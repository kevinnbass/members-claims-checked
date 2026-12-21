"""Draw one bar a month from zero, in calendar order, with one month marked, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string and every value comes from the caller, nothing is counted here.

From the top: kicker and hairline; the headline; the measure; the bars, all on one scale from zero, each over the first
letter of its month. The marked month alone is in the accent and carries its figure. A bracket stands over the months of
`span` with their sum. The months in `pale` are drawn light, and `pale_note` says why. Under the axis one line for the
second place, then the foot. A month of zero has no bar, only its letter.
"""
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, AXIS, TICK = 4, 6, 34
PALE = "#c9c4b8"
TEXT = ("kicker", "name", "measure", "mark_value", "span_label", "pale_note", "second", "principle", "limits", "source")
MONTHS = "January February March April May June July August September October November December".split()


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"rows", "mark", "span", "pale"}:
        raise ValueError("expected the exact keys of a month card")
    for key in TEXT:
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    rows = spec["rows"]
    if not isinstance(rows, list) or not 12 <= len(rows) <= 24:
        raise ValueError("expected twelve to twenty-four months")
    for r in rows:
        if not isinstance(r, dict) or set(r) != {"label", "value"} or not _USD.fullmatch(r["value"]):
            raise ValueError("each bar holds a month and a plain dollar figure")
    at = [(int(y), MONTHS.index(m)) for m, y in (r["label"].split() for r in rows)]
    if any(12 * a[0] + a[1] + 1 != 12 * b[0] + b[1] for a, b in zip(at, at[1:])):
        raise ValueError("the months must follow each other")
    names = [r["label"] for r in rows]
    if spec["mark"] not in names or not isinstance(spec["span"], list) or len(spec["span"]) != 2 or not set(spec["span"]) | set(spec["pale"]) <= set(names) \
            or names.index(spec["span"][0]) >= names.index(spec["span"][1]) or spec["mark"] in spec["pale"]:
        raise ValueError("the marked, bracketed and pale months must be months of the chart")
    values = {r["label"]: _usd(r["value"]) for r in rows}
    if any(v >= values[spec["mark"]] for k, v in values.items() if k != spec["mark"]):
        raise ValueError("the marked month is not the highest")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
        """The largest size that keeps the text on one line, and only then more lines."""
        for most in dict.fromkeys((lines,) if "\n" in text else (1, lines)):
            for px in sizes:
                try:
                    return _Text(text, face(px), width, key, most, tracking=tracking)
                except _DoesNotFit as exc:
                    reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["kicker"].upper(), "kicker", lambda px: sans(px, "medium"), range(74, 69, -1), 1, tracking=6), MARGIN, MARGIN, "muted") + 50
    rect(MARGIN, y, SPAN, HAIR, "line")
    y = write(largest(spec["name"], "name", serif, range(250, 159, -2), 2), MARGIN, y + HAIR + 66)
    y = write(largest(spec["measure"], "measure", sans, range(98, 83, -1), 2), MARGIN, y + 62, "body")

    foot = [(_Text(spec[k], sans(84, w), SPAN, k, 2), c, gap) for k, w, c, gap in (
        ("principle", "bold", "ink", 40), ("limits", "regular", "body", 36), ("source", "regular", "muted", 0))]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    second = largest(spec["second"], "second", lambda px: sans(px, "medium"), range(100, 83, -1), 1)
    line = _Text("JFMASOND2", sans(84), SPAN, "line").height
    base = low - 64 - second.height - 62 - 2 * line - 30 - 26
    figure = largest(spec["mark_value"], "mark value", serif, range(210, 139, -2), 1)
    top = y + 60 + figure.height + 34
    if base - top < 900:
        raise ValueError("shorten the text (the bars get too low)")

    rows, pitch = spec["rows"], Decimal(SPAN) / len(spec["rows"])
    bar = int(pitch * 74 / 100)
    most = _usd(next(r["value"] for r in rows if r["label"] == spec["mark"]))
    left, height = {}, {}
    letter = _Text("J", sans(84), SPAN, "letter")
    for i, r in enumerate(rows):
        x = MARGIN + round(pitch * i) + (int(pitch) - bar) // 2
        h = max(round((base - top) * _usd(r["value"]) / most), 6) if _usd(r["value"]) else 0
        left[r["label"]], height[r["label"]] = x, h
        kind = "accent" if r["label"] == spec["mark"] else "pale" if r["label"] in spec["pale"] else "muted"
        rect(x, base - h, bar, h, kind)
        name = _Text(r["label"][0], sans(84, "bold" if r["label"] == spec["mark"] else "regular"), SPAN, "letter")
        write(name, x + (bar - name.width) // 2, base + AXIS + 26 + letter.first_baseline - name.first_baseline, "emphasis" if r["label"] == spec["mark"] else "body")
        if r["label"].startswith("January") or not i:
            write(_Text(r["label"].split()[1], sans(84, "medium"), SPAN, "year"), x, base + AXIS + 26 + line + 30, "ink")
    rect(MARGIN, base, SPAN, AXIS, "body")
    x = left[spec["mark"]] + bar // 2 - figure.width // 2
    write(figure, max(MARGIN, min(x, MARGIN + SPAN - figure.width)), base - height[spec["mark"]] - 34 - figure.height, "emphasis")

    names = [r["label"] for r in rows]
    a, b = (names.index(k) for k in spec["span"])
    x0, x1 = left[spec["span"][0]], left[spec["span"][1]] + bar
    roof = base - max(height[k] for k in names[a:b + 1]) - 60 - TICK
    rect(x0, roof, x1 - x0, AXIS, "ink")
    rect(x0, roof, AXIS, TICK, "ink")
    rect(x1 - AXIS, roof, AXIS, TICK, "ink")
    words = largest(spec["span_label"], "span label", lambda px: sans(px, "bold"), range(112, 87, -1), 1, x1 - x0)
    write(words, x0 + (x1 - x0 - words.width) // 2, roof - 34 - words.height)

    note = _Text(spec["pale_note"], sans(84), SPAN // 2, "pale note")
    write(note, MARGIN + SPAN - note.width, base + AXIS + 26 + line + 30, "body")
    write(second, MARGIN, low - 64 - second.height)
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=PALE if op[2] == "pale" else STYLE[op[2]])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
