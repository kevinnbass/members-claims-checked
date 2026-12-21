"""Members for whom one employer's people gave the most, counted from the public tables beside this file."""
from collections import Counter, defaultdict
import re

from common import card, cents, finish, need, read, rows_of, seat, table, text, usd

TABLES = {"EVERY_MEMBER_TOP_3.tsv": "bioguide name party state chamber employer_1 usd_1 flagged_not_counted_1 employer_2 usd_2 flagged_not_counted_2 "
                                    "employer_3 usd_3 flagged_not_counted_3 anthropic_usd anthropic_flagged_not_counted counted_as_first",
          "FIRST_BY_EMPLOYER.tsv": "employer members",
          "MEMBERS_FIRST.tsv": "place bioguide name party state chamber anthropic_usd next_employer next_usd",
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
    return dict(first=listed, top=order[:case["bars"]], people=people, ties=ties)


def spec(t, case):
    n = recount(t, case)
    need(n["top"][0] == case["leader"], "another employer leads")
    return {**{k: case[k].format(n=n["first"][case["leader"]]) for k in ("kicker", "name", "measure", "principle", "limits", "source")}, "mark": case["leader"],
            "rows": [dict(label=case["short"].get(k, k), value=str(n["first"][k])) for k in n["top"]]}


def readme(raw, case, n):
    page = raw["README.md"].decode("utf-8")
    shown = rows_of(page)
    names = lambda v: v.replace("(all firms of the name)", ", all firms of the name").replace(" ,", ",").upper()
    head = shown[:len(shown) - len(n["people"])]
    need([names(r) for r in head] == [names(f"| {k} | {v} |") for k, v in list(n["first"].items())[:len(head)]], "the first README table differs")
    second = [f"| {p['place']} | {p['name']} | {seat(p)} | {usd(cents(p['anthropic_usd']))} | {p['next_employer']} | {usd(cents(p['next_usd']))} |" for p in n["people"]]
    plain = lambda rows: [re.sub(r",? (?:INC|LLC|LLP)\.? \| \$", " | $", r.upper()) for r in rows]        # the page may drop these endings
    need(plain(shown[len(head):]) == plain(second), "the second README table differs")
    party, chamber = Counter(p["party"] for p in n["people"]), Counter(p["chamber"] for p in n["people"])
    for words in (f"{len(n['people'])} members of Congress have more money", f"Second is {n['top'][1]}, with {n['first'][n['top'][1]]}.",
                  f"{chamber['Senate']} senators and {chamber['House']} members of the House. {party['D']} Democrats and {party['R']} Republicans."):
        need(words in page, "the README does not say: " + words)
    need(f"For {n['ties']} members two employers tie" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name the ties")
    return finish(page).encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    s, n = spec(t, case), recount(t, case)
    return {**raw, **card(s, fonts), "README.md": readme(raw, case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["employer", "members"], [dict(employer=k, members=n["first"][k]) for k in n["top"]])}
