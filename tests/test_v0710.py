"""0.7.10: name cap 240, and overflow keeps names near the question."""

from __future__ import annotations

from contextpress.models import Conversation, Turn
from contextpress.pinned_facts import apply_pinned_facts


def _roster_name(i: int) -> str:
    return f"Ann {chr(65 + (i // 26))}{chr(97 + (i % 26))}n"


def _pair(passage: str, question: str) -> tuple[Conversation, Conversation]:
    original = Conversation(
        type="rag_doc",
        turns=[
            Turn(role="user", content=passage),
            Turn(role="user", content=question),
        ],
    )
    compressed = Conversation(
        type="rag_doc",
        turns=[
            Turn(
                role="assistant",
                content="[1 earlier messages omitted]",
                compressed=True,
                metadata={"_trim_stub": True},
            ),
            Turn(role="user", content=question),
        ],
    )
    return original, compressed


def test_two_hundred_fifty_names_pin_two_hundred_forty() -> None:
    dropped = "\n".join(f"{_roster_name(i)}." for i in range(250))
    original, compressed = _pair(dropped, "What is the roster?")
    out, count = apply_pinned_facts(original, compressed)
    assert count == 240
    line = next(str(t.content or "") for t in out.turns if "Kept names:" in str(t.content or ""))
    assert _roster_name(0) in line
    assert _roster_name(239) in line
    assert _roster_name(240) not in line


def test_overflow_keeps_the_name_in_the_asked_sentence() -> None:
    offtopic = "\n".join(f"{_roster_name(i)} lives abroad." for i in range(240))
    passage = f"{offtopic}\nThe treaty was signed by Zora Quill."
    original, compressed = _pair(passage, "Who signed the treaty?")
    out, count = apply_pinned_facts(original, compressed)
    assert count == 240
    line = next(str(t.content or "") for t in out.turns if "Kept names:" in str(t.content or ""))
    assert "Zora Quill" in line
    assert _roster_name(239) not in line
