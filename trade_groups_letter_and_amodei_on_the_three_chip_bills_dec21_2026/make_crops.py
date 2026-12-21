#!/usr/bin/env python3
"""Cut the enlarged, marked crop of the Sept. 3, 2026 letter's key sentence from its saved PDF.

Usage: python3 -I make_crops.py <letter.pdf> <out_dir>
The letter: https://www.itic.org/documents/NDAAExportControlsLetter.pdf
(saved copy sha256 4ea575fba51e90052e9c02493111d7f82dbdb351340a864b8097f5c094f3d2f7).
Page 1 is rendered with pdftoppm at 800 dpi. The sentence's three printed lines are cut at
word breaks into five strips (boxes in PDF points, 72 an inch, read from `pdftotext -bbox`),
which the card stacks in reading order so the original type reads at 390 pixels wide.
The highlight is a translucent accent band behind the ask; no letter of the page is altered."""
import hashlib, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image, ImageDraw

DPI = 800
K = DPI / 72.0
HL = (201, 100, 66, 70)  # accent #c96442, translucent
L1, L2, L3 = (287.6, 301.6), (301.1, 315.1), (314.6, 328.6)   # the three printed lines, top and bottom
STRIPS = [
    # name, (x0, x1) in points, line, highlight (x0, x1) in points or None
    ('letter_p1_ask_strip1.png', (376.5, 522.5), L1, (505.5, 521.5)),   # "(NDAA) for Fiscal Year 2027, we"
    ('letter_p1_ask_strip2.png', (70.0, 316.0), L2, (70.5, 316.0)),     # "urge you to reject ... Chip Security Act"
    ('letter_p1_ask_strip3.png', (315.5, 519.5), L2, (315.5, 519.5)),   # "(S.Amdt. 6105), AI OVERWATCH Act (S.Amdt."
    ('letter_p1_ask_strip4.png', (70.0, 296.0), L3, (70.5, 296.0)),     # "6575), and MATCH Act (S.Amdt. 6585) as included"
    ('letter_p1_ask_strip5.png', (295.5, 450.0), L3, (295.5, 449.0)),   # "in the Senate manager's package."
]


def main(pdf, out):
    pdf, out = Path(pdf), Path(out)
    print('pdf sha256', hashlib.sha256(pdf.read_bytes()).hexdigest())
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        base = Path(td) / 'p1'
        subprocess.run(['pdftoppm', '-r', str(DPI), '-png', '-singlefile',
                        '-f', '1', '-l', '1', str(pdf), str(base)], check=True)
        page = Image.open(str(base) + '.png').convert('RGBA')
        for name, (x0, x1), (y0, y1), hl in STRIPS:
            im = page.copy()
            over = Image.new('RGBA', im.size, (0, 0, 0, 0))
            if hl:
                ImageDraw.Draw(over).rectangle([hl[0] * K, (y0 + 0.4) * K, hl[1] * K, (y1 - 0.4) * K], fill=HL)
            im = Image.alpha_composite(im, over).convert('RGB')
            im.crop((round(x0 * K), round(y0 * K), round(x1 * K), round(y1 * K))).save(out / name)
            print(name, hashlib.sha256((out / name).read_bytes()).hexdigest())


if __name__ == '__main__':
    main(*sys.argv[1:3])
