"""Pin critical spans dropped by rag_doc medium/high compression."""

from __future__ import annotations

import copy
import re

from contextpress.critical_spans import extract_critical_spans, span_present
from contextpress.models import Conversation, Turn, clone_turn
from contextpress.namespans import extract_names, name_present
from contextpress.normalizer import apply_text_to_turn, extract_text_for_processing
from contextpress.strategies.recency import _split_sentences
from contextpress.text_sim import tfidf_query_scores

KEPT_FIGURES_LINE = "Kept figures:"
KEPT_NAMES_LINE = "Kept names:"
PIN_TARGET_KEY = "_pinned_facts"
# Numbers are short. One shared cap of 40 filled up on a pasted chapter and
# left later figures unpinned (0.7.7). URLs and identifiers stay tighter.
MAX_PINNED_NUMBERS = 120
MAX_PINNED_OTHER = 40
# 0.7.8 capped names at 160. One 20k page has 235 names, so the tail was
# dropped (0.7.10). When a text still exceeds the cap, keep the names whose
# sentence is closest to the question.
MAX_PINNED_NAMES = 240
_IS_NUMBER = re.compile(r"^(?:\d{4}-\d{2}-\d{2}|\d+\.\d+(?:\.\d+)*|\d{3,})$")


def _non_system_text(conversation: Conversation) -> str:
    parts: list[str] = []
    for turn in conversation.turns:
        if turn.role == "system":
            continue
        parts.append(extract_text_for_processing(turn))
    return "\n".join(parts)


def _pin_target_index(turns: list[Turn]) -> int | None:
    for i, turn in enumerate(turns):
        if turn.metadata.get("_trim_stub"):
            return i
    last_user: int | None = None
    for i in range(len(turns) - 1, -1, -1):
        if turns[i].role == "user":
            last_user = i
            break
    compressed: list[int] = []
    for i, turn in enumerate(turns):
        if turn.role == "system":
            continue
        if last_user is not None and i == last_user:
            continue
        if turn.compressed:
            compressed.append(i)
    if compressed:
        return compressed[-1]
    if last_user is not None and last_user > 0:
        return last_user - 1
    return None


def _spans_to_pin(original_text: str, compressed_text: str) -> list[str]:
    blob = compressed_text.casefold()
    numbers: list[str] = []
    others: list[str] = []
    for span in extract_critical_spans(original_text):
        if span_present(span, blob):
            continue
        bucket = numbers if _IS_NUMBER.fullmatch(span) else others
        cap = MAX_PINNED_NUMBERS if bucket is numbers else MAX_PINNED_OTHER
        if len(bucket) >= cap:
            continue
        bucket.append(span)
    return numbers + others


def _last_user_text(conversation: Conversation) -> str:
    for turn in reversed(conversation.turns):
        if turn.role == "user":
            return extract_text_for_processing(turn)
    return ""


def _dropped_name_sentences(original_text: str, compressed_text: str) -> list[tuple[str, str]]:
    """Dropped names with the first sentence that contained them, first-seen."""
    sentences = _split_sentences(original_text)
    if not sentences and original_text.strip():
        sentences = [original_text]
    found: list[tuple[str, str]] = []
    seen: set[str] = set()
    for sentence in sentences:
        for name in extract_names(sentence):
            if name in seen:
                continue
            seen.add(name)
            if name_present(name, compressed_text):
                continue
            found.append((name, sentence))
    return found


def _names_to_pin(original_text: str, compressed_text: str, question: str) -> list[str]:
    dropped = _dropped_name_sentences(original_text, compressed_text)
    if len(dropped) <= MAX_PINNED_NAMES:
        return [name for name, _sentence in dropped]
    sentences = list(dict.fromkeys(sentence for _name, sentence in dropped))
    score_by_sentence = dict(zip(sentences, tfidf_query_scores(question, sentences), strict=True))
    ranked = sorted(
        enumerate(dropped),
        key=lambda pair: (-score_by_sentence[pair[1][1]], pair[0]),
    )
    return [name for _index, (name, _sentence) in ranked[:MAX_PINNED_NAMES]]


def apply_pinned_facts(
    original: Conversation, compressed: Conversation
) -> tuple[Conversation, int]:
    """Append dropped figures and names. Returns (conv, pin count)."""
    if original.type != "rag_doc" or compressed.type != "rag_doc":
        return compressed, 0

    orig_text = _non_system_text(original)
    comp_text = _non_system_text(compressed)
    lines: list[tuple[str, str]] = []
    figures = _spans_to_pin(orig_text, comp_text)
    if figures:
        lines.append((KEPT_FIGURES_LINE, f"{KEPT_FIGURES_LINE} " + "; ".join(figures)))
    kept_names = _names_to_pin(orig_text, comp_text, _last_user_text(original))
    if kept_names:
        lines.append((KEPT_NAMES_LINE, f"{KEPT_NAMES_LINE} " + "; ".join(kept_names)))
    if not lines:
        return compressed, 0

    turns = [clone_turn(t) for t in compressed.turns]
    target = _pin_target_index(turns)
    if target is None:
        return compressed, 0

    for marker, line in lines:
        turns[target] = apply_text_to_turn(turns[target], _append_line(turns[target], line, marker))
    turns[target].metadata[PIN_TARGET_KEY] = True
    return (
        Conversation(
            turns=turns,
            type=compressed.type,
            metadata=copy.deepcopy(compressed.metadata),
        ),
        len(figures) + len(kept_names),
    )


def _append_line(turn: Turn, line: str, marker: str) -> str:
    text = extract_text_for_processing(turn)
    if marker in text:
        return text
    return f"{text.rstrip()}\n{line}" if text.strip() else line


def count_pinned_facts(conversation: Conversation) -> int:
    """Count items still listed on Kept figures / Kept names lines."""
    n = 0
    for turn in conversation.turns:
        for line in extract_text_for_processing(turn).splitlines():
            marker = _pin_marker(line)
            if marker is None:
                continue
            rest = line[len(marker) :].strip()
            if rest:
                n += len([part for part in rest.split(";") if part.strip()])
    return n


def _pin_marker(line: str) -> str | None:
    stripped = line.strip()
    if stripped.startswith(KEPT_FIGURES_LINE):
        return KEPT_FIGURES_LINE
    if stripped.startswith(KEPT_NAMES_LINE):
        return KEPT_NAMES_LINE
    return None


def shorten_pin_lines(
    conversation: Conversation, *, token_budget: int, model: str | None
) -> Conversation:
    """Drop pin items from the end until the thread fits, or the pin lines are empty."""
    from contextpress.stats import count_turn_tokens, get_encoding

    enc = get_encoding(model)
    turns = [clone_turn(t) for t in conversation.turns]

    def total() -> int:
        return sum(count_turn_tokens(t, enc) for t in turns)

    if total() <= token_budget:
        return conversation

    target = next((i for i, t in enumerate(turns) if t.metadata.get(PIN_TARGET_KEY)), None)
    if target is None:
        target = next(
            (
                i
                for i, t in enumerate(turns)
                if any(_pin_marker(line) for line in extract_text_for_processing(t).splitlines())
            ),
            None,
        )
    if target is None:
        return conversation

    text = extract_text_for_processing(turns[target])
    body: list[str] = []
    pins: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        marker = _pin_marker(line)
        if marker is None:
            body.append(line)
            continue
        rest = line[len(marker) :].strip()
        pins.append((marker, [part.strip() for part in rest.split(";") if part.strip()]))
    if not pins:
        return conversation

    shortened = False
    while total() > token_budget and any(items for _marker, items in pins):
        for marker_items in reversed(pins):
            if marker_items[1]:
                marker_items[1].pop()
                shortened = True
                break
        rebuilt = _rebuild_pin_text(body, pins)
        turns[target] = apply_text_to_turn(turns[target], rebuilt)
        turns[target].metadata[PIN_TARGET_KEY] = True

    if not shortened:
        return conversation
    return Conversation(
        turns=turns,
        type=conversation.type,
        metadata=copy.deepcopy(conversation.metadata),
    )


def _rebuild_pin_text(body: list[str], pins: list[tuple[str, list[str]]]) -> str:
    lines = [line for line in body]
    while lines and not lines[-1].strip():
        lines.pop()
    for marker, items in pins:
        if items:
            lines.append(f"{marker} " + "; ".join(items))
    return "\n".join(lines)
