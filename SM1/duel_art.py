"""Draw two companies side by side: one huge number each, then one bar each, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string comes from the caller, nothing is counted here.

From the top: two halves with a line between them, each with its name over its number, both numbers at one size, so that
nobody reads the two as one number, the first in the accent and the second in ink; the one
sentence that says what both count; a hairline; the measure of the bars; the two bars on one scale from zero, each with
its figure; the foot. A value under one phone pixel still shows as a sliver.
"""
from decimal import Decimal
from pathlib import Path
import re

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, SPINE, GAP = 4, 6, 240
TEXT = ("counts", "measure", "principle", "source")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "rows"}:
        raise ValueError("expected the exact keys of a two-company card")
    if any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected nonblank text")
    for key in ("pair", "rows"):
        if not isinstance(spec[key], list) or len(spec[key]) != 2 or any(set(r) != {"label", "value"} for r in spec[key]):
            raise ValueError("exactly two companies, each with a name and a value")
    if [r["label"] for r in spec["pair"]] != [r["label"] for r in spec["rows"]] or spec["pair"][0]["label"] == spec["pair"][1]["label"]:
        raise ValueError("numbers and bars must name the same two companies in the same order")
    if not all(re.fullmatch(r"0|[1-9]\d{0,2}", r["value"]) for r in spec["pair"]) or not all(_USD.fullmatch(r["value"]) for r in spec["rows"]):
        raise ValueError("the numbers are plain counts and the bars plain dollar figures")
    if int(spec["pair"][0]["value"]) <= int(spec["pair"][1]["value"]) or _usd(spec["rows"][0]["value"]) <= _usd(spec["rows"][1]["value"]):
        raise ValueError("the first company must be the higher one in both")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
        """The largest size that fits in the lines allowed."""
        for px in sizes:
            try:
                return _Text(text, face(px), width, key, lines, tracking=tracking)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    foot = [(_Text(spec["principle"], sans(88, "bold"), SPAN, "principle", 1), "ink", 34), (_Text(spec["source"], sans(84), SPAN, "source", 1), "muted", 0)]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    half, colors = (SPAN - GAP) // 2, ("emphasis", "ink")
    names = [_Text(r["label"].upper(), sans(166, "bold"), half, "name", tracking=11) for r in spec["pair"]]
    counts = largest(spec["counts"], "counts", lambda px: sans(px, "medium"), range(112, 91, -1), 2)
    measure = largest(spec["measure"], "measure", sans, range(96, 83, -1), 1)
    bar, between = 224, 60
    bars = low - 84 - 2 * bar - between
    below = bars - 50 - measure.height - 62 - HAIR - 70 - counts.height
    top = MARGIN + max(n.height for n in names) + 60
    room = below - 78 - top
    for px in range(1300, 699, -10):
        numbers = [_Text(r["value"], serif(px), SPAN, "number") for r in spec["pair"]]
        if max(n.width for n in numbers) <= half and max(n.height for n in numbers) <= room:
            break
    else:
        raise ValueError("shorten the text (the two numbers get too small)")
    for i, (name, number) in enumerate(zip(names, numbers)):
        middle = MARGIN + i * (half + GAP) + half // 2
        write(name, middle - name.width // 2, MARGIN, colors[i])
        write(number, middle - number.width // 2, top + (room - number.height) // 2, colors[i])
    rect(SIZE // 2 - SPINE // 2, MARGIN, SPINE, below - 78 - MARGIN, "muted")
    write(counts, MARGIN, below)
    rect(MARGIN, below + counts.height + 70, SPAN, HAIR, "line")
    write(measure, MARGIN, bars - 50 - measure.height, "body")

    labels = [_Text(r["label"], sans(112, "bold"), SPAN // 3, "bar name") for r in spec["rows"]]
    values = [_Text(r["value"], serif(168), SPAN, "value", figures=True) for r in spec["rows"]]
    x0, money = MARGIN + max(b.width for b in labels) + 44, [_usd(r["value"]) for r in spec["rows"]]
    scale = Decimal(MARGIN + SPAN - x0 - 40 - values[0].width) / money[0]
    y = bars
    for i, (label, value, m) in enumerate(zip(labels, values, money)):
        write(label, MARGIN, y + (bar - label.height) // 2, colors[i])
        width = max(round(m * scale), 8)
        rect(x0, y, width, bar, "accent" if i == 0 else "ink")
        write(value, x0 + width + 40, y + (bar - value.height) // 2, colors[i])
        y += bar + between
    rect(x0 - SPINE, bars - 16, SPINE, 2 * bar + between + 32, "body")
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=STYLE[op[2]])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
