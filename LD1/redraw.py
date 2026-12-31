#!/usr/bin/env python3
"""Count the members again from the filing lines in this entry and rebuild both pictures and every table."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lead_entry

FILES = {
    "INPUT.json", "CARD.json", "ARTWORK.json", "CARD.png", "CARD_2026-12-30.png", "CAPTION_FACTS.txt", "README.md", "LIMITS.md", "RECOUNT.tsv",
    "COMPANIES.tsv", "MEMBERS_45.tsv", "MEMBERS_OTHER_COMPANIES.tsv", "THRESHOLDS.tsv", "LINES_TOP_COMPANIES.tsv", "NAME_RULES.tsv",
    "LEFT_OUT.tsv", "GIVERS_45.tsv", "REPORTS.tsv", "EVERY_EMPLOYER_5000.tsv", "WORD_TEST.tsv",
    "art.py", "bars_art.py", "lead_entry.py", "redraw.py",
    "fonts/inter.woff2", "fonts/newsreader.woff2", "fonts/inter-license.txt", "fonts/newsreader-license.txt",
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
    case = json.loads((directory / "INPUT.json").read_bytes())
    raw = {name: (directory / name).read_bytes() for name in list(lead_entry.TABLES) + list(lead_entry.TEXTS)}
    page, end = raw["README.md"], lead_entry.REDRAW.encode()
    if not page.endswith(end):
        raise ValueError("the README lacks its last section")
    raw["README.md"] = page[:-len(end)]
    outputs = lead_entry.files(raw, case, fonts)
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
