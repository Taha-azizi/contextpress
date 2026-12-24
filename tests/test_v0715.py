"""0.7.15: budget acts only on pin lines the pipeline wrote."""

from __future__ import annotations

from contextpress import ContextManager
from contextpress.models import Conversation, Turn
from contextpress.stats import count_turn_tokens, get_encoding
from contextpress.strategies.budget import BudgetStrategy

_LIST = "Kept names: " + "; ".join(f"item {i}" for i in range(40))


def test_user_text_with_pin_marker_is_never_rewritten() -> None:
    question = f"Which of these matter?\n{_LIST}"
    messages = [
        {"role": "user", "content": "old " * 100},
        {"role": "assistant", "content": "ok then"},
        {"role": "user", "content": question},
    ]
    for ctype in ("chat", "agent", "rag_doc"):
        out = ContextManager(type=ctype, compression="low").compress(messages, token_budget=60)
        assert out[-1]["content"] == question


def test_user_turn_with_pin_marker_is_not_protected_from_removal() -> None:
    messages = [
        {"role": "user", "content": _LIST},
        {"role": "assistant", "content": "Noted."},
        {"role": "user", "content": "What next?"},
        {"role": "assistant", "content": "Ship it."},
    ]
    out = ContextManager(type="chat", compression="low").compress(messages, token_budget=30)
    assert [m["content"] for m in out] == ["What next?", "Ship it."]


def test_system_truncation_counts_the_role_prefix() -> None:
    conv = Conversation(
        type="chat",
        turns=[
            Turn(role="system", content="Answer only from the passage. " * 10),
            Turn(role="user", content="What is in the warehouse?"),
        ],
    )
    enc = get_encoding(None)
    for budget in (20, 33, 47):
        out = BudgetStrategy(token_budget=budget).process(conv)
        assert sum(count_turn_tokens(t, enc) for t in out.turns) <= budget
