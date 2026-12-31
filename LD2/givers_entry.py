"""The people behind the 45 members, counted from the public tables beside this file."""
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO, StringIO
import json
import re

import dots_art

TABLES = {
    "GIVERS_45.tsv": "place giver names_as_filed members usd",
    "MEMBERS_45.tsv": "place bioguide name party state chamber own_usd direct_usd allocated_usd",
    "LINES_45.tsv": "giver bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url"}
TEXTS = ("README.md", "LIMITS.md")               # written by the owner of the count; README gets REDRAW at its end
KINDS = {"direct", "joint", "partner", "moved", "refund"}
RECOUNT = "measure value".split()
REDRAW = """
RECOUNT.tsv holds the count as corrected on December 30, 2026, made from LINES_45.tsv by the script below. DOTS.json holds the place of every dot on the card. The 5,300 grey dots stand for the company's own approximate figure.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds up every gift line again, compares each table and the table above with it, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the two members added since, whom INPUT.json names. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
"""


def need(ok, why):
    if not ok:
        raise ValueError(why)


def cents(value):
    need(isinstance(value, str) and re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d\d", value), "dollars need two decimals")
    return int(Decimal(value) * 100)


def usd(c):
    return f"${c // 100:,}.{c % 100:02d}" if c % 100 else f"${c // 100:,}"


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def read(raw):
    need(set(raw) == set(TABLES) | set(TEXTS), "table list")
    out = {}
    for name, columns in TABLES.items():
        rows = csv.DictReader(StringIO(raw[name].decode("utf-8"), newline=""), delimiter="\t", strict=True)
        need(rows.fieldnames == columns.split(), "wrong columns in " + name)
        out[name] = list(rows)
        need(out[name] and all(None not in r and None not in r.values() for r in out[name]), "ragged " + name)
    return out


def recount(t, case):
    """Every number on the card from the gift lines, by giver and by member."""
    givers, members = t["GIVERS_45.tsv"], t["MEMBERS_45.tsv"]
    spelled = {}
    for g in givers:
        for name in g["names_as_filed"].split(" | "):
            need(name not in spelled, "a spelling stands with two givers")
            spelled[name] = g["giver"]
    by_giver, by_member, reach, seen, used = defaultdict(int), defaultdict(int), defaultdict(lambda: defaultdict(int)), set(), set()
    ids = {m["bioguide"] for m in members}
    for l in t["LINES_45.tsv"]:
        c = cents(l["signed_usd"])
        need(l["employer"].upper().startswith(tuple(case["employers"])), "a line without the employer")
        need(l["bioguide"] in ids and l["date"] >= case["first_day"] and l["kind"] in KINDS and c and (c < 0 or l["kind"] != "refund"), "a line outside the count")
        need(spelled.get(l["donor"]) == l["giver"], "a donor outside the list of givers")
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        used.add(l["donor"])
        by_giver[l["giver"]] += c
        by_member[l["bioguide"]] += c
        reach[l["giver"]][l["bioguide"]] += c
    need(used == set(spelled) and len({g["giver"] for g in givers}) == len(givers), "givers differ from the gift lines")
    for table, sums, key, money in ((givers, by_giver, "giver", "usd"), (members, by_member, "bioguide", "own_usd")):
        values = [cents(r[money]) for r in table]
        need(values == [sums[r[key]] for r in table], "sums differ by " + key)
        need(values == sorted(values, reverse=True) and [int(r["place"]) for r in table] == list(range(1, len(table) + 1)), "order by " + key)
    need(all(int(g["members"]) == sum(c > 0 for c in reach[g["giver"]].values()) for g in givers), "members per giver")
    need(min(by_giver.values()) > 0 and min(by_member.values()) >= case["size_usd"] * 100, "a giver or member below the count")
    total = sum(by_giver.values())
    need(total == sum(by_member.values()), "givers and members differ")
    return dict(givers=givers, members=members, total=total, ten=sum(cents(g["usd"]) for g in givers[:10]), spellings=len(spelled), lines=len(seen))


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those of the members added since."""
    since, by = set(case["posted"]["members_added_since"]), defaultdict(int)
    need(since <= {m["bioguide"] for m in n["members"]}, "a member added since the posting is missing")
    for l in t["LINES_45.tsv"]:
        if l["bioguide"] not in since:
            by[l["giver"]] += cents(l["signed_usd"])
    was = {**n, "givers": [g for g in n["givers"] if by.get(g["giver"], 0) > 0], "members": [m for m in n["members"] if m["bioguide"] not in since], "total": sum(by.values())}
    need((len(was["givers"]), len(was["members"]), was["total"]) == (case["posted"]["givers"], case["posted"]["members"], cents(case["posted"]["usd"])), "the numbers as posted differ")
    return was


def spec(case, n):
    millions = (Decimal(n["total"]) / 100000000).quantize(Decimal("0.1"), ROUND_HALF_UP)
    words = dict(givers=len(n["givers"]), members=len(n["members"]), total=usd(n["total"]), millions=millions, staff=f"{case['staff']:,}")
    return {**{k: v.format(**words) for k, v in case["card"].items()}, "few": len(n["givers"]), "many": case["staff"]}


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    return ("\n".join(" ".join(s[k].splitlines()) for k in
                      ("name", "measure", "few_label", "many_label", "principle", "limits", "source")) + "\n").encode()


def readme(raw, case, n):
    """The owner's text with the redraw section. Its table and sentences must be the recounted ones."""
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    shown = [re.fullmatch(r"\| (\d+) \| (.+) \| (\d+) \| (\$\S+) \|", l) for l in page.splitlines() if re.match(r"\| \d", l)]
    need(all(shown) and [(m[1], m[3], m[4]) for m in shown] == [(g["place"], g["members"], usd(cents(g["usd"]))) for g in n["givers"]],
         "the README table differs from the recount")
    for m, g in zip(shown, n["givers"]):
        last, first = g["giver"].split(",")
        need(re.sub(r"[^A-Z]", "", m[2].upper()) == re.sub(r"[^A-Z]", "", first + last), "a README name differs: " + m[2])
    line, was = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")], case["posted"]
    need(len(line) == 1 and f"it is {len(n['members'])} members and {usd(n['total'])}, from the same {len(n['givers'])} people." in line[0] and
         f"The page said {was['members']} and {usd(cents(was['usd']))}, because" in line[0], "the README does not say what was corrected")
    need(page.startswith(f"# {len(n['givers'])} people who list Anthropic as their employer gave {usd(n['total'])} to {len(n['members'])} members"), "the README title differs from the recount")
    for words in (f"{len(n['members'])} members of Congress have ${case['size_usd']:,} or more",
                  f"{len(n['givers'])} people gave all of it: {usd(n['total'])} to", f"Ten of them gave {usd(n['ten'])}, {round(n['ten'] * 100 / n['total'])}%.",
                  f"approximately {case['staff']:,} employees", f"the {n['spellings']} spellings", f"the {n['lines']} filing lines"):
        need(words in page, "the README does not say: " + words)
    return (page.rstrip("\n") + "\n" + REDRAW).encode()


def files(raw, case, fonts):
    t = read(raw)
    n = recount(t, case)
    now, s = spec(case, n), spec(case, as_posted(t, case, n))      # the tables hold the corrected count, the picture stays as posted
    was = case["posted"]
    facts = labels(now) + (f"Corrected on December 30, 2026: {len(n['members'])} members and {usd(n['total'])}. The picture of December 30 shows this. "
                           f"The picture posted on {was['day']} shows {was['members']} and {usd(cents(was['usd']))}.\n").encode()
    image, boxes, dots = dots_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    dots_art.render(now, fonts)[0].save(fixed, format="PNG")
    rows = [("people who gave", len(n["givers"])), ("members", len(n["members"])), ("total usd", f"{n['total'] / 100:.2f}"),
            ("given by the first ten usd", f"{n['ten'] / 100:.2f}"), ("filing lines", n["lines"]), ("spellings of names", n["spellings"]),
            ("staff on Sept. 30, 2026, approximate", case["staff"])]
    out = "\t".join(RECOUNT) + "\n" + "".join(f"{a}\t{b}\n" for a, b in rows)
    places = {k: [[round(x, 1), round(y, 1)] for x, y in v] for k, v in dots.items()}
    return {**raw, "README.md": readme(raw, case, n), "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes),
            "DOTS.json": (json.dumps(places, separators=(",", ":")) + "\n").encode(), "CAPTION_FACTS.txt": facts,
            "RECOUNT.tsv": out.encode(), "INPUT.json": text(case)}
