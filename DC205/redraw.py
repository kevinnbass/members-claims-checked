#!/usr/bin/env python3
"""Rebuild the picture from the evidence projection in an entry."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import card_view


FILES={'INPUT.json','CARD.json','ARTWORK.json','CARD.png','CAPTION_FACTS.txt','README.md',
       'ADS.tsv','DATA.tsv','RECORDS.tsv','SOURCES.tsv','amounts.py','art.py','card_view.py','redraw.py',
       'ACCOUNTING.tsv','CITATIONS.tsv','QUALIFICATIONS.tsv','RECOUNT.tsv','OTHER_AI.tsv','reconcile.py','gift_display.py','evidence.py',
       'fonts/inter.woff2','fonts/newsreader.woff2','fonts/inter-license.txt','fonts/newsreader-license.txt'}


def verify_entry(directory):
    """Check completeness and byte identity, including information absent from the drawing."""
    expected={}
    for line in (directory/'SHA256SUMS').read_text().splitlines():
        digest,name=line.split('  ',1)
        if name in expected or name not in FILES:
            raise ValueError('unexpected entry file')
        expected[name]=digest
    actual={path.relative_to(directory).as_posix() for path in directory.rglob('*') if path.is_file()}
    if expected.keys()!=FILES or actual!=FILES|{'SHA256SUMS'}:
        raise ValueError('incomplete or mixed entry')
    for name,digest in expected.items():
        if hashlib.sha256((directory/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('entry manifest differs for '+name)


def redraw(directory, fonts, out):
    verify_entry(directory)
    data=json.loads((directory/'INPUT.json').read_bytes())
    spec=card_view.display(data)
    documents=card_view.documents(data, spec)
    for name,content in documents.items():
        if (directory/name).read_bytes()!=content:
            raise ValueError('The account or measurement note differs from the saved projection for '+name)
    image,spec,boxes=card_view.draw(data,fonts)
    if (json.loads((directory/'CARD.json').read_bytes())!=spec or
            json.loads((directory/'ARTWORK.json').read_bytes())!=boxes or
            (directory/'CARD.png').read_bytes()!=image):
        raise ValueError('redraw differs from the displayed text, layout or picture')
    out.mkdir(parents=True,exist_ok=False)
    with (out/'CARD.png').open('xb') as f:
        f.write(image)
    with (out/'RECOUNT.tsv').open('xb') as f:
        f.write(documents['RECOUNT.tsv'])
    print('RECOUNT.tsv',hashlib.sha256(documents['RECOUNT.tsv']).hexdigest())
    print('CARD.png',hashlib.sha256(image).hexdigest())


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts',type=Path,default=HERE/'fonts')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    redraw(HERE,args.fonts,args.out)
