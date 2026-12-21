"""Station label panel: the order through the estimate on the left, a zoom of the label on the right.

panel(crop, fonts, heading, caption) -> RGB image, exactly 2658 x 650.

`crop` is a region of a real rendered order page: points x82..230, y68..158
(origin top left), rendered by pdftoppm at 1440 dpi (20 px per point), so it must
be exactly 2960 x 1800. Nothing in it is redrawn, retouched or replaced: the left panel ends after the Estimate row and the right isolates the label. Marks (the underline under the printed label and the outline of the zoomed
region) are drawn so that no dark source pixel is covered: after drawing, every
pixel that was ink in the scaled source is put back. The heading and caption sit outside the crop on the paper.
"""

from pathlib import Path
from PIL import Image, ImageDraw
import art

STYLE = art.STYLE

WIDTH, HEIGHT = 2658, 650
PX_PER_PT = 20                      # 1440 dpi / 72
CROP_PT = (82, 68, 230, 158)        # absolute page points of the supplied crop
CROP_SIZE = (2960, 1800)
LABEL_PT = (171, 116, 205, 126)     # printed product label, absolute page points
ZOOM_PT = (166, 114, 210, 127)      # zoomed source region, absolute page points
PAD, GAP = 24, 36
INK_LEVEL = 170                     # luminance below this counts as a glyph pixel


def _px(box_pt, scale):
    """Absolute page points -> pixels in the crop scaled by `scale`."""
    ox, oy = CROP_PT[:2]
    l, t, r, b = box_pt
    return tuple(round(v * PX_PER_PT * scale) for v in (l - ox, t - oy, r - ox, b - oy))


def _keep_glyphs(marked, source):
    """Put back every source pixel that is ink, so a mark never covers a glyph."""
    ink = source.convert("L").point(lambda v: 255 if v < INK_LEVEL else 0)
    marked.paste(source, (0, 0), ink)
    return marked


def _mark(image, label_box, outline_box=None):
    marked = image.copy()
    draw = ImageDraw.Draw(marked)
    accent = STYLE["accent"]
    l, t, r, b = label_box
    # The printed letters end at y=124.25 pt. The station rule begins at 127.25.
    h = max(3, round((b - t) * 0.12))
    y = b - round((b - t) * 0.09)
    if y + h > image.height:
        raise ValueError("no room below the label for the underline")
    draw.rectangle((l, y, r - 1, y + h - 1), fill=accent)
    if outline_box:
        w = max(3, round(image.width / 330))
        draw.rectangle(outline_box, outline=accent, width=w)
    return _keep_glyphs(marked, image)


def _block(font, text, field, width, sizes, weight, limit):
    for size in sizes:
        try:
            return art._Text(text, font("sans", size, STYLE[weight]), width, field, limit)
        except art._DoesNotFit:
            continue
    raise ValueError(f"{field} does not fit; shorten it")


def panel(crop: Image.Image, fonts: Path, heading: str, caption: str) -> Image.Image:
    if not isinstance(crop, Image.Image) or crop.size != CROP_SIZE:
        raise ValueError(f"crop must be a {CROP_SIZE[0]}x{CROP_SIZE[1]} image")
    for name, text in (("heading", heading), ("caption", caption)):
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"expected nonblank {name}")
    source = crop.convert("RGB")
    font = art._fonts(Path(fonts))
    out = Image.new("RGB", (WIDTH, HEIGHT), STYLE["paper"])
    draw = ImageDraw.Draw(out)

    # End at the rule below Estimate. The original crop extends into part of the next row.
    lh = HEIGHT - 2 * PAD
    context = source.crop((0, 0, CROP_SIZE[0], (145 - CROP_PT[1]) * PX_PER_PT))
    scale = lh / context.height
    lw = round(CROP_SIZE[0] * scale)
    left = context.resize((lw, lh), Image.LANCZOS)
    left = _mark(left, _px(LABEL_PT, scale), _px(ZOOM_PT, scale))
    out.paste(left, (PAD, PAD))
    draw.rectangle((PAD - 2, PAD - 2, PAD + lw + 1, PAD + lh + 1), outline=STYLE["line"], width=2)

    # Right column: heading, accent rule, zoom, caption.
    x0 = PAD + lw + 2 * GAP
    span = WIDTH - PAD - x0
    head = _block(font, heading, "heading", span, (84, 80, 76, 72), "bold", 1)
    cap = _block(font, caption, "caption", span, (74, 72, 70), "medium", 2)
    rule_h = 8
    y = PAD
    head.paint(draw, [], x0, y, "ink")
    y += head.height + 18
    draw.rectangle((x0, y, x0 + span - 1, y + rule_h - 1), fill=STYLE["accent"])
    y += rule_h + 20
    cap_top = HEIGHT - PAD - cap.height
    zh_max = cap_top - 20 - y
    zl, zt, zr, zb = _px(ZOOM_PT, 1)
    region = source.crop((zl, zt, zr, zb))
    zscale = min(span / region.width, zh_max / region.height)
    if zh_max <= 0 or zscale < 0.5:
        raise ValueError("no room for a legible zoom; shorten heading or caption")
    zw, zh = round(region.width * zscale), round(region.height * zscale)
    zoom = region.resize((zw, zh), Image.LANCZOS)
    ll, lt, lr, lb = (round((a - b) * PX_PER_PT * zscale) for a, b in zip(
        LABEL_PT, (ZOOM_PT[0], ZOOM_PT[1], ZOOM_PT[0], ZOOM_PT[1])))
    zoom = _mark(zoom, (ll, lt, lr, lb))
    out.paste(zoom, (x0, y))
    draw.rectangle((x0 - 2, y - 2, x0 + zw + 1, y + zh + 1), outline=STYLE["line"], width=2)
    cap.paint(draw, [], x0, cap_top, "body")
    return out
