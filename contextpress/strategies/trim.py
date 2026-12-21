"""Keep the opening and the live tail; drop the middle of the thread."""

from __future__ import annotations

import copy

from contextpress.models import Conversation, Turn, clone_turn
from contextpress.normalizer import extract_text_for_processing
from contextpress.strategies.base import BaseStrategy
from contextpress.strategies.recency import _split_sentences
from contextpress.text_sim import tfidf_query_scores
from contextpress.tools import has_tool_marker, tool_group_indices

_STUB = "[{n} earlier messages omitted]"
_QUERY_SENTENCE = 0.3
_SENTENCE_END = frozenset(".!?")
_TRAILING_CLOSE = frozenset("\"'”’»)]")


def _ends_sentence(text: str) -> bool:
    """True when the section ends a sentence, ignoring a closing quote or bracket."""
    stripped = text.rstrip()
    while stripped and stripped[-1] in _TRAILING_CLOSE:
        stripped = stripped[:-1].rstrip()
    return bool(stripped) and stripped[-1] in _SENTENCE_END


def _last_user_text(turns: list[Turn]) -> str:
    for turn in reversed(turns):
        if turn.role == "user":
            return extract_text_for_processing(turn)
    return ""


def _best_sentence_score(text: str, query: str) -> float:
    sentences = _split_sentences(text) or ([text] if text.strip() else [])
    if not sentences or not query.strip():
        return 0.0
    scores = tfidf_query_scores(query, sentences)
    return max(scores) if scores else 0.0


def _head_tail(aggressiveness: float) -> tuple[int, int]:
    """Non-system turns to keep at each end. Tail is always at least 3."""
    if aggressiveness < 0.35:
        return 3, 4
    if aggressiveness < 0.7:
        return 2, 3
    return 1, 3


class TrimStrategy(BaseStrategy):
    """Drop middle history. Opening intent and the last few turns stay verbatim."""

    def __init__(self, aggressiveness: float = 0.5, **kwargs: object):
        super().__init__(aggressiveness, **kwargs)

    def process(self, conversation: Conversation) -> Conversation:
        turns = conversation.turns
        ns = [i for i, t in enumerate(turns) if not self._is_protected(t)]
        head, tail = _head_tail(self.aggressiveness)
        if len(ns) <= head + tail:
            return Conversation(
                turns=[clone_turn(t) for t in turns],
                type=conversation.type,
                metadata=copy.deepcopy(conversation.metadata),
            )

        keep: set[int] = {i for i, t in enumerate(turns) if self._is_protected(t)}
        keep.update(ns[:head])
        keep.update(ns[-tail:])
        if conversation.type == "rag_doc":
            query = _last_user_text(turns)
            for i in ns:
                if i in keep:
                    continue
                text = extract_text_for_processing(turns[i])
                if _best_sentence_score(text, query) >= _QUERY_SENTENCE:
                    keep.add(i)
            # A blank line can split the asked sentence into the next section.
            # Continue only the best matching section, and only when it does
            # not already end a sentence. One following section, not a chain.
            ns_set = set(ns)
            best_i: int | None = None
            best_score = 0.0
            last_user = next(
                (i for i in range(len(turns) - 1, -1, -1) if turns[i].role == "user"),
                None,
            )
            for i in ns:
                if i == last_user:
                    continue
                text = extract_text_for_processing(turns[i])
                score = _best_sentence_score(text, query)
                if score > best_score:
                    best_score = score
                    best_i = i
            if (
                best_i is not None
                and best_score >= _QUERY_SENTENCE
                and not _ends_sentence(extract_text_for_processing(turns[best_i]))
            ):
                nxt = best_i + 1
                if nxt in ns_set:
                    keep.add(nxt)
        for i in ns:
            if has_tool_marker(turns[i]):
                keep.update(tool_group_indices(turns, i))

        dropped = [i for i in ns if i not in keep]
        if not dropped:
            return Conversation(
                turns=[clone_turn(t) for t in turns],
                type=conversation.type,
                metadata=copy.deepcopy(conversation.metadata),
            )

        stub_at = dropped[0]
        out: list[Turn] = []
        stub_added = False
        for i, t in enumerate(turns):
            if i == stub_at and not stub_added:
                out.append(
                    Turn(
                        role="assistant",
                        content=_STUB.format(n=len(dropped)),
                        compressed=True,
                        metadata={"_trim_stub": True, "omitted": len(dropped)},
                    )
                )
                stub_added = True
            if i in keep:
                out.append(clone_turn(t))

        if not stub_added:
            out.append(
                Turn(
                    role="assistant",
                    content=_STUB.format(n=len(dropped)),
                    compressed=True,
                    metadata={"_trim_stub": True, "omitted": len(dropped)},
                )
            )

        return Conversation(
            turns=out,
            type=conversation.type,
            metadata=copy.deepcopy(conversation.metadata),
        )
