"""0.7.12: rag_doc repetition keeps the section the question points at."""

from __future__ import annotations

from contextpress.models import Conversation, Turn
from contextpress.strategies.repetition import RepetitionStrategy

_SHARED = (
    "Warehouse clerks counted nutmeg beside the dock and wrote the tally in the ledger. "
) * 6
_ASKED = (
    _SHARED
    + "The declaration was approved by the Assembly and published on 26 August "
    + "as a statement of principle for the whole country and its citizens abroad."
)
_DUP = (
    _SHARED
    + "The clerks finished the tally before nightfall and locked the warehouse door."
)
_QUESTION = (
    "Using only the passage, what does it say in the part that begins "
    "“The declaration was approved by the Assembly and published”? "
    "Answer in one or two sentences and keep any numbers."
)


def test_rag_doc_keeps_the_section_the_question_quotes() -> None:
    turns = [
        Turn(role="user", content=_ASKED),
        Turn(role="user", content=_DUP),
        Turn(role="user", content=_QUESTION),
    ]
    out = RepetitionStrategy(aggressiveness=1.0, role_aware=False, conv_type="rag_doc").process(
        Conversation(turns=turns, type="rag_doc")
    )
    body = "\n".join(t.content for t in out.turns)
    assert "statement of principle" in body
    assert "locked the warehouse door" not in body
    assert out.turns[-1].content == _QUESTION


def test_rag_doc_still_drops_an_older_offtopic_duplicate() -> None:
    older = "Warehouse clerks counted nutmeg beside the dock " * 4
    newer = older + "today"
    question = "What did the declaration say about the Assembly?"
    turns = [
        Turn(role="user", content=older),
        Turn(role="user", content=newer),
        Turn(role="user", content=question),
    ]
    out = RepetitionStrategy(aggressiveness=1.0, role_aware=False, conv_type="rag_doc").process(
        Conversation(turns=turns, type="rag_doc")
    )
    assert len(out.turns) == 2
    assert "today" in out.turns[0].content
    assert out.turns[-1].content == question
