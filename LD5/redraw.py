#!/usr/bin/env python3
"""Count again from the tables in this entry and rebuild both pictures and every table."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FILES = {
    'ARTWORK.json',
    'BIGGEST_MONTHS.tsv',
    'CAPTION_FACTS.txt',
    'CARD.json',
    'CARD.png',
    'CARD_2026-12-30.png',
    'FUND_DATES.tsv',
    'INPUT.json',
    'LIMITS.md',
    'LINES.tsv',
    'MONTHS.tsv',
    'NAME_RULES.tsv',
    'README.md',
    'RECOUNT.tsv',
    'REPORTS.tsv',
    'SEPTEMBER_EMPLOYERS.tsv',
    'SEPTEMBER_GIVERS.tsv',
    'SEPTEMBER_MEMBERS.tsv',
    'art.py',
    'common.py',
    'fund_dates_check.py',
    'fonts/inter-license.txt',
    'fonts/inter.woff2',
    'fonts/newsreader-license.txt',
    'fonts/newsreader.woff2',
    'month_art.py',
    'month_entry.py',
    'rank_art.py',
    'redraw.py',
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
    import common
    import month_entry as entry
    case = json.loads((directory / "INPUT.json").read_bytes())
    raw = {name: (directory / name).read_bytes() for name in list(entry.TABLES) + list(entry.TEXTS)}
    if "README.md" in raw:
        page, end = raw["README.md"], common.REDRAW.encode()
        if not page.endswith(end):
            raise ValueError("the README lacks its last section")
        raw["README.md"] = page[:-len(end)]
    outputs = entry.files(raw, case, fonts)
    for name, content in outputs.items():
        if (directory / name).read_bytes() != content:
            raise ValueError("redraw differs for " + name)
    if out.resolve().is_relative_to(directory.resolve()):
        raise ValueError("use a fresh directory outside this entry")
    out.mkdir(parents=True, exist_ok=False)
    for name in ("CARD.png", "CARD_2026-12-30.png", "RECOUNT.tsv", "ARTWORK.json"):
        with (out / name).open("xb") as target:
            target.write(outputs[name])
        print(name, hashlib.sha256(outputs[name]).hexdigest())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fonts", type=Path, default=HERE / "fonts")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    redraw(HERE, args.fonts, args.out)
