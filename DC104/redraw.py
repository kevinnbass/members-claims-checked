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
import order_entry

FILES = {
    "INPUT.json", "CARD.json", "ARTWORK.json", "CARD.png", "CAPTION_FACTS.txt",
    "TV_RECORDS.tsv", "SOURCES.tsv", "RECOUNT.tsv", "README.md", "SOURCE_CROP.png",
    "art.py", "order_art.py", "source_panel.py", "order_entry.py", "redraw.py",
    "fonts/inter.woff2", "fonts/newsreader.woff2", "fonts/inter-license.txt",
    "fonts/newsreader-license.txt",
}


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
    outputs = order_entry.files(data, fonts, (directory/'SOURCE_CROP.png').read_bytes())
    for name, content in outputs.items():
        if (directory/name).read_bytes() != content:
            raise ValueError("redraw differs for " + name)
    if out.resolve().is_relative_to(directory.resolve()):
        raise ValueError("use a fresh directory outside this entry")
    out.mkdir(parents=True, exist_ok=False)
    for name in ("CARD.png", "RECOUNT.tsv", "ARTWORK.json"):
        with (out/name).open("xb") as target:
            target.write(outputs[name])
        print(name, hashlib.sha256(outputs[name]).hexdigest())


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fonts',type=Path,default=HERE/'fonts')
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    redraw(HERE,args.fonts,args.out)
