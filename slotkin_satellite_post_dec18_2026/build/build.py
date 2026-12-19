#!/usr/bin/env python3
"""build.py: draws ONE card on the Nvidia chips of Sen. Elissa Slotkin's post of Dec. 18, 2026, set on a dated line.

  python3 -I build/build.py        (run build/pdf_words.py and build/render_8k.py SCRATCH first if record/page_images is empty)

Reads record/pages (the saved pages; news articles as excerpt files, <stem>__excerpts.txt), record/page_images (the paper's page 16 at 300 dpi with its text-layer word boxes; the
saved Form 8-K drawn by a browser with the boxes of the quoted words) and build/fonts. Writes cards/card.png, cards/card.html,
elements.tsv, crops.tsv, quotations.tsv, layout.tsv. A quotation not found letter for letter in its saved page (curly marks set
straight, runs of spaces made one) stops the build (exit 2); a string under 70 px, a colour outside the table, a card over
3750 px or a mark outside its crop stops it too (exit 3)."""
import csv, html, json, os, re, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont

# ============ THE ONE TABLE: colours and type sizes (the figure look of Dec. 18, 2026) ============
PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT = '#faf9f5', '#141413', '#4a4843', '#77736a', '#e1dcd0', '#eeebe2', '#c96442', '#9a3e20'
SHEET, TINT = '#ffffff', '#f3d9cf'      # the pages' own white; the accent laid thinly over the marked words (multiplied: letters stay black)
PALETTE = (PAPER, INK, SECOND, MUTED, HAIR, PANEL, ACCENT, ACCENT_TEXT, SHEET, TINT)
SIZE = {'kicker': 70, 'headline': 104, 'quote': 76, 'body': 70, 'small': 70}
FONTS = {'inter': 'inter.woff2', 'newsreader': 'newsreader.woff2'}
WEIGHTS = {'r': ('inter', 400), 'b': ('inter', 600), 'x': ('inter', 700), 'h': ('newsreader', 650)}
W, MAXH, MARGIN, SMALLEST = 3000, 3750, 135, 70
DPI = 300 / 72                          # points of the paper's page to pixels of its 300 dpi picture
# ==================================================================================================
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
KICK = "SENATOR SLOTKIN'S POST OF DEC. 18, 2026 · THE CHIPS, BY DATE"
FOOT = ('Sources: Chang Guang Satellite Technology, arXiv 2507.00356 (July 1, 2025); NVIDIA Corporation, Form 8-K (Oct. 24, 2023); '
        "Nvidia's statement in The Register (Nov. 8, 2022); Federal Register 2022-21658; Financial Times (Apr. 15, 2026); CNBC (Dec. 3, 2026).")

class Refused(Exception): pass
class CannotDraw(Exception): pass

def norm(t):
    for a, b in (('‘', "'"), ('’', "'"), ('“', '"'), ('”', '"'), (' ', ' ')):
        t = t.replace(a, b)
    return re.sub(r'\s+', ' ', t).strip()

def page(name): return os.path.join(ROOT, 'record/pages', name)
SRC = {
 'post': ('Sen. Elissa Slotkin on X, Dec. 18, 2026', 'fx_status_2133985896714145996.json',
          norm(json.load(open(page('fx_status_2133985896714145996.json'), encoding='utf-8'))['status']['text'])),
 'paper': ('Chang Guang Satellite Technology, CGEarthEye, arXiv 2507.00356 (text layer of the PDF)', 'arxiv_2507.00356_pdftotext.txt', None),
 '8k': ('NVIDIA Corporation, Form 8-K, Oct. 24, 2023', 'sec_nvda_8k_20231023__heldcopy_ms-gf-origin-135.txt', None),
 'register': ('The Register, Nov. 8, 2022 (Nvidia spokesperson)', 'theregister_20221108_chipmakers_alter_products_china_ban__excerpts.txt', None),
 'ft': ('Financial Times, Apr. 15, 2026, as reprinted by The Irish Times', 'irishtimes_20260415__excerpts.txt', None),
}
for k, (lab, fn, txt) in list(SRC.items()):
    if txt is None: SRC[k] = (lab, fn, norm(open(page(fn), encoding='utf-8').read()))

Q = {
 'post': ("We're seeing these chips used in Chinese satellites to target Americans in Iran. This is what happens when the President "
          "of the United States decides to enrich himself instead of protecting our country.", 'post'),
 'register': ("The A800 meets the US government's clear test for reduced export control", 'register'),
 'k8a': ('the United States Government informed NVIDIA', '8k'),
 'k8b': ("effective immediately, impacting shipments of the Company's A100, A800, H100, H800, and L40S products", '8k'),
 'ft': ('agreed to pay about Rmb250mn ($36.6mn) to acquire control over the satellite system', 'ft'),
 'paper': ('The experiment was conducted over 150 days using 16 NVIDIA A800 GPUs (80GB)', 'paper'),
 'gpu': ('GPU: 16× NVIDIA A800 GPU / 80GB VRAM', 'paper'),
}

def locate(key):
    q, s = Q[key]; t = SRC[s][2]; i = t.find(q)
    if i < 0: raise Refused(f'not in {SRC[s][1]} letter for letter: {q!r}')
    if t.find(q, i + 1) >= 0: raise Refused(f'stands more than once in {SRC[s][1]}: {q!r}')
    return i, i + len(q)

_fc = {}
def F(k, s):
    if (k, s) not in _fc:
        fam, wt = WEIGHTS[k]
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', FONTS[fam]), s)
        f.set_variation_by_axes([32, wt] if fam == 'inter' else [wt, 72])
        _fc[(k, s)] = f
    return _fc[(k, s)]

# ---------- the pages: word boxes of the paper (points), mark boxes of the drawn 8-K (pixels) ----------
def rd(p): return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
WORDS = rd(os.path.join(ROOT, 'record/page_images/cgeartheye_pdf_p10_words.tsv'))
K8MARKS = [tuple(int(r[k]) for k in ('x0', 'y0', 'x1', 'y1')) for r in rd(os.path.join(ROOT, 'record/page_images/nvidia_8k_marks.tsv'))]

def pdf_mark(key):
    """Pixel boxes (one a printed line) of the words of a quotation on the paper's page, from the text layer."""
    want = Q[key][0].split(); ws = [w['word'] for w in WORDS]
    for i in range(len(ws) - len(want) + 1):
        if all(ws[i + j] == want[j] or (j == len(want) - 1 and ws[i + j].rstrip(',.') == want[j]) for j in range(len(want))):
            got = WORDS[i:i + len(want)]; lines = {}
            for w in got: lines.setdefault(round(float(w['y0'])), []).append(w)
            return [(round(min(float(w['x0']) for w in l) * DPI) - 6, round(min(float(w['y0']) for w in l) * DPI) - 4,
                     round(max(float(w['x1']) for w in l) * DPI) + 6, round(max(float(w['y1']) for w in l) * DPI) + 4) for l in lines.values()]
    raise Refused('the words are not on the paper\'s page 16: ' + Q[key][0])

# crop id: (picture, box in pixels, marks, label)
P10, K8 = 'record/page_images/cgeartheye_pdf_p10-10.png', 'record/page_images/nvidia_8k_20231023_rendered.png'
CROPS = {
 'paper_sentence': (P10, (round(52 * DPI), round(74 * DPI), round(454 * DPI), round(93 * DPI)), lambda: pdf_mark('paper'), ['paper']),
 'paper_table': (P10, (round(250 * DPI), round(158.6 * DPI), round(443 * DPI), round(206.2 * DPI)), lambda: pdf_mark('gpu'), ['gpu']),
 'k8_line1': (K8, (20, 6985, 2710, 7066), lambda: [K8MARKS[0]], ['k8a']),
 'k8_lines7_8': (K8, (20, 7475, 2710, 7637), lambda: K8MARKS[1:], ['k8b']),
}

class Card:
    def __init__(self):
        self.im = Image.new('RGB', (W, MAXH + 1500), PAPER); self.dr = ImageDraw.Draw(self.im)
        self.el, self.lay, self.svg, self.crop_rows = [], [], [], []
    def string(self, x, y, t, k, s, col):
        if s < SMALLEST: raise CannotDraw(f'a string under {SMALLEST} px: {t!r}')
        if col not in PALETTE: raise CannotDraw(f'a colour outside the table: {col}')
        xy = (round(x), round(y + s * 0.95)); self.dr.text(xy, t, font=F(k, s), fill=col, anchor='ls')
        bb = self.dr.textbbox(xy, t, font=F(k, s), anchor='ls')
        if bb[0] < 0 or bb[2] > W - 60: raise CannotDraw(f'text runs off the card: {t!r}')
        fam, wt = WEIGHTS[k]
        self.svg.append(f'<text x="{xy[0]}" y="{xy[1]}" font-family="{fam}" font-weight="{wt}" font-size="{s}" fill="{col}" '
                        f'textLength="{F(k, s).getlength(t):.1f}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{html.escape(t, quote=False)}</text>')
        return bb
    def text(self, x, y, runs, width, lh=1.2):
        """runs: (text, font, size, colour, kind, key of Q or ''). Returns the new y."""
        words = []
        for ri, r in enumerate(runs):
            for m in re.finditer(r'(\S+)(\s*)', r[0]): words.append([m.group(1), bool(m.group(2)), ri])
            if r[0][:1] == ' ' and ri:
                for w in reversed(words):
                    if w[2] < ri: w[1] = True; break
        lines, cur, cw = [], [], 0
        for w in words:
            f = F(runs[w[2]][1], runs[w[2]][2]); wl = f.getlength(w[0])
            if cur and cw + wl > width: lines.append(cur); cur, cw = [], 0
            cur.append(w); cw += wl + (f.getlength(' ') if w[1] else 0)
        if cur: lines.append(cur)
        boxes = {}
        for ln in lines:
            size, xx, i = max(runs[w[2]][2] for w in ln), x, 0
            while i < len(ln):
                j = i
                while j + 1 < len(ln) and ln[j + 1][2] == ln[i][2] and ln[j][1]: j += 1
                seg = ' '.join(w[0] for w in ln[i:j + 1]); r = runs[ln[i][2]]
                bb = self.string(xx, y + (size - r[2]) * 0.95, seg, r[1], r[2], r[3])
                boxes.setdefault(ln[i][2], []).append(bb)
                xx += F(r[1], r[2]).getlength(seg) + (F(r[1], r[2]).getlength(' ') if ln[j][1] else 0); i = j + 1
            y += size * lh
        for ri, r in enumerate(runs):
            b = boxes[ri]; s = e = src = ''
            if r[5]:
                s, e = locate(r[5]); src = SRC[Q[r[5]][1]][1]
                if '"' + Q[r[5]][0] + '"' not in r[0]: raise Refused(f'the drawn words are not the quotation {r[5]}: {r[0]!r}')
            self.el.append(dict(element=f'e{len(self.el) + 1}', kind=r[4], text=r[0].strip(), quotation=r[5], saved_page=src, start=s, end=e,
                                font=r[1], size=r[2], color=r[3], x0=min(v[0] for v in b), y0=min(v[1] for v in b), x1=max(v[2] for v in b), y1=max(v[3] for v in b)))
        return y
    def rect(self, kind, x0, y0, x1, y1, col, detail=''):
        if col not in PALETTE: raise CannotDraw(f'a colour outside the table: {col}')
        x0, y0, x1, y1 = map(round, (x0, y0, x1, y1))
        self.dr.rectangle([x0, y0, x1 - 1, y1 - 1], fill=col)
        self.svg.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{col}"/>')
        self.lay.append(dict(kind=kind, x0=x0, y0=y0, x1=x1, y1=y1, color=col, detail=detail))
    def rule(self, y, col=HAIR, h=4, kind='rule'): self.rect(kind, MARGIN, y, W - MARGIN, y + h, col)
    def crop(self, cid, x, y, width):
        """A slice of an original page, scaled to width, the quoted words tinted and underlined. Returns its bottom."""
        pic, box, marks, keys = CROPS[cid]
        pg = Image.open(os.path.join(ROOT, pic)).convert('RGB')
        if not (0 <= box[0] < box[2] <= pg.width and 0 <= box[1] < box[3] <= pg.height): raise CannotDraw(f'{cid}: the crop runs off its page')
        sc = width / (box[2] - box[0]); h = round((box[3] - box[1]) * sc)
        cut = pg.crop(box).resize((round(width), h), Image.LANCZOS)
        tint = Image.new('RGB', cut.size, SHEET); td = ImageDraw.Draw(tint); und = []; mb = marks()
        for m in mb:
            if not (box[0] <= m[0] < m[2] <= box[2] and box[1] <= m[1] < m[3] <= box[3]): raise CannotDraw(f'{cid}: a mark outside its crop: {m} {box}')
            r = [round((m[0] - box[0]) * sc), round((m[1] - box[1]) * sc), round((m[2] - box[0]) * sc), round((m[3] - box[1]) * sc)]
            td.rectangle([r[0], r[1], r[2] - 1, r[3] - 1], fill=TINT); und.append(r)
        x, y = round(x), round(y)
        self.im.paste(ImageChops.multiply(cut, tint), (x, y))
        self.svg.append(f'<svg x="{x}" y="{y}" width="{round(width)}" height="{h}" viewBox="{box[0]} {box[1]} {box[2] - box[0]} {box[3] - box[1]}" preserveAspectRatio="none">'
                        f'<image href="../{pic}" width="{pg.width}" height="{pg.height}"/></svg>')
        for r in und:
            self.svg.append(f'<rect x="{x + r[0]}" y="{y + r[1]}" width="{r[2] - r[0]}" height="{r[3] - r[1]}" fill="{TINT}" style="mix-blend-mode:multiply"/>')
        self.lay.append(dict(kind='crop', x0=x, y0=y, x1=x + round(width), y1=y + h, color='', detail=f'{cid} scale={sc:.3f}'))
        for r in und: self.rect('underline', x + r[0], y + r[3] - 2, x + r[2], y + r[3] + 5, ACCENT, cid)
        self.crop_rows.append(dict(crop=cid, page_image=pic, box=','.join(map(str, box)), marked_boxes=';'.join(','.join(map(str, m)) for m in mb),
                                   marked_words=' | '.join(Q[k][0] for k in keys), scale=f'{sc:.3f}', card_box=f'{x},{y},{x + round(width)},{y + h}'))
        return y + h

def q(key, k='r', s=None, col=INK): return ('"' + Q[key][0] + '"', k, s or SIZE['body'], col, 'quotation', key)
def p(t, k='r', s=None, col=INK, kind='plain'): return (t, k, s or SIZE['body'], col, kind, '')

ROWS = [
 ('Oct. 7, 2022', 'President Biden', [p("The Commerce Department's export rule on advanced chips takes effect.")]),
 ('2022', 'President Biden', [p("Nvidia's A800 for China goes into production. Nvidia, Nov. 2022: "), q('register')]),
 ('Oct. 23, 2023', 'President Biden', [p("Nvidia's 8-K: "), q('k8a'), p(' that the license rule is '), q('k8b')]),
 ('Sept. 2024', 'President Biden', [p("TEE-01B: Iran's Revolutionary Guard "), q('ft'), p(' (FT)')]),
 None,
 ('July 1, 2025', 'President Trump', [p("Chang Guang Satellite Technology's paper: "), q('paper')]),
]

def card():
    c = Card()
    c.text(MARGIN, 96, [p(KICK, 'b', SIZE['kicker'], MUTED, 'kicker')], W - 2 * MARGIN)
    c.rule(206)
    y = c.text(MARGIN, 244, [p("The chips in the post are Nvidia A800s: in production from 2022 to meet that year's export rule, "
                               'put under export controls in October 2023, and ', 'h', SIZE['headline'], INK, 'headline'),
                             p('used in a server.', 'h', SIZE['headline'], ACCENT_TEXT, 'headline')], W - 2 * MARGIN, 1.06) + 36
    top = y
    y = c.text(MARGIN + 60, y, [q('post', 'r', SIZE['quote'], INK)], W - 2 * MARGIN - 60, 1.2) + 4
    y = c.text(MARGIN + 60, y, [p('Sen. Elissa Slotkin on X, Dec. 18, 2026', 'b', SIZE['small'], MUTED, 'label')], 2400) + 6
    c.rect('quote bar', MARGIN, top + 8, MARGIN + 14, y - 14, SECOND)
    y += 30
    LX, TX = MARGIN, MARGIN + 560
    c.text(LX, y, [p('DATE', 'b', SIZE['small'], MUTED, 'column head')], 540)
    y = c.text(TX, y, [p("WHAT HAPPENED, IN THE SOURCE'S WORDS", 'b', SIZE['small'], MUTED, 'column head')], W - MARGIN - TX) + 6
    for row in ROWS:
        if row is None:
            c.rule(y + 6, ACCENT, 10, 'accent rule'); y += 34
            y = c.text(LX, y, [p('Jan. 20, 2025', 'x', SIZE['body'], ACCENT_TEXT, 'date'), p('  ·  President Trump takes office', 'x', SIZE['body'], ACCENT_TEXT, 'event')], W - 2 * MARGIN) + 14
            continue
        c.rule(y); y += 20
        d, pres, runs = row
        yl = c.text(LX, y, [p(d, 'x', SIZE['body'], INK, 'date')], 540, 1.17)
        yl = c.text(LX, yl, [p(pres, 'b', SIZE['small'], SECOND, 'president')], 540, 1.17)
        yr = c.text(TX, y, runs, W - MARGIN - TX, 1.17)
        y = max(yl, yr) + 14
    c.rule(y); y += 34
    top = y; c.rect('panel', 0, top, W, MAXH + 1500, PANEL)       # the soft panel behind the crops; cut to its height below
    pan = len(c.lay) - 1; svg_i = len(c.svg) - 1
    y += 30
    y = c.crop('paper_sentence', MARGIN, y, W - 2 * MARGIN) + 24
    yt = c.crop('paper_table', MARGIN, y, 1480)
    c.text(MARGIN + 1560, y + 10, [p('Chang Guang Satellite Technology, CGEarthEye, arXiv 2507.00356, July 1, 2025, page 16: the sentence and Table 2',
                                     'b', SIZE['small'], SECOND, 'crop label')], W - 2 * MARGIN - 1560, 1.18)
    y = yt + 44
    y = c.crop('k8_line1', MARGIN, y, W - 2 * MARGIN) + 10
    c.text(MARGIN, y - 8, [p('...', 'b', SIZE['small'], MUTED, 'gap')], 300)
    y = c.crop('k8_lines7_8', MARGIN, y + 62, W - 2 * MARGIN) + 14
    y = c.text(MARGIN, y, [p('NVIDIA Corporation, Form 8-K, Oct. 24, 2023, Item 8.01', 'b', SIZE['small'], SECOND, 'crop label')], W - 2 * MARGIN) + 24
    c.lay[pan]['y1'] = y                                             # nothing is drawn below y yet: paper again from here
    c.svg[svg_i] = f'<rect x="0" y="{top}" width="{W}" height="{y - top}" fill="{PANEL}"/>'
    c.dr.rectangle([0, y, W - 1, MAXH + 1499], fill=PAPER)
    y += 36
    y = c.text(MARGIN, y, [p(FOOT, 'r', SIZE['small'], MUTED, 'source')], W - 2 * MARGIN, 1.18) + 50
    c.h = round(y)
    if c.h > MAXH: raise CannotDraw(f'the card is {c.h} px high; the rule allows {MAXH}')
    c.im = c.im.crop((0, 0, W, c.h))
    return c

def tsv(name, rows):
    with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
        f.write('\t'.join(rows[0]) + '\n')
        for r in rows: f.write('\t'.join(str(v) for v in r.values()) + '\n')

def main():
    os.makedirs(os.path.join(ROOT, 'cards'), exist_ok=True)
    try:
        for k in Q: locate(k)
        c = card()
    except Refused as e: print('REFUSED:', e); return 2
    except CannotDraw as e: print('CANNOT DRAW:', e); return 3
    c.im.save(os.path.join(ROOT, 'cards', 'card.png'))
    faces = ''.join(f"@font-face{{font-family:{n};src:url(../build/fonts/{f}) format('woff2');font-weight:100 900}}" for n, f in FONTS.items())
    with open(os.path.join(ROOT, 'cards', 'card.html'), 'w', encoding='utf-8') as f:
        f.write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>{html.escape(KICK)}</title><style>{faces}body{{margin:0;background:{PAPER}}}svg{{display:block}}</style>\n'
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{c.h}" viewBox="0 0 {W} {c.h}">\n' + '\n'.join(c.svg) + '\n</svg></html>\n')
    tsv('elements.tsv', c.el); tsv('layout.tsv', c.lay); tsv('crops.tsv', c.crop_rows)
    used = {e['quotation'] for e in c.el if e['quotation']} | {k for r in CROPS.values() for k in r[3]}
    tsv('quotations.tsv', [dict(quotation=k, saved_page=SRC[Q[k][1]][1], source=SRC[Q[k][1]][0], start=locate(k)[0], end=locate(k)[1], words=Q[k][0],
                                where=('card text and crop' if any(e['quotation'] == k for e in c.el) and any(k in r[3] for r in CROPS.values()) else
                                       'card text' if any(e['quotation'] == k for e in c.el) else 'crop'))
                           for k in Q if k in used])
    print('card', W, c.h, round(c.h / W, 3)); return 0

if __name__ == '__main__': sys.exit(main())
