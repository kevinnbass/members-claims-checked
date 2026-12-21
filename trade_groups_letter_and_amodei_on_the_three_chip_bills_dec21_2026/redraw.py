#!/usr/bin/env python3
"""Draw card C1 (two cards) again from ROWS.tsv, CARD_TEXT.json, the crops and the fonts.

Card 1 / 2 (CARD.png): the letter, with the five signers set as rows and an enlarged marked crop of its ask.
Card 2 / 2 (CARD_2.png): the two sides, dated rows.
Usage: python3 -IB redraw.py --out NEW_DIRECTORY   (writes CARD.png and CARD_2.png there)
       add --check to compare both with the saved pictures in this folder byte for byte.
Needs Python 3 with Pillow (RAQM layout) and the fonts in fonts/.
The crops in crops/ are cut from the saved letter PDF by make_crops.py."""
import argparse, csv, hashlib, io, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
# ---- the look (LOOK.md section 2): one table
PAPER = '#faf9f5'; INK = '#141413'; INK2 = '#4a4843'; MUTED = '#77736a'
LINE = '#e1dcd0'; PANEL = '#eeebe2'; ACC = '#c96442'; ACC_T = '#9a3e20'; SLATE = '#4a4843'
LH = 92
W = 3000; M = 135; CW = W - 2 * M
MAX_H = 3750


def font(name, size, weight, opsz=None):
    f = ImageFont.truetype(str(HERE / 'fonts' / name), size, layout_engine=ImageFont.Layout.RAQM)
    vals = []
    for a in f.get_variation_axes():
        n = a['name'] if isinstance(a['name'], str) else a['name'].decode()
        vals.append(weight if n.lower().startswith('weight') else max(a['minimum'], min(a['maximum'], opsz or size / 3)))
    f.set_variation_by_axes(vals)
    return f


def wrap(d, text, f, width):
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fonts():
    return dict(kick=font('inter.woff2', 70, 600), head=font('newsreader.woff2', 128, 650, 72),
                num=font('newsreader.woff2', 250, 650, 72), body=font('inter.woff2', 76, 400),
                bodyb=font('inter.woff2', 76, 600), date=font('inter.woff2', 70, 700),
                small=font('inter.woff2', 70, 400), smallb=font('inter.woff2', 72, 600),
                signer=font('inter.woff2', 84, 600))


def top(d, F, T):
    y = 120
    d.text((M, y), T['kicker'], font=F['kick'], fill=MUTED)
    d.text((W - M - d.textlength(T['of'], font=F['kick']), y), T['of'], font=F['kick'], fill=MUTED)
    y += 100
    d.rectangle([M, y, W - M, y + 3], fill=LINE)
    y += 60
    for ln in wrap(d, T['headline'], F['head'], CW):
        d.text((M, y), ln, font=F['head'], fill=INK)
        y += 134
    y += 30
    d.rectangle([M, y, W - M, y + 3], fill=LINE)
    return y + 50


def foot(d, F, T, y):
    d.rectangle([M, y, W - M, y + 3], fill=LINE)
    y += 45
    for ln in wrap(d, T['foot_bold'], F['smallb'], CW):
        d.text((M, y), ln, font=F['smallb'], fill=INK); y += 90
    for ln in wrap(d, T['foot_sources'], F['small'], CW):
        d.text((M, y), ln, font=F['small'], fill=MUTED); y += 88
    return y + 60


def count_row(d, F, n, label, accent, y, extra=()):
    d.text((M + 50, y - 20), n, font=F['num'], fill=INK)
    ly = y + 30
    for ln in wrap(d, label, F['body'], CW - 290):
        d.text((M + 290, ly), ln, font=F['body'], fill=INK if accent else INK2); ly += LH
    for t in extra:
        for ln in wrap(d, t, F['body'], CW - 290):
            d.text((M + 290, ly), ln, font=F['body'], fill=INK2); ly += LH
    d.rectangle([M, y + 40, M + 14, max(y + 240, ly - 20)], fill=ACC if accent else SLATE)
    return max(y + 270, ly + 30)


def finish(img, H):
    if H > MAX_H:
        raise SystemExit(f'card too tall: {H} > {MAX_H}')
    img = img.crop((0, 0, W, max(H, W)))
    buf = io.BytesIO(); img.save(buf, format='PNG', optimize=False)
    return buf.getvalue()


def card1(rows, T, F):
    img = Image.new('RGB', (W, 6000), PAPER); d = ImageDraw.Draw(img)
    y = top(d, F, T)
    c = T['count']
    y = count_row(d, F, c['n'], c['label'], True, y)
    d.text((M + 290, y - 10), T['signers_label'], font=F['small'], fill=MUTED)
    y += 90
    for r in [r for r in rows if r['place'] == 'signer']:
        d.rectangle([M + 290, y + 34, M + 312, y + 56], fill=ACC)
        d.text((M + 350, y), r['lead'], font=F['signer'], fill=INK)
        y += 112
    y += 30
    d.rectangle([M, y, W - M, y + 3], fill=LINE)
    y += 55
    r = [r for r in rows if r['place'] == 'row'][0]
    d.text((M, y + 6), r['date'], font=F['date'], fill=ACC_T)
    d.text((M + 560, y), r['lead'], font=F['body'], fill=INK2)
    y += LH + 30
    strips = [Image.open(HERE / p).convert('RGB') for p in r['crop'].split(';')]
    pad, gap = 40, 14
    s = min(1.0, (CW - 2 * pad) / max(i.width for i in strips))
    strips = [i.resize((round(i.width * s), round(i.height * s)), Image.LANCZOS) for i in strips]
    h = sum(i.height for i in strips) + gap * (len(strips) - 1)
    d.rectangle([M, y, W - M, y + h + 2 * pad], fill=PANEL)
    yy = y + pad
    for i in strips:
        img.paste(i, (M + pad, yy)); yy += i.height + gap
    y += h + 2 * pad + 30
    for ln in wrap(d, r['crop_label'], F['small'], CW):
        d.text((M, y), ln, font=F['small'], fill=MUTED); y += 88
    y += 30
    return finish(img, foot(d, F, T, y))


def card2(rows, T, F):
    img = Image.new('RGB', (W, 6000), PAPER); d = ImageDraw.Draw(img)
    y = top(d, F, T)
    sub = [r['lead'] for r in rows if r['place'] == 'count']
    for k, c in enumerate(T['count']):
        y = count_row(d, F, c['n'], c['label'], c['accent'], y, sub if k == len(T['count']) - 1 else ())
    d.rectangle([M, y, W - M, y + 3], fill=LINE)
    y += 55
    tx = M + 560; TW = W - M - tx
    rr = [r for r in rows if r['place'] == 'row']
    sen = [r for r in rows if r['place'] == 'senate']
    for i, r in enumerate(rr):
        d.text((M, y + 6), r['date'], font=F['date'], fill=ACC_T)
        for ln in wrap(d, r['lead'], F['body'], TW):
            d.text((tx, y), ln, font=F['body'], fill=INK2 if r['quote'] else INK); y += LH
        for ln in wrap(d, r['quote'], F['bodyb'], TW) if r['quote'] else []:
            d.text((tx, y), ln, font=F['bodyb'], fill=INK); y += LH
        y += 25
        if i < len(rr) - 1:
            d.rectangle([M, y, W - M, y + 3], fill=LINE); y += 45
    # D16: one separate dated row at the foot of the rows, set apart from the letter on its own panel
    for r in sen:
        y += 20
        lines = wrap(d, r['lead'], F['body'], TW - 40)
        h = 40 + LH * len(lines) + 30
        d.rectangle([M, y, W - M, y + h], fill=PANEL)
        d.text((M + 40, y + 46), r['date'], font=F['date'], fill=ACC_T)
        yy = y + 40
        for ln in lines:
            d.text((tx, yy), ln, font=F['body'], fill=INK); yy += LH
        y += h + 25
    y += 20
    return finish(img, foot(d, F, T, y))


def build():
    rows = list(csv.DictReader(open(HERE / 'ROWS.tsv', newline=''), delimiter='\t'))
    T = json.loads((HERE / 'CARD_TEXT.json').read_text())
    F = fonts()
    return {'CARD.png': card1([r for r in rows if r['card'] == '1'], T['card1'], F),
            'CARD_2.png': card2([r for r in rows if r['card'] == '2'], T['card2'], F)}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=Path, required=True)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    ok = True
    for name, png in build().items():
        (a.out / name).write_bytes(png)
        h = hashlib.sha256(png).hexdigest()
        print(name, Image.open(io.BytesIO(png)).size, h)
        if a.check:
            same = (HERE / name).exists() and (HERE / name).read_bytes() == png
            print(name, 'matches saved' if same else 'DIFFERS from saved'); ok &= same
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
