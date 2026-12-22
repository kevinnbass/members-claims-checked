"""Draw one group's two sums side by side, then one pair of small bars a person, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px square and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the group; two halves with a line between them, each with its name over its sum, the first in a muted blue
and the second in the red of this set; the sentence about both; a hairline; the people in three columns, read from left
to right, each with a name over two bars, all bars on one scale from zero; the foot.
"""
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

SIZE, MARGIN = 3000, 130
SPAN = SIZE - 2 * MARGIN
HAIR, LINE, GAP, COLUMNS = 4, 6, 130, 3
BLUE, BLUE_INK = "#5b7893", "#34536f"
TEXT = ("group", "sentence", "principle", "source")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"pair", "people"}:
        raise ValueError("expected the exact keys of this card")
    if any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected nonblank text")
    if not isinstance(spec["pair"], list) or len(spec["pair"]) != 2 or any(set(r) != {"label", "value"} or not _USD.fullmatch(r["value"]) for r in spec["pair"]):
        raise ValueError("two sides, each with a name and a plain dollar figure")
    people = spec["people"]
    if not isinstance(people, list) or not 9 <= len(people) <= 24 or any(set(p) != {"name", "first", "second"} for p in people) or len({p["name"] for p in people}) != len(people):
        raise ValueError("nine to twenty-four different people, each with two amounts")
    if not all(_USD.fullmatch(p[k]) and _usd(p[k]) > 0 for p in people for k in ("first", "second")):
        raise ValueError("every person has both amounts")
    sums = [_usd(p["first"]) + _usd(p["second"]) for p in people]
    if sums != sorted(sums, reverse=True):
        raise ValueError("the people must fall in order of their sum")
    for side, key in zip(spec["pair"], ("first", "second")):
        if abs(sum(_usd(p[key]) for p in people) - _usd(side["value"])) > len(people):
            raise ValueError("the people do not add up to " + side["label"])


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN, tracking=0):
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

    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle"), "ink", 30), (_Text(spec["source"], sans(84), SPAN, "source"), "muted", 0)]
    low = SIZE - MARGIN - sum(b.height + gap for b, _, gap in foot)
    half = (SPAN - GAP) // 2
    group = _Text(spec["group"].upper(), sans(176, "bold"), SPAN, "group", tracking=10)
    y = write(group, (SIZE - group.width) // 2, MARGIN) + 84
    top = y
    heads = [_Text(r["label"].upper(), sans(112, "bold"), half, "side", tracking=8) for r in spec["pair"]]
    for px in range(300, 179, -2):
        sums = [_Text(r["value"], serif(px), SIZE, "sum", figures=True) for r in spec["pair"]]
        if max(s.width for s in sums) <= half:
            break
    else:
        raise ValueError("shorten the text (the two sums get too small)")
    under = top + max(h.height for h in heads) + 44
    for i, (head, total) in enumerate(zip(heads, sums)):
        middle, color = MARGIN + i * (half + GAP) + half // 2, ("blue ink", "emphasis")[i]
        write(head, middle - head.width // 2, top, color)
        write(total, middle - total.width // 2, under, color)
    y = under + max(s.height for s in sums)
    rect(SIZE // 2 - LINE // 2, top, LINE, y - top, "muted")
    y = write(largest(spec["sentence"], "sentence", lambda px: sans(px, "medium"), range(108, 87, -1), 2), MARGIN, y + 62) + 52
    rect(MARGIN, y, SPAN, HAIR, "line")
    y += HAIR + 44

    people = spec["people"]
    rows, cell = -(-len(people) // COLUMNS), (SPAN - (COLUMNS - 1) * 80) // COLUMNS
    pitch = (low - 50 - y) // rows
    names = [_Text(p["name"], sans(68, "medium"), cell, "person") for p in people]
    tall = _Text("Hgj", sans(68, "medium"), cell, "person")
    bar = min((pitch - tall.height - 12 - 8 - 40) // 2, 46)
    if bar < 24:
        raise ValueError("shorten the text (the small bars get too thin)")
    most = max(max(_usd(p["first"]), _usd(p["second"])) for p in people)
    for i, (p, name) in enumerate(zip(people, names)):
        x, at = MARGIN + i % COLUMNS * (cell + 80), y + i // COLUMNS * pitch
        write(name, x, at + tall.first_baseline - name.first_baseline)
        at += tall.height + 12
        for key, color in (("first", "blue"), ("second", "accent")):
            rect(x, at, max(round(cell * _usd(p[key]) / most), 8), bar, color)
            at += bar + 8
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (SIZE, SIZE), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=BLUE if op[2] == "blue" else STYLE[op[2]])
        else:
            _, block, x, y, color = op
            if color == "blue ink":
                for line, parts, left, baseline, (_, t, r, b) in block.lines:
                    for dx, token in parts:
                        draw.text((x + dx - left, y + baseline), token, font=block.face, fill=BLUE_INK, anchor="ls", features=block.features)
                    boxes.append({"text": line, "box": [x, y + t, x + r, y + b]})
            else:
                block.paint(draw, boxes, x, y, color)
    return image, boxes
