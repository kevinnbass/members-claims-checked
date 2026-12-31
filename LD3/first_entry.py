"""Members for whom one employer's people gave the most, counted from the public tables beside this file."""
from collections import Counter, defaultdict
import re

from common import card, cents, finish, labels, need, read, rows_of, seat, table, text, usd

TABLES = {"EVERY_MEMBER_TOP_3.tsv": "bioguide name party state chamber employer_1 usd_1 flagged_not_counted_1 employer_2 usd_2 flagged_not_counted_2 "
                                    "employer_3 usd_3 flagged_not_counted_3 anthropic_usd anthropic_flagged_not_counted counted_as_first",
          "FIRST_BY_EMPLOYER.tsv": "employer members",
          "MEMBERS_FIRST.tsv": "place bioguide name party state chamber anthropic_usd next_employer next_usd",
          "FIRST_BY_EMPLOYER_DIRECT.tsv": "employer members",
          "MEMBERS_FIRST_DIRECT.tsv": "place bioguide name party state chamber anthropic_usd next_employer next_usd",
          "SPELLINGS_BY_MEMBER.tsv": "bioguide name place employer as_filed usd filing filing_line donor note"}
TEXTS = ("README.md", "LIMITS.md")


def recount(t, case):
    everyone = {r["bioguide"]: r for r in t["EVERY_MEMBER_TOP_3.tsv"]}
    need(len(everyone) == len(t["EVERY_MEMBER_TOP_3.tsv"]) == case["members"], "sitting members")
    spelled, flagged = defaultdict(int), defaultdict(int)
    for r in t["SPELLINGS_BY_MEMBER.tsv"]:
        need(r["employer"] == everyone[r["bioguide"]]["employer_" + r["place"]], "a spelling under another employer")
        spelled[r["bioguide"], r["place"]] += cents(r["usd"])
        if r["note"].startswith("taken off"):
            need(cents(r["usd"]) < 0 and r["filing"] and r["filing_line"], "a gift taken off without its filing line")
            if "flags this gift" in r["note"]:
                flagged[r["bioguide"], r["place"]] -= cents(r["usd"])
    first, ties = Counter(), 0
    for b, r in everyone.items():
        money = [cents(r["usd_" + i]) if r["usd_" + i] else 0 for i in "123"]
        need(money == sorted(money, reverse=True) and money[0] > 0, "order of the employers of " + r["name"])
        need(all(spelled[b, i] == m for i, m in zip("123", money)), "the spellings do not add up for " + r["name"])
        need(all(flagged[b, i] == (cents(r["flagged_not_counted_" + i]) if r["flagged_not_counted_" + i] else 0) for i in "123"), "a flagged gift has no line for " + r["name"])
        if money[0] == money[1]:
            need(case["leader"] not in (r["employer_1"], r["employer_2"]), "the leader ties for " + r["name"])
            ties, counts_for = ties + 1, ""
        else:
            counts_for = r["employer_1"]
            first[counts_for] += 1
        need(r["counted_as_first"] == counts_for, "the table counts another first employer for " + r["name"])
    listed = {r["employer"]: int(r["members"]) for r in t["FIRST_BY_EMPLOYER.tsv"]}
    need(listed == dict(first) and list(listed.values()) == sorted(listed.values(), reverse=True), "the counts by employer differ")
    order = list(listed)
    need(listed[order[case["bars"] - 1]] > listed[order[case["bars"]]], "the last bar shares its place with an employer left off")
    people = t["MEMBERS_FIRST.tsv"]
    need({p["bioguide"] for p in people} == {b for b, r in everyone.items() if r["employer_1"] == case["leader"]}, "the members differ")
    for p in people:
        r = everyone[p["bioguide"]]
        need((p["anthropic_usd"], p["next_employer"].upper(), p["next_usd"]) == (r["usd_1"], r["employer_2"].upper(), r["usd_2"]) and
             r["anthropic_usd"] == r["usd_1"], "a member's row differs: " + p["name"])
    money = [cents(p["anthropic_usd"]) for p in people]
    need(money == sorted(money, reverse=True) and [int(p["place"]) for p in people] == list(range(1, len(people) + 1)), "order of the members")
    # The cut without the shares of joint funds: its two tables must agree with each other and with the members.
    direct = {r["employer"]: int(r["members"]) for r in t["FIRST_BY_EMPLOYER_DIRECT.tsv"]}
    alone = t["MEMBERS_FIRST_DIRECT.tsv"]
    money = [cents(p["anthropic_usd"]) for p in alone]
    need(list(direct.values()) == sorted(direct.values(), reverse=True) and list(direct)[0] == case["leader"] and direct[case["leader"]] == len(alone) == len({p["bioguide"] for p in alone}), "the counts by direct gifts differ")
    need(list(direct.values())[1] < len(alone) and sum(direct.values()) <= case["members"], "the leader is not first by direct gifts")
    need(money == sorted(money, reverse=True) and all(p["bioguide"] in everyone and cents(p["next_usd"]) < cents(p["anthropic_usd"]) for p in alone), "a member by direct gifts")
    new = [p["name"] for p in alone if p["bioguide"] not in {q["bioguide"] for q in people}]
    return dict(direct=direct, alone=alone, new=new, first=listed, top=order[:case["bars"]], people=people, ties=ties)


def as_posted(case, n):
    """The count as the posted picture shows it: without the members added since."""
    since, who = set(case["posted"]["members_added_since"]), case["leader"]
    need(all(since <= {p["bioguide"] for p in n[k]} for k in ("people", "alone")), "a member added since the posting is missing")
    was = {**n, "first": {**n["first"], who: n["first"][who] - len(since)}, "direct": {**n["direct"], who: n["direct"][who] - len(since)}}
    need((was["first"][who], was["direct"][who]) == (case["posted"]["members"], case["posted"]["direct"]), "the numbers as posted differ")
    return was


def spec(case, n):
    need(n["top"][0] == case["leader"], "another employer leads")
    second = list(n["direct"])[1]
    return {**{k: case[k].format(n=n["first"][case["leader"]], leader=case["leader"], direct=n["direct"][case["leader"]], second=second, second_direct=n["direct"][second]) for k in ("kicker", "name", "measure", "principle", "limits", "source")}, "mark": case["leader"],
            "rows": [dict(label=case["short"].get(k, k), value=str(n["first"][k])) for k in n["top"]]}


def readme(raw, case, n):
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    shown = rows_of(page)
    names = lambda v: v.replace("(all firms of the name)", ", all firms of the name").replace(" ,", ",").upper()
    head = shown[:len(shown) - len(n["people"])]
    need([names(r) for r in head] == [names(f"| {k} | {v} |") for k, v in list(n["first"].items())[:len(head)]], "the first README table differs")
    second = [f"| {p['place']} | {p['name']} | {seat(p)} | {usd(cents(p['anthropic_usd']))} | {p['next_employer']} | {usd(cents(p['next_usd']))} |" for p in n["people"]]
    plain = lambda rows: [re.sub(r",? (?:INC|LLC|LLP)\.? \| \$", " | $", r.upper()) for r in rows]        # the page may drop these endings
    need(plain(shown[len(head):]) == plain(second), "the second README table differs")
    party, chamber = Counter(p["party"] for p in n["people"]), Counter(p["chamber"] for p in n["people"])
    line = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")]
    need(len(line) == 1 and f"it is {len(n['people'])} members, and {len(n['alone'])} by direct gifts alone. The page said {case['posted']['members']} and {case['posted']['direct']}, because" in line[0],
         "the README does not say what was corrected")
    for p in (p for p in n["people"] if p["bioguide"] in case["posted"]["members_added_since"]):
        need(f"With it {p['name'].split()[-1]} has {usd(cents(p['anthropic_usd']))} from {case['leader']}'s people, more than from {p['next_employer']}'s, {usd(cents(p['next_usd']))}." in line[0], "the README does not give the sums of the member added since")
    need(page.startswith(f"# For {len(n['people'])} members of Congress"), "the README title differs from the recount")
    for words in (f"{len(n['people'])} members of Congress have more money", f"With them {n['top'][1]} is second, with {n['first'][n['top'][1]]}.",
                  f"By direct gifts alone {case['leader']} is first for {n['direct'][case['leader']]} members and {list(n['direct'])[1]} for {list(n['direct'].values())[1]}.",
                  f"{chamber['Senate']} senators and {chamber['House']} members of the House. {party['D']} Democrats and {party['R']} Republicans."):
        need(words in page, "the README does not say: " + words)
    row = "By direct gifts alone it is " + ", ".join(f"{k} {v}" for k, v in list(n["direct"].items())[:8]) + "."
    need(row.upper() in page.upper(), "the README does not name the direct cut")                         # the page writes one name in small letters
    need(f"For {n['ties']} members two employers tie" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name the ties")
    alone = Counter(p["chamber"] for p in n["alone"])
    need(f"for {len(n['alone'])} members ({alone['Senate']} senators and {alone['House']} in the House)" in raw["LIMITS.md"].decode("utf-8") and
         f"{len(n['alone']) - len(n['new'])} of the {len(n['alone'])} are among the {len(n['people'])}" in raw["LIMITS.md"].decode("utf-8") and all(x in raw["LIMITS.md"].decode("utf-8") for x in n["new"]), "the LIMITS do not name the direct cut")
    return finish(page).encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    n = recount(t, case)
    now, s = spec(case, n), spec(case, as_posted(case, n))      # the tables hold the corrected count, the picture stays as posted
    facts = labels(now) + (f"Corrected on December 30, 2026: {len(n['people'])} members, {len(n['alone'])} by direct gifts alone. The picture of December 30 shows this. "
                           f"The picture posted on {case['posted']['day']} shows {case['posted']['members']} and {case['posted']['direct']}.\n").encode()
    return {**raw, **card(s, fonts), "CARD_2026-12-30.png": card(now, fonts)["CARD.png"], "CAPTION_FACTS.txt": facts, "README.md": readme(raw, case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["employer", "members"], [dict(employer=k, members=n["first"][k]) for k in n["top"]])}
