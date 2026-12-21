"""0.7.13: rag_doc trim keeps the next section when the asked sentence is split."""

from __future__ import annotations

from contextpress import ContextManager

_QUESTION = (
    "Using only the passage, what does it say in the part that begins "
    "“On the first head she could not make a mistake”? "
    "Answer in one or two sentences."
)
_HEAD = "On the first head she could not make a mistake and her realism is real"
_TAIL = "to a degree which makes the false realism of our own day look merely dead-alive."
_DONE = "On the first head she could not make a mistake and her realism is real."
_OFF = (
    "Oak ships sailed past the granite lighthouse during a spring storm.",
    "Bakers folded cinnamon dough before sunrise in the market street.",
    "Miners mapped a copper vein under the northern ridge last winter.",
    "Potters glazed blue bowls and set them along the sunny wall.",
    "Shepherds moved wool flocks toward the high meadow at dawn.",
    "Printers stacked damp pamphlets beside the courthouse door.",
    "Fishers mended hemp nets after the river flood receded.",
    "Masons raised a limestone arch over the narrow canal.",
)


def _messages(asked: str, following: str) -> list[dict[str, str]]:
    bodies = [_OFF[0], _OFF[1], asked, following, *_OFF[2:]]
    messages = [
        {"role": "user", "content": f"SECTION {i + 1}.\n{body}"} for i, body in enumerate(bodies)
    ]
    messages.append({"role": "user", "content": _QUESTION})
    return messages


def test_high_keeps_the_rest_of_a_split_asked_sentence() -> None:
    out = ContextManager(type="rag_doc", compression="high").compress(_messages(_HEAD, _TAIL))
    body = "\n".join(str(m.get("content") or "") for m in out)
    assert "dead-alive" in body
    assert out[-1]["content"] == _QUESTION


def test_high_still_drops_the_next_section_after_a_finished_sentence() -> None:
    out = ContextManager(type="rag_doc", compression="high").compress(
        _messages(_DONE, "Cinnabar pigment was ground beside the quiet canal.")
    )
    body = "\n".join(str(m.get("content") or "") for m in out)
    assert "cinnabar" not in body.lower()
