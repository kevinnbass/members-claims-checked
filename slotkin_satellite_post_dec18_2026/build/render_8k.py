#!/usr/bin/env python3
"""render_8k.py: renders the saved Form 8-K twice with headless Chrome (500 css px wide, device scale 5.46, so 2730 px):
the page as saved (record/page_images/nvidia_8k_20231023_rendered.png) and a marked copy whose quoted words carry a pure green
background, read only to find where those words stand (record/page_images/nvidia_8k_marks.tsv). Usage: python3 -I build/render_8k.py SCRATCH"""
import os, subprocess, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SCR = sys.argv[1]
SRC = os.path.join(ROOT, 'record/pages/sec_nvda_8k_20231023__heldcopy_ms-gf-origin-135.html')
MARKS = {'informed': 'the United States Government informed NVIDIA',
         'effective': 'effective immediately, impacting shipments of the Company&#8217;s A100, A800, H100, H800, and L40S products'}
def shot(html_path, out):
    subprocess.run(['google-chrome', '--headless=new', '--no-sandbox', '--disable-gpu', '--user-data-dir=' + os.path.join(SCR, 'chrome'),
                    '--hide-scrollbars', '--force-device-scale-factor=5.46', '--window-size=500,1500', '--screenshot=' + out,
                    'file://' + html_path], check=True, capture_output=True, timeout=120)
def main():
    os.makedirs(SCR, exist_ok=True)
    out = os.path.join(ROOT, 'record/page_images/nvidia_8k_20231023_rendered.png'); shot(SRC, out)
    s = open(SRC, encoding='utf-8').read()
    for k, w in MARKS.items():
        if s.count(w) != 1: print('REFUSED: not once in the filing:', w); return 2
        s = s.replace(w, f'<span style="background:#00ff00">{w}</span>')
    mp = os.path.join(SCR, 'marked_copy.html'); open(mp, 'w', encoding='utf-8').write(s)
    mo = os.path.join(SCR, 'marked_copy.png'); shot(mp, mo)
    A = np.array(Image.open(mo).convert('RGB')).astype(int)
    G = (A[..., 1] > 200) & (A[..., 0] < 60) & (A[..., 2] < 60)
    rows = np.where(G.any(axis=1))[0]; bands = []
    for y in rows:
        if bands and y == bands[-1][1] + 1: bands[-1][1] = y
        else: bands.append([y, y])
    with open(os.path.join(ROOT, 'record/page_images/nvidia_8k_marks.tsv'), 'w') as f:
        f.write('x0\ty0\tx1\ty1\n')
        lh = min(b - a + 1 for a, b in bands)          # one line of the marked copy; a taller band is lines whose backgrounds touch
        for a, b in bands:
            n = max(1, round((b - a + 1) / lh))
            for i in range(n):
                y0, y1 = a + round(i * (b - a + 1) / n), a + round((i + 1) * (b - a + 1) / n)
                xs = np.where(G[y0:y1].any(axis=0))[0]; f.write(f'{xs.min()}\t{y0}\t{xs.max() + 1}\t{y1}\n')
    print(len(bands), 'marked line boxes;', Image.open(out).size); return 0
if __name__ == '__main__': sys.exit(main())
