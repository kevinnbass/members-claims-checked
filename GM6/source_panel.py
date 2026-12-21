"""Mark the printed words on an unmarked crop of an original page.

panel(crop, meta) scales the crop to meta["shown_px"] wide and lays a translucent tint behind each box of
meta["marks_pt"], and a thin line under each box of meta["lines_pt"], only where the ground is plain. Tint is
multiplied, so every printed letter stays as printed. Nothing is redrawn,
retouched or replaced. Coordinates are page points from the upper left; the crop is rendered at meta["dpi"].
"""
from PIL import Image, ImageChops, ImageDraw

TINT = (244, 205, 187)          # the card's one accent, thinned


def panel(crop, meta):
    left, top, right, bottom = meta["rectangle_pt"]
    unit = meta["dpi"] / 72
    if crop.size != (round((right - left) * unit), round((bottom - top) * unit)):
        raise ValueError("crop size differs from its page rectangle")
    width = meta["shown_px"]
    scale = width / crop.width
    if not 0.2 <= scale <= 1:
        raise ValueError("the original is only scaled down, and stays legible")
    image = crop.convert("RGB").resize((width, round(crop.height * scale)), Image.LANCZOS)
    tint = Image.new("RGB", image.size, "white")
    draw = ImageDraw.Draw(tint)
    for l, t, r, b in meta["marks_pt"]:
        if not (left <= l < r <= right and top <= t < b <= bottom):
            raise ValueError("a mark lies outside the crop")
        pad = 1.2
        box = [round((v - o) * unit * scale) for v, o in
               ((max(left, l - pad), left), (max(top, t - pad), top), (min(right, r + pad), left), (min(bottom, b + pad), top))]
        draw.rectangle(box, fill=TINT)
    image = ImageChops.multiply(image, tint)
    pen = ImageDraw.Draw(image)
    for l, t, r, b in meta.get("lines_pt", []):         # an underline where the print is light on a dark ground
        box = [round((v - o) * unit * scale) for v, o in ((l, left), (t, top), (r, left), (b, top))]
        low, high = zip(*image.crop(box).getextrema())
        if not (left <= l < r <= right and top <= t < b <= bottom) or max(h - w for w, h in zip(low, high)) > 24:
            raise ValueError("an underline touches print or leaves the crop")
        pen.rectangle(box, fill=TINT)
    return image
