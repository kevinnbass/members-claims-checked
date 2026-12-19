#!/usr/bin/env python3
"""views.py: the card at 1200, 430 and 390 px wide, and the crops' strip at 390 px scale; views/VIEWS.tsv with sha256. python3 -I build/views.py"""
import hashlib, os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
src = os.path.join(ROOT, 'cards/card.png'); im = Image.open(src).convert('RGB'); rows = []
for w in (1200, 430, 390):
    out = os.path.join(ROOT, f'views/card_{w}.png'); im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(out); rows.append(('cards/card.png', f'views/card_{w}.png'))
with open(os.path.join(ROOT, 'views/VIEWS.tsv'), 'w') as f:
    f.write('source\tsource_sha256\tview\tview_sha256\n')
    for s, v in rows: f.write(f'{s}\t{sha(os.path.join(ROOT, s))}\t{v}\t{sha(os.path.join(ROOT, v))}\n')
print(len(rows), 'views')
