"""Draw one committee card from supplied display strings, in the look of the member money cards.

render(spec, fonts) returns an RGB image 3000 px wide, 3000 to 3750 px high, and every visible line with its
[left, top, right, bottom] box. Layout only: every string comes from the caller, nothing is summed here.

From the top: kicker and hairline; the committee; beside one accent bar the large number and its label; the
point in one bold line; two comparisons side by side, the committee's bar in the accent above its chamber's in
grey, dollars on one scale from zero, percentages on a track of 100; the largest members by name, bars on one scale; the foot.
"""
import math
from decimal import Decimal
from pathlib import Path
import re

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, MAX_HEIGHT, MARGIN = 3000, 3750, 135
SPAN = WIDTH - 2 * MARGIN
HAIR, STRIPE, INDENT, COL_GAP = 4, 22, 104, 150
COL = (SPAN - COL_GAP) // 2
TEXT = ("kicker", "name", "amount", "label", "point", "largest_head", "principle", "limits", "source")
# kicker, name, amount, label, point, body, small, bar, gap
PRESETS = (
    (72, 212, 470, 108, 124, 96, 80, 34, 70),
    (72, 200, 440, 104, 118, 92, 78, 32, 62),
    (72, 188, 410, 100, 112, 88, 76, 30, 54),
    (70, 176, 380, 96, 104, 84, 74, 28, 46),
    (70, 164, 340, 90, 96, 80, 72, 26, 40),
)
_PCT = re.compile(r"[0-9]{1,3}%")


def _number(text):
    if _USD.fullmatch(text):
        return Decimal(text[1:].replace(",", ""))
    if _PCT.fullmatch(text) and int(text[:-1]) <= 100:
        return Decimal(text[:-1])
    raise ValueError("a drawn value must be plain dollars or a whole percent")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"compare", "largest"}:
        raise ValueError("expected the exact committee card keys")
    for key in TEXT:
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    if not _USD.fullmatch(spec["amount"]):
        raise ValueError("amount must be a plain dollar figure")
    if not isinstance(spec["compare"], list) or len(spec["compare"]) != 2:
        raise ValueError("expected two comparisons")
    for c in spec["compare"]:
        if set(c) != {"head", "rows"} or len(c["rows"]) != 2 or not c["head"].strip():
            raise ValueError("a comparison holds a head and two rows")
        kinds = {("$" in r["value"]) for r in c["rows"]}
        if len(kinds) != 1:
            raise ValueError("a comparison mixes units")
    if not isinstance(spec["largest"], list) or not 1 <= len(spec["largest"]) <= 5:
        raise ValueError("expected at most five names")
    rows = [r for c in spec["compare"] for r in c["rows"]] + spec["largest"]
    for r in rows:
        if set(r) != {"label", "value"} or not r["label"].strip():
            raise ValueError("each row holds a label and a value")
        _number(r["value"])
    values = [_number(r["value"]) for r in spec["largest"]]
    if values != sorted(values, reverse=True) or values[-1] <= 0:
        raise ValueError("the largest names must fall in order and hold money")


def _widths(rows, width):
    """Dollars share one scale from zero to the largest. Percent bars fill a track that stands for 100%."""
    values = [_number(r["value"]) for r in rows]
    top = Decimal(100) if rows[0]["value"].endswith("%") else max(values)
    if top <= 0:
        raise ValueError("nothing to draw")
    return [max(math.floor(width * v / top), 8) if v else 0 for v in values]


def _layout(spec, font, preset):
    k_px, n_px, a_px, l_px, p_px, b_px, s_px, bar, gap = preset
    sans = lambda px, weight="regular": font("sans", px, STYLE[weight])
    serif = lambda px: font("serif", px, STYLE["display_weight"])
    ops = []

    def write(block, y, color="ink", x=MARGIN):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    def rule(y):
        rect(MARGIN, y, SPAN, HAIR, "line")
        return y + HAIR

    line = _Text("Agj $1,234", sans(b_px, "bold"), SPAN, "line", figures=True)     # every row is this tall

    def pair(row, x, y, width, bar_width, color, weight="regular"):
        value = _Text(row["value"], sans(b_px, "bold"), width, "row value", figures=True)
        words = _Text(row["label"], sans(b_px, weight), width - value.width - 48, "row label")
        base = y + line.first_baseline
        write(words, base - words.first_baseline, "ink", x)
        write(value, base - value.first_baseline, "ink", x + width - value.width)
        y += line.height + gap // 4
        rect(x, y + bar // 3, width, bar // 3, "line")
        rect(x, y, bar_width, bar, color)
        return y + bar

    y = rule(write(_Text(spec["kicker"].upper(), sans(k_px, "medium"), SPAN, "kicker", tracking=max(3, gap // 9)), MARGIN, "muted") + gap)
    y = write(_Text(spec["name"], serif(n_px), SPAN, "name", 2), y + gap)
    top = y + gap
    number = _Text(spec["amount"], serif(a_px), SPAN - INDENT, "amount", figures=True)
    y = write(number, top, "ink", MARGIN + INDENT) + gap * 2 // 3
    y = write(_Text(spec["label"], sans(l_px, "medium"), SPAN - INDENT, "label", 3), y, "emphasis", MARGIN + INDENT)
    rect(MARGIN, top, STRIPE, y - top, "accent")
    y = write(_Text(spec["point"], sans(p_px, "bold"), SPAN, "point", 2), y + gap)

    y = rule(y + gap) + gap * 2 // 3
    low = y
    for i, c in enumerate(spec["compare"]):
        x = MARGIN + i * (COL + COL_GAP)
        cy = write(_Text(c["head"], sans(s_px, "medium"), COL, "comparison head"), y, "muted", x) + gap // 2
        for row, w, color, weight in zip(c["rows"], _widths(c["rows"], COL), ("accent", "body"), ("medium", "regular")):
            cy = pair(row, x, cy, COL, w, color, weight) + gap // 2
        low = max(low, cy)
    y = rule(low + gap // 6) + gap * 2 // 3
    y = write(_Text(spec["largest_head"], sans(s_px, "medium"), SPAN, "largest head"), y, "muted") + gap // 2
    for i, (row, w) in enumerate(zip(spec["largest"], _widths(spec["largest"], SPAN))):
        y = pair(row, MARGIN, y, SPAN, w, "body") + gap // 2
    y = rule(y + gap // 6)
    y = write(_Text(spec["principle"], sans(s_px, "bold"), SPAN, "principle", 2), y + gap * 2 // 3)
    y = write(_Text(spec["limits"], sans(s_px), SPAN, "limits", 2), y + gap // 2, "body")
    y = write(_Text(spec["source"], sans(s_px), SPAN, "source", 2), y + gap // 2, "muted")
    if y + MARGIN > MAX_HEIGHT:
        raise _DoesNotFit("card exceeds the height limit")
    return max(WIDTH, y + MARGIN), ops


def render(spec, fonts):
    check(spec)
    font, reason = _fonts(Path(fonts)), ""
    for preset in PRESETS:
        try:
            height, ops = _layout(spec, font, preset)
            break
        except _DoesNotFit as exc:
            reason = str(exc)
    else:
        raise ValueError(f"shorten the text ({reason})")
    image = Image.new("RGB", (WIDTH, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=STYLE[op[2]])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
