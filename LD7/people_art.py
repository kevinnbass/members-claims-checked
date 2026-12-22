"""Draw a group of people, the one sum they gave, then one pair of small two-tone bars a person, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px wide and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: the group; the sum in ink; the sentences about it; a hairline and the key; the people in three columns, read from
left to right, each with a name over two bars, the first blue and the second red, all on one scale from zero. The full tone
of a bar is one part of it (direct gifts), the light tone the rest (shares of joint funds). Then the foot.
"""
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, HEIGHT, MARGIN = 3000, 3560, 130
SPAN = WIDTH - 2 * MARGIN
HAIR, COLUMNS, BETWEEN = 4, 3, 80
TONES = {"first": ("#5b7893", "#bccad6"), "second": (STYLE["accent"], "#ecc3b3")}
TEXT = ("group", "total", "sentence", "key_first", "key_second", "key_light", "principle", "direct", "source")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"people"}:
        raise ValueError("expected the exact keys of this card")
    if any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT) or not _USD.fullmatch(spec["total"]):
        raise ValueError("expected nonblank text and a plain dollar figure")
    people = spec["people"]
    keys = ("first", "second", "first_direct", "second_direct")
    if not isinstance(people, list) or not 9 <= len(people) <= 24 or any(set(p) != {"name", *keys} for p in people) or len({p["name"] for p in people}) != len(people):
        raise ValueError("nine to twenty-four different people, each with two amounts and their direct parts")
    if not all(_USD.fullmatch(p[k]) for p in people for k in keys) or not all(_usd(p[k]) > 0 and _usd(p[k]) >= _usd(p[k + "_direct"]) for p in people for k in ("first", "second")):
        raise ValueError("every person has both amounts, neither below its direct part")
    sums = [_usd(p["first"]) + _usd(p["second"]) for p in people]
    if sums != sorted(sums, reverse=True):
        raise ValueError("the people must fall in order of their sum")
    if abs(sum(sums) - _usd(spec["total"])) > len(people):
        raise ValueError("the people do not add up to the total")


def render(spec, fonts):
    check(spec)
    font, ops = _fonts(Path(fonts)), []
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])

    def largest(text, key, face, sizes, lines, width=SPAN):
        for px in sizes:
            try:
                return _Text(text, face(px), width, key, lines)
            except _DoesNotFit as exc:
                reason = str(exc)
        raise ValueError(f"shorten the text ({reason})")

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    foot = [(largest(spec["principle"], "principle", lambda px: sans(px, "bold"), range(84, 77, -1), 1), "ink", 32), (largest(spec["direct"], "direct", sans, range(84, 77, -1), 1), "ink", 32),
            (_Text(spec["source"], sans(84), SPAN, "source", 2), "muted", 0)]
    low = HEIGHT - MARGIN - sum(b.height + gap for b, _, gap in foot)
    y = write(_Text(spec["group"].upper(), sans(176, "bold"), SPAN, "group", tracking=10), MARGIN, MARGIN) + 72
    y = write(_Text(spec["total"], serif(420), SPAN, "total", figures=True), MARGIN, y) + 72
    y = write(largest(spec["sentence"], "sentence", lambda px: sans(px, "medium"), range(112, 95, -1), 3), MARGIN, y) + 56
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y += HAIR + 44
    x, line = MARGIN, _Text("To Dh", sans(84), SPAN, "key")
    for words, colours in ((spec["key_first"], TONES["first"][:1]), (spec["key_second"], TONES["second"][:1]), (spec["key_light"], (TONES["first"][1], TONES["second"][1]))):
        t = _Text(words, sans(84), SPAN, "key")
        for c in colours:
            rect(x, y, 64, 64, c)
            x += 72
        write(t, x + 16, y + (64 - line.height) // 2 + line.first_baseline - t.first_baseline, "body")
        x += 16 + t.width + 90
    if x - 90 > MARGIN + SPAN:
        raise ValueError("shorten the text (the key is too wide)")
    y += 64 + 56

    people = spec["people"]
    rows, cell = -(-len(people) // COLUMNS), (SPAN - (COLUMNS - 1) * BETWEEN) // COLUMNS
    pitch = (low - 40 - y) // rows
    names = [_Text(p["name"], sans(72, "medium"), cell, "person") for p in people]
    tall = _Text("Hgj", sans(72, "medium"), cell, "person")
    bar = min((pitch - tall.height - 12 - 8 - 44) // 2, 46)
    if bar < 26:
        raise ValueError("shorten the text (the small bars get too thin)")
    most = max(max(_usd(p["first"]), _usd(p["second"])) for p in people)
    for i, (p, name) in enumerate(zip(people, names)):
        x, at = MARGIN + i % COLUMNS * (cell + BETWEEN), y + i // COLUMNS * pitch
        write(name, x, at + tall.first_baseline - name.first_baseline)
        at += tall.height + 12
        for key in ("first", "second"):
            whole, part = (round(cell * _usd(p[k]) / most) for k in (key, key + "_direct"))
            rect(x, at, max(whole, 8), bar, TONES[key][1])
            rect(x, at, part, bar, TONES[key][0])
            at += bar + 8
    y = low
    for block, color, gap in foot:
        y = write(block, MARGIN, y, color) + gap

    image = Image.new("RGB", (WIDTH, HEIGHT), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
