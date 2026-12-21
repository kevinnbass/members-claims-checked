"""Draw card C3 again from ROWS.tsv (every text on the card, by key) and COMMITTEES.tsv (the seven committees' list).

python3 -IB redraw.py --out NEW_DIRECTORY   (writes CARD.png and the 390 and 430 px views; refuses an existing directory)
python3 -IB redraw.py --check               (redraws in memory and compares with CARD.png byte for byte)
Needs Python 3 with Pillow (RAQM layout) and the fonts in fonts/.
The sum of COMMITTEES.tsv must round to $30,384,053, or the script stops.
"""
import argparse, csv, hashlib, io, pathlib, sys
from decimal import Decimal, ROUND_HALF_UP
from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
W, H = 3000, 3750
M = 140
PAPER, INK, SEC, MUTED, LINE, SOFT, ACC, ACCT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20'


def font(name, size, weight, opsz=None):
    f = ImageFont.truetype(str(HERE / 'fonts' / name), size)
    axes = [a['name'] for a in f.get_variation_axes()]
    vals = []
    for a in axes:
        if a in (b'Weight', 'Weight'):
            vals.append(weight)
        else:
            vals.append(opsz if opsz else (72 if 'newsreader' in name else 32))
    f.set_variation_by_axes(vals)
    return f


def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def usd(x):
    return '${:,}'.format(int(Decimal(x).quantize(Decimal('1'), rounding=ROUND_HALF_UP)))


def draw():
    rows = list(csv.DictReader(open(HERE / 'ROWS.tsv', encoding='utf-8'), delimiter='\t'))
    cms = list(csv.DictReader(open(HERE / 'COMMITTEES.tsv', encoding='utf-8'), delimiter='\t'))
    total = sum(Decimal(c['from_public_first_action_usd']) for c in cms)
    assert usd(total) == '$30,384,053' and len(cms) == 7, usd(total)
    R = {r['key']: r['text'] for r in rows}

    im = Image.new('RGB', (W, 6000), PAPER)
    d = ImageDraw.Draw(im)
    kick = font('inter.woff2', 70, 600)
    head = font('newsreader.woff2', 132, 640)
    body = font('inter.woff2', 80, 400)
    bodyb = font('inter.woff2', 84, 700)
    small = font('inter.woff2', 72, 400)
    smallb = font('inter.woff2', 72, 600)
    big = font('newsreader.woff2', 230, 640)
    quote = font('newsreader.woff2', 92, 500)
    TW = W - 2 * M

    def para(text, f, fill, lh, x=M, width=TW):
        nonlocal y
        for ln in wrap(d, text, f, width):
            d.text((x, y), ln, font=f, fill=fill)
            y += lh

    y = 100
    d.text((M, y), R['kicker'], font=kick, fill=MUTED)
    y += 115
    d.line((M, y, W - M, y), fill=LINE, width=4)
    y += 70
    para(R['title'], head, INK, 142)
    y += 40
    # the amount, and directly under it the dated line (R-443)
    d.text((M, y), R['amount'], font=big, fill=INK)
    tx = M + d.textlength(R['amount'], font=big) + 50
    yy = y + 70
    for ln in wrap(d, R['amount_label'], smallb, W - M - tx):
        d.text((tx, yy), ln, font=smallb, fill=INK); yy += 90
    y += 270
    para(R['line'], bodyb, INK, 104)
    y += 40
    # Anthropic's July statement, set as a quotation
    para(R['july_lead'], small, SEC, 90)
    y += 10
    q0 = y
    para(R['july_quote'], quote, INK, 112, x=M + 60, width=TW - 60)
    d.rectangle((M, q0 + 14, M + 18, y - 20), fill=ACC)
    y += 40
    d.line((M, y, W - M, y), fill=LINE, width=4)
    y += 45
    # separately: what the seven committees report, as their own list
    para(R['list_head'], smallb, MUTED, 90)
    y += 20
    for c in cms:
        v = usd(c['from_public_first_action_usd'])
        d.text((M + 520 - d.textlength(v, font=bodyb), y), v, font=bodyb, fill=INK)
        d.text((M + 580, y + 4), c['committee'], font=body, fill=SEC)
        y += 104
    y += 10
    para(R['list_foot'], small, MUTED, 90)
    y += 30
    d.line((M, y, W - M, y), fill=LINE, width=4)
    y += 50
    para(R['foot_bold'], smallb, INK, 92)
    y += 10
    para(R['foot_sources'], small, MUTED, 90)
    y += 70
    if y > 3750:
        raise SystemExit('card too tall: %d' % y)
    im = im.crop((0, 0, W, max(y, W)))
    buf = io.BytesIO()
    im.save(buf, format='PNG', optimize=False)
    return buf.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out', type=pathlib.Path)
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    png = draw()
    print('CARD.png', Image.open(io.BytesIO(png)).size, hashlib.sha256(png).hexdigest())
    if a.out:
        a.out.mkdir(parents=True, exist_ok=False)
        (a.out / 'CARD.png').write_bytes(png)
        im = Image.open(io.BytesIO(png))
        for w in (390, 430):
            im.resize((w, round(im.height * w / W)), Image.LANCZOS).save(a.out / f'CARD_{w}px.png')
    if a.check:
        same = (HERE / 'CARD.png').read_bytes() == png
        print('matches saved CARD.png' if same else 'DIFFERS from saved CARD.png')
        sys.exit(0 if same else 1)


if __name__ == '__main__':
    main()
