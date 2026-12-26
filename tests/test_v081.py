"""0.8.1: sentence-start pairs such as The Thing are not names."""

from __future__ import annotations

from contextpress import ContextManager
from contextpress.namespans import extract_names
from tests.test_v074 import _QUESTION, _sections


def test_sentence_start_openers_are_not_names() -> None:
    assert extract_names("The Thing waited beside the canal.") == []
    assert extract_names("As Mars rose over the ridge.") == []


def test_a_real_name_at_sentence_start_is_kept() -> None:
    assert extract_names("Ada Lovelace wrote the notes.") == ["Ada Lovelace"]
    assert extract_names("She met Ada Lovelace yesterday.") == ["Ada Lovelace"]


def test_an_opener_pair_seen_mid_sentence_is_kept() -> None:
    text = "They sailed past The Hague. Later The Hague was quiet."
    assert "The Hague" in extract_names(text)


def test_high_does_not_pin_sentence_start_openers() -> None:
    messages = _sections()
    messages[6] = {
        "role": "user",
        "content": "The Thing waited beside the canal. As Mars rose over the ridge.",
    }
    out = ContextManager(type="rag_doc", compression="high").compress(messages, return_stats=True)
    body = "\n".join(str(m.get("content") or "") for m in out.messages)
    assert "The Thing" not in body
    assert "As Mars" not in body
    assert "Kept names:" not in body
    assert out.messages[-1]["content"] == _QUESTION


def test_high_still_pins_a_dropped_real_name() -> None:
    messages = _sections()
    messages[6] = {
        "role": "user",
        "content": "Warehouse clerks counted nutmeg beside Ada Lovelace.",
    }
    out = ContextManager(type="rag_doc", compression="high").compress(messages, return_stats=True)
    body = "\n".join(str(m.get("content") or "") for m in out.messages)
    assert "Ada Lovelace" in body
    assert "Kept names:" in body
