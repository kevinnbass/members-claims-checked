"""Draw one count as thick bars from zero, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom]
box. Layout only: every string comes from the caller, nothing is counted here.

From the top: kicker and hairline; the headline; the measure in one or two lines; the bars, the first in the accent
and the others in one calm grey, all on one scale from zero, each with its number at its end; under a hairline the
line set apart from the ranking; the foot. The bars take the height that the texts leave.
"""
from pathlib import Path
import re

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, SPINE = 4, 6
NAMES, TO_BAR, TO_NUMBER = 640, 44, 40          # the column of names, and the space on either side of a bar
TEXT = ("kicker", "name", "measure", "principle", "limits", "source")
_COUNT = re.compile(r"0|[1-9][0-9]{0,2}")
CALM = "muted"


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"rows", "apart"}:
        raise ValueError("expected the exact keys of a count card")
    for key in TEXT:
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    if not isinstance(spec["rows"], list) or not 3 <= len(spec["rows"]) <= 7 or not isinstance(spec["apart"], list) or len(spec["apart"]) > 1:
        raise ValueError("expected three to seven bars and at most one line apart")
    for r in spec["rows"] + spec["apart"]:
        if not isinstance(r, dict) or set(r) != {"label", "value"} or not r["label"].strip() or not _COUNT.fullmatch(r["value"]):
            raise ValueError("each bar holds a name and a whole count")
    values = [int(r["value"]) for r in spec["rows"]]
    if values != sorted(values, reverse=True) or values[0] <= values[1] or values[-1] < 1:
        raise ValueError("the bars must fall in order, with one leader")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def largest(key, face, sizes, lines):
        for px in sizes:
            try:
                return _Text(spec[key], face(px), SPAN, key, lines)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(_Text(spec["kicker"].upper(), sans(74, "medium"), SPAN, "kicker", tracking=6), MARGIN, MARGIN, "muted") + 50
    rect(MARGIN, y, SPAN, HAIR, "line")
    y = write(largest("name", serif, range(200, 159, -2), 3), MARGIN, y + HAIR + 66)
    y = write(largest("measure", sans, range(96, 83, -1), 2), MARGIN, y + 62, "body") + 58

    # The foot is measured first, from the bottom up. What is left belongs to the bars.
    foot = [(_Text(spec[k], sans(84, w), SPAN, k, 3), c, gap) for k, w, c, gap in (
        ("principle", "bold", "ink", 42), ("limits", "regular", "body", 38), ("source", "regular", "muted", 0))]
    rows, tail = spec["rows"] + spec["apart"], sum(b.height + gap for b, _, gap in foot) + MARGIN
    low = SIZE - tail
    pitch = (low - 56 - 40 * len(spec["apart"]) - y) // len(rows)
    bar = min(pitch * 76 // 100, 190)
    if bar < 110:
        raise ValueError("shorten the text (the bars get too thin)")

    x0 = MARGIN + NAMES + TO_BAR
    lead, plain = serif(bar * 126 // 100), serif(bar * 96 // 100)
    widest = max(_Text(r["value"], lead, SPAN, "count", figures=True).width for r in rows)
    scale = (MARGIN + SPAN - widest - TO_NUMBER - x0) / int(rows[0]["value"])
    start = y
    for i, r in enumerate(rows):
        apart, first = i >= len(spec["rows"]), i == 0
        if apart:
            rect(MARGIN, y + 18, SPAN, HAIR, "line")
            y += 40
        top = y + (pitch - bar) // 2
        words = _Text(r["label"], sans(min(108, bar * 4 // 5), "bold" if first else "medium"), NAMES, "bar name")
        plain_words = _Text("Hx", words.face, NAMES, "line")
        ops.append(("text", words, MARGIN, top + (bar - plain_words.height) // 2 + plain_words.first_baseline - words.first_baseline,
                    "emphasis" if first else "ink"))
        width = round(int(r["value"]) * scale)
        rect(x0, top, width, bar, "accent" if first else CALM)
        rect(x0 - SPINE, y, SPINE, pitch, "body")
        number = _Text(r["value"], lead if first else plain, SPAN, "count", figures=True)
        write(number, x0 + width + TO_NUMBER, top + (bar - number.height) // 2, "emphasis" if first else "ink")
        y += pitch
    if start == y or y > low:
        raise ValueError("the bars meet the foot")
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
