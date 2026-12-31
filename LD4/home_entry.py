"""Senators with a gift from their own state, by the giver's employer, counted from the public tables beside this file."""
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

from common import card, cents, finish, labels, need, read, rows_of, seat, table, text, usd

TABLES = {"COMPANIES.tsv": ("company company_state_left_out senators senators_with_a_gift_from_home senators_usd senators_usd_from_home house "
                            "house_with_a_gift_from_home house_usd house_usd_from_home"),
          "SENATORS_57.tsv": "place bioguide name party state usd gift_lines usd_from_home",
          "FROM_HOME.tsv": "company name party state chamber usd_from_home usd",
          "WHERE_THE_GIVERS_LIVE.tsv": "state usd share_pct",
          "LINES.tsv": ("company bioguide member_state chamber committee_id filing filing_line kind donor employer signed_usd date city state zip public_url"),
          "NAME_RULES.tsv": "company employer_as_filed usd"}
TEXTS = ("README.md", "LIMITS.md")
STATES = {"CA": "California", "WA": "Washington", "NY": "New York"}


def recount(t, case):
    left = {r["company"]: r["company_state_left_out"] for r in t["COMPANIES.tsv"]}
    rules = {(r["company"], r["employer_as_filed"]) for r in t["NAME_RULES.tsv"]}
    total, home, where, seen, lines = defaultdict(int), defaultdict(int), defaultdict(int), set(), Counter()
    for l in t["LINES.tsv"]:
        c = cents(l["signed_usd"])
        need((l["company"], l["employer"]) in rules, "an employer outside the name rules")
        need(l["member_state"] != left[l["company"]] and l["chamber"] in ("House", "Senate") and l["date"] >= "20250101" and c, "a line outside the count")
        need(len(l["state"]) == 2 and l["state"].isalpha() or not l["state"] and l["company"] not in case["shown"], "a line without a state")
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        key = l["company"], l["chamber"], l["bioguide"]
        total[key] += c
        lines[key] += 1
        if l["state"] == l["member_state"]:
            home[key] += c
        if l["company"] == case["leader"] and l["chamber"] == "Senate":
            where[l["state"]] += c
    found = {}
    for r in t["COMPANIES.tsv"]:
        row = {}
        for chamber, word in (("Senate", "senators"), ("House", "house")):
            have = {k: c for k, c in total.items() if k[:2] == (r["company"], chamber) and c > 0}
            near = {k: home[k] for k in have if home.get(k, 0) > 0}
            row |= {word: len(have), word + "_with_a_gift_from_home": len(near), word + "_usd": sum(have.values()), word + "_usd_from_home": sum(near.values())}
        need(all((f"{Decimal(v) / 100:.2f}" if "usd" in k else str(v)) == r[k] for k, v in row.items()), "the lines differ for " + r["company"])
        found[r["company"]] = row
    own = {k[2]: c for k, c in total.items() if k[:2] == (case["leader"], "Senate") and c > 0}
    people = t["SENATORS_57.tsv"]
    need({p["bioguide"]: cents(p["usd"]) for p in people} == own and len(people) == len(own), "the senators differ")
    need(all(int(p["gift_lines"]) == lines[case["leader"], "Senate", p["bioguide"]] and
             cents(p["usd_from_home"]) == home.get((case["leader"], "Senate", p["bioguide"]), 0) for p in people), "a senator's lines differ")
    money = [cents(p["usd"]) for p in people]
    need(money == sorted(money, reverse=True) and [int(p["place"]) for p in people] == list(range(1, len(people) + 1)), "order of the senators")
    listed = Counter((r["company"], r["chamber"]) for r in t["FROM_HOME.tsv"])
    need(all(listed[c, ch] == found[c][w + "_with_a_gift_from_home"] for c in found for ch, w in (("Senate", "senators"), ("House", "house"))), "FROM_HOME differs")
    need({r["state"]: cents(r["usd"]) for r in t["WHERE_THE_GIVERS_LIVE.tsv"]} == {k: v for k, v in where.items() if v}, "where the givers live")
    gifts = [cents(l["signed_usd"]) for l in t["LINES.tsv"] if l["company"] == case["leader"] and l["chamber"] == "Senate" and cents(l["signed_usd"]) > 0]
    small = [cents(l["signed_usd"]) for l in t["LINES.tsv"] if l["company"] in ("Google", "Amazon") and l["chamber"] == "Senate"
             and l["state"] == l["member_state"] and cents(l["signed_usd"]) > 0]
    return dict(found=found, people=people, where=where, gifts=len(gifts), middle=int(median(gifts)), small=len(small),
                under=round(100 * sum(c <= 5000 for c in small) / len(small)), left=left)


def as_posted(t, case, n):
    """The leader's row as the posted picture shows it: the same lines without those added since."""
    since, by = {tuple(k) for k in case["posted"]["lines_added_since"]}, defaultdict(int)
    mine = [l for l in t["LINES.tsv"] if l["company"] == case["leader"] and l["chamber"] == "Senate"]
    need(len(since & {(l["filing"], l["filing_line"]) for l in mine}) == len(since), "a line added since the posting is missing")
    for l in mine:
        if (l["filing"], l["filing_line"]) not in since:
            by[l["bioguide"]] += cents(l["signed_usd"])
    row = {**n["found"][case["leader"]], "senators": sum(c > 0 for c in by.values()), "senators_usd": sum(c for c in by.values() if c > 0)}
    need((row["senators"], row["senators_usd"]) == (case["posted"]["senators"], cents(case["posted"]["usd"])), "the numbers as posted differ")
    return {**n["found"], case["leader"]: row}


def corrected(page, case, new, old):
    """The line on the correction, with the numbers now and the numbers as posted."""
    line = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")]
    need(len(line) == 1 and new in line[0] and old in line[0], "the README does not say what was corrected")


def spec(case, f):
    need(f[case["leader"]]["senators_with_a_gift_from_home"] == 0, "the title says that not one gift came from home")
    words = dict(n=f[case["leader"]]["senators"], total=usd(f[case["leader"]]["senators_usd"]))
    rows = sorted(({"label": c, "value": str(f[c]["senators_with_a_gift_from_home"]), "of": str(f[c]["senators"])} for c in case["shown"]),
                  key=lambda r: -int(r["value"]))
    return {**{k: case[k].format(**words) for k in ("kicker", "name", "measure", "principle", "limits", "source")}, "mark": case["leader"], "rows": rows}


def readme(raw, t, case, n):
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    f, who = n["found"], n["people"]
    first = [f"| {c} | {STATES[n['left'][c]]} | {r['senators']} | {r['senators_with_a_gift_from_home']} | {usd(r['senators_usd_from_home'])} |" for c, r in f.items()]
    second = [f"| {p['place']} | {p['name']} | {seat(p)} | {usd(cents(p['usd']))} | {usd(cents(p['usd_from_home']))} |" for p in who]
    need(rows_of(page) == first + second, "a README table differs from the recount")
    lead, party = f[case["leader"]], Counter(p["party"] for p in who)
    share = (Decimal(n["where"]["CA"]) * 100 / lead["senators_usd"]).quantize(Decimal("0.1"), ROUND_HALF_UP)
    for words in (f"{lead['senators']} senators from outside California have {usd(lead['senators_usd'])} from people",
                  f"{party['R']} Republicans, {party['D']} Democrats and {party['I']} independent, from {len({p['state'] for p in who})} states",
                  ", ".join(f"{k} {usd(v)}" for k, v in sorted(n["where"].items(), key=lambda kv: -kv[1]) if v) + f". California is {share}%",
                  f"Of the {n['gifts']} gifts to the {lead['senators']}, the middle one is {usd(n['middle'])}",
                  f"Of the {n['small']} gifts that Google's and Amazon's people gave to senators from home, {n['under']}% are $50 or less",
                  f"{lead['house']} House members from outside California have {usd(lead['house_usd'])}", f"the {len(t['LINES.tsv']):,} filing lines"):
        need(words in page, "the README does not say: " + words)
    need(page.startswith(f"# {lead['senators']} senators from outside California have gifts from people"), "the README title differs from the recount")
    was = as_posted(t, case, n)[case["leader"]]
    corrected(page, case, f"it is {lead['senators']} senators and {usd(lead['senators_usd'])}.", f"said {was['senators']} and {usd(was['senators_usd'])}, because")
    return finish(page).encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    n = recount(t, case)
    now, was = spec(case, n["found"]), spec(case, as_posted(t, case, n))       # the tables hold the corrected count, the picture stays as posted
    a, b = n["found"][case["leader"]], as_posted(t, case, n)[case["leader"]]
    facts = labels(now) + (f"Corrected on December 30, 2026: {a['senators']} senators and {usd(a['senators_usd'])}. The picture of December 30 shows this. "
                           f"The picture posted on {case['posted']['day']} shows {b['senators']} and {usd(b['senators_usd'])}.\n").encode()
    rows = [dict(company=c, senators=r["senators"], from_home=r["senators_with_a_gift_from_home"]) for c, r in n["found"].items()]
    return {**raw, **card(was, fonts), "CARD_2026-12-30.png": card(now, fonts)["CARD.png"], "CAPTION_FACTS.txt": facts, "README.md": readme(raw, t, case, n), "INPUT.json": text(case), "RECOUNT.tsv": table(["company", "senators", "from_home"], rows)}
