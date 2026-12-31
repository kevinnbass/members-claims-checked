"""Two companies: members of Congress at $40,000 or more, and all gifts, counted from the gift lines beside this file."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO

import duel_art
from common import cents, finish, need, read, table, text, usd

ALSO = ("duel_art.py",)
TABLES = {"COMPANIES.tsv": "rank company members_40000 members_any total_usd",
          "THRESHOLDS.tsv": "company at_1000 at_5000 at_10000 at_20000 at_30000 at_40000 at_50000 at_75000 at_100000",
          "NAME_RULES.tsv": "company employer_as_filed usd",
          "LINES.tsv": "company bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url"}
TEXTS = ()
LEVELS = (1000, 5000, 10000, 20000, 30000, 40000, 50000, 75000, 100000)


def subset(raw, case):
    """The rows of the two companies, byte for byte, from the full tables of the public entry on the members."""
    out = {}
    for name, source, column in (("COMPANIES.tsv", "COMPANIES.tsv", 1), ("THRESHOLDS.tsv", "THRESHOLDS.tsv", 0),
                                 ("NAME_RULES.tsv", "NAME_RULES.tsv", 0), ("LINES.tsv", "LINES_TOP_COMPANIES.tsv", 0)):
        head, *rows = raw[source].decode("utf-8").splitlines(keepends=True)
        out[name] = "".join([head] + [r for r in rows if r.split("\t")[column] in case["companies"]]).encode()
    return out


def recount(t, case):
    rules = {(r["company"], r["employer_as_filed"]): cents(r["usd"]) for r in t["NAME_RULES.tsv"]}
    member, spelled, seen, lines = defaultdict(int), defaultdict(int), set(), defaultdict(int)
    for l in t["LINES.tsv"]:
        c = cents(l["signed_usd"])
        need(l["company"] in case["companies"] and (l["company"], l["employer"]) in rules, "an employer outside the name rules")
        need(c and l["date"] >= "20250101", "a line outside the count")
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        member[l["company"], l["bioguide"]] += c
        spelled[l["company"], l["employer"]] += c
        lines[l["company"]] += 1
    need(dict(spelled) == rules, "the spellings do not add up")
    found = {}
    need([r["company"] for r in t["COMPANIES.tsv"]] == case["companies"] == [r["company"] for r in t["THRESHOLDS.tsv"]], "exactly the two companies, in order")
    for r, level in zip(t["COMPANIES.tsv"], t["THRESHOLDS.tsv"]):
        own = sorted((v for (c, _), v in member.items() if c == r["company"] and v > 0), reverse=True)
        at = {n: sum(v >= n * 100 for v in own) for n in LEVELS}
        total = sum(v for (c, _), v in member.items() if c == r["company"])
        need((at[case["level"]], len(own), total) == (int(r["members_40000"]), int(r["members_any"]), cents(r["total_usd"])), "the lines differ for " + r["company"])
        need(all(int(level[f"at_{n}"]) == at[n] for n in LEVELS), "the levels differ for " + r["company"])
        found[r["company"]] = dict(at=at, any=len(own), total=total, top=own[0], lines=lines[r["company"]])
    return found


def whole(c):
    """Whole dollars, rounded to the nearest."""
    return usd(int((Decimal(c) / 100).quantize(Decimal(1), ROUND_HALF_UP)) * 100)


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those added since."""
    since, by, who = {tuple(k) for k in case["posted"]["lines_added_since"]}, defaultdict(int), case["companies"][0]
    mine = [l for l in t["LINES.tsv"] if l["company"] == who]
    need(len(since & {(l["filing"], l["filing_line"]) for l in mine}) == len(since), "a line added since the posting is missing")
    for l in mine:
        if (l["filing"], l["filing_line"]) not in since:
            by[l["bioguide"]] += cents(l["signed_usd"])
    own = [v for v in by.values() if v > 0]
    row = {**n[who], "at": {k: sum(v >= k * 100 for v in own) for k in LEVELS}, "any": len(own), "total": sum(by.values())}
    need((row["at"][case["level"]], row["total"]) == (case["posted"]["members"], cents(case["posted"]["usd"])), "the numbers as posted differ")
    return {**n, who: row}


def corrected(case, n, was):
    a = case["companies"][0]
    now, then, level = n[a], was[a], case["level"]
    return (f"**Corrected on December 30, 2026:** it is {now['at'][level]} members and {usd(now['total'])} for {a}. The page said {then['at'][level]} and {usd(then['total'])}, because on 20 gift lines "
            f"in 12 reports, of Mike Lee's leadership PAC and of 10 members of the House, employer and job stand in each other's columns, and the count had looked for {a} in the employer column only. "
            f"New at $40,000 are Brian Mast ($54,000) and Don Beyer ($45,000). The picture above has the numbers of December 30; [the picture as posted on December 21, 2026](#the-card-as-posted-on-december-21-2026) stands further down.")


def spec(case, n):
    return dict(pair=[dict(label=c, value=str(n[c]["at"][case["level"]])) for c in case["companies"]],
                rows=[dict(label=c, value=whole(n[c]["total"])) for c in case["companies"]],
                **{k: case[k] for k in ("counts", "measure", "principle", "source")})


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    return ("\n".join([f"{r['label']} · {r['value']}" for r in s["pair"]] + [s["counts"], s["measure"]] +
                      [f"{r['label']} · {r['value']}" for r in s["rows"]] + [s["principle"], s["source"]]) + "\n").encode()


def finding(case, n):
    """The title: what was found, with its size."""
    a, b = case["companies"]
    level = case["level"]
    if n[b]["at"][level]:
        raise ValueError("the title says no member for the second company")
    return f"{n[a]['at'][level]} members of Congress have ${level:,} or more from people who list {a} as their employer, and no member has that much from people who list {b}"


def page_head(case, n):
    """What stands between the first paragraph and the account: the tables, the sources, the check, the limits, the maker."""
    b = case["companies"][1]
    return (
        "- **The tables behind the card:** [the two companies](COMPANIES.tsv), [every filing line](LINES.tsv), [the same count at nine levels](THRESHOLDS.tsv), "
        "[the names counted](NAME_RULES.tsv), [the count made again](RECOUNT.tsv).\n"
        "- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing.\n"
        "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). "
        "It checks every file, counts again, draws the card and compares it.\n"
        f"- **What it does not show:** that {b}'s people gave nothing: {n[b]['any']} members have gifts from them, the highest {usd(n[b]['top'])}. Why anyone gave. "
        "That the company gave: the gifts are the people's own. All of its limits are in [LIMITS.md](LIMITS.md).\n"
        "- **Who made it:** scripts and AI models. Not checked by a person.")


def readme(t, case, n, was):
    a, b = case["companies"]
    rows = "\n".join(f"| {c} | {n[c]['at'][case['level']]} | {n[c]['any']} | {usd(n[c]['total'])} | {usd(n[c]['top'])} |" for c in case["companies"])
    levels = "\n".join(f"| ${v:,} | {n[a]['at'][v]} | {n[b]['at'][v]} |" for v in LEVELS)
    rules = "\n".join(f"| {r['company']} | {r['employer_as_filed']} | {usd(cents(r['usd']))} |" for r in t["NAME_RULES.tsv"])
    return finish(f"""# {finding(case, n)}

![The card of December 30, 2026: {finding(case, n)}](CARD_2026-12-30.png)

{corrected(case, n, was)}

{n[a]['at'][case['level']]} members of Congress have $40,000 or more in campaign gifts from people who list {a} as their employer. For {b} it is {'no member' if not n[b]['at'][case['level']] else n[b]['at'][case['level']]}. Gifts since Jan. 1, 2025, to the campaign committees and leadership PACs of the 532 sitting members, in reports received through Dec. 9, 2026.

{page_head(case, n)}

| Company the givers list | Members at $40,000 or more | Members with any such gift | All gifts | Highest member |
| --- | ---: | ---: | ---: | ---: |
{rows}

The card rounds the two sums to whole dollars.

## At other amounts

| Members at or above | {a} | {b} |
| ---: | ---: | ---: |
{levels}

## Where the numbers come from

There is no new count here. The rows are those of the two companies in the [entry on the {n[case['companies'][0]]['at'][case['level']]} members](../LD1/), byte for byte: COMPANIES.tsv, THRESHOLDS.tsv and NAME_RULES.tsv from the files of the same name, LINES.tsv from ../LD1/LINES_TOP_COMPANIES.tsv. To take them out again:

    head -1 ../LD1/COMPANIES.tsv; awk -F'\\t' '$2=="{a}" || $2=="{b}"' ../LD1/COMPANIES.tsv
    head -1 ../LD1/LINES_TOP_COMPANIES.tsv; awk -F'\\t' '$1=="{a}" || $1=="{b}"' ../LD1/LINES_TOP_COMPANIES.tsv

LINES.tsv holds {len(t['LINES.tsv']):,} filing lines, {n[a]['lines']:,} for {a} and {n[b]['lines']:,} for {b}, each with its filing, line and address. The script below adds them up by member and gets every number above.

## Name rules

| Company | Employer as filed | Gifts |
| --- | --- | ---: |
{rules}

## The card as posted on December 21, 2026

![The card as posted on {case['posted']['day']}: {finding(case, was)}](CARD.png)

## What counts

- Personal gifts of people, by the employer on the recipient's report. They are not gifts of the company, and the filings do not show why anyone gave.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off.
- No PAC or ad money.
""").encode()


def limits(case, n):
    a, b = case["companies"]
    return f"""# Limits

- These are personal gifts of people who list the company as their employer. They are not gifts of the company.
- The count does not show why the gifts were made.
- The gap is about large sums. {b} is not at zero below $40,000: {n[b]['any']} members have gifts from people who list it, {n[b]['at'][1000]} of them $1,000 or more and {n[b]['at'][20000]} of them $20,000 or more. The highest has {usd(n[b]['top'])}.
- Raphael Warnock stands at exactly $40,000 for {a}. Bill Foster stands at $53,000, and another $3,500 to him is marked for refund and left out.
- Gifts that a committee only flags for a possible refund or reattribution stay in, as in ../LD1.
- An employee who lists another employer, or none, is not counted.
- On two lines of FEC report 2027443, gifts to Vicente Gonzalez, $1,666.67, {b} stands in the job column. They are not counted. With them he has $8,966.67 from people who list {b}.
- Joint fundraising shares count as allocated. What a member keeps after shared costs is not known.
- The reports end on different dates. Most run through Nov. 23, 2026, and some end Sept. 30. All were received by Dec. 9, 2026.
""".encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    n = recount(t, case)
    was = as_posted(t, case, n)
    now, s = spec(case, n), spec(case, was)                    # the tables hold the corrected count, the picture stays as posted
    a, level = case["companies"][0], case["level"]
    facts = labels(now) + (f"Corrected on December 30, 2026: {n[a]['at'][level]} members and {usd(n[a]['total'])}. The picture of December 30 shows this in whole dollars. "
                           f"The picture posted on {case['posted']['day']} shows {was[a]['at'][level]} and {whole(was[a]['total'])}.\n").encode()
    image, boxes = duel_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    duel_art.render(now, fonts)[0].save(fixed, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts,
            "README.md": readme(t, case, n, was), "LIMITS.md": limits(case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["company", "members_40000", "total_usd"], [dict(company=c, members_40000=n[c]["at"][case["level"]],
                                 total_usd=f"{Decimal(n[c]['total']) / 100:.2f}") for c in case["companies"]])}
