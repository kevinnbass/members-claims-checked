"""Draw a ranking of two-tone bars, the first one marked, and one sum set apart below it, in the look of the money cards.

render(spec, fonts) returns an RGB image 3000 px wide and every visible line with its [left, top, right, bottom] box.
Layout only: every string and value comes from the caller, nothing is counted here.

From the top: kicker and hairline; the headline; the accent stripe with the large number and its label; the key; the bars on one
scale from zero, the full tone for one part (direct gifts), the light tone for the rest (shares of joint funds), each with its
value at its end; a hairline; the sum set apart, drawn on the same scale, with the names behind it; the foot.
"""
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, HEIGHT, MARGIN = 3000, 3640, 130
SPAN = WIDTH - 2 * MARGIN
HAIR, SPINE, STRIPE, INDENT, TO_BAR, TO_VALUE = 4, 6, 22, 104, 40, 32
TONES = {True: (STYLE["accent"], "#ecc3b3"), False: (STYLE["muted"], "#c9c5ba")}
TEXT = ("kicker", "name", "amount", "amount_label", "key_full", "key_light", "apart_names", "principle", "limits", "source")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"rows", "apart"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a two-tone ranking")
    if not isinstance(spec["rows"], list) or not 4 <= len(spec["rows"]) <= 9:
        raise ValueError("expected four to nine bars")
    for r in [*spec["rows"], spec["apart"]]:
        if set(r) != {"label", "value", "direct"} or not r["label"].strip() or not all(_USD.fullmatch(r[k]) for k in ("value", "direct")) or not 0 <= _usd(r["direct"]) <= _usd(r["value"]):
            raise ValueError("each bar holds a name, a plain dollar figure and its direct part")
    values = [_usd(r["value"]) for r in spec["rows"]]
    if values != sorted(values, reverse=True):
        raise ValueError("the bars must fall in order")
    if any(_usd(r["direct"]) >= _usd(spec["rows"][0]["direct"]) for r in [*spec["rows"][1:], spec["apart"]]) or _usd(spec["apart"]["value"]) >= values[0]:
        raise ValueError("the first bar must be first by direct gifts too")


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
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    y = write(largest(spec["kicker"].upper(), "kicker", lambda px: sans(px, "medium"), range(74, 69, -1), 1, tracking=6), MARGIN, MARGIN, "muted") + 46
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y = write(largest(spec["name"], "name", serif, range(200, 135, -2), 2), MARGIN, y + HAIR + 60)
    top = y + 72
    y = write(_Text(spec["amount"], serif(340), SPAN - INDENT, "amount", figures=True), MARGIN + INDENT, top, "emphasis") + 44
    y = write(largest(spec["amount_label"], "amount label", lambda px: sans(px, "medium"), range(108, 87, -1), 1, SPAN - INDENT), MARGIN + INDENT, y)
    rect(MARGIN, top, STRIPE, y - top, STYLE["accent"])
    y += 68
    x, line = MARGIN, _Text("Dg", sans(84), SPAN, "key")
    for words, tone in ((spec["key_full"], 0), (spec["key_light"], 1)):
        t = _Text(words, sans(84), SPAN, "key")
        for mark in (True, False):
            rect(x, y, 64, 64, TONES[mark][tone])
            x += 72
        write(t, x + 14, y + (64 - line.height) // 2 + line.first_baseline - t.first_baseline, "body")
        x += 14 + t.width + 90
    if x - 90 > MARGIN + SPAN:
        raise ValueError("shorten the text (the key is too wide)")
    y += 64 + 44

    foot = [(_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 2), "ink", 36), (_Text(spec["limits"], sans(84), SPAN, "limits", 2), "body", 36), (_Text(spec["source"], sans(84), SPAN, "source", 2), "muted", 0)]
    low = HEIGHT - MARGIN - sum(b.height + gap for b, _, gap in foot)
    names_under = largest(spec["apart_names"], "names set apart", sans, range(88, 83, -1), 1)
    every, n = [*spec["rows"], spec["apart"]], len(spec["rows"])
    pitch = (low - 56 - names_under.height - 20 - 60 - y) // (n + 1)
    bar = min(pitch * 76 // 100, 150)
    if bar < 84:
        raise ValueError("shorten the text (the bars get too thin)")
    size = min(100, bar * 9 // 10)
    names = [_Text(r["label"], sans(size, "bold" if i == 0 else "medium"), SPAN // 2, "bar name") for i, r in enumerate(every)]
    values = [_Text(r["value"], serif(size * (128 if i == 0 else 104) // 100), SPAN, "value", figures=True) for i, r in enumerate(every)]
    x0 = MARGIN + max(b.width for b in names) + TO_BAR
    scale = min(Decimal(MARGIN + SPAN - x0 - TO_VALUE - v.width) / _usd(r["value"]) for r, v in zip(every, values))
    tall = _Text("Hx", sans(size, "medium"), SPAN, "line")
    for i, (r, words, value) in enumerate(zip(every, names, values)):
        if i == n:                                                           # the sum set apart
            rect(MARGIN, y + 24, SPAN, HAIR, STYLE["line"])
            y += 60
        at = y + (pitch - bar) // 2
        ops.append(("text", words, MARGIN, at + (bar - tall.height) // 2 + tall.first_baseline - words.first_baseline, "emphasis" if i == 0 else "ink"))
        whole, part = (round(_usd(r[k]) * scale) for k in ("value", "direct"))
        rect(x0, at, whole, bar, TONES[i == 0][1])
        rect(x0, at, part, bar, TONES[i == 0][0])
        rect(x0 - SPINE, y, SPINE, pitch, STYLE["body"])
        write(value, x0 + whole + TO_VALUE, at + (bar - value.height) // 2, "emphasis" if i == 0 else "ink")
        y += pitch
    write(names_under, MARGIN, y + 20, "body")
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
