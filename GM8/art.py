"""Draw a member card from the display strings.

render(spec, fonts) returns an RGB image and the text of each visible line with
its [left, top, right, bottom] box in full-size pixels. Right and bottom are
exclusive. The caller selects the lead, labels, row order and qualifications.
No amounts are combined. Explicit line breaks in prose are respected.
The kicker is set in capitals. Use one line each for the name, amount and
row values, up to two for subtitle and main label, up to three for a row
with a cost disclosure, three for the note and four for costs and sources. A blank row value leaves the full width to the label. The fonts
directory supplies the variable WOFF2 files. Tabular figures use Pillow RAQM.
"""

import re
from decimal import Decimal
from functools import lru_cache
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


# Frontier Ledger, LOOK.md, sections 1–4. Each preset is a whole-card scale.
STYLE = {
    "paper": "#faf9f5", "ink": "#141413", "body": "#4a4843", "muted": "#77736a",
    "line": "#e1dcd0", "accent": "#c96442", "emphasis": "#9a3e20",
    "serif": "newsreader.woff2", "sans": "inter.woff2",
    "display_weight": 650, "regular": 400, "medium": 600, "bold": 700,
    "name_min": 124, "amount_min": 210,
    # kicker, name, subtitle, amount, label, rows, note, source, gap
    "presets": (
        (78, 260, 102, 536, 125, 108, 94, 86, 78),
        (74, 232,  94, 476, 114,  98, 86, 80, 64),
        (72, 214,  88, 428, 106,  90, 80, 76, 54),
        (70, 196,  82, 376,  98,  84, 76, 72, 43),
        (70, 176,  76, 324,  90,  78, 72, 70, 36),
        (70, 162,  72, 284,  80,  72, 70, 70, 30),
    ),
}
WIDTH, MAX_HEIGHT, MARGIN = 3000, 3750, 135
RIGHT = WIDTH - MARGIN
SPAN = RIGHT - MARGIN
HAIR, STRIPE, INDENT = 4, 22, 104
_USD = re.compile(r"\$(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]{2})?")
# Keep the attribution and each full source date together at phone width.
_WORD = re.compile(
    r"Anthropic lobbyists(?!\S)|\$[0-9]+ million[.,]?(?!\S)|"
    r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? +"
    r"[0-9]{1,2}(?:–[0-9]{1,2})?(?:, +[0-9]{4})?[.,:;)]*(?!\S)|\S+", re.I
)


class _DoesNotFit(ValueError):
    pass


def _fonts(folder):
    # Load each supplied variable font once, even when a compact preset is needed.
    files = {key: (folder / STYLE[key]).read_bytes() for key in ("serif", "sans")}

    @lru_cache(maxsize=None)
    def get(family, size, weight):
        face = ImageFont.truetype(BytesIO(files[family]), size)
        axes = face.get_variation_axes()
        settings = []
        for axis in axes:
            name = axis["name"]
            if isinstance(name, bytes):
                name = name.decode()
            if name.lower().startswith("weight"):
                settings.append(weight)
            elif name.lower().startswith("optical"):
                settings.append(axis["maximum"])
            else:
                settings.append(axis["default"])
        face.set_variation_by_axes(settings)
        return face

    return get


def _wrap(text, face, width, limit, field):
    """Greedy wrap with balanced final lines and no splits within a word."""
    result = []
    for paragraph in text.splitlines():
        words = _WORD.findall(paragraph)
        if not words:
            raise _DoesNotFit(f"empty line in {field}")
        lines = [[]]
        for word in words:
            if face.getlength(" ".join(lines[-1] + [word])) > width:
                if not lines[-1] or face.getlength(word) > width:
                    raise _DoesNotFit(f"a word in {field} is too wide")
                lines.append([])
            lines[-1].append(word)
            if len(result) + len(lines) > limit:
                raise _DoesNotFit(f"{field} exceeds {limit} lines")
        # Avoid a lone word at the end of a label or source.
        if len(lines) > 1:
            a, b = lines[-2:]
            while len(a) > 1 and face.getlength(" ".join(a[-1:] + b)) < face.getlength(" ".join(a)):
                b.insert(0, a.pop())
        result.extend(" ".join(line) for line in lines)
    return result


class _Text:
    """A measured block. Origin is the upper left of the block's ink box."""

    def __init__(self, text, face, width, field, limit=1, *, tracking=0, figures=False):
        self.face = face
        self.features = ["tnum"] if figures else None
        self.lines = []
        self.width = self.height = 0
        if limit == 1 and text.splitlines() != [text]:
            raise _DoesNotFit(f"{field} needs a single line")
        lines = [text] if limit == 1 else _wrap(text, face, width, limit, field)
        baseline = 0
        for line in lines:
            # Only the kicker uses letter spacing. Report one box for that line.
            parts = []
            x = 0
            for token in (list(line) if tracking else [line]):
                parts.append((round(x), token))
                if tracking:
                    x += face.getlength(token) + tracking
            boxes = [face.getbbox(t, anchor="ls", features=self.features) for _, t in parts]
            left = min(dx + b[0] for (dx, _), b in zip(parts, boxes))
            right = max(dx + b[2] for (dx, _), b in zip(parts, boxes))
            top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
            if right - left > width:
                raise _DoesNotFit(f"{field} is too wide")
            baseline = -top if not self.lines else max(
                baseline + round(1.28 * face.size), self.height + 12 - top
            )
            self.lines.append((line, parts, left, baseline, (0, baseline + top, right - left, baseline + bottom)))
            self.width = max(self.width, right - left)
            self.height = baseline + bottom
        self.first_baseline = self.lines[0][3]

    def paint(self, draw, boxes, x, y, color):
        for line, parts, left, baseline, (_, t, r, b) in self.lines:
            for dx, token in parts:
                draw.text((x + dx - left, y + baseline), token, font=self.face,
                          fill=STYLE[color], anchor="ls", features=self.features)
            boxes.append({"text": line, "box": [x, y + t, x + r, y + b]})


def _bars(rows):
    """One common linear scale only for two or more plain USD row values.

    Do not interpret prose, blanks, signs or mixed units as zero. The large
    headline amount is separate and never used to scale the rows.
    """
    values = [row["value"] for row in rows if row["value"].strip()]
    if len(values) < 2 or not all(_USD.fullmatch(v) for v in values):
        return {}
    data = {v: Decimal(v[1:].replace(",", "")) for v in values}
    scale = max(data.values())
    if not scale:
        return {}
    widths = {v: round(SPAN * amount / scale) for v, amount in data.items()}
    if any(amount and widths[v] * 390 < WIDTH for v, amount in data.items()):
        return {}  # Preserve the table alone if a bar vanishes at phone width.
    return widths


def _layout(spec, font, widths, preset):
    kicker, name, sub, amount, label, body, note, source, gap = preset
    if spec.get('funding'):
        gap = max(gap, 42 if len(spec["funding"]) == 5 else 37)

    def sans(px, weight="regular"):
        return font("sans", px, STYLE[weight])

    def display(key, px, width):
        face = font("serif", px, STYLE["display_weight"])
        text = spec[key]
        advance = face.getlength(text)
        if advance > width:
            px = max(STYLE[key + "_min"], int(px * (width - 8) / advance))
            face = font("serif", px, STYLE["display_weight"])
        return _Text(text, face, width, key)

    heading = _Text(spec["kicker"].upper(), sans(kicker, "medium"), SPAN, "kicker",
                    tracking=max(3, gap // 9))
    title = display("name", name, SPAN)
    subtitle = _Text(spec["subtitle"], sans(sub), SPAN, "subtitle", 2)
    number = display("amount", amount, SPAN - INDENT)
    caption = _Text(spec["label"], sans(label, "medium"), SPAN - INDENT, "label", 2)
    principle = _Text(spec["note"], sans(note, "bold"), SPAN, "note", 3)
    basis = "before shared costs" in spec["source"]
    citations = _Text(spec["source"], sans(max(source, note), "bold") if basis else sans(source),
                      SPAN, "source", 4 if basis else 3)
    disclosure = []
    if 'funding' in spec:
        key, total, *dates, limits, link = spec['funding']
        first = _Text(key, sans(body, "medium"), SPAN - INDENT, "announcements", 3)
        disclosure = [_Text(total, sans(sub, "medium"), SPAN, "combined amount"),
                      *[_Text(text, sans(sub), SPAN, "dates and receipts", 4) for text in dates],
                      _Text(limits, sans(sub), SPAN, "restriction", 3),
                      _Text(link, sans(sub, "medium"), SPAN, "tracing", 2)]
    entries = []
    for row in spec["rows"]:
        value = row["value"]
        figure = _Text(value, sans(body, "bold"), SPAN, "row value", figures=True) if value.strip() else None
        space = SPAN - (figure.width + 76 if figure else 0)
        disclosure_row = "LD-203" in row["label"] and "allocated before shared costs" in row["label"]
        line = _Text(row["label"], sans(body), space, "row label", 3 if disclosure_row else 2)
        # The amount and the first label line share a baseline, even with accents.
        rise = figure.first_baseline - line.first_baseline if figure else 0
        height = max(line.height + max(0, rise), figure.height + max(0, -rise) if figure else 0)
        entries.append((line, figure, rise, height, widths.get(value)))

    def place(pad):
        # Lay out once before allocating pixels. Extra space on a short card
        # goes between sections and rows, never below a stranded source line.
        ops = []

        def write(block, y, color="ink", x=MARGIN):
            ops.append((block, x, y, color))
            return y + block.height

        def rect(x, y, w, h, color):
            ops.append((None, (x, y, x + w - 1, y + h - 1), color))

        def rule(y):
            rect(MARGIN, y, SPAN, HAIR, "line")
            return y + HAIR

        y = rule(write(heading, MARGIN, "muted") + gap)
        y = write(title, y + pad + gap // 2)
        top = y + 2 * pad
        y = write(number, top + gap // 3, x=MARGIN + INDENT)
        y = write(caption, y + gap, "emphasis", MARGIN + INDENT)
        if disclosure:
            y = write(first, y + gap, "ink", MARGIN + INDENT)
        y += gap // 3
        rect(MARGIN, top, STRIPE, y - top, "accent")
        y = write(subtitle, y + gap, "body") + 2 * pad
        if disclosure:
            y = rule(y - pad) + pad
            y = write(disclosure[0], y, "emphasis")
            for item in disclosure[1:-1]:
                y = write(item, y + gap, "body")
            y = write(disclosure[-1], y + gap, "ink") + pad
        for line, figure, rise, height, bar in entries:
            y = rule(y) + pad
            write(line, y + max(0, rise))
            if figure:
                write(figure, y + max(0, -rise), x=RIGHT - figure.width)
            y += height
            if bar is not None:
                y += gap // 2
                rect(MARGIN, y + 10, SPAN, 8, "line")
                if bar:
                    rect(MARGIN, y, bar, 28, "body")
                y += 28
            y += pad
        y = write(principle, rule(y) + pad, "body")
        y = write(citations, y + gap // 2, "ink" if basis else "muted")
        return y + MARGIN, ops

    height, ops = place(gap)
    if height < WIDTH:
        slots = 6 + 2 * len(entries)
        height, ops = place(gap + (WIDTH - height) // slots)
    if height > MAX_HEIGHT:
        raise _DoesNotFit("card exceeds the height limit")
    return max(WIDTH, height), ops


def render(spec, fonts: Path):
    """Render supplied strings and up to four rows. Refuse overflow, never clip."""
    def required(data, key):
        if not isinstance(data, dict) or not isinstance(data.get(key), str) or not data[key].strip():
            raise ValueError(f"expected nonblank {key} text")

    for key in ("kicker", "name", "subtitle", "amount", "label", "note", "source"):
        required(spec, key)
    rows = spec.get("rows")
    if not isinstance(rows, list) or len(rows) > 4:
        raise ValueError("expected a list of up to four rows")
    for row in rows:
        required(row, "label")
        if not isinstance(row.get("value"), str):
            raise ValueError("row value must be text or an empty string")
    expected = {"Public First Action TV buys": 5, "Defending Our Values PAC": 6}.get(spec["label"].splitlines()[0])
    if expected or 'funding' in spec:
        context = spec.get('funding')
        if (not expected or not isinstance(context, list) or len(context) != expected
                or not all(isinstance(s, str) and s.strip() for s in context)):
            raise ValueError('incomplete funding disclosure')
    font = _fonts(Path(fonts))
    widths = _bars(rows)
    for preset in STYLE["presets"]:
        try:
            height, ops = _layout(spec, font, widths, preset)
            break
        except _DoesNotFit as exc:
            reason = str(exc)
    else:
        raise ValueError(f"split the card or shorten the text ({reason})")

    image = Image.new("RGB", (WIDTH, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for block, *args in ops:
        if block is None:
            coords, color = args
            draw.rectangle(coords, fill=STYLE[color])
        else:
            block.paint(draw, boxes, *args)
    return image, boxes
