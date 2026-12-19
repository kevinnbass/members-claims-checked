#!/usr/bin/env python3
"""pdf_words.py: the text layer's word boxes (points) of page 10 of the saved paper (pdftotext -bbox, no OCR) and the page picture
at 300 dpi (pdftoppm). Writes record/page_images/cgeartheye_pdf_p10_words.tsv and cgeartheye_pdf_p10-10.png. python3 -I build/pdf_words.py"""
import html, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PDF = os.path.join(ROOT, 'record/pages/arxiv_2507.00356.pdf')
OUT = os.path.join(ROOT, 'record/page_images')
def main():
    subprocess.run(['pdftoppm', '-f', '10', '-l', '10', '-r', '300', '-png', PDF, os.path.join(OUT, 'cgeartheye_pdf_p10')], check=True)
    x = subprocess.run(['pdftotext', '-f', '10', '-l', '10', '-bbox', PDF, '-'], check=True, capture_output=True, text=True).stdout
    rows = re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>', x)
    with open(os.path.join(OUT, 'cgeartheye_pdf_p10_words.tsv'), 'w', encoding='utf-8') as f:
        f.write('n\tword\tx0\ty0\tx1\ty1\n')
        for i, (a, b, c, d, w) in enumerate(rows): f.write(f'{i}\t{html.unescape(w)}\t{a}\t{b}\t{c}\t{d}\n')
    print(len(rows), 'words'); return 0
if __name__ == '__main__': sys.exit(main())
