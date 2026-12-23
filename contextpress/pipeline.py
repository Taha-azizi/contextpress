"""
CONTEXTPRESS BEHAVIOR CONTRACT
===============================
1. system turns are ALWAYS passed through NLP stages untouched. Budget may
   truncate system content as a last resort when the token cap cannot otherwise
   be met (emits a warning).
2. Input is NEVER mutated. Always return new objects.
3. Output format ALWAYS mirrors input format.
4. Most recent 3 non-system turns are NEVER compressed by recency, except a
   ``rag_doc`` turn longer than 1,500 tokens that is not the last user turn.
   On ``medium`` / ``high`` that turn is reduced to query-relevant sentences.
5. Last 2 non-system turns are NEVER removed by budget. The turn that holds
   ``Kept figures:`` / ``Kept names:`` is protected the same way.
6. Trim never removes system turns, the opening non-system turns, or the last 3
   non-system turns. Tool call/result groups that fall in the dropped span are kept.
   On ``rag_doc``, trim also keeps a turn whose best sentence has TF-IDF cosine
   >= 0.3 against the last user turn. If the best matching section does not end
   a sentence, trim also keeps the next section so the split sentence finishes.
7. Resolution requires BOTH sides in chat mode. One side is not enough.
8. In repetition detection, the MORE RECENT turn wins. On ``rag_doc``, the
   last user turn and a turn whose best sentence scores at least 0.3 against
   that question are kept; the duplicate is dropped instead. If both turns
   are kept that way, neither is dropped.
9. Tier 1 (no LLM) behavior is ALWAYS deterministic. Tests must pass consistently.
10. LLM backend failures fall back to Tier 1 and emit a warning.
11. token_budget=None means run all stages but skip budget enforcement.
12. Compression presets (low/medium/high) select non-budget stages; budget runs when
    token_budget is set unless opted out. On ``rag_doc`` ``medium`` / ``high``,
    pins are applied after every non-budget stage and before budget, including
    on preview / dry_run, so ``tokens_after`` matches compress. If the pinned
    thread is still over budget after turn drops, pin lines are shortened from
    the end and a warning is emitted.
13. Tier 2 (when enabled) may dedupe non-system turns, then replace them with one assistant
    summary; system turns stay unchanged.
14. Lexical never mutates system turns, JSON blobs, fenced JSON, or tool
    call/result turns. It only substitutes whole words/phrases from a frozen
    dictionary. rag_doc leaves lexical off unless stages= names it.
    Opt-in ``contractions`` / ``wordy_phrases`` reuse the same mechanism with
    different dictionaries; ``number_normalize`` rewrites multi-word number
    phrases to digits. None of those three are in low/medium/high presets.
15. Abbrev and alias never mutate system / JSON / tool turns. Alias only fires
    for phrases that repeat 3+ times in the conversation (chat/agent).
16. On ``rag_doc``, filler does not rewrite the last user turn.
17. On ``rag_doc`` ``medium`` / ``high``, critical spans dropped by trim, recency,
    or long-turn sentence cuts are appended once on the trim stub or a compressed
    turn (``Kept figures: …``). Numbers, decimals, and ISO dates cap at 120.
    URLs, emails, paths, and identifiers cap at 40. Two-word names go on a
    separate line (``Kept names: …``, max 240). When more names were dropped
    than that, the line keeps the names whose sentence is closest to the last
    user turn. Chat/agent runs do not pin. Pins are counted in the token
    budget: preview includes them, and budget runs on the pinned thread.
"""

from __future__ import annotations

import copy
import time
import warnings
from typing import TYPE_CHECKING, Any

from contextpress.compression import STAGE_ORDER, normalize_compression_level
from contextpress.models import Conversation, Turn, clone_conversation, clone_turn
from contextpress.normalizer import extract_text_for_processing
from contextpress.pinned_facts import apply_pinned_facts, count_pinned_facts
from contextpress.profiles import Profile, StageConfig
from contextpress.registry import (
    build_custom_strategy,
    effective_stage_order,
    registered_stage_names,
)
from contextpress.stats import CompressionStats, ConversationTokenCounter, get_encoding
from contextpress.strategies.abbrev import AbbreviationStrategy
from contextpress.strategies.alias import AliasStrategy
from contextpress.strategies.base import BaseStrategy
from contextpress.strategies.budget import BudgetStrategy
from contextpress.strategies.filler import FillerStrategy
from contextpress.strategies.lexical import LexicalCompression
from contextpress.strategies.number_normalize import NumberNormalizeStrategy
from contextpress.strategies.recency import RecencyStrategy
from contextpress.strategies.repetition import RepetitionStrategy
from contextpress.strategies.resolution import ResolutionStrategy
from contextpress.strategies.structure import StructureStrategy
from contextpress.strategies.trim import TrimStrategy

if TYPE_CHECKING:
    from contextpress.llm.base import LLMBackend

VALID_LLM_MODES = frozenset({"replace_all", "dedupe_only", "summarize_only"})


class Pipeline:
    """Runs STAGE_ORDER on a copy of the conversation; optional LLM pass at the end."""

    STAGE_ORDER = list(STAGE_ORDER)

    def __init__(
        self,
        profile: Profile,
        token_budget: int | None = None,
        model: str | None = None,
        llm_backend: LLMBackend | None = None,
        *,
        llm_min_input_chars: int = 1500,
        llm_max_summary_tokens: int = 2048,
        llm_mode: str = "replace_all",
        custom_stages: dict[str, StageConfig] | None = None,
        compression_level: str = "medium",
    ):
        self.profile = profile
        self.compression_level = normalize_compression_level(compression_level)
        self.token_budget = token_budget
        self.model = model
        self.llm_backend = llm_backend  # None = Tier 1 only
        self.llm_min_input_chars = max(0, int(llm_min_input_chars))
        self.llm_max_summary_tokens = max(64, int(llm_max_summary_tokens))
        if llm_mode not in VALID_LLM_MODES:
            raise ValueError(
                f"unknown llm_mode {llm_mode!r}; use one of: {sorted(VALID_LLM_MODES)}"
            )
        self.llm_mode = llm_mode
        self.custom_stages = custom_stages or {}
        self._encoding = get_encoding(self.model)

    def run(
        self,
        conversation: Conversation,
        stats: CompressionStats | None = None,
        *,
        dry_run: bool = False,
    ) -> Conversation:
        token_counter = ConversationTokenCounter(self._encoding)
        if stats is not None:
            stats.turns_before = len(conversation.turns)
            stats.tokens_before = token_counter.count_conversation(conversation)
            stats.context_type = conversation.type
            stats.token_budget = self.token_budget
            stats.dry_run = dry_run

        result = clone_conversation(conversation)
        stage_order = effective_stage_order()
        running_tokens = stats.tokens_before if stats is not None else 0
        t_run = time.perf_counter()
        run_budget = False
        for stage_name in stage_order:
            if stage_name == "budget":
                if self.token_budget is None:
                    continue
                stage_config = self._stage_config(stage_name)
                if stage_config is None or not stage_config.enabled:
                    continue
                run_budget = True
                continue
            stage_config = self._stage_config(stage_name)
            if stage_config is None or not stage_config.enabled:
                continue
            result, running_tokens = self._run_recorded_stage(
                stage_name,
                stage_config,
                result,
                stats,
                token_counter,
                running_tokens,
            )

        if self.profile.name == "rag_doc" and self.compression_level in ("medium", "high"):
            result, pinned = apply_pinned_facts(conversation, result)
            if stats is not None:
                stats.pinned_fact_count = pinned
                if pinned:
                    running_tokens = token_counter.count_conversation(result)

        if run_budget:
            budget_config = self._stage_config("budget")
            if budget_config is not None:
                result, running_tokens = self._run_recorded_stage(
                    "budget",
                    budget_config,
                    result,
                    stats,
                    token_counter,
                    running_tokens,
                )
                if stats is not None:
                    stats.pinned_fact_count = count_pinned_facts(result)

        if self.llm_backend is not None and not dry_run:
            result = self._run_llm_tier(result, stats=stats)

        if stats is not None:
            stats.turns_after = len(result.turns)
            stats.tokens_after = running_tokens
            if self.llm_backend is not None and not dry_run:
                stats.tokens_after = token_counter.count_conversation(result)
            stats.elapsed_ms = round((time.perf_counter() - t_run) * 1000.0, 3)

        return result

    def _run_recorded_stage(
        self,
        stage_name: str,
        stage_config: StageConfig,
        result: Conversation,
        stats: CompressionStats | None,
        token_counter: ConversationTokenCounter,
        running_tokens: int,
    ) -> tuple[Conversation, int]:
        before_turns = len(result.turns)
        t_stage = time.perf_counter()
        strategy = self._build_strategy(stage_name, stage_config)
        result = strategy.process(result)
        if stats is not None:
            stats.stages_run.append(stage_name)
            stats.elapsed_ms_by_stage[stage_name] = round(
                (time.perf_counter() - t_stage) * 1000.0, 3
            )
            turn_delta = len(result.turns) - before_turns
            if turn_delta != 0:
                stats.turn_delta_by_stage[stage_name] = turn_delta
            after_tokens = token_counter.count_conversation(result)
            token_delta = after_tokens - running_tokens
            if token_delta != 0:
                stats.token_delta_by_stage[stage_name] = token_delta
            running_tokens = after_tokens
        return result, running_tokens

    def _stage_config(self, name: str) -> StageConfig | None:
        if name in self.custom_stages:
            return self.custom_stages[name]
        if hasattr(self.profile, name):
            return getattr(self.profile, name)
        return None

    def _build_strategy(self, name: str, config: StageConfig) -> BaseStrategy:
        kwargs: dict[str, Any] = {
            "aggressiveness": config.aggressiveness,
            "conv_type": self.profile.name,
            "role_aware": self.profile.role_aware,
        }
        if name in registered_stage_names():
            return build_custom_strategy(
                name,
                config,
                conv_type=self.profile.name,
                role_aware=self.profile.role_aware,
            )
        if name == "structure":
            return StructureStrategy(**kwargs)
        if name == "lexical":
            return LexicalCompression(
                encoding_name=self._encoding.name,
                dict_name="lexical",
                **kwargs,
            )
        if name == "contractions":
            return LexicalCompression(
                encoding_name=self._encoding.name,
                dict_name="contractions",
                allow_equal_tokens=True,
                **kwargs,
            )
        if name == "wordy_phrases":
            return LexicalCompression(
                encoding_name=self._encoding.name,
                dict_name="wordy_phrases",
                **kwargs,
            )
        if name == "number_normalize":
            return NumberNormalizeStrategy(
                encoding_name=self._encoding.name,
                **kwargs,
            )
        if name == "filler":
            return FillerStrategy(**kwargs)
        if name == "abbrev":
            return AbbreviationStrategy(
                encoding_name=self._encoding.name,
                **kwargs,
            )
        if name == "alias":
            return AliasStrategy(
                encoding_name=self._encoding.name,
                **kwargs,
            )
        if name == "repetition":
            return RepetitionStrategy(**kwargs)
        if name == "trim":
            return TrimStrategy(**kwargs)
        if name == "resolution":
            return ResolutionStrategy(**kwargs)
        if name == "recency":
            long_turn_mode = None
            if self.profile.name == "rag_doc":
                long_turn_mode = "high" if self.profile.trim.enabled else "medium"
            return RecencyStrategy(**kwargs, long_turn_mode=long_turn_mode)
        if name == "budget":
            if self.token_budget is None:
                raise RuntimeError("budget stage requires token_budget")
            return BudgetStrategy(
                aggressiveness=config.aggressiveness,
                token_budget=self.token_budget,
                model=self.model,
            )
        raise ValueError(f"unknown stage {name!r}")

    def _run_llm_tier(
        self,
        conversation: Conversation,
        stats: CompressionStats | None = None,
    ) -> Conversation:
        if self.llm_backend is None:
            return conversation

        turns = conversation.turns
        system_turns = [clone_turn(t) for t in turns if t.role == "system"]
        ns_turns = [t for t in turns if t.role != "system"]
        if not ns_turns:
            return conversation

        if stats is not None:
            stats.llm_dedup_turns_before = len(ns_turns)

        texts = [extract_text_for_processing(t) for t in ns_turns]
        if self.llm_mode in ("replace_all", "dedupe_only"):
            try:
                keep_idx = self.llm_backend.deduplicate(texts)
            except Exception:
                warnings.warn(
                    "contextpress: LLM deduplicate failed; keeping all non-system turns",
                    stacklevel=2,
                )
                keep_idx = list(range(len(ns_turns)))
            valid = sorted(
                {
                    i
                    for i in keep_idx
                    if type(i) is int and not isinstance(i, bool) and 0 <= i < len(ns_turns)
                }
            )
            if not valid:
                valid = list(range(len(ns_turns)))
            if len(valid) < len(ns_turns):
                ns_turns = [ns_turns[i] for i in valid]
                texts = [texts[i] for i in valid]

            if stats is not None:
                stats.llm_dedup_turns_after = len(ns_turns)

            if self.llm_mode == "dedupe_only":
                new_turns = list(system_turns) + [clone_turn(t) for t in ns_turns]
                if stats is not None:
                    stats.llm_tier_applied = True
                return Conversation(
                    turns=new_turns,
                    type=conversation.type,
                    metadata=copy.deepcopy(conversation.metadata),
                )

        lines = [f"{t.role}: {txt}" for t, txt in zip(ns_turns, texts, strict=True)]
        combined = "\n\n".join(lines)
        if self.llm_min_input_chars > 0 and len(combined) < self.llm_min_input_chars:
            return conversation

        try:
            summary = self.llm_backend.summarize(combined, max_tokens=self.llm_max_summary_tokens)
        except Exception:
            warnings.warn(
                "contextpress: LLM tier failed; using Tier 1 result only",
                stacklevel=2,
            )
            return conversation

        summary = (summary or "").strip()
        if not summary:
            return conversation

        if stats is not None:
            stats.llm_tier_applied = True

        if self.llm_mode == "summarize_only":
            new_turns = list(system_turns) + [clone_turn(t) for t in ns_turns]
            new_turns.append(
                Turn(
                    role="assistant",
                    content=summary,
                    metadata={"source": "contextpress_llm_tier", "mode": "summarize_only"},
                    compressed=True,
                )
            )
            return Conversation(
                turns=new_turns,
                type=conversation.type,
                metadata=copy.deepcopy(conversation.metadata),
            )

        new_turns: list[Turn] = list(system_turns)
        new_turns.append(
            Turn(
                role="assistant",
                content=summary,
                metadata={"source": "contextpress_llm_tier"},
                compressed=True,
            )
        )
        return Conversation(
            turns=new_turns,
            type=conversation.type,
            metadata=copy.deepcopy(conversation.metadata),
        )
