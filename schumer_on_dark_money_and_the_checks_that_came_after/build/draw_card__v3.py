#!/usr/bin/env python3
"""Draw CARD__v3.png of this folder again and compare it with this folder's files.

    python3 -IB build/draw_card__v3.py [--out NEW_FOLDER]

It is draw_card.py with the words of build/card_settings__v3.json."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import draw_card as old

FOLDER = HERE.parent
NAMES = {"CARD.png": "CARD__v3.png", "ALT.txt": "ALT__v3.txt"}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path)
    a = cli.parse_args()
    if a.out and a.out.resolve().is_relative_to(FOLDER):
        raise SystemExit("use a new folder outside this one")
    settings = json.loads((HERE / "card_settings__v3.json").read_text(encoding="utf-8"))
    tables = {n: (FOLDER / f"tables/{n}.tsv").read_bytes() for n in old.claim_tables(settings)}
    pictures = {p.name: p.read_bytes() for p in sorted((FOLDER / "page").glob("*"))}
    made, wrong = {NAMES[n]: d for n, d in old.outputs(settings, tables, pictures).items() if n in NAMES}, []
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        for name, data in made.items():
            (a.out / name).write_bytes(data)
    else:
        for line in (FOLDER / "MANIFEST.sha256").read_text().splitlines():
            digest, name = line.split("  ", 1)
            if sha256((FOLDER / name).read_bytes()).hexdigest() != digest:
                raise SystemExit("changed file: " + name)
    for name, data in sorted(made.items()):
        same = (FOLDER / name).exists() and (FOLDER / name).read_bytes() == data
        print("SAME " if same else "OTHER", name)
        wrong += [] if same else [name]
    if wrong and not a.out:
        raise SystemExit("card: DIFFERENT " + ", ".join(wrong))
    print("card: WRITTEN" if a.out else "card: PASS")


if __name__ == "__main__":
    main()
