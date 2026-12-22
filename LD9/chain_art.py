"""Draw one person between two groups, the money of one of them, and a short list of groups with their ties, in the look of the money cards.

render(spec, crops, fonts) returns an RGB image 3000 px wide and every visible line with its [left, top, right, bottom] box.
Layout only: every string comes from the caller. The crops are the pages' own pixels, with a tint or a line laid over them as the mark.

From the top: the headline; the person; a line down to each of two frames, each with a verb, a group and a note;
under the right frame alone an arrow from the money up to it, the money, its giver and the sentence that explains it, under the left frame
that group's own words; a hairline; one row a group with its tie; the foot.
"""
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

from art import STYLE, _DoesNotFit, _Text, _fonts

WIDTH, MARGIN, TALLEST = 3000, 130, 3750
SPAN = WIDTH - 2 * MARGIN
HAIR, LINE, GAP, PAD, EDGE, TINT = 4, 8, 100, 40, "#b9b4a7", (246, 206, 186)
TEXT = ("name", "person", "left_words", "amount", "giver", "money_words", "principle", "source")
FRAME = ("verb", "group", "note", "page")


def check(spec):
    if not isinstance(spec, dict) or set(spec) != set(TEXT) | {"left", "right", "groups"} or any(not isinstance(spec[k], str) or not spec[k].strip() for k in TEXT):
        raise ValueError("expected the exact keys of a chain card")
    if any(set(spec[k]) != set(FRAME) or not all(isinstance(v, str) for v in spec[k].values()) for k in ("left", "right")):
        raise ValueError("each frame holds a verb, a group and a note")
    if not 3 <= len(spec["groups"]) <= 8 or any(set(g) != {"group", "tie", "found"} or not g["group"].strip() or not g["tie"].strip() or not isinstance(g["found"], bool) for g in spec["groups"]):
        raise ValueError("three to eight groups, each with its tie")


def marked(data, style, marks, width):
    """The page's own pixels at the width asked for: a tint under dark words, a line under light ones."""
    im = Image.open(BytesIO(data)).convert("RGB")
    under = Image.new("RGB", im.size, "white") if style == "tint" else im
    for box in marks:
        ImageDraw.Draw(under).rectangle(box, fill=TINT if style == "tint" else STYLE["accent"])
    im = ImageChops.multiply(im, under) if style == "tint" else im
    return im.resize((width, round(im.height * width / im.width)), Image.Resampling.LANCZOS)


def render(spec, crops, fonts):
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

    y = write(largest(spec["name"], "name", serif, range(196, 159, -2), 2), MARGIN, MARGIN) + 90
    person = _Text(spec["person"].upper(), sans(150, "bold"), SPAN, "person", tracking=8)
    y = write(person, (WIDTH - person.width) // 2, y) + 26
    column = (SPAN - GAP) // 2
    middle = [MARGIN + column // 2, MARGIN + column + GAP + column // 2]
    rect(WIDTH // 2 - LINE // 2, y, LINE, 40, STYLE["ink"])
    rect(middle[0] - LINE // 2, y + 40, middle[1] - middle[0] + LINE, LINE, STYLE["ink"])
    for x in middle:
        rect(x - LINE // 2, y + 40, LINE, 56, STYLE["ink"])
    top, inner, ends = y + 96, column - 2 * PAD, []
    verbs = [_Text(spec[k]["verb"], sans(84), inner, "verb") for k in ("left", "right")]
    line = max(v.first_baseline for v in verbs)

    def passage(i, x, y, width):
        """A cut from a page and the page's name under it."""
        cut = marked(*crops[i], width)
        ops.append(("paste", cut, x, y))
        return write(_Text(spec[("left", "right")[i]]["page"], sans(66), width, "page"), x, y + cut.height + 20, "muted")
    for i, key in enumerate(("left", "right")):
        f, x = spec[key], MARGIN + i * (column + GAP) + PAD
        write(verbs[i], x, top + PAD + line - verbs[i].first_baseline, "body")
        at = write(largest(f["group"], "group", lambda px: sans(px, "bold"), range(116, 91, -1), 2, inner), x, top + PAD + line + 34)
        at = write(_Text(f["note"], sans(84), inner, "note", 1), x, at + 30, "body") if f["note"] else passage(i, x, at + 36, inner)
        ends.append(at + PAD)
    low = max(ends)
    for i in (0, 1):
        ops.append(("frame", (MARGIN + i * (column + GAP), top, MARGIN + i * (column + GAP) + column - 1, low - 1)))

    right = MARGIN + column + GAP
    ops.append(("arrow", (middle[1], low + 8, low + 104), STYLE["accent"]))
    at = write(largest(spec["amount"], "amount", serif, range(300, 149, -2), 1, column), right, low + 128, "emphasis") + 36
    at = write(_Text(spec["giver"], sans(112, "bold"), column, "giver"), right, at, "emphasis") + 40
    end = write(_Text(spec["money_words"], sans(84), column, "money words", 5), right, at, "ink")
    at = write(_Text(spec["left_words"], sans(96, "medium"), column, "left words", 4), MARGIN, low + 128, "ink")
    end = max(end, passage(0, MARGIN, at + 44, column))
    y = end + 48
    rect(MARGIN, y, SPAN, HAIR, STYLE["line"])
    y += HAIR + 40
    names = [_Text(g["group"], sans(72, "bold"), SPAN // 2, "row") for g in spec["groups"]]
    x = MARGIN + max(n.width for n in names) + 56
    for g, n in zip(spec["groups"], names):
        tie = _Text(g["tie"], sans(72), MARGIN + SPAN - x, "tie", 3)
        write(n, MARGIN, y + tie.first_baseline - n.first_baseline if tie.first_baseline > n.first_baseline else y, "ink" if g["found"] else "muted")
        y = max(y + n.height, write(tie, x, y + max(0, n.first_baseline - tie.first_baseline), "ink" if g["found"] else "muted")) + 26
    y += 22
    for block, color, gap in ((_Text(spec["principle"], sans(84, "bold"), SPAN, "principle", 2), "ink", 34), (_Text(spec["source"], sans(74), SPAN, "source", 2), "muted", 0)):
        y = write(block, MARGIN, y, color) + gap
    height = y + MARGIN
    if height > TALLEST:
        raise ValueError(f"shorten the text (the card gets {height} px tall)")

    image = Image.new("RGB", (WIDTH, height), STYLE["paper"])
    draw, boxes = ImageDraw.Draw(image), []
    for op in ops:
        if op[0] == "rect":
            draw.rectangle(op[1], fill=op[2])
        elif op[0] == "frame":
            draw.rectangle(op[1], outline=EDGE, width=5)
        elif op[0] == "paste":
            _, im, x, y = op
            image.paste(im, (x, y))
            draw.rectangle((x - 2, y - 2, x + im.width + 1, y + im.height + 1), outline=EDGE, width=2)
        elif op[0] == "arrow":
            x, tip, tail = op[1]
            draw.rectangle((x - 9, tip + 40, x + 9, tail), fill=op[2])
            draw.polygon([(x - 44, tip + 56), (x, tip), (x + 44, tip + 56)], fill=op[2])
        else:
            _, block, x, y, color = op
            block.paint(draw, boxes, x, y, color)
    return image, boxes
