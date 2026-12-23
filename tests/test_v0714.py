"""0.7.14: rag_doc pins count toward token_budget, including preview."""

from __future__ import annotations

from contextpress import ContextManager
from tests.test_v074 import _QUESTION, _sections


def _pinned_messages() -> list[dict[str, str]]:
    messages = _sections()
    figures = " ".join(str(3000 + i) for i in range(40))
    names = " ".join(f"Ada Lovelace{i}" for i in range(12))
    messages[6] = {
        "role": "user",
        "content": f"Warehouse clerks counted {figures} beside {names} in the quiet loft.",
    }
    return messages


def _body(messages: list[dict[str, str]]) -> str:
    return "\n".join(str(m.get("content") or "") for m in messages)


def test_compress_with_budget_stays_within_token_budget() -> None:
    cm = ContextManager(type="rag_doc", compression="high")
    messages = _pinned_messages()
    unbounded = cm.compress(messages, return_stats=True)
    budget = max(1, unbounded.stats.tokens_after - 20)
    out = cm.compress(messages, token_budget=budget, return_stats=True)
    assert out.stats.tokens_after <= budget
    assert out.messages[-1]["content"] == _QUESTION


def test_preview_token_count_equals_compress() -> None:
    cm = ContextManager(type="rag_doc", compression="high")
    messages = _pinned_messages()
    unbounded = cm.compress(messages, return_stats=True)
    budget = unbounded.stats.tokens_after
    preview = cm.preview(messages, token_budget=budget)
    compressed = cm.compress(messages, token_budget=budget, return_stats=True)
    assert preview.stats.tokens_after == compressed.stats.tokens_after
    preview_free = cm.preview(messages)
    compressed_free = cm.compress(messages, return_stats=True)
    assert preview_free.stats.tokens_after == compressed_free.stats.tokens_after


def test_fits_budget_matches_real_compress() -> None:
    cm = ContextManager(type="rag_doc", compression="high")
    messages = _pinned_messages()
    unbounded = cm.compress(messages, return_stats=True)
    for budget in (unbounded.stats.tokens_after, max(1, unbounded.stats.tokens_after - 20)):
        compressed = cm.compress(messages, token_budget=budget, return_stats=True)
        assert cm.fits_budget(messages, budget) is (compressed.stats.tokens_after <= budget)


def test_pins_remain_when_the_budget_has_room() -> None:
    cm = ContextManager(type="rag_doc", compression="high")
    messages = _pinned_messages()
    unbounded = cm.compress(messages, return_stats=True)
    out = cm.compress(messages, token_budget=unbounded.stats.tokens_after + 50, return_stats=True)
    body = _body(out.messages)
    assert "Kept figures:" in body
    assert "3000" in body
    assert out.stats.pinned_fact_count >= 1
    assert out.stats.tokens_after <= unbounded.stats.tokens_after + 50


def test_no_budget_still_pins_dropped_figures() -> None:
    messages = _pinned_messages()
    out = ContextManager(type="rag_doc", compression="high").compress(messages, return_stats=True)
    body = _body(out.messages)
    assert "Kept figures:" in body
    assert "3000" in body
    assert out.stats.pinned_fact_count >= 1
    assert out.messages[-1]["content"] == _QUESTION
