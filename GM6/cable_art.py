"""Draw one cable TV card with a marked original and a gift block.

render(spec, fonts, crop) returns an RGB image 3000 px wide and 3000 to 3750 px high, and the text of each
visible line with its [left, top, right, bottom] box in full-size pixels.

Layout only: no amount, name or sentence of any case stands here. From the top: kicker and hairline;
the headline; beside one accent bar the label, the large black amount (with its tag where there is
one) and the funding sentence directly below it, verbatim; the dates; the rows (parts of the same
amount, with bars on one scale where `bars` is true); the note, two lines; the already marked
original page on a soft mat with its label at its right; then, under a hairline, the gifts in their own
block under their own head, side by side with bars on one scale of their own; the restriction, the tracing line and the
source.

The amount takes the largest size its own line allows. Every other size steps down together, never
below SMALLEST, until the card fits, and the height left over is shared between the gaps. The label,
the dates and the note may go down to SMALLEST on their own where that keeps them on one line.
Nothing is summed, shortened or clipped. What does not fit is refused.
"""
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, MAX_HEIGHT, MARGIN = 3000, 3750, 135
SPAN = WIDTH - 2 * MARGIN
HAIR, STRIPE, INDENT = 4, 22, 104
SMALLEST = 84                       # body and foot: 11 px on a 390 px phone
KICKER = 74
COL_GAP = 120
AMOUNT = (440, 320)                 # largest and smallest
BAR, TRACK = 28, 8
MAT, PANEL, SIDE = 32, "#eeebe2", 1900         # a page panel is at most SIDE wide, its label stands beside it
# One unit of space: widest and tightest in a square, then in the taller card a long text needs.
FITS = ((WIDTH, 96, 56), (3400, 84, 58), (3600, 84, 56), (MAX_HEIGHT, 70, 40))
REQUIRED = ("kicker", "name", "label", "amount", "funding", "dates", "note", "restriction", "tracing", "source", "crop_label")
KEYS = set(REQUIRED) | {"tag", "rows", "bars", "gifts_head", "gifts"}

# name, label, funding, body (dates, rows, note), foot
SIZES = ((232, 116, 112, 106, 94), (224, 112, 108, 102, 92), (216, 108, 104, 98, 90), (208, 104, 100, 94, 88),
         (200, 100, 98, 90, 86), (190, 98, 96, 88, 84), (180, 94, 92, 86, 84), (170, 90, 90, 84, 84))


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def check(spec, crop):
    if not isinstance(spec, dict) or not set(REQUIRED) | {"rows", "bars"} <= set(spec) <= KEYS:
        raise ValueError("expected the exact ad card keys")
    for key in REQUIRED + (("tag",) if "tag" in spec else ()):
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    for key in ("kicker", "amount", "tag"):
        if key in spec and spec[key].splitlines() != [spec[key]]:
            raise ValueError(key + " must be one line")
    if not _USD.fullmatch(spec["amount"]):
        raise ValueError("amount must be a plain dollar figure")
    if type(spec["bars"]) is not bool:
        raise ValueError("bars must be true or false")
    if not isinstance(spec["rows"], list) or len(spec["rows"]) > 6:
        raise ValueError("expected at most six rows")
    if not {"gifts", "gifts_head"} <= set(spec) or not (isinstance(spec["gifts"], list) and 1 <= len(spec["gifts"]) <= 3
                                                                             and isinstance(spec["gifts_head"], str) and spec["gifts_head"].strip()):
        raise ValueError("gifts stand apart, one to three of them under their own head")
    for row in spec["rows"] + spec.get("gifts", []):
        if not isinstance(row, dict) or set(row) != {"label", "value"} or not all(
                isinstance(v, str) and v.strip() for v in row.values()) or not _USD.fullmatch(row["value"]):
            raise ValueError("each row holds a label and a plain dollar figure")
    if not isinstance(crop, Image.Image) or not 1000 <= crop.width <= SIDE or crop.height < 1:
        raise ValueError("the original page needs its panel")


def _columns(count, tight=False):
    cols = 2 if count >= (2 if tight else 4) else 1
    return cols, (SPAN - (cols - 1) * COL_GAP) // cols


def _amount(spec, font):
    """The largest amount, with its tag at about a third of its size, that one line holds."""
    room = SPAN - INDENT
    for px in range(AMOUNT[0], AMOUNT[1] - 1, -2):
        number = _Text(spec["amount"], font("serif", px, STYLE["display_weight"]), WIDTH * 2, "amount", figures=True)
        if "tag" not in spec:
            if number.width <= room:
                return number, None
            continue
        t_px = max(96, round(px * .34))
        tag = _Text(spec["tag"], font("sans", t_px, STYLE["bold"]), WIDTH, "tag", tracking=t_px // 14)
        if number.width + 56 + tag.width <= room:
            return number, tag
    raise ValueError("amount and tag do not fit one line at a readable size")


def _blocks(spec, font, sizes, crop):
    n_px, l_px, f_px, b_px, s_px = sizes

    def sans(px, weight="regular"):
        return font("sans", px, STYLE[weight])

    def one_line(key, px, width, weight="medium"):
        """The largest size down to SMALLEST that keeps the text on one line, or two lines at px."""
        for size in range(px, SMALLEST - 1, -1):
            if "\n" not in spec[key] and sans(size, weight).getlength(spec[key]) <= width - 8:
                return _Text(spec[key], sans(size, weight), width, key)
        return _Text(spec[key], sans(px, weight), width, key, 2)

    def headline(px):
        """One line where a size down to the smallest headline allows it, else two lines at px."""
        for size in range(px, SIZES[-1][0] - 1, -2):
            face = font("serif", size, STYLE["display_weight"])
            if "\n" not in spec["name"] and face.getlength(spec["name"]) <= SPAN - 8:
                return _Text(spec["name"], face, SPAN, "name")
        return _Text(spec["name"], font("serif", px, STYLE["display_weight"]), SPAN, "name", 2)

    text = dict(
        kicker=_Text(spec["kicker"].upper(), sans(KICKER, "medium"), SPAN, "kicker", tracking=6),
        name=headline(n_px),
        label=one_line("label", l_px, SPAN - INDENT),
        funding=_Text(spec["funding"], sans(f_px, "medium"), SPAN - INDENT, "funding", 3),
        dates=one_line("dates", b_px, SPAN, "regular"),
        note=_Text(spec["note"], sans(s_px, "medium"), SPAN, "note", 2),
        crop_label=_Text(spec["crop_label"], sans(SMALLEST), SPAN - 3 * MAT - crop.width - 30, "crop label", 4),
        restriction=_Text(spec["restriction"], sans(s_px, "medium"), SPAN, "restriction", 3),
        tracing=_Text(spec["tracing"], sans(s_px, "medium"), SPAN, "tracing", 2),
        source=_Text(spec["source"], sans(s_px), SPAN, "source", 2))
    rows, width = [], _columns(len(spec["rows"]), "gifts" in spec)[1]
    for row in spec["rows"]:
        value = _Text(row["value"], sans(b_px, "bold"), width, "row value", figures=True)
        rows.append((_Text(row["label"], sans(b_px), width - value.width - 60, "row label"), value))
    text["gifts_head"] = one_line("gifts_head", s_px, SPAN)
    gifts, width = [], (SPAN - (len(spec["gifts"]) - 1) * COL_GAP) // len(spec["gifts"])
    for row in spec["gifts"]:
        gifts.append((_Text(row["label"], sans(SMALLEST), width, "gift label", 2),
                      _Text(row["value"], sans(l_px + 10, "bold"), width, "gift value", figures=True)))
    return text, rows, gifts


def _place(spec, blocks, amount, gap, crop):
    """Lay the measured blocks with one unit of space, and return the lowest edge and the drawing steps."""
    (text, rows, gifts), (number, tag), ops = blocks, amount, []
    g = lambda share: round(gap * share)

    def write(block, x, y, color="ink"):
        ops.append(("text", block, x, y, color))
        return y + block.height

    def rect(x, y, w, h, color):
        if w > 0 and h > 0:
            ops.append(("rect", (x, y, x + w - 1, y + h - 1), color))

    def rule(y):
        rect(MARGIN, y, SPAN, HAIR, "line")
        return y + HAIR

    y = rule(write(text["kicker"], MARGIN, MARGIN, "muted") + g(.8))
    y = write(text["name"], MARGIN, y + g(1))
    top = y + g(1.15)
    y = write(text["label"], MARGIN + INDENT, top, "emphasis") + g(.7)
    write(number, MARGIN + INDENT, y)
    if tag:
        write(tag, MARGIN + INDENT + number.width + 56, y + number.first_baseline - tag.first_baseline, "emphasis")
    y = write(text["funding"], MARGIN + INDENT, y + number.height + g(.7))
    rect(MARGIN, top, STRIPE, y - top, "accent")
    y = rule(write(text["dates"], MARGIN, y + g(1), "body") + g(.8))

    if rows:
        data = [_usd(r["value"]) for r in spec["rows"]]
        cols, width = _columns(len(rows), "gifts" in spec)
        deep, start, low = -(-len(rows) // cols), y, y
        for i, ((words, value), cents) in enumerate(zip(rows, data)):
            x = MARGIN + i // deep * (width + COL_GAP)
            y = (start if i % deep == 0 else y) + g(.75)
            line = max(words.first_baseline, value.first_baseline)
            y = max(write(words, x, y + line - words.first_baseline),
                    write(value, x + width - value.width, y + line - value.first_baseline))
            if spec["bars"]:
                y += g(.45)
                rect(x, y + (BAR - TRACK) // 2, width, TRACK, "line")
                # One scale in every column. A part under one phone pixel still shows as a sliver, never as nothing.
                rect(x, y, max(int(width * cents / max(data)), 8), BAR, "body")
                y += BAR
            low = max(low, y)
        y = low
        y = rule(y + g(.7))

    y = write(text["note"], MARGIN, y + g(.9))
    y += g(.8)
    rect(MARGIN, y, SPAN, crop.height + 2 * MAT, "panel")
    ops.append(("crop", (MARGIN + MAT, y + MAT)))
    write(text["crop_label"], MARGIN + 2 * MAT + crop.width + 30, y + MAT + (crop.height - text["crop_label"].height) // 2, "body")
    y += crop.height + 2 * MAT
    y = rule(y + g(.8))
    y = write(text["gifts_head"], MARGIN, y + g(.9), "emphasis") + g(.8)
    money, width = [_usd(r["value"]) for r in spec["gifts"]], (SPAN - (len(gifts) - 1) * COL_GAP) // len(gifts)
    top, bar = y, y + max(value.height for _, value in gifts) + g(.4)
    for i, ((words, value), cents) in enumerate(zip(gifts, money)):
        x = MARGIN + i * (width + COL_GAP)
        write(value, x, top)
        rect(x, bar + (BAR - TRACK) // 2, width, TRACK, "line")
        rect(x, bar, max(int(width * cents / max(money)), 8), BAR, "accent")       # one scale in every column
        y = max(y, write(words, x, bar + BAR + g(.45), "body"))
    y = rule(y + g(.9))
    y = write(text["restriction"], MARGIN, y + g(.95), "body")
    y = write(text["tracing"], MARGIN, y + g(.85), "body")
    return write(text["source"], MARGIN, y + g(.85), "muted"), ops


def render(spec, fonts, crop):
    check(spec, crop)
    font = _fonts(Path(fonts))
    amount = _amount(spec, font)
    measured, reason = [], "no size fits"
    for sizes in SIZES:
        try:
            measured.append(_blocks(spec, font, sizes, crop))
        except _DoesNotFit as exc:
            reason = str(exc)
    low, ops = next((placed for height, wide, tight in FITS for blocks in measured for gap in range(wide, tight - 1, -1)
                     if (placed := _place(spec, blocks, amount, gap, crop))[0] + MARGIN <= height), (0, None))
    if ops is None:
        raise ValueError("shorten the text (" + (reason if not measured else "card exceeds the height limit") + ")")
    image = Image.new("RGB", (WIDTH, max(WIDTH, low + MARGIN)), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=PANEL if op[2] == "panel" else STYLE[op[2]])
        elif op[0] == "crop":
            image.paste(crop, op[1])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
