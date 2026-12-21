"""Draw one ad card from supplied display strings, in the look of the Banks order card.

render(spec, fonts, crop) returns an RGB image 3000 px wide, 3000 to 3750 px high, and the text of
each visible line with its [left, top, right, bottom] box in full-size pixels.

Layout only: no amount, name, station or sentence of any case stands here. From the top: kicker and
hairline; the headline; beside one accent bar the label, the large black amount with its tag, and the
funding sentence directly below it, verbatim; the dates; the rows (parts of the same amount, with bars
on one scale where `bars` is true); a note; the separate gift cells where given (never added to the
amount, no bars); the excerpt in curly marks where given; the already marked original page, where there
is one, on a soft mat with its label; the restriction, the tracing line and the source.

Nothing is summed, shortened or clipped here. What does not fit is refused. Fonts, colours and the
smallest sizes come from art.py (docs LOOK.md), which must sit beside this module.
"""
import math
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, MAX_HEIGHT, MARGIN = 3000, 3750, 135
SPAN = WIDTH - 2 * MARGIN
HAIR, STRIPE, INDENT = 4, 22, 104
COL_GAP = 120
BAR, TRACK = 26, 8
MAT, PANEL = 36, "#eeebe2"
CROP_WIDTH = SPAN - 2 * MAT           # 2658: draw the evidence panel at this width
SIDE_WIDTH = 1900                     # a panel up to this width takes its label at its right
REQUIRED = ("kicker", "name", "label", "amount", "tag", "funding", "dates", "note",
            "restriction", "tracing", "source")
OPTIONAL = ("excerpt", "crop_label", "gifts_head")
KEYS = set(REQUIRED) | set(OPTIONAL) | {"rows", "bars", "gifts"}

# kicker, name, amount, tag, label, funding, body (rows, dates), small (foot), gap
PRESETS = (
    (72, 208, 430, 150, 104, 98, 90, 78, 64),
    (72, 200, 410, 144, 100, 94, 86, 76, 56),
    (72, 186, 380, 134, 96, 90, 82, 74, 48),
    (70, 172, 340, 122, 92, 86, 78, 72, 42),
    (70, 160, 310, 112, 86, 80, 74, 70, 36),
    (70, 150, 280, 102, 82, 76, 72, 70, 30),
)


def check(spec, crop):
    if not isinstance(spec, dict) or not set(REQUIRED) | {"rows", "bars"} <= set(spec) <= KEYS:
        raise ValueError("expected the exact ad card keys")
    for key in REQUIRED:
        if not isinstance(spec[key], str) or not spec[key].strip():
            raise ValueError("expected nonblank " + key)
    for key in OPTIONAL:
        if key in spec and (not isinstance(spec[key], str) or not spec[key].strip()):
            raise ValueError("leave out an empty " + key)
    for key in ("kicker", "amount", "tag"):
        if spec[key].splitlines() != [spec[key]]:
            raise ValueError(key + " must be one line")
    if not _USD.fullmatch(spec["amount"]):
        raise ValueError("amount must be a plain dollar figure")
    if type(spec["bars"]) is not bool or bool(spec.get("gifts")) != bool(spec.get("gifts_head")):
        raise ValueError("bars must be true or false, and gifts need their own head")
    for name, most in (("rows", 14), ("gifts", 3)):
        rows = spec.get(name, [] if name == "gifts" else None)
        if not isinstance(rows, list) or not (name == "gifts" or rows) or len(rows) > most:
            raise ValueError(f"expected at most {most} {name}")
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"label", "value"} or not all(
                    isinstance(v, str) and v.strip() for v in row.values()):
                raise ValueError("each row holds a label and a value")
            if not _USD.fullmatch(row["value"]) and (spec["bars"] or name == "gifts"):
                raise ValueError("a measured row needs a plain dollar figure")
    if crop is None:
        if "crop_label" in spec or "excerpt" in spec:
            raise ValueError("no original on the card, so no excerpt and no label for one")
    elif not isinstance(crop, Image.Image) or crop.height < 1 or not (
            crop.width == CROP_WIDTH or crop.width <= SIDE_WIDTH and "crop_label" in spec):
        raise ValueError(f"the evidence panel must be {CROP_WIDTH} px wide, or at most {SIDE_WIDTH} with a label")


def _usd(text):
    return Decimal(text[1:].replace(",", ""))


def _bars(rows, width):
    data = [_usd(r["value"]) for r in rows]
    top = max(data)
    if top <= 0:
        raise ValueError("all rows are zero")
    # A part under one phone pixel still shows as a sliver, never as nothing.
    return [max(math.floor(width * v / top), 8) if v else 0 for v in data]


def _flat(crop):
    rgba = crop.convert("RGBA")
    base = Image.new("RGB", rgba.size, STYLE["paper"])
    base.paste(rgba, mask=rgba.getchannel("A"))
    return base


def _layout(spec, font, crop, preset):
    k_px, n_px, a_px, t_px, l_px, f_px, b_px, s_px, gap = preset

    def sans(px, weight="regular"):
        return font("sans", px, STYLE[weight])

    def serif(px):
        return font("serif", px, STYLE["display_weight"])

    kicker = _Text(spec["kicker"].upper(), sans(k_px, "medium"), SPAN, "kicker", tracking=max(3, gap // 9))
    title = _Text(spec["name"], serif(n_px), SPAN, "name", 2)
    label = _Text(spec["label"], sans(l_px, "medium"), SPAN - INDENT, "label", 2)
    tag = _Text(spec["tag"], sans(t_px, "bold"), SPAN, "tag", tracking=max(4, t_px // 14))
    room = SPAN - INDENT - tag.width - 56
    if serif(a_px).getlength(spec["amount"]) > room:
        raise _DoesNotFit("amount and tag do not fit one line")
    number = _Text(spec["amount"], serif(a_px), room, "amount", figures=True)
    funding = _Text(spec["funding"], sans(f_px, "medium"), SPAN - INDENT, "funding", 3)
    dates = _Text(spec["dates"], sans(b_px), SPAN, "dates", 2)
    note = _Text(spec["note"], sans(b_px, "medium"), SPAN, "note", 2)
    restriction = _Text(spec["restriction"], sans(s_px, "bold"), SPAN, "restriction", 3)
    tracing = _Text(spec["tracing"], sans(s_px, "medium"), SPAN, "tracing", 3)
    source = _Text(spec["source"], sans(s_px), SPAN, "source", 2)
    excerpt = _Text("“" + spec["excerpt"] + "”", serif(l_px + 12), SPAN, "excerpt", 2) if "excerpt" in spec else None
    side = crop is not None and crop.width <= SIDE_WIDTH
    crop_label = None
    if "crop_label" in spec:
        crop_label = _Text(spec["crop_label"], sans(s_px, "medium"),
                           CROP_WIDTH - crop.width - 72 if side else SPAN, "crop label", 5 if side else 2)

    count = len(spec["rows"])
    cols = 3 if count >= 9 else 2 if count >= 4 else 1
    width = (SPAN - (cols - 1) * COL_GAP) // cols
    bars = _bars(spec["rows"], width) if spec["bars"] else [None] * len(spec["rows"])
    cells = []
    for row, bar in zip(spec["rows"], bars):
        value = _Text(row["value"], sans(b_px, "bold"), width, "row value", figures=True)
        words = _Text(row["label"], sans(b_px), width - value.width - 48, "row label", 2 if cols == 1 else 1)
        rise = value.first_baseline - words.first_baseline
        cells.append((words, value, rise, max(words.height + max(0, rise), value.height + max(0, -rise)), bar))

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

    y = rule(write(kicker, MARGIN, "muted") + gap)
    y = write(title, y + gap)
    top = y + gap
    y = write(label, top, "emphasis", MARGIN + INDENT) + round(gap * .7)
    base = y + number.first_baseline
    write(number, y, "ink", MARGIN + INDENT)
    write(tag, base - tag.first_baseline, "emphasis", MARGIN + INDENT + number.width + 56)
    y = write(funding, y + number.height + round(gap * .7), "ink", MARGIN + INDENT)
    rect(MARGIN, top, STRIPE, y - top, "accent")
    y = write(dates, y + gap, "body")

    y = rule(y + gap * 3 // 4) + gap // 2
    per_col = math.ceil(len(cells) / cols)
    bottom = y
    for c in range(cols):
        x0, cy = MARGIN + c * (width + COL_GAP), y
        for i, (words, value, rise, height, bar) in enumerate(cells[c * per_col:(c + 1) * per_col]):
            if i:
                rect(x0, cy, width, HAIR, "line")
                cy += HAIR + gap // 3
            write(words, cy + max(0, rise), "ink", x0)
            write(value, cy + max(0, -rise), "ink", x0 + width - value.width)
            cy += height + gap // 3
            if bar is not None:
                rect(x0, cy + (BAR - TRACK) // 2, width, TRACK, "line")
                rect(x0, cy, bar, BAR, "body")
                cy += BAR
            cy += gap // 2
        bottom = max(bottom, cy)
    y = rule(bottom)
    y = write(note, y + gap // 2)

    if spec.get("gifts"):
        y = rule(y + gap // 2)
        y = write(_Text(spec["gifts_head"], sans(b_px), SPAN, "gifts head", 1), y + gap // 2, "body")
        n, between = len(spec["gifts"]), COL_GAP // 2
        shares = {1: (1,), 2: (.55, .45), 3: (.42, .22, .36)}[n]
        x0, y, low = MARGIN, y + gap // 2, 0
        for row, share in zip(spec["gifts"], shares):
            w = math.floor((SPAN - (n - 1) * between) * share)
            cy = write(_Text(row["value"], sans(l_px + 8, "bold"), w, "gift value", figures=True), y, "ink", x0)
            low = max(low, write(_Text(row["label"], sans(s_px), w, "gift label", 3), cy + gap // 3, "body", x0))
            x0 += w + between
        y = low

    if excerpt:
        y = write(excerpt, y + gap)
    if crop is not None:
        y += gap * 3 // 4
        rect(MARGIN, y, SPAN, crop.height + 2 * MAT, "panel")
        ops.append(("crop", (MARGIN + MAT, y + MAT)))
        if side:
            write(crop_label, y + MAT + (crop.height - crop_label.height) // 2, "body", MARGIN + MAT + crop.width + 72)
        y += crop.height + 2 * MAT
    if crop_label and not side:
        y = write(crop_label, y + gap // 2, "body")
    y = write(restriction, y + gap * 3 // 4, "body")
    y = write(tracing, y + gap // 2, "body")
    y = write(source, y + gap // 2, "muted")
    if y + MARGIN > MAX_HEIGHT:
        raise _DoesNotFit("card exceeds the height limit")
    return max(WIDTH, y + MARGIN), ops


def render(spec, fonts, crop):
    check(spec, crop)
    font = _fonts(Path(fonts))
    flat = _flat(crop) if crop is not None else None
    reason = ""
    for preset in PRESETS:
        try:
            height, ops = _layout(spec, font, flat, preset)
            break
        except _DoesNotFit as exc:
            reason = str(exc)
    else:
        raise ValueError(f"shorten the text ({reason})")
    image = Image.new("RGB", (WIDTH, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=PANEL if op[2] == "panel" else STYLE[op[2]])
        elif op[0] == "crop":
            image.paste(flat, op[1])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
