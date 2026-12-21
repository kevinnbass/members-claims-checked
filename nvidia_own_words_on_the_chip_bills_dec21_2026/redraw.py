#!/usr/bin/env python3
"""Draw CARD.png again from ROWS.tsv, the two crops in crops/ and the fonts in fonts/.

python3 -IB redraw.py --out NEW_DIRECTORY   (writes NEW_DIRECTORY/CARD.png, refuses an existing directory)
python3 -IB redraw.py --check               (redraws in memory and compares with CARD.png byte for byte)
"""
import argparse
import csv
import hashlib
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = 3000
M = 135                      # side margin, 4.5 percent of the width
PAPER = '#faf9f5'; INK = '#141413'; SEC = '#4a4843'; MUTED = '#77736a'
HAIR = '#e1dcd0'; PANEL = '#eeebe2'; ACCENT = '#c96442'; ACCENT_T = '#9a3e20'
HILITE = (201, 100, 66, 70)  # translucent accent over the key words of the crop


def font(name, size, weight, opsz=None):
    f = ImageFont.truetype(str(HERE / 'fonts' / (name + '.woff2')), size)
    if name == 'inter':
        f.set_variation_by_axes([min(32, opsz or 32), weight])
    else:
        f.set_variation_by_axes([weight, min(72, opsz or 72)])
    return f


def wrap(draw, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, text, f, width, fill, lh):
    for line in wrap(draw, text, f, width):
        draw.text((x, y), line, font=f, fill=fill)
        y += lh
    return y


def load_rows():
    with open(HERE / 'ROWS.tsv', newline='') as fh:
        return list(csv.DictReader(fh, delimiter='\t', quoting=csv.QUOTE_NONE))


def draw_card():
    rows = load_rows()
    multi = ('panel', 'excerpt', 'crop')
    one = {r['role']: r for r in rows if r['role'] not in multi}
    panel = [r for r in rows if r['role'] == 'panel']
    excerpts = [r for r in rows if r['role'] == 'excerpt']
    crops = [r for r in rows if r['role'] == 'crop']
    img = Image.new('RGB', (W, 6000), PAPER)
    d = ImageDraw.Draw(img, 'RGBA')
    tw = W - 2 * M

    kick = font('inter', 66, 600)
    y = 100
    d.text((M, y), one['kicker']['text'], font=kick, fill=MUTED)
    y += 105
    d.line((M, y, W - M, y), fill=HAIR, width=4)
    y += 60

    head = font('newsreader', 140, 650)
    y = block(d, M, y, one['headline']['text'], head, tw, INK, 148) + 40

    # count panel: one row a bill, a mark for help (accent) or risk (secondary ink)
    d.line((M, y, W - M, y), fill=HAIR, width=4)
    y += 45
    ph = font('inter', 70, 600)
    d.text((M, y), one['panel_head']['text'].upper(), font=ph, fill=MUTED)
    cnt = one['count']
    big = font('newsreader', 210, 700)
    cw = d.textlength(cnt['text'], font=big)
    y += 100
    left_w = tw - 720
    lab = font('inter', 84, 700)
    q = font('inter', 70, 400)
    tag = font('inter', 70, 700)
    top_panel = y
    for r in panel:
        help_ = r['value'] == 'help'
        colour = ACCENT if help_ else SEC
        d.rectangle((M, y + 12, M + 24, y + 96), fill=colour)
        d.text((M + 60, y), r['label'], font=lab, fill=INK)
        word = 'A POSSIBLE HELP' if help_ else 'A RISK'
        lw = d.textlength(r['label'], font=lab)
        d.text((M + 60 + lw + 40, y + 12), word, font=tag, fill=ACCENT_T if help_ else SEC)
        y = block(d, M + 60, y + 96, r['text'], q, left_w - 60, SEC, 84) + 14
    # the count, at the right of the panel
    cx = W - M - 640
    d.line((cx - 40, top_panel, cx - 40, y - 30), fill=HAIR, width=4)
    d.text((cx + (640 - cw) / 2, top_panel + 60), cnt['text'], font=big, fill=ACCENT_T)
    cl = font('inter', 74, 600)
    yy = top_panel + 320
    for line in wrap(d, cnt['value'], cl, 600):
        lw = d.textlength(line, font=cl)
        d.text((cx + (640 - lw) / 2, yy), line, font=cl, fill=INK)
        yy += 96
    y += 10

    # Huang: question line, marked crop of the transcript page, label
    d.line((M, y, W - M, y), fill=HAIR, width=4)
    y += 40
    qh = font('inter', 80, 600)
    y = block(d, M, y, one['quote_head']['text'], qh, tw, INK, 98) + 24
    # the large typeset excerpts of Huang's two points (each word read again at the transcript)
    exf = font('newsreader', 100, 600)
    for ex in excerpts:
        ex_lines = wrap(d, ex['text'], exf, tw - 60)
        d.rectangle((M, y + 14, M + 18, y + len(ex_lines) * 108 - 10), fill=ACCENT)
        y = block(d, M + 60, y, ex['text'], exf, tw - 60, INK, 108) + 18
    y += 4
    # the marked crops of the transcript page, one panel, one scale
    pad, gap = 30, 16
    ims = [Image.open(HERE / cr['text']).convert('RGB') for cr in crops]
    scale = (tw - 2 * pad) / max(i.width for i in ims)
    done = []
    for cr, crop in zip(crops, ims):
        marked = Image.new('RGBA', crop.size, (0, 0, 0, 0))
        md = ImageDraw.Draw(marked)
        for box in cr['value'].split(';'):
            x0, y0, x1, y1 = (int(v) for v in box.split(','))
            md.rectangle((x0, y0, x1, y1), fill=HILITE)
        crop = Image.alpha_composite(crop.convert('RGBA'), marked).convert('RGB')
        done.append(crop.resize((round(crop.width * scale), round(crop.height * scale)), Image.LANCZOS))
    h = sum(i.height for i in done) + gap * (len(done) - 1)
    d.rectangle((M, y, W - M, y + h + 2 * pad), fill=PANEL)
    yy = y + pad
    for crop in done:
        img.paste(crop, (M + pad, yy))
        d.rectangle((M + pad - 2, yy - 2, M + pad + crop.width + 1, yy + crop.height + 1), outline=HAIR, width=3)
        yy += crop.height + gap
    y += h + 2 * pad + 25
    small = font('inter', 66, 400)
    y = block(d, M, y, one['crop_label']['text'], small, tw, MUTED, 86) + (20 if 'senate' in one else 35)

    # D16: one separate dated row at the foot of the rows, set apart on its own panel
    if 'senate' in one:
        sr = one['senate']
        df = font('inter', 70, 700); sf = font('inter', 76, 400)
        tx = M + 40 + d.textlength(sr['label'], font=df) + 50
        lines = wrap(d, sr['text'], sf, W - M - 40 - tx)
        h = 20 + 92 * len(lines) + 20
        d.rectangle((M, y, W - M, y + h), fill=PANEL)
        d.text((M + 40, y + 26), sr['label'], font=df, fill=ACCENT_T)
        block(d, tx, y + 20, sr['text'], sf, W - M - 40 - tx, INK, 92)
        y += h + 25

    # foot
    d.line((M, y, W - M, y), fill=HAIR, width=4)
    y += 45
    y = block(d, M, y, one['foot_bold']['text'], font('inter', 70, 700), tw, SEC, 90) + 15
    y = block(d, M, y, one['foot']['text'], small, tw, MUTED, 90) + (45 if 'senate' in one else 70)
    if y > 3750:
        raise SystemExit('card too tall: %d' % y)
    img = img.crop((0, 0, W, max(y, W)))
    buf = io.BytesIO()
    img.save(buf, format='PNG', optimize=False)
    return buf.getvalue()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path)
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    png = draw_card()
    print('CARD.png', hashlib.sha256(png).hexdigest())
    if a.check:
        same = (HERE / 'CARD.png').read_bytes() == png
        print('matches saved CARD.png' if same else 'DIFFERS from saved CARD.png')
        sys.exit(0 if same else 1)
    if a.out:
        a.out.mkdir(parents=True, exist_ok=False)
        (a.out / 'CARD.png').write_bytes(png)


if __name__ == '__main__':
    main()
