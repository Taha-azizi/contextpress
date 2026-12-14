"""0.7.8 raised the name cap to 160. 0.7.10 raised it again, so 170 names all pin."""

from __future__ import annotations

from contextpress.models import Conversation, Turn
from contextpress.pinned_facts import apply_pinned_facts


def test_one_hundred_seventy_names_all_pin_after_cap_raise() -> None:
    dropped = "\n".join(f"Ann {chr(65 + (i // 26))}{chr(97 + (i % 26))}n" for i in range(170))
    original = Conversation(
        type="rag_doc",
        turns=[
            Turn(role="user", content=dropped),
            Turn(role="user", content="What is the roster?"),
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
            Turn(role="user", content="What is the roster?"),
        ],
    )
    _out, count = apply_pinned_facts(original, compressed)
    assert count == 170
