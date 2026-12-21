#!/usr/bin/env python3
"""Rebuild the picture and every table from INPUT.json (and the original crop, where the card has one) in this entry."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

FILES = {
    'ADS.tsv',
    'AD_DETAIL.tsv',
    'ARTWORK.json',
    'CAPTION_FACTS.txt',
    'CARD.json',
    'CARD.png',
    'CITATIONS.tsv',
    'INPUT.json',
    'QUALIFICATIONS.tsv',
    'README.md',
    'RECORDS.tsv',
    'RECOUNT.tsv',
    'SOURCES.tsv',
    'SOURCE_CROP.png',
    'ad_art.py',
    'ad_entry.py',
    'art.py',
    'fonts/inter-license.txt',
    'fonts/inter.woff2',
    'fonts/newsreader-license.txt',
    'fonts/newsreader.woff2',
    'redraw.py',
    'source_panel.py',
}


def verify_entry(directory):
    """Completeness and byte identity, including what the drawing does not show."""
    expected = {}
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        if name in expected or name not in FILES:
            raise ValueError("unexpected entry file")
        expected[name] = digest
    actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
    if expected.keys() != FILES or actual != FILES | {"SHA256SUMS"}:
        raise ValueError("incomplete or mixed entry")
    for name, digest in expected.items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError("entry manifest differs for " + name)


def redraw(directory, fonts, out):
    verify_entry(directory)
    sys.path.insert(0, str(directory))
    import ad_entry
    data = json.loads((directory / "INPUT.json").read_bytes())
    crop = (directory / "SOURCE_CROP.png").read_bytes() if "SOURCE_CROP.png" in FILES else None
    outputs = ad_entry.files(data, fonts, crop)
    outputs["INPUT.json"] = ad_entry.text(data)
    for name, content in outputs.items():
        if (directory / name).read_bytes() != content:
            raise ValueError("redraw differs for " + name)
    if out.resolve().is_relative_to(directory.resolve()):
        raise ValueError("use a fresh directory outside this entry")
    out.mkdir(parents=True, exist_ok=False)
    for name in ("CARD.png", "RECOUNT.tsv", "ARTWORK.json"):
        with (out / name).open("xb") as target:
            target.write(outputs[name])
        print(name, hashlib.sha256(outputs[name]).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=HERE / "fonts")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    redraw(HERE, args.fonts, args.out)
