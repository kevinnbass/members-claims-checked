"""Draw one station-order card from supplied display strings.

render(spec, fonts, crop) returns an RGB image 3000 px wide, at most 3750 px
high, and the text of each visible line with its [left, top, right, bottom]
box in full-size pixels (right and bottom exclusive).

Layout only. It holds no amount, name, station or sentence of any case: every
string comes from the caller, who supplies signed records. Order on the card:
kicker and hairline; name; the product label followed by a large black amount with
ORDERED beside it (accent bar at left); the funding sentence
immediately below, set verbatim; the dates line; six station rows in a
two-column table, each with a bar on ONE common linear scale (the largest row
is the full cell width; zero is the left edge); the invoice line, separate and
off the scale; the supplied, already-marked original crop on a soft mat with
its label; the restriction, the tracing line and the source in the foot.

The headline amount is never used for the scale and nothing is summed. The
crop is only scaled (never drawn on, never cropped further); the card refuses
to shrink it below MIN_CROP_SCALE so its marked text stays legible. Overflow
is refused, never clipped. Fonts, colours and type ladder come from art.py
(LOOK.md sections 2 to 4), which must sit beside this module.
"""

import math
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _USD, _fonts

WIDTH, MAX_HEIGHT, MARGIN = 3000, 3750, 135
RIGHT = WIDTH - MARGIN
SPAN = RIGHT - MARGIN
HAIR, STRIPE, INDENT = 4, 22, 104
COL_GAP = 120
COL = (SPAN - COL_GAP) // 2
BAR, TRACK = 26, 8
MAT = 36                      # soft panel around the crop (LOOK.md: #eeebe2)
PANEL = "#eeebe2"
MIN_CROP_SCALE = 0.5          # never shrink the original below half size
MAX_CROP_SCALE = 2.0          # nor blow it up past twice its pixels
MIN_CROP_HEIGHT = 630         # the crop must stay a real panel
ROWS = 6
TEXT_KEYS = ("kicker", "name", "amount", "label", "funding", "dates", "invoice",
             "crop_label", "restriction", "tracing", "source")
ORDERED = "ORDERED"

# kicker, name, amount, ordered, label, funding, body(rows, dates), small(foot), gap
PRESETS = (
    (72, 200, 420, 150, 108, 96, 86, 76, 58),
    (72, 184, 380, 136, 100, 90, 82, 74, 50),
    (70, 170, 340, 124, 94, 86, 78, 72, 44),
    (70, 156, 300, 112, 88, 80, 74, 70, 38),
    (70, 144, 270, 100, 82, 76, 72, 70, 32),
)


def _check(spec, crop):
    if not isinstance(spec, dict) or set(spec) != set(TEXT_KEYS) | {"rows"}:
        raise ValueError("expected exact station layout keys")
    for key in TEXT_KEYS:
        value = spec.get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"expected nonblank {key} text")
    for key in ("kicker", "name", "amount"):
        if spec[key].splitlines() != [spec[key]]:
            raise ValueError(f"{key} must be one line")
    if not _USD.fullmatch(spec["amount"]):
        raise ValueError("amount must be a plain dollar figure such as $1,234")
    rows = spec.get("rows")
    if not isinstance(rows, list) or len(rows) != ROWS:
        raise ValueError(f"expected a list of exactly {ROWS} rows")
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"label", "value"}:
            raise ValueError("each row is a dict with label and value only")
        for key in ("label", "value"):
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError(f"expected nonblank row {key}")
        if row["label"].splitlines() != [row["label"]]:
            raise ValueError("a station label is one line")
        if not _USD.fullmatch(row["value"]):
            raise ValueError("row value must be a plain dollar figure such as $1,234")
    if not isinstance(crop, Image.Image) or crop.width < 1 or crop.height < 1:
        raise ValueError("crop must be a non-empty PIL image")


def _scale(rows):
    data = [Decimal(r["value"][1:].replace(",", "")) for r in rows]
    top = max(data)
    if top <= 0:
        raise ValueError("station amounts are all zero")
    widths = [math.floor(COL * v / top) for v in data]
    # A nonzero bar must show at 390 px wide (at least one phone pixel).
    if any(v and w * 390 < WIDTH for v, w in zip(data, widths)):
        raise ValueError("a bar would vanish at phone width; split the table")
    return widths


def _flat(crop):
    if crop.mode in ("RGBA", "LA") or (crop.mode == "P" and "transparency" in crop.info):
        rgba = crop.convert("RGBA")
        base = Image.new("RGB", rgba.size, STYLE["paper"])
        base.paste(rgba, mask=rgba.getchannel("A"))
        return base
    return crop.convert("RGB")


def _layout(spec, font, widths, crop, preset):
    k_px, n_px, a_px, o_px, l_px, f_px, b_px, s_px, gap = preset

    def sans(px, weight="regular"):
        return font("sans", px, STYLE[weight])

    def serif(px):
        return font("serif", px, STYLE["display_weight"])

    heading = _Text(spec["kicker"].upper(), sans(k_px, "medium"), SPAN, "kicker",
                    tracking=max(3, gap // 9))
    name_face = serif(n_px)
    if name_face.getlength(spec["name"]) > SPAN:
        raise _DoesNotFit("name is too wide")
    title = _Text(spec["name"], name_face, SPAN, "name")
    ordered = _Text(ORDERED, sans(o_px, "bold"), SPAN, "ordered",
                    tracking=max(4, o_px // 14))
    room = SPAN - INDENT - ordered.width - 56
    amount_face = serif(a_px)
    if amount_face.getlength(spec["amount"]) > room:
        raise _DoesNotFit("amount and ORDERED do not fit one line")
    number = _Text(spec["amount"], amount_face, room, "amount", figures=True)
    label = _Text(spec["label"], sans(l_px, "medium"), SPAN - INDENT, "label", 2)
    funding = _Text(spec["funding"], sans(f_px, "medium"), SPAN - INDENT, "funding", 3)
    dates = _Text(spec["dates"], sans(b_px), SPAN, "dates", 2)
    cells = []
    for row, bar in zip(spec["rows"], widths):
        figure = _Text(row["value"], sans(b_px, "bold"), COL, "row value", figures=True)
        station = _Text(row["label"], sans(b_px), COL - figure.width - 48, "row label")
        rise = figure.first_baseline - station.first_baseline
        height = max(station.height + max(0, rise), figure.height + max(0, -rise))
        cells.append((station, figure, rise, height, bar))
    invoice = _Text(spec["invoice"], sans(b_px, "medium"), SPAN, "invoice", 2)
    crop_label = _Text(spec["crop_label"], sans(s_px, "medium"), SPAN, "crop label", 2)
    restriction = _Text(spec["restriction"], sans(s_px, "bold"), SPAN, "restriction", 3)
    tracing = _Text(spec["tracing"], sans(s_px, "medium"), SPAN, "tracing", 2)
    source = _Text(spec["source"], sans(s_px), SPAN, "source", 3)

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

    y = rule(write(heading, MARGIN, "muted") + gap)
    y = write(title, y + gap)
    top = y + gap
    # Amount in black, ORDERED on the same baseline in the accent-as-text colour.
    number_top = write(label, top, "emphasis", MARGIN + INDENT) + gap // 2
    base = number_top + number.first_baseline
    write(number, number_top, "ink", MARGIN + INDENT)
    write(ordered, base - ordered.first_baseline, "emphasis",
          MARGIN + INDENT + number.width + 56)
    y = number_top + number.height
    y = write(funding, y + gap // 2, "ink", MARGIN + INDENT)
    rect(MARGIN, top, STRIPE, y - top, "accent")
    y = write(dates, y + gap, "body")

    y = rule(y + gap) + gap // 2
    per_col = (len(cells) + 1) // 2
    col_bottom = y
    for c in range(2):
        x0 = MARGIN + c * (COL + COL_GAP)
        cy = y
        for i, (station, figure, rise, height, bar) in enumerate(cells[c * per_col:(c + 1) * per_col]):
            if i:
                rect(x0, cy, COL, HAIR, "line")
                cy += HAIR + gap // 3
            write(station, cy + max(0, rise), "ink", x0)
            write(figure, cy + max(0, -rise), "ink", x0 + COL - figure.width)
            cy += height + gap // 3
            rect(x0, cy + (BAR - TRACK) // 2, COL, TRACK, "line")
            rect(x0, cy, bar, BAR, "body")
            cy += BAR + gap // 2
        col_bottom = max(col_bottom, cy)
    y = rule(col_bottom)
    y = write(invoice, y + gap // 2, "ink") + gap // 2

    foot = (gap // 2 + crop_label.height + gap + restriction.height + gap // 3
            + tracing.height + gap // 3 + source.height + MARGIN)
    box_w = SPAN - 2 * MAT
    box_h = MAX_HEIGHT - y - foot - 2 * MAT
    scale = min(box_w / crop.width, box_h / crop.height, MAX_CROP_SCALE)
    cw, ch = round(crop.width * scale), round(crop.height * scale)
    if scale < MIN_CROP_SCALE or ch < MIN_CROP_HEIGHT:
        raise _DoesNotFit("no room for the crop at a legible size")
    rect(MARGIN, y, SPAN, ch + 2 * MAT, "panel")
    ops.append(("crop", ((WIDTH - cw) // 2, y + MAT), (cw, ch)))
    y += ch + 2 * MAT
    y = write(crop_label, y + gap // 2, "body")
    y = write(restriction, y + gap, "body")
    y = write(tracing, y + gap // 3, "body")
    y = write(source, y + gap // 3, "body")
    height = max(WIDTH, y + MARGIN)
    if height > MAX_HEIGHT:
        raise _DoesNotFit("card exceeds the height limit")
    return height, ops


def render(spec, fonts: Path, crop: Image.Image):
    """Render the supplied strings, six rows and the marked crop."""
    _check(spec, crop)
    font = _fonts(Path(fonts))
    widths = _scale(spec["rows"])
    flat = _flat(crop)
    reason = "no preset tried"
    for preset in PRESETS:
        try:
            height, ops = _layout(spec, font, widths, flat, preset)
            break
        except _DoesNotFit as exc:
            reason = str(exc)
    else:
        raise ValueError(f"split the card or shorten the text ({reason})")

    image = Image.new("RGB", (WIDTH, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            _, coords, color = op
            draw.rectangle(coords, fill=PANEL if color == "panel" else STYLE[color])
        elif op[0] == "crop":
            _, at, size = op
            image.paste(flat.resize(size, Image.LANCZOS), at)
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
