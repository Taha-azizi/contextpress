from __future__ import annotations

import asyncio
import copy
import warnings
from typing import TYPE_CHECKING, Any

from contextpress.compression import apply_stage_selection, normalize_compression_level
from contextpress.costs import CostEstimate, estimate_token_cost
from contextpress.models import clone_conversation
from contextpress.normalizer import denormalize_output, normalize_messages
from contextpress.pipeline import VALID_LLM_MODES, Pipeline
from contextpress.profiles import PROFILES, Profile, StageConfig
from contextpress.registry import register_stage as _register_stage
from contextpress.stats import CompressionResult, CompressionStats, count_conversation_tokens
from contextpress.warnings_capture import capture_warnings

if TYPE_CHECKING:
    from collections.abc import Callable

    from contextpress.llm.base import LLMBackend
    from contextpress.strategies.base import BaseStrategy


def _validate_token_budget(token_budget: int | None) -> None:
    if token_budget is None:
        return
    if isinstance(token_budget, bool) or not isinstance(token_budget, int):
        raise TypeError("token_budget must be a positive int or None (bools are not allowed)")
    if token_budget < 1:
        raise ValueError("token_budget must be >= 1 when set")


class ContextManager:
    """Main API: ``compress()`` runs Tier 1 (and Tier 2 if ``llm_backend`` is set).

    ``model`` is only for tiktoken when enforcing ``token_budget``. It does not call that model
    unless you pass an ``llm_backend`` that uses it.
    """

    def __init__(
        self,
        type: str = "chat",
        model: str | None = None,
        llm_backend: LLMBackend | None = None,
        *,
        compression: str | None = None,
        llm_min_input_chars: int = 1500,
        llm_max_summary_tokens: int = 2048,
        llm_mode: str = "replace_all",
        cost_provider: str | None = None,
        cost_output_tokens: int = 0,
    ):
        if type not in PROFILES:
            raise ValueError(f"unknown context type {type!r}")
        if llm_mode not in VALID_LLM_MODES:
            raise ValueError(
                f"unknown llm_mode {llm_mode!r}; use one of: {sorted(VALID_LLM_MODES)}"
            )
        self._type = type
        self._profile: Profile = copy.deepcopy(PROFILES[type])
        if compression is None:
            compression = "low" if type == "chat" else "medium"
        self._compression: str = normalize_compression_level(compression)
        self.model = model
        self.llm_backend = llm_backend
        self.llm_min_input_chars = int(llm_min_input_chars)
        self.llm_max_summary_tokens = int(llm_max_summary_tokens)
        self.llm_mode = llm_mode
        # When set, compress(..., return_stats=True) attaches USD fields on stats.
        self.cost_provider = cost_provider
        self.cost_output_tokens = int(cost_output_tokens)
        self._custom_stages: dict[str, StageConfig] = {}

    def estimate_tokens(self, messages: Any, *, model: str | None = None) -> int:
        """Count tokens for ``messages`` using the same encoding as the budget stage."""
        conv, _ = normalize_messages(messages, context_type=self._type)
        return count_conversation_tokens(conv, model if model is not None else self.model)

    def estimate_cost(
        self,
        messages: Any,
        *,
        provider: str = "openai",
        model: str | None = None,
        output_tokens: int = 0,
    ) -> CostEstimate:
        """Approximate USD cost for ``messages`` (bundled list prices; for planning)."""
        tok_model = model if model is not None else self.model
        tokens = self.estimate_tokens(messages, model=tok_model)
        return estimate_token_cost(
            tokens,
            provider=provider,
            model=tok_model or "gpt-4o-mini",
            output_tokens=output_tokens,
        )

    def fits_budget(
        self,
        messages: Any,
        token_budget: int,
        *,
        compression: str | None = None,
        stages: list[str] | None = None,
        disable: list[str] | None = None,
    ) -> bool:
        """Return True if ``messages`` would fit ``token_budget`` after compression (dry run)."""
        preview = self.preview(
            messages,
            token_budget=token_budget,
            compression=compression,
            stages=stages,
            disable=disable,
        )
        return preview.stats.tokens_after <= token_budget

    def compare_presets(
        self,
        messages: Any,
        token_budget: int | None = None,
        *,
        presets: tuple[str, ...] = ("low", "medium", "high"),
    ) -> dict[str, CompressionStats]:
        """Dry-run each compression preset and return stats keyed by preset name."""
        results: dict[str, CompressionStats] = {}
        for preset in presets:
            preview = self.preview(messages, token_budget=token_budget, compression=preset)
            results[preset] = preview.stats
        return results

    def recommend_preset(
        self,
        messages: Any,
        token_budget: int,
        *,
        presets: tuple[str, ...] = ("low", "medium", "high"),
    ) -> str:
        """Return the mildest preset whose dry-run output fits ``token_budget``.

        Chat starts on ``low``. ``rag_doc`` and ``agent`` start on ``medium``.
        This method does not change that starting point. Presets are tried in
        order (default: low → medium → high). If none fit, returns the preset
        with the lowest ``tokens_after`` (most compression).
        """
        _validate_token_budget(token_budget)
        rows = self.compare_presets(messages, token_budget=token_budget, presets=presets)
        for preset in presets:
            if rows[preset].tokens_after <= token_budget:
                return preset
        return min(presets, key=lambda name: rows[name].tokens_after)

    def preview(
        self,
        messages: Any,
        token_budget: int | None = None,
        *,
        compression: str | None = None,
        stages: list[str] | None = None,
        disable: list[str] | None = None,
    ) -> CompressionResult:
        """Dry-run compression: stats only, original ``messages`` returned unchanged."""
        return self.compress(
            messages,
            token_budget=token_budget,
            compression=compression,
            stages=stages,
            disable=disable,
            return_stats=True,
            dry_run=True,
        )

    def register_stage(
        self,
        name: str,
        factory: Callable[..., BaseStrategy],
        *,
        before: str = "budget",
        aggressiveness: float = 0.5,
    ) -> None:
        """Register a custom pipeline stage (see ``contextpress.registry``)."""
        _register_stage(name, factory, before=before)
        self._custom_stages[name] = StageConfig(enabled=False, aggressiveness=aggressiveness)

    def compress(
        self,
        messages: Any,
        token_budget: int | None = None,
        *,
        compression: str | None = None,
        stages: list[str] | None = None,
        disable: list[str] | None = None,
        return_stats: bool = False,
        dry_run: bool = False,
        cost_provider: str | None = None,
        output_tokens: int | None = None,
    ) -> Any | CompressionResult:
        """Run the pipeline; return value matches input shape (dict list, tuples, strings, etc.).

        ``token_budget`` must be a positive int or None. Unknown keys in ``disable`` are ignored.
        With ``return_stats=True``, returns a ``CompressionResult`` with ``messages`` and ``stats``.
        With ``dry_run=True``, runs Tier 1 only (no LLM calls) and returns the original messages.
        When ``cost_provider`` (or ``self.cost_provider``) is set and stats are returned,
        ``stats`` includes approximate input USD before/after compression.
        ``output_tokens`` (or ``self.cost_output_tokens``) adds an assumed completion cost
        that is unchanged by compression.
        """
        if dry_run:
            return_stats = True
        _validate_token_budget(token_budget)
        level = compression if compression is not None else self._compression
        level = normalize_compression_level(level)
        profile = copy.deepcopy(self._profile)
        custom_stages = copy.deepcopy(self._custom_stages)
        apply_stage_selection(
            profile,
            base_profile=self._profile,
            compression=level,
            stages=stages,
            disable=disable,
            token_budget=token_budget,
            custom_stages=custom_stages,
        )

        conv, ctx = normalize_messages(messages, context_type=self._type)
        stats = CompressionStats(compression_level=level) if return_stats else None
        pipeline = Pipeline(
            profile,
            token_budget=token_budget,
            model=self.model,
            llm_backend=self.llm_backend,
            llm_min_input_chars=self.llm_min_input_chars,
            llm_max_summary_tokens=self.llm_max_summary_tokens,
            llm_mode=self.llm_mode,
            custom_stages=custom_stages,
            compression_level=level,
        )
        with capture_warnings() as captured:
            out = pipeline.run(conv, stats=stats, dry_run=dry_run)
        if stats is not None:
            stats.warnings_emitted = captured
            prov = cost_provider if cost_provider is not None else self.cost_provider
            if prov is not None:
                out_tok = output_tokens if output_tokens is not None else self.cost_output_tokens
                stats.attach_cost(
                    provider=prov,
                    model=self.model or "gpt-4o-mini",
                    output_tokens=out_tok,
                )
        if dry_run:
            messages_out = denormalize_output(clone_conversation(conv), ctx)
        else:
            messages_out = denormalize_output(out, ctx)
        if return_stats:
            assert stats is not None
            return CompressionResult(messages=messages_out, stats=stats)
        return messages_out

    def compress_many(
        self,
        conversations: list[Any],
        token_budget: int | None = None,
        *,
        compression: str | None = None,
        stages: list[str] | None = None,
        disable: list[str] | None = None,
        return_stats: bool = False,
        dry_run: bool = False,
        cost_provider: str | None = None,
        output_tokens: int | None = None,
    ) -> list[Any] | list[CompressionResult]:
        """Run ``compress()`` on each conversation in ``conversations``."""
        if not isinstance(conversations, list):
            raise TypeError("conversations must be a list")
        return [
            self.compress(
                messages,
                token_budget=token_budget,
                compression=compression,
                stages=stages,
                disable=disable,
                return_stats=return_stats,
                dry_run=dry_run,
                cost_provider=cost_provider,
                output_tokens=output_tokens,
            )
            for messages in conversations
        ]

    async def compress_async(
        self,
        messages: Any,
        token_budget: int | None = None,
        *,
        compression: str | None = None,
        stages: list[str] | None = None,
        disable: list[str] | None = None,
        return_stats: bool = False,
        dry_run: bool = False,
        cost_provider: str | None = None,
        output_tokens: int | None = None,
    ) -> Any | CompressionResult:
        """Async wrapper around ``compress()`` (runs in a worker thread)."""
        return await asyncio.to_thread(
            self.compress,
            messages,
            token_budget,
            compression=compression,
            stages=stages,
            disable=disable,
            return_stats=return_stats,
            dry_run=dry_run,
            cost_provider=cost_provider,
            output_tokens=output_tokens,
        )

    def set_compression(self, compression: str) -> None:
        """Change the default preset for subsequent ``compress()`` calls (low / medium / high)."""
        self._compression = normalize_compression_level(compression)

    def configure(self, stage: str, **kwargs: Any) -> None:
        """Patch ``StageConfig`` fields on the live profile (e.g. aggressiveness, enabled)."""
        if stage in self._custom_stages:
            sc = self._custom_stages[stage]
        elif hasattr(self._profile, stage):
            sc = getattr(self._profile, stage)
        else:
            raise ValueError(f"unknown stage {stage!r}")
        for k, v in kwargs.items():
            if hasattr(sc, k):
                setattr(sc, k, v)
        unknown = [k for k in kwargs if not hasattr(sc, k)]
        if unknown:
            warnings.warn(
                f"contextpress: configure({stage!r}) ignored unknown key(s): {unknown}",
                stacklevel=2,
            )
