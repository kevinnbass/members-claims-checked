#!/usr/bin/env python3
"""Every aired spot on the saved cable bill, read by word position. Usage: bill.py BILL.pdf NEW.tsv

Each spot is the row of words level with one ad code on pages 11 to 34. Where the program title runs over the
charge column, the charge is not printed and the rate of the same order line (pages 6 to 11) stands in, marked so.
"""
import csv
from decimal import Decimal
from hashlib import sha256
import io
from pathlib import Path
import re
import subprocess
import sys

PDF = "a2bdd1cc64e826e6c454346748a1b20e68968f51da9860ae3f9683cd4c9114df"
CODE = "PFA26AL03TV01H"
COLUMNS = "page line_no region network air_date air_time program charge_usd charge_from".split()
MONEY = re.compile(r"\d[\d,]*\.\d\d")


def words(path):
    raw = subprocess.run(["pdftotext", "-bbox", str(path), "-"], capture_output=True, text=True, check=True).stdout
    unescape = __import__("html").unescape
    pages = []
    for page in raw.split("<page ")[1:]:
        pages.append([(float(a), float(b), float(c), unescape(w).lstrip("\ue024")) for a, b, c, w in re.findall(
            r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">(.*?)</word>', page)])
    return pages


def level(page, y, reach=2.0):
    return sorted(w for w in page if abs(w[1] - y) < reach)


def rates(pages):
    """Order line summary: line number to (network, spots aired, rate). Rate times aired must be the printed cost."""
    out = {}
    for page in pages[5:11]:
        for x, y, _, w in page:
            if x < 60 and re.fullmatch(r"\d\d/\d\d/\d\d", w):
                row = [t[3] for t in level(page, y)]
                if len(row) < 9 or not MONEY.fullmatch(row[-1]) or not re.fullmatch(r"\d\d/\d\d/\d\d", row[1]):
                    continue
                rate, cost = (Decimal(v.replace(",", "")) for v in row[-2:])
                aired, network = int(row[-3]), row[-7]
                if rate * aired != cost or row[2] in out:
                    raise ValueError("order line " + row[2])
                out[row[2]] = (network, aired, rate)
    return out


def spots(path):
    if sha256(Path(path).read_bytes()).hexdigest() != PDF:
        raise ValueError("not the saved bill")
    pages = words(path)
    if len(pages) != 34:
        raise ValueError("34 pages expected")
    line_rates, rows = rates(pages), []
    for number, page in enumerate(pages[10:], 11):
        for cx, y, cr, w in sorted((t for t in page if t[3] == CODE), key=lambda t: t[1]):
            row = level(page, y)
            left, right = [t for t in row if t[0] < cx], [t for t in row if t[0] > cr]
            date = next(i for i, t in enumerate(left) if re.fullmatch(r"\d\d/\d\d/\d\d", t[3]))
            clock = [t[3] for t in left[date + 1:]]
            if len(clock) == 1:         # AM or PM stands on the line below, under the date
                below = [t[3] for t in page if t[3] in ("AM", "PM") and 2 < t[1] - y < 14 and abs(t[0] - left[date][0]) < 40]
                clock += below
            if len(clock) != 2 or clock[1] not in ("AM", "PM"):
                raise ValueError(f"time on page {number}: {clock}")
            no, network = left[0][3], left[date - 1][3]
            charge = [t for t in right if MONEY.fullmatch(t[3])]
            name, aired, rate = line_rates[no]
            if name != network or len(charge) > 1:
                raise ValueError("network or charge on page %d, line %s" % (number, no))
            tail = [t[3] for t in right if not charge or t[0] < charge[0][0]]
            program = " ".join(t for t in tail)
            program = re.sub(r"\s*\b30$", "", program)
            m, d, yy = left[date][3].split("/")
            printed = Decimal(charge[0][3].replace(",", "")) if charge else rate
            if printed != rate:
                raise ValueError("charge differs from its order line")
            rows.append(dict(page=str(number), line_no=no, region=" ".join(t[3] for t in left[1:date - 2]), network=network,
                             air_date=f"20{yy}-{m}-{d}", air_time=" ".join(clock), program=program, charge_usd=f"{printed:.2f}",
                             charge_from="charges column" if charge else "rate of the order line"))
    seen = {}
    for r in rows:
        seen[r["line_no"]] = seen.get(r["line_no"], 0) + 1
    if seen != {k: v[1] for k, v in line_rates.items() if v[1]}:
        raise ValueError("spots per order line differ")
    return rows


def table(rows):
    out = io.StringIO(newline="")
    w = csv.DictWriter(out, COLUMNS, delimiter="\t", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


if __name__ == "__main__":
    data = spots(sys.argv[1])
    with open(sys.argv[2], "xb") as f:
        f.write(table(data))
    print(len(data), sum(Decimal(r["charge_usd"]) for r in data))
