"""One count of members by the employer their givers list, computed from the public tables beside this file."""
import csv
from collections import defaultdict
from decimal import Decimal
from io import BytesIO, StringIO
import json
import re

import bars_art

TABLES = {
    "COMPANIES.tsv": "rank company members_40000 members_any total_usd",
    "MEMBERS_45.tsv": "place bioguide name party state chamber own_usd direct_usd allocated_usd",
    "MEMBERS_OTHER_COMPANIES.tsv": "company bioguide name party state chamber own_usd",
    "THRESHOLDS.tsv": "company at_1000 at_5000 at_10000 at_20000 at_30000 at_40000 at_50000 at_75000 at_100000",
    "LINES_TOP_COMPANIES.tsv": "company bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url",
    "NAME_RULES.tsv": "company employer_as_filed usd",
    "LEFT_OUT.tsv": "entry_as_filed usd",
    "GIVERS_45.tsv": "place giver names_as_filed members usd",
    "REPORTS.tsv": "committee_id filing received cov_from cov_through",
    "EVERY_EMPLOYER_5000.tsv": "employer_as_filed bioguide name usd",
    "WORD_TEST.tsv": "word_or_pair members_40000"}
TEXTS = ("README.md", "LIMITS.md")               # written by the owner of the count; README gets REDRAW at its end
REDRAW = """
RECOUNT.tsv holds the count of the seven employers on the card as corrected on December 30, 2026, made from LINES_TOP_COMPANIES.tsv by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds up every gift line again, compares each table and the tables above with it, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the 21 lines added since (20 gifts and a refund), which INPUT.json names. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
"""
KINDS = {"direct", "joint", "partner", "moved", "refund"}
RECOUNT = "company members_40000 members_any total_usd gift_lines".split()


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


def loose(t, case):
    """Employers that look like a company on the card and stand under none of its spellings, apart from the firms known to be others."""
    ruled = defaultdict(set)
    for r in t["NAME_RULES.tsv"]:
        ruled[r["company"]].add(r["employer_as_filed"])
    names = {r["employer_as_filed"] for r in t["EVERY_EMPLOYER_5000.tsv"]}
    return sorted((company, name) for company, words in case["looks_like"].items() for name in names - ruled[company] - set(case["other_firms"])
                  if re.search(words, re.sub(r"[^A-Z]", "", name.upper())))


def recount(t, case):
    """Every number on the card from the gift lines, and every other table against them."""
    size = case["size_usd"] * 100
    names, reports = {(r["company"], r["employer_as_filed"]) for r in t["NAME_RULES.tsv"]}, {}
    for r in t["REPORTS.tsv"]:
        need(r["received"] <= case["last_received"] and r["filing"] not in reports, "a report outside the count")
        reports[r["filing"]] = r["committee_id"]
    need(set(case["looks_like"]) >= {r["company"] for r in t["LINES_TOP_COMPANIES.tsv"]} and not loose(t, case),
         "a spelling outside the name rules: " + str(loose(t, case)[:4]))
    sums, lines, seen, person = defaultdict(lambda: defaultdict(int)), defaultdict(int), set(), defaultdict(int)
    lobby = defaultdict(int)
    leaders = {r["bioguide"] for r in t["MEMBERS_45.tsv"]}
    for l in t["LINES_TOP_COMPANIES.tsv"]:
        c = cents(l["signed_usd"])
        need((l["company"], l["employer"]) in names, "an employer outside the name rules")
        need(reports.get(l["filing"]) == l["committee_id"], "a line outside the reports")
        need(l["date"] >= case["first_day"] and l["kind"] in KINDS and c, "a line outside the count")
        need(c < 0 or l["kind"] != "refund", "a refund that adds")
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        sums[l["company"]][l["bioguide"]] += c
        lines[l["company"]] += 1
        if l["company"] == case["leader"] and l["donor"] == case["lobbyist"]:
            lobby[l["bioguide"]] += c
        elif l["company"] == case["leader"] and l["bioguide"] in leaders:
            person[l["donor"]] += c
    listed = {r["company"]: r for r in t["COMPANIES.tsv"]}
    need(len(listed) == len(t["COMPANIES.tsv"]), "a company appears twice")
    counts = [int(r["members_40000"]) for r in t["COMPANIES.tsv"]]
    need(counts == sorted(counts, reverse=True) and all(int(r["rank"]) == 1 + sum(k > int(r["members_40000"]) for k in counts)
                                                       for r in t["COMPANIES.tsv"]), "company ranks")
    top = [r["company"] for r in t["COMPANIES.tsv"][:case["bars"]]]
    need(counts[case["bars"] - 1] > counts[case["bars"]], "the last bar shares its place with a company left off")
    need(top[0] == case["leader"] and case["apart"] not in top and set(sums) == set(top) | {case["apart"]}, "the companies with gift lines")
    bands = {r["company"]: r for r in t["THRESHOLDS.tsv"]}
    need(set(bands) == set(listed) and all(bands[k]["at_40000"] == r["members_40000"] for k, r in listed.items()), "counts by size")
    found = {}
    for company, by in sums.items():
        row = dict(company=company, members_40000=sum(c >= size for c in by.values()), members_any=sum(c > 0 for c in by.values()),
                   total_usd=f"{Decimal(sum(by.values())) / 100:.2f}", gift_lines=lines[company])
        need(all(str(row[k]) == listed[company][k] for k in ("members_40000", "members_any", "total_usd")), "gift lines differ for " + company)
        for band, shown in bands[company].items():
            if band != "company":
                need(sum(c >= int(band[3:]) * 100 for c in by.values()) == int(shown), "counts by size for " + company)
        found[company] = row
    # The leader's members by name, on the basis of the member cards: a registered lobbyist's gift stands apart there.
    apart = {k: cents(v) for k, v in case["lobbyist_gifts"].items()}
    need({i: c for i, c in lobby.items() if i in leaders} == apart, "the lobbyist's gifts differ")
    own = sums[case["leader"]]
    members = t["MEMBERS_45.tsv"]
    need(leaders == {i for i, c in own.items() if c >= size} and len(members) == len(leaders), "the named members differ")
    order = [cents(r["own_usd"]) for r in members]
    need(order == sorted(order, reverse=True) and order[-1] >= size and [int(r["place"]) for r in members] == list(range(1, len(members) + 1)), "order")
    for r in members:
        need(cents(r["own_usd"]) == cents(r["direct_usd"]) + cents(r["allocated_usd"]) == own[r["bioguide"]] - apart.get(r["bioguide"], 0),
             "amount differs for " + r["name"])
        need(r["party"] in "DRI" and r["chamber"] in ("House", "Senate"), "party or chamber of " + r["name"])
    others = t["MEMBERS_OTHER_COMPANIES.tsv"]
    need({(r["company"], r["bioguide"]): cents(r["own_usd"]) for r in others} ==
         {(k, i): c for k in top[1:] for i, c in sums[k].items() if c >= size}, "the members of the other companies differ")
    # Who gave to the named members. Spellings of one person are joined in GIVERS_45.tsv.
    joined, total = {}, 0
    for g in t["GIVERS_45.tsv"]:
        for spelling in g["names_as_filed"].split(" | "):
            need(spelling not in joined, "a giver appears twice")
            joined[spelling] = g["giver"]
        need(cents(g["usd"]) == sum(person[k] for k in g["names_as_filed"].split(" | ")), "amount differs for giver " + g["giver"])
        total += cents(g["usd"])
    need(set(joined) == {d for d, c in person.items()}, "givers differ from the gift lines")
    need(total == sum(order), "the givers do not add to the members")
    return dict(top=top, found=found, members=members, total=sum(order), givers=t["GIVERS_45.tsv"], spellings=len(joined), sums=sums)


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those added since."""
    since, by, who = {tuple(k) for k in case["posted"]["lines_added_since"]}, defaultdict(int), case["leader"]
    mine = [l for l in t["LINES_TOP_COMPANIES.tsv"] if l["company"] == who]
    need(len(since & {(l["filing"], l["filing_line"]) for l in mine}) == len(since), "a line added since the posting is missing")
    for l in mine:
        if (l["filing"], l["filing_line"]) not in since:
            by[l["bioguide"]] += cents(l["signed_usd"])
    count = sum(c >= case["size_usd"] * 100 for c in by.values())
    row = dict(members_40000=count, members_any=sum(c > 0 for c in by.values()), total_usd=f"{Decimal(sum(by.values())) / 100:.2f}")
    need((count, row["members_any"], row["total_usd"]) == tuple(case["posted"][k] for k in ("members", "members_any", "total_usd")), "the numbers as posted differ")
    return {**n, "found": {**n["found"], who: {**n["found"][who], **row}}, "sums": {**n["sums"], who: by}}


def spec(case, n):
    words = dict(n=n["found"][case["leader"]]["members_40000"], size=f"{case['size_usd']:,}", members=case["members"])
    bar = lambda k: dict(label=case["labels"].get(k, k), value=str(n["found"][k]["members_40000"]))
    return {**{k: v.format(**words) for k, v in case["card"].items()}, "rows": [bar(k) for k in n["top"]], "apart": [bar(case["apart"])]}


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda v: " ".join(v.splitlines())
    return ("\n".join([flat(s["name"]), s["measure"]] + [f"{r['label']} · {r['value']}" for r in s["rows"] + s["apart"]] +
                      [s[k] for k in ("principle", "limits", "source")]) + "\n").encode()


def readme(raw, t, case, s, n):
    """The owner's text with the redraw section. Its title and both of its tables must be the recounted ones."""
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    have = page.splitlines()
    need(have[0] == "# " + " ".join(s["name"].splitlines()), "the README title differs from the card")
    first = [f"| {r['company']} | {r['members_40000']} | {r['members_any']} | {usd(cents(r['total_usd']))} |" for r in t["COMPANIES.tsv"]]
    second = [f"| {r['place']} | {r['name']} | {r['party']}-{r['state']} | {usd(cents(r['own_usd']))} | {usd(cents(r['direct_usd']))} | "
              f"{usd(cents(r['allocated_usd']))} |" for r in n["members"]]
    shown = [l for l in have if l.startswith("| ") and "---" not in l and not l.startswith(("| | ", "| Employer "))]
    need(shown == first + second, "a README table differs from the recount")
    line = [x for x in have if x.startswith("**Corrected on December 30, 2026:** ")]
    lead = n["found"][case["leader"]]
    need(len(line) == 1 and f"it is {lead['members_40000']} members, " in line[0] and f"The page said {case['posted']['members']}, because" in line[0] and
         f"{lead['members_any']} members have a gift from people who list {case['leader']}, {usd(cents(lead['total_usd']))} in all" in line[0] and
         f"The page said {case['posted']['members_any']} and {usd(cents(case['posted']['total_usd']))}." in line[0], "the README does not say what was corrected")
    before = as_posted(t, case, n)["sums"][case["leader"]]
    new = [r for r in n["members"] if before[r["bioguide"]] < case["size_usd"] * 100]
    need("with " + " and ".join(f"{r['name']} ({usd(cents(r['own_usd']))})" for r in new) + "." in line[0], "the README does not name the members added since with their sums")
    count = lambda key, value: sum(r[key] == value for r in n["members"])
    ten = sum(cents(g["usd"]) for g in n["givers"][:10])
    second_place = n["found"][n["top"][1]]["members_40000"]
    for words in (f"{count('chamber', 'Senate')} senators and {count('chamber', 'House')} members of the House. {count('party', 'D')} Democrats "
                  f"and {count('party', 'R')} Republicans. Together {usd(n['total'])}.",
                  f"{len(n['givers'])} people gave all of it. Ten of them gave {usd(ten)}, {round(ten * 100 / n['total'])}%.",
                  f"No other company has more than {second_place}.", f"{len(t['LINES_TOP_COMPANIES.tsv']):,} filing lines",
                  f"the {n['found'][case['apart']]['gift_lines']} for Nvidia", f"{len(t['REPORTS.tsv']):,} reports read",
                  f"the {case['members']} sitting members"):
        need(words in page, "the README does not say: " + words)
    single = defaultdict(int)
    for r in t["EVERY_EMPLOYER_5000.tsv"]:
        single[r["employer_as_filed"]] += cents(r["usd"]) >= case["size_usd"] * 100
    ruled = {r["employer_as_filed"] for r in t["NAME_RULES.tsv"] if r["company"] == case["leader"]}
    need(max(c for k, c in single.items() if k not in ruled) <= second_place, "another employer stands above second place")
    return (page.rstrip("\n") + "\n" + REDRAW).encode()


def files(raw, case, fonts):
    t = read(raw)
    n = recount(t, case)
    now, s = spec(case, n), spec(case, as_posted(t, case, n))      # the tables hold the corrected count, the picture stays as posted
    facts = labels(now) + (f"Corrected on December 30, 2026: {n['found'][case['leader']]['members_40000']} members. The picture of December 30 shows this. "
                           f"The picture posted on {case['posted']['day']} shows {case['posted']['members']}.\n").encode()
    image, boxes = bars_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    bars_art.render(now, fonts)[0].save(fixed, format="PNG")
    out = StringIO(newline="")
    w = csv.DictWriter(out, RECOUNT, delimiter="\t", lineterminator="\n", extrasaction="raise")
    w.writeheader()
    w.writerows(n["found"][k] for k in n["top"] + [case["apart"]])
    return {**raw, "README.md": readme(raw, t, case, now, n), "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts,
            "RECOUNT.tsv": out.getvalue().encode(), "INPUT.json": text(case)}
