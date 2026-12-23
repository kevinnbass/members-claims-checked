"""One senator beside the five highest on his committee, counted from the public tables beside this file."""
from common import card, cents, finish, need, read, seat, table, text, usd

TABLES = {"MEMBERS.tsv": "place bioguide name party state role own_usd direct_usd allocated_usd",
          "GIFT_LINES.tsv": ("bioguide committee_id committee committee_kind bucket signed_usd date donor employer occupation filing filing_line "
                             "transaction_id public_url"),
          "SOURCES.tsv": "source_id public_url sha256 locator"}
TEXTS = ()
SPELLINGS = ("ANTHROPIC", "ANTRHOPIC", "ANTROPIC")


def recount(t, case):
    members = t["MEMBERS.tsv"]
    need(len(members) == case["members"] == len({m["bioguide"] for m in members}), "committee members")
    money = [cents(m["own_usd"]) for m in members]
    need(money == sorted(money, reverse=True) and [int(m["place"]) for m in members] == list(range(1, len(members) + 1)), "order of the members")
    need(all(cents(m["own_usd"]) == cents(m["direct_usd"]) + cents(m["allocated_usd"]) >= 0 for m in members), "amount split")
    need(money[4] > money[5], "the fifth place is shared")
    [him] = [m for m in members if m["name"] == case["person"]]
    six = members[:5] + [him]
    need(him not in members[:5], "he is among the five")
    sums, seen = {}, set()
    for l in t["GIFT_LINES.tsv"]:
        c = cents(l["signed_usd"])
        kind = l["bucket"].rsplit("_", 1)[0]
        need(kind in ("direct", "joint", "adjustment", "refund") and c and (c < 0) >= (kind == "refund"), "a line outside the count")
        need(kind == "refund" or l["employer"].upper().startswith(SPELLINGS), "a line without the employer")
        need("20250101" <= l["date"].replace("-", ""), "a gift before the count")
        key = (l["filing"], l["filing_line"])
        need(key not in seen, "a line appears twice")
        seen.add(key)
        sums[l["bioguide"]] = sums.get(l["bioguide"], 0) + c
    need(sums == {m["bioguide"]: cents(m["own_usd"]) for m in six}, "gift lines differ from the six members")
    return dict(six=six, him=him, members=members)


def spec(t, case):
    n = recount(t, case)
    return dict(kicker=case["kicker"], name=case["person"], amount=usd(cents(n["him"]["own_usd"])), amount_label=case["amount_label"],
                measure=case["measure"], mark=case["person"], rows=[dict(label=m["name"], value=usd(cents(m["own_usd"]))) for m in n["six"]],
                **{k: case[k] for k in ("principle", "limits", "source")})


def finding(case, n):
    """The title: what was found, with its size."""
    five = [usd(cents(n["six"][i]["own_usd"])) for i in (0, 4)]
    return (f"{case['person']} has {usd(cents(n['him']['own_usd']))} from people who list Anthropic as their employer, "
            f"the five highest on the Senate Banking Committee {five[1]} to {five[0]}")


def page_head(case, t):
    """What stands between the first paragraph and the account: the tables, the sources, the check, the limits, the maker."""
    urls = {r["source_id"]: r["public_url"] for r in t["SOURCES.tsv"]}
    return "\n".join([
        "- **The tables behind the card:** [the 24 members](MEMBERS.tsv), [every filing line of the six senators on the card](GIFT_LINES.tsv), [the count made again](RECOUNT.tsv).",
        f"- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings]({urls['gift_lines']}). Every line names its own filing. "
        f"Who sits on the committee: [the Senate's own list]({urls['senate_sban']}). [SOURCES.tsv](SOURCES.tsv) has the hashes.",
        "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). "
        "It checks every file, counts again, draws the card and compares it.",
        f"- **What it does not show:** why anyone gave, or why {case['person']} has so little. That the company gave: the gifts are the people's own. "
        "How senators on other committees stand: some have amounts between these. All of its limits are in [LIMITS.md](LIMITS.md).",
        "- **Who made it:** scripts and AI models. Not checked by a person."])


def readme(t, case, n):
    him = n["him"]
    rows = "\n".join(f"| {m['place']} | {m['name']} | {seat(m)} | {usd(cents(m['own_usd']))} | {usd(cents(m['direct_usd']))} | "
                     f"{usd(cents(m['allocated_usd']))} |" for m in n["members"])
    own = [l for l in t["GIFT_LINES.tsv"] if l["bioguide"] == him["bioguide"]]
    src = "\n".join(f"- {s['source_id']}: {s['public_url']} · {s['locator']}" for s in t["SOURCES.tsv"])
    given = sum(cents(m["own_usd"]) > 0 for m in n["members"])
    return finish(f"""# {finding(case, n)}

![The card: {finding(case, n)}](CARD.png)

{case['person']} ({seat(him)}) has {usd(cents(him['own_usd']))} from people who list Anthropic as their employer. The five highest on his committee have {usd(cents(n['six'][0]['own_usd']))} to {usd(cents(n['six'][4]['own_usd']))}. Gifts since Jan. 1, 2025, to each senator's own campaign committees and leadership PACs, in reports received through Dec. 9, 2026.

{page_head(case, t)}

## The {len(n['members'])} members of the committee

{given} of them have such gifts.

| | Senator | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
{rows}

A zero means that no such gift was found in these reports. It is not proof of none.

## What counts

- Personal gifts of people who list Anthropic as their employer. They are not gifts of the company, and the filings do not show why anyone gave.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off.
- No PAC or ad money. Gifts on a lobbyist's own LD-203 report are left out.

{case['person']}'s {usd(cents(him['own_usd']))} is {'one line' if len(own) == 1 else f'{len(own)} lines'}: {'; '.join(f"filing {l['filing']}, line {l['filing_line']}" for l in own)}.

## Files

MEMBERS.tsv holds the {len(n['members'])} members. GIFT_LINES.tsv holds the {len(t['GIFT_LINES.tsv'])} filing lines behind the six senators on the card, each with its filing number, line and address. They add to every amount on the card.

{src}
""").encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    s, n = spec(t, case), recount(t, case)
    limits = f"""# Limits

- These are personal gifts of people who list Anthropic as their employer. They are not gifts of the company.
- The five are the highest on the Senate Banking Committee. Senators on other committees have amounts between theirs.
- The count does not show why the gifts were made, or why {case['person']} has so few.
- Joint fundraising shares count as allocated. What a senator keeps after shared costs is not known.
- The reports end on different dates. All were received by Dec. 9, 2026.
"""
    return {**raw, **card(s, fonts), "README.md": readme(t, case, n), "LIMITS.md": limits.encode(), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["name", "own_usd"], [dict(name=m["name"], own_usd=m["own_usd"]) for m in n["six"]])}
