"""Draw two groups of people as dots of one size, the few above the many, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px square, every visible line with its [left, top, right, bottom] box,
and the centre of every dot by group. Layout only: every string and both counts come from the caller.
"""
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR = 4
TEXT = ("kicker", "name", "measure", "few_label", "many_label", "principle", "limits", "source")
SMOOTH = 4                                      # dots are drawn four times larger and reduced


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"few", "many"}:
        raise ValueError("expected the exact keys of a dot card")
    if not all(isinstance(spec[k], str) and spec[k].strip() for k in TEXT):
        raise ValueError("expected nonblank texts")
    if not all(type(spec[k]) is int for k in ("few", "many")) or not 1 <= spec["few"] < spec["many"] <= 8000:
        raise ValueError("expected two whole counts, the few below the many")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])

    def largest(key, face, sizes, lines):
        for px in sizes:
            try:
                return _Text(spec[key], face(px), SPAN, key, lines)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, y, color="ink"):
        ops.append((block, y, color))
        return y + block.height

    y = write(_Text(spec["kicker"].upper(), sans(74, "medium"), SPAN, "kicker", tracking=6), MARGIN, "muted") + 50
    hair = y
    y = write(largest("name", lambda px: font("serif", px, STYLE["display_weight"]), range(236, 159, -2), 2), y + HAIR + 66)
    y = write(largest("measure", sans, range(104, 83, -1), 1), y + 60, "body") + 76
    foot = [(_Text(spec[k], sans(84, w), SPAN, k, 2), c, gap) for k, w, c, gap in (
        ("principle", "bold", "ink", 42), ("limits", "regular", "body", 38), ("source", "regular", "muted", 0))]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    few_label = largest("few_label", lambda px: sans(px, "bold"), range(120, 95, -1), 1)
    many_label = largest("many_label", lambda px: sans(px, "medium"), range(104, 83, -1), 1)

    # One pitch for both groups: the largest whose rows fill the room between the texts.
    room = low - 64 - y - few_label.height - many_label.height - 34 - 34 - 70
    for pitch in range(60, 9, -1):
        cols = SPAN // pitch
        rows = [-(-spec[k] // cols) for k in ("few", "many")]
        if sum(rows) * pitch <= room:
            break
    else:
        raise ValueError("too many dots for the room")
    radius, dots, left = pitch * 0.37, {}, MARGIN
    for key, label, color, n in (("few", few_label, "emphasis", rows[0]), ("many", many_label, "ink", rows[1])):
        y = write(label, y, color) + 34
        dots[key] = [(left + (i % cols) * pitch + pitch / 2, y + (i // cols) * pitch + pitch / 2) for i in range(spec[key])]
        y += n * pitch + (70 if key == "few" else 0)
    if y > low:
        raise ValueError("the dots meet the foot")
    y = low
    for block, color, gap in foot:
        y = write(block, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    for key, color in (("few", "accent"), ("many", "muted")):
        cell = Image.new("L", (pitch * SMOOTH, pitch * SMOOTH), 0)
        c, r = pitch * SMOOTH / 2, radius * SMOOTH
        ImageDraw.Draw(cell).ellipse((c - r, c - r, c + r, c + r), fill=255)
        cell = cell.resize((pitch, pitch), Image.Resampling.LANCZOS)
        ink = Image.new("RGB", (pitch, pitch), STYLE[color])
        for x, cy in dots[key]:
            image.paste(ink, (round(x - pitch / 2), round(cy - pitch / 2)), cell)
    draw, boxes = ImageDraw.Draw(image), []
    draw.rectangle((MARGIN, hair, MARGIN + SPAN - 1, hair + HAIR - 1), fill=STYLE["line"])
    for block, y, color in ops:
        block.paint(draw, boxes, MARGIN, y, color)
    return image, boxes, dots
