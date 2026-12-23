"""The listening page. maker.py builds it from song/page.py and song/scene.js."""
from ..voice.mouth import word


def spelled(rows, lines):
    """The score's lines with every syllable written the way the page writes it, for page.SUNG: a score spells for the mouth ("bo", "dy") and may carry
    marks for the singer, a page spells for the eye ("bod-y"). Complains when a section does not have the same number of syllables."""
    bits, sung = " ".join(lines).replace("-", " ").split(), [w for *row, _ in rows for *_, w in row if word(w) != "~"]
    assert len(bits) == len(sung), f"the page writes {len(bits)} syllables, {bits}; the score sings {len(sung)}, {sung}"
    bits = iter(bits)
    return [(*((q, p, "~" if word(w) == "~" else next(bits)) for q, p, w in row), stop) for *row, stop in rows]
