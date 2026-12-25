"""0.8.0: chat defaults to low. rag_doc and agent stay on medium."""

from __future__ import annotations

from contextpress import ContextManager

_CHAT = [
    {"role": "system", "content": "You are helpful."},
    {"role": "user", "content": "Old question: " + "blah " * 40},
    {"role": "assistant", "content": "Basically, honestly, " + "yak " * 40},
    {"role": "user", "content": "What is 2+2?"},
    {"role": "assistant", "content": "Four."},
]


def test_chat_default_is_low() -> None:
    for cm in (ContextManager(), ContextManager(type="chat")):
        out = cm.compress(_CHAT, return_stats=True)
        low = ContextManager(type="chat", compression="low").compress(_CHAT, return_stats=True)
        assert out.stats.compression_level == "low"
        assert out.messages == low.messages
        assert "recency" not in out.stats.stages_run


def test_rag_doc_and_agent_defaults_stay_medium() -> None:
    for ctype in ("rag_doc", "agent"):
        out = ContextManager(type=ctype).compress(_CHAT, return_stats=True)
        medium = ContextManager(type=ctype, compression="medium").compress(_CHAT, return_stats=True)
        assert out.stats.compression_level == "medium"
        assert out.messages == medium.messages


def test_explicit_chat_medium_and_high_still_work() -> None:
    medium = ContextManager(type="chat", compression="medium").compress(_CHAT, return_stats=True)
    high = ContextManager(type="chat", compression="high").compress(_CHAT, return_stats=True)
    assert medium.stats.compression_level == "medium"
    assert high.stats.compression_level == "high"
    assert "recency" in medium.stats.stages_run
    assert "trim" in high.stats.stages_run
