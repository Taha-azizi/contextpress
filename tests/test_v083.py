"""0.8.3: rag_doc filler keeps so. Chat still strips it."""

from __future__ import annotations

from contextpress import ContextManager
from contextpress.models import Conversation, Turn
from contextpress.strategies.filler import FillerStrategy


def test_rag_doc_keeps_so_in_prose() -> None:
    text = "He is so gentle, yet so wise; his mind is so cultivated."
    out = FillerStrategy(conv_type="rag_doc").process(
        Conversation(type="rag_doc", turns=[Turn(role="user", content=text)])
    )
    assert out.turns[0].content == text


def test_rag_doc_keeps_sentence_initial_so() -> None:
    text = "So with the three passengers shut up in the mail coach."
    out = FillerStrategy(conv_type="rag_doc").process(
        Conversation(type="rag_doc", turns=[Turn(role="user", content=text)])
    )
    assert str(out.turns[0].content).startswith("So with the")


def test_chat_still_strips_so() -> None:
    out = FillerStrategy(conv_type="chat").process(
        Conversation(
            type="chat",
            turns=[Turn(role="user", content="This is so important for the migration.")],
        )
    )
    assert "so" not in str(out.turns[0].content).lower().split()
    assert "important" in str(out.turns[0].content).lower()


def test_rag_doc_compress_keeps_so_in_the_passage() -> None:
    messages = [
        {"role": "user", "content": "He is so gentle, yet so wise."},
        {"role": "user", "content": "What does the passage say about him?"},
    ]
    out = ContextManager(type="rag_doc", compression="low").compress(messages)
    body = "\n".join(str(m.get("content") or "") for m in out)
    assert "so gentle" in body
    assert "so wise" in body
