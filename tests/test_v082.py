"""0.8.2: asked-sentence check is stricter than anchor-word hits."""

from __future__ import annotations

from benchmarks.run_longform import _whole_word_hits, asked_sentence_kept
from contextpress.models import Conversation, Turn
from contextpress.strategies.filler import FillerStrategy

_ANCHOR = "The brass sextant showed a bearing of 214 degrees toward the island of Zephyra."


def test_scattered_anchor_words_do_not_count_as_the_sentence() -> None:
    body = "The brass island showed a bearing. Zephyra degrees toward the sextant."
    words = ["brass", "sextant", "bearing", "degrees", "toward", "island", "zephyra"]
    assert _whole_word_hits(words, body) == len(words)
    assert asked_sentence_kept(_ANCHOR, body) is False


def test_intact_sentence_counts_including_gutenberg_italics() -> None:
    assert asked_sentence_kept(_ANCHOR, f"Lead in. {_ANCHOR} Tail.")
    italic = "They read the _Daily Chronicle_ before the hearing began that morning."
    assert asked_sentence_kept(italic, italic)
    assert asked_sentence_kept(
        italic, "They read the Daily Chronicle before the hearing began that morning."
    )


def test_chunk_label_between_halves_still_counts() -> None:
    body = (
        "SECTION 3:\nOn the first head she could not make a mistake and her realism is real\n"
        "SECTION 4:\nto a degree which makes the false realism of our own day "
        "look merely dead-alive."
    )
    anchor = (
        "On the first head she could not make a mistake and her realism is real "
        "to a degree which makes the false realism of our own day look merely dead-alive."
    )
    assert asked_sentence_kept(anchor, body)


def test_filler_does_not_break_a_hyphenated_compound() -> None:
    text = "I met Ogilvy, the well-known astronomer, at Ottershaw."
    out = FillerStrategy(conv_type="rag_doc").process(
        Conversation(type="rag_doc", turns=[Turn(role="user", content=text)])
    )
    assert "well-known" in str(out.turns[0].content)
    standalone = FillerStrategy(conv_type="chat").process(
        Conversation(
            type="chat",
            turns=[Turn(role="user", content="Well, that is the plan.")],
        )
    )
    assert "well" not in str(standalone.turns[0].content).lower()


def test_missing_number_from_the_asked_sentence_fails() -> None:
    body = "The brass sextant showed a bearing of degrees toward the island of Zephyra."
    assert asked_sentence_kept(_ANCHOR, body) is False
