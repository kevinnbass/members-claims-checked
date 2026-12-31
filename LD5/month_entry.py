"""Gifts by month from the people of one employer, counted from the public tables beside this file."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO

import month_art
from common import cents, finish, need, read, rows_of, seat, table, text, usd

ALSO = ("month_art.py",)
TABLES = {"MONTHS.tsv": None,
          "LINES.tsv": "company month member party state chamber bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url",
          "SEPTEMBER_EMPLOYERS.tsv": "place employer usd spellings", "BIGGEST_MONTHS.tsv": "place employer month usd",
          "SEPTEMBER_GIVERS.tsv": "place giver names_as_filed members usd",
          "SEPTEMBER_MEMBERS.tsv": "place bioguide name party state chamber september_usd since_2025_usd seat_on_the_ballot fec_candidate_id",
          "NAME_RULES.tsv": "company employer_as_filed", "REPORTS.tsv": "committee_id filing received cov_from cov_through"}
TEXTS = ("README.md", "LIMITS.md")
COMPANIES = ["Anthropic", "Blackstone", "Apollo", "KKR", "Jane Street", "Google (Alphabet)", "Nvidia"]
TABLES["MONTHS.tsv"] = "\t".join(["month"] + COMPANIES + ["reports"])


def tables(raw):
    """MONTHS.tsv has company names with blanks as columns, so its header is compared by tabs."""
    need(raw["MONTHS.tsv"].decode().splitlines()[0] == TABLES["MONTHS.tsv"], "wrong columns in MONTHS.tsv")
    out = read({k: v for k, v in raw.items() if k != "MONTHS.tsv"}, {k: v for k, v in TABLES.items() if k != "MONTHS.tsv"}, TEXTS)
    head, *rest = [r.split("\t") for r in raw["MONTHS.tsv"].decode().splitlines()]
    need(rest and all(len(r) == len(head) for r in rest), "ragged MONTHS.tsv")
    return {**out, "MONTHS.tsv": [dict(zip(head, r)) for r in rest]}


def named(month):
    return f"{month_art.MONTHS[int(month[5:]) - 1]} {month[:4]}"


def recount(t, case):
    who, top = case["leader"], case["month"]
    rules = {(r["company"], r["employer_as_filed"]) for r in t["NAME_RULES.tsv"]}
    reports = {r["filing"] for r in t["REPORTS.tsv"]}
    need(len(reports) == len(t["REPORTS.tsv"]), "a report appears twice")
    straight = defaultdict(int)                          # the leader's months by direct gifts alone, refunds off
    month, member, ever, giver, seen = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int), set()
    alias = {n: g["giver"] for g in t["SEPTEMBER_GIVERS.tsv"] for n in g["names_as_filed"].split(" | ")}
    for l in t["LINES.tsv"]:
        c = cents(l["signed_usd"])
        need((l["company"], l["employer"]) in rules, "an employer outside the name rules")
        need(l["filing"] in reports and (l["filing"], l["filing_line"]) not in seen, "a line appears twice or from a report not listed")
        seen.add((l["filing"], l["filing_line"]))
        need(c and l["date"] >= "20250101" and l["month"] == f"{l['date'][:4]}-{l['date'][4:6]}", "a line outside its month")
        month[l["company"], l["month"]] += c
        if l["company"] == who:
            ever[l["bioguide"]] += c
            straight[l["month"]] += c if l["kind"] != "joint" else 0
            if l["month"] == top:
                member[l["bioguide"]] += c
                giver[alias.get(l["donor"], "?" + l["donor"])] += c
    rows = t["MONTHS.tsv"]
    need(all(cents(r[who]) == month.get((who, r["month"]), 0) for r in rows) and {m for c, m in month if c == who} <= {r["month"] for r in rows}, "the lines differ from the months")
    by = {r["month"]: cents(r[who]) for r in rows}
    [now] = [r for r in rows if r["month"] == top]
    need(all(month[c, top] == cents(now[c]) for c in COMPANIES), "another company's lines differ in the month")
    need(all(v < by[top] for m, v in by.items() if m != top), "another month is higher")
    year = sum(v for m, v in by.items() if m[:4] == case["year"])
    need(sum(m[:4] == case["year"] for m in by) == 12, "twelve months of the bracket")
    firms = t["SEPTEMBER_EMPLOYERS.tsv"]
    money = [cents(r["usd"]) for r in firms]
    need(money == sorted(money, reverse=True) and money[0] > money[1] > money[2] and firms[0]["employer"] == who and money[0] == by[top], "order of the employers")
    second = firms[1]["employer"]
    need(second in COMPANIES and month[second, top] == money[1], "the second place")
    big = t["BIGGEST_MONTHS.tsv"]
    sums = [cents(r["usd"]) for r in big]
    need(sums == sorted(sums, reverse=True) and (big[0]["employer"], big[0]["month"]) == (who, top) and
         all(cents(r["usd"]) == by[r["month"]] for r in big if r["employer"] == who), "the biggest months")
    people = t["SEPTEMBER_MEMBERS.tsv"]
    need(all(cents(p["september_usd"]) == member.get(p["bioguide"], 0) and cents(p["since_2025_usd"]) == ever[p["bioguide"]] for p in people)
         and {b for b, v in member.items() if v > 0} <= {p["bioguide"] for p in people}, "the members differ")
    given = {g["giver"]: cents(g["usd"]) for g in t["SEPTEMBER_GIVERS.tsv"]}
    need(all(given.get(g) == v for g, v in giver.items() if v > 0) and sum(given.values()) == by[top], "the givers differ")
    got = [p for p in people if cents(p["september_usd"]) > 0]
    late = [p for p in got if p["chamber"] == "Senate" and p["seat_on_the_ballot"] in ("2028", "2030")]
    total = lambda ps: sum(cents(p["september_usd"]) for p in ps)
    return dict(by=by, year=year, direct=straight[top], direct_year=sum(v for m, v in straight.items() if m[:4] == case["year"]), top=by[top], second=(second, money[1]), givers=sum(v > 0 for v in giver.values()), got=got, late=late, total=total,
                pale=[r["month"] for r in rows if r["reports"] != "complete"])


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those added since."""
    since, by, straight = {tuple(k) for k in case["posted"]["lines_added_since"]}, dict(n["by"]), n["direct_year"]
    mine = [l for l in t["LINES.tsv"] if l["company"] == case["leader"] and (l["filing"], l["filing_line"]) in since]
    need(len(mine) == len(since), "a line added since the posting is missing")
    for l in mine:
        by[l["month"]] -= cents(l["signed_usd"])
        straight -= cents(l["signed_usd"]) if l["month"][:4] == case["year"] and l["kind"] != "joint" else 0
    year = sum(v for m, v in by.items() if m[:4] == case["year"])
    need((year, straight, by[case["month"]]) == (cents(case["posted"]["year_usd"]), cents(case["posted"]["year_direct_usd"]), n["top"]), "the numbers as posted differ")
    return {**n, "by": by, "year": year, "direct_year": straight}


def spec(case, n):
    whole = lambda c: usd(c // 100 * 100)               # whole dollars on the card, the cents stand in the tables
    need(n["pale"] == case["pale"], "months whose reports are not complete")
    need(case["name"].startswith(f"${Decimal(n['top']) / 10**8:.1f} million "), "the title differs from the month")
    words = dict(year=case["year"], year_usd=whole(n["year"]), second=n["second"][0], second_usd=whole(n["second"][1]), month=named(case["month"]).split()[0],
                 direct=whole(n["direct"]), direct_year=whole(n["direct_year"]))
    return {**{k: case[k].format(**words) for k in ("kicker", "name", "measure", "span_label", "pale_note", "second", "principle", "limits", "source")},
            "mark_value": whole(n["top"]), "rows": [dict(label=named(m), value=whole(v)) for m, v in n["by"].items()], "mark": named(case["month"]),
            "span": [named(case["year"] + "-01"), named(case["year"] + "-12")], "pale": [named(m) for m in n["pale"]]}


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    return ("\n".join([s["name"], s["measure"], f"{s['mark']} · {s['mark_value']}"] + [s[k] for k in ("span_label", "pale_note", "second", "principle", "limits", "source")]) + "\n").encode()


def readme(raw, t, case, n):
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    months = [f"| {named(r['month'])} | {usd(cents(r['Anthropic']))} | {usd(cents(r['Jane Street']))} | {usd(cents(r['Blackstone']))} | {usd(cents(r['Google (Alphabet)']))} |" for r in t["MONTHS.tsv"]]
    firms = [f"| {r['place']} | {r['employer']} | {usd(cents(r['usd']))} |" for r in t["SEPTEMBER_EMPLOYERS.tsv"][:10]]
    big = [f"| {r['place']} | {r['employer']} | {named(r['month'])} | {usd(cents(r['usd']))} |" for r in t["BIGGEST_MONTHS.tsv"][:10]]
    got = [f"| {p['place']} | {p['name']} | {seat(p)} | {usd(cents(p['september_usd']))} | {usd(cents(p['since_2025_usd']))} | {p['seat_on_the_ballot']} |" for p in t["SEPTEMBER_MEMBERS.tsv"][:25]]
    shown, want = rows_of(page), months + firms + big + got
    need(len(shown) == len(want), "a README table has another length")
    for a, b in zip(shown, want):
        need(a.upper() == b.upper(), f"a README row differs from the recount: {a} | {b}")
    party = {k: sum(cents(p["september_usd"]) for p in t["SEPTEMBER_MEMBERS.tsv"] if p["party"] == k) for k in "DR"}
    senate = [p for p in t["SEPTEMBER_MEMBERS.tsv"] if p["chamber"] == "Senate"]
    share = (Decimal(100) * n["total"](n["late"]) / n["total"](senate)).quantize(Decimal("0.1"), ROUND_HALF_UP)
    line, was = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")], case["posted"]
    need(len(line) == 1 and f"All of {case['year']} is {usd(n['year'])}, {usd(n['direct_year'])} of it in direct gifts. The page said {usd(cents(was['year_usd']))} and {usd(cents(was['year_direct_usd']))}, because" in line[0],
         "the README does not say what was corrected")
    for words in (f"{named(case['month'])}: {usd(n['top'])} in one month", f"In all of {case['year']} such gifts came to {usd(n['year'])}.",
                  f"alone is {Decimal(n['top']) / n['year']:.1f} times that",
                  f"it is {usd(n['direct'])} in {named(case['month'])} against {usd(n['direct_year'])} in {case['year']}", f"{n['givers']} people. That is about ${round(n['top'] / 3000000):,},000 a day",
                  f"{len(n['got'])} members of Congress. {usd(party['D'])} went to Democrats and {usd(party['R'])} to Republicans.",
                  f"Senators got {usd(n['total'](senate))}. {usd(n['total'](n['late']))} of it, {share}%, went to {len(n['late'])} senators",
                  f"LINES.tsv holds {len(t['LINES.tsv']):,} filing lines", f"the {len(t['REPORTS.tsv']):,} reports read"):
        need(words in page, "the README does not say: " + words)
    return finish(page).encode()


def files(raw, case, fonts):
    t = tables(raw)
    n = recount(t, case)
    now, s = spec(case, n), spec(case, as_posted(t, case, n))      # the tables hold the corrected count, the picture stays as posted
    facts = labels(now) + (f"Corrected on December 30, 2026: {usd(n['year'])} in all of {case['year']}, {usd(n['direct_year'])} in direct gifts. The picture of December 30 shows this in whole dollars. "
                           f"The picture posted on {case['posted']['day']} shows {s['span_label'].split(': ')[1]} and {usd(cents(case['posted']['year_direct_usd']) // 100 * 100)}.\n").encode()
    image, boxes = month_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    month_art.render(now, fonts)[0].save(fixed, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts,
            "README.md": readme(raw, t, case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["month", "usd"], [dict(month=m, usd=f"{Decimal(v) / 100:.2f}") for m, v in n["by"].items()])}
