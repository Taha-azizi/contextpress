"""Two-word capitalized names. A newline does not join the words."""

from __future__ import annotations

import re

_NAME = re.compile(r"(?<![A-Za-z])[A-Z][a-z]+(?:[ \t]+[A-Z][a-z]+)+(?![A-Za-z])")
_WS = re.compile(r"\s+")
# Capitalized only because a sentence started. "The Thing" and "As Mars"
# are not names. A real name that starts a sentence, "Ada Lovelace", stays.
_SENTENCE_OPENERS = frozenset(
    """
    The A An As At By For From In Into Of On Onto Over To With Without
    After Before About Against Among Between Through During Under Upon Within
    This That These Those It He She We They You
    But And Or If When While Because Although Though Since Until Unless Whether
    Where What Which Who Whom Whose Why How
    There Here Then Thus Hence Also Still Even Just Only Not
    His Her Their Our My Your Its
    """.split()
)
_SKIP_BEFORE = frozenset(" \t\"'“”‘’«»([")
_SENTENCE_END = frozenset(".!?")


def extract_names(text: str) -> list[str]:
    """Unique names, first-seen order. Words must sit on the same line."""
    hits: list[tuple[str, bool]] = []
    mid_sentence: set[str] = set()
    for match in _NAME.finditer(text):
        name = _WS.sub(" ", match.group())
        at_start = _at_sentence_start(text, match.start())
        hits.append((name, at_start))
        if not at_start:
            mid_sentence.add(name)
    found: list[str] = []
    seen: set[str] = set()
    for name, at_start in hits:
        if name in seen:
            continue
        first = name.split(" ", 1)[0]
        if at_start and first in _SENTENCE_OPENERS and name not in mid_sentence:
            continue
        seen.add(name)
        found.append(name)
    return found


def _at_sentence_start(text: str, start: int) -> bool:
    i = start - 1
    while i >= 0 and text[i] in _SKIP_BEFORE:
        i -= 1
    if i < 0 or text[i] == "\n":
        return True
    return text[i] in _SENTENCE_END


def name_present(name: str, text: str) -> bool:
    return name in _WS.sub(" ", text)
