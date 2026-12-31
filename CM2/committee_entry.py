"""One committee entry, computed from the public tables in INPUT.json alone."""
import csv
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO, StringIO
import json
import re

import committee_art

SINCE = "Since Jan. 1, 2025 · reports received through Dec. 9, 2026"
MONTHS = "Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.".split()
AMOUNTS = "bioguide name party state chamber own_usd direct_usd allocated_usd".split()
MEMBERS = "rank bioguide name party state role own_usd direct_usd allocated_usd gift_lines".split()
RECOUNT = "measure committee chamber".split()
LINES = ("bioguide committee_id committee committee_kind bucket signed_usd date donor employer occupation filing filing_line "
         "transaction_id public_url").split()
SOURCES = "source_id public_url sha256 locator".split()
SPELLINGS = ("ANTHROPIC", "ANTRHOPIC", "ANTROPIC")     # the last two are the filers' own typing errors


def need(ok, why):
    if not ok:
        raise ValueError(why)


def cents(value):
    need(isinstance(value, str) and re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d\d", value), "dollars need two decimals")
    return int(Decimal(value) * 100)


def whole(value):
    return int(Decimal(value).quantize(Decimal(1), ROUND_HALF_UP))


def usd(c):
    """Rounded to the dollar for the picture."""
    return f"${whole(Decimal(c) / 100):,}"


def exact(c):
    return f"${c // 100:,}.{c % 100:02d}" if c % 100 else f"${c // 100:,}"


def day(text):
    d = date.fromisoformat(text)
    return f"{MONTHS[d.month - 1]} {d.day}, {d.year}"


def table(columns, rows):
    out = StringIO(newline="")
    w = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n", extrasaction="raise")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def recount(view):
    """Every figure from the member rows and the gift lines, both ways."""
    c, amounts, roster = view["committee"], view["amounts"], view["roster"]
    by = {r["bioguide"]: r for r in amounts}
    need(len(by) == len(amounts), "a member appears twice")
    for r in amounts:
        need(r["chamber"] == c["chamber"] and r["party"] in "DRI" and r["name"].strip(), "chamber rows are mixed")
        need(cents(r["own_usd"]) == cents(r["direct_usd"]) + cents(r["allocated_usd"]) >= 0, "amount split for " + r["name"])
    need(len(amounts) == view["seats"], "chamber count")
    ids = [r["bioguide"] for r in roster]
    need(len(set(ids)) == len(ids) == int(c["members_total"]) and int(c["outside"]) == 0, "roster count")
    need(set(ids) <= set(by), "a committee member is not among the sitting members")
    sums = {}
    for line in view["lines"]:
        c1 = cents(line["signed_usd"])
        kind, side = line["bucket"].rsplit("_", 1)
        need(line["bioguide"] in ids and kind in ("direct", "joint", "adjustment", "refund") and side in ("campaign", "leadership"),
             "a line is outside the count")
        need(c1 < 0 if kind == "refund" else line["employer"].upper().startswith(SPELLINGS), "a line without the employer")
        need(c1 != 0, "an empty gift line")
        sums[line["bioguide"]] = sums.get(line["bioguide"], 0) + cents(line["signed_usd"])
    for i in ids:
        need(sums.get(i, 0) == cents(by[i]["own_usd"]), "gift lines do not add to " + by[i]["name"])
    members = sorted(({**by[r["bioguide"]], "role": r["role"]} for r in roster), key=lambda r: (-cents(r["own_usd"]), r["name"]))

    def measure(rows):
        total, giving = sum(cents(r["own_usd"]) for r in rows), sum(cents(r["own_usd"]) > 0 for r in rows)
        return dict(total=total, members=len(rows), giving=giving, share=whole(Decimal(giving * 100) / len(rows)),
                    average=Decimal(total) / len(rows))
    own, chamber = measure(members), measure(amounts)
    need(own["total"] > 0 and own["giving"] >= 5, "nothing to show")
    top = members[:5]
    need(cents(top[4]["own_usd"]) > cents(members[5]["own_usd"]), "the fifth place is shared")
    return dict(own=own, chamber=chamber, members=members, top=top)


def as_posted(view):
    """The same view as the first picture shows it: without the lines added since, and with the members' sums of that day."""
    old, since = view["posted"], {tuple(k) for k in view["posted"]["lines_added_since"]}
    need(len(since & {(l["filing"], l["filing_line"]) for l in view["lines"]}) == len(since), "a line added since is missing")
    was = {**view, "point": old.get("point", view["point"]), "lines": [l for l in view["lines"] if (l["filing"], l["filing_line"]) not in since],
           "amounts": [{**r, **old["amounts"].get(r["bioguide"], {})} for r in view["amounts"]]}
    n = recount(was)
    need((n["own"]["total"], n["chamber"]["total"]) == (cents(old["own_usd"]), cents(old["chamber_usd"])), "the numbers as first published differ")
    return was


def corrected(view):
    """The line on the correction, with the numbers now and the numbers before."""
    n, w = recount(view), recount(as_posted(view))
    return view["correction"].format(own=n["own"], ch=n["chamber"], pown=w["own"], pch=w["chamber"], ownt=exact(n["own"]["total"]), pownt=exact(w["own"]["total"]), cht=exact(n["chamber"]["total"]),
                                     pcht=exact(w["chamber"]["total"]), cha=usd(n["chamber"]["average"]), pcha=usd(w["chamber"]["average"]))


def point(view, n):
    """The one true line for this committee. Each form is refused unless its figures bear it out."""
    own, ch, house = n["own"], n["chamber"], view["committee"]["chamber"]
    kind = view["point"]
    if kind == "more than half":
        need(own["giving"] * 2 > own["members"], "not more than half")
        return f"{own['giving']} of its {own['members']} members have such gifts,\nagainst {ch['giving']} of the {ch['members']} in the {house}."
    if kind == "twice the average":
        need(own["average"] > 2 * ch["average"], "not twice the chamber average")
        return f"{own['giving']} of its {own['members']} members have such gifts.\nMore than twice the {house} average per member."
    if kind == "half against a third":
        need(own["giving"] * 2 == own["members"] and abs(ch["giving"] * 3 - ch["members"]) * 100 <= ch["members"], "not half against a third")
        return f"Half of its {own['members']} members have such gifts,\nagainst a third of the {house}."
    need(kind == "above the average" and own["average"] > ch["average"], "not above the chamber average")
    return (f"{own['giving']} of its {own['members']} members have such gifts.\n{usd(own['average'])} a member, "
            f"against {usd(ch['average'])} across the {house}.")


def spec(view):
    n, c = recount(view), view["committee"]
    own, ch, house = n["own"], n["chamber"], c["chamber"]
    return dict(
        kicker=f"Campaign and leadership PAC gifts   /   U.S. {house}",
        name=view["title"], amount=usd(own["total"]),
        label="Gifts listing Anthropic as the employer\n" + SINCE, point=point(view, n),
        compare=[dict(head="Members with such gifts", rows=[dict(label=view["short"], value=f"{own['share']}%"),
                                                            dict(label=f"All of the {house}", value=f"{ch['share']}%")]),
                 dict(head="Average per member", rows=[dict(label=view["short"], value=usd(own["average"])),
                                                       dict(label=f"All of the {house}", value=usd(ch["average"]))])],
        largest_head="The five largest on the committee",
        largest=[dict(label=f"{r['name']} {r['party']}-{r['state']}", value=usd(cents(r["own_usd"]))) for r in n["top"]],
        principle="Personal gifts from donors, not from the company.",
        limits="Joint fundraising shares count as allocated, before shared costs. No PAC, ad or lobbyist money is in these figures.",
        source=f"FEC filings. {view['roster_words']}, {day(c['roster_as_of'])}.")


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda t, by=" ": by.join(t.splitlines())
    out = [s["name"], f"{s['amount']} · {flat(s['label'], ' · ')}", flat(s["point"])]
    for c in s["compare"]:
        out += [c["head"]] + [f"{r['label']} · {r['value']}" for r in c["rows"]]
    out += [s["largest_head"]] + [f"{r['label']} · {r['value']}" for r in s["largest"]]
    return ("\n".join(out + [s["principle"], s["limits"], s["source"]]) + "\n").encode()


def finding(view, n):
    """The title: what was found, with its size."""
    own = n["own"]
    return (f"{own['giving']} of the {own['members']} members of the {view['committee']['name']} have gifts from people who list Anthropic as their employer, "
            f"{exact(own['total'])} in all")


def page_head(view):
    """What stands between the first paragraph and the account: the tables, the sources, the check, the limits, the maker."""
    house = view["committee"]["chamber"]
    urls = {r["source_id"]: r["public_url"] for r in view["sources"]}
    names = {"clerk": "the House clerk's list of members", "senators": "the Senate's list of senators", "house_ranking": "a list of committee members, for the ranking members"}
    lists = [f"[{names.get(k, 'the list of the committee')}]({u})" for k, u in urls.items() if k != "gift_lines"]
    return "\n".join([
        f"- **The tables behind the card:** [the committee's members](MEMBERS.tsv), [every sitting member of the {house}](AMOUNTS.tsv), [every filing line](GIFT_LINES.tsv), "
        "[the count made again](RECOUNT.tsv).",
        f"- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings]({urls['gift_lines']}). Every line names its own filing. "
        f"Who sits on the committee: {' and '.join(lists)}. [SOURCES.tsv](SOURCES.tsv) has the hashes.",
        "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). "
        "It checks every file, counts again, draws the card and compares it.",
        "- **What it does not show:** why anyone gave, or that it was because of the committee or its work. That the company gave: the gifts are the people's own. "
        "That the other members got none: none was found in these reports. All of its limits are in [LIMITS.md](LIMITS.md).",
        "- **Who made it:** scripts and AI models. Not checked by a person."])


def readme(view, s):
    n, c = recount(view), view["committee"]
    own, ch, house = n["own"], n["chamber"], c["chamber"]
    count = {i: 0 for i in (r["bioguide"] for r in view["roster"])}
    for l in view["lines"]:
        count[l["bioguide"]] += 1
    rows = "\n".join(f"| {i} | {r['name']} | {r['party']}-{r['state']} | {exact(cents(r['own_usd']))} | {exact(cents(r['direct_usd']))} | "
                     f"{exact(cents(r['allocated_usd']))} |" for i, r in enumerate(n["members"], 1) if cents(r["own_usd"]))
    none = [f"{r['name']} ({r['party']}-{r['state']})" for r in n["members"] if not cents(r["own_usd"])]
    odd = sorted({l["employer"].upper() for l in view["lines"] if l["employer"] and not l["employer"].upper().startswith(SPELLINGS[0])})
    typed = f", counting the filers' typing error{'s' if len(odd) > 1 else ''} {' and '.join(odd)}" if odd else ""
    src = "\n".join(f"- {r['source_id']}: {r['public_url']} · {r['locator']}" for r in view["sources"])
    return f"""# {finding(view, n)}

![The card of December 30, 2026: {finding(view, n)}](CARD_2026-12-30.png)

{corrected(view)}

{exact(own['total'])} in gifts whose donors list Anthropic as the employer went to the campaign committees and leadership PACs of {own['giving']} of the committee's {own['members']} members. Gifts since Jan. 1, 2025, in reports received through Dec. 9, 2026.

{page_head(view)}

| Measure | Committee | All of the {house} |
| --- | ---: | ---: |
| Members | {own['members']} | {ch['members']} |
| Members with such gifts | {own['giving']} ({own['share']}%) | {ch['giving']} ({ch['share']}%) |
| Total | {exact(own['total'])} | {exact(ch['total'])} |
| Average per member | {usd(own['average'])} | {usd(ch['average'])} |

The {house} column counts every sitting member of the {house}, this committee's own members included. The card rounds to the dollar.

## Members with such gifts

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
{rows}

No such gift was found in these reports for {', '.join(none[:-1]) + ' and ' + none[-1] if len(none) > 1 else ''.join(none)}. That is not proof of none.

## The card {view['posted']['when']}

![The card {view['posted']['when']}: {finding(as_posted(view), recount(as_posted(view)))}](CARD.png)

## What counts

- Personal gifts of people who list Anthropic as their employer{typed}. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, as those committees reported them, with refunds taken off.
- Shares from joint fundraising committees as allocated, before shared costs. What a member keeps of one donor's share after costs is not known.
- No PAC, ad or lobbyist money. Gifts already on a lobbyist's own LD-203 report are left out.
- Members sit on several committees, so totals of different committees must not be added.

## Files

MEMBERS.tsv ranks the committee. AMOUNTS.tsv holds every sitting member of the {house} on the same basis. GIFT_LINES.tsv holds the {len(view['lines'])} filing lines behind the committee's total, each with its filing number, line and address. They add to every member's figure. RECOUNT.tsv repeats the four measures.

{src}

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds the gift lines again, recounts both columns and compares every table, label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png {view['posted']['when']}, with the sums and without the lines that INPUT.json names under "posted". It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
""".encode()


def refund(view, n):
    """One gift that goes back: it is still in the total of the House."""
    if view["committee"]["chamber"] != "House":
        return ""
    back, foster = 350000, next(r for r in view["amounts"] if r["name"] == "Bill Foster")
    return (f"- The House total counts {exact(cents(foster['own_usd']))} for Bill Foster. The Foster campaign says that it will refund {exact(back)} of that, and our other pages leave it out already. "
            f"Without it the House average is {usd(n['chamber']['average'] - back / Decimal(n['chamber']['members']))}.\n")


def limits(view, s):
    n, c = recount(view), view["committee"]
    fifth, sixth = n["members"][4], n["members"][5]
    gap = cents(fifth["own_usd"]) - cents(sixth["own_usd"])
    return f"""# Limits · {c['name']}

- These are personal gifts of people who list Anthropic as their employer. They are not gifts of the company.
- Standing out is a count. It does not show why the gifts were made. Nothing here says they were made because of the committee or its work.
- {view['caution']}
- The fifth name on the card, {fifth['name']}, is {exact(gap)} above the sixth, {sixth['name']}.
- Members sit on several committees. Totals of different committees must not be added.
- Joint fundraising shares count as allocated, before shared costs.
- The reports end on different dates. Most run through Nov. 23, 2026, and some end Sept. 30. All were received by Dec. 9, 2026.
- A zero means no such gift was found in these reports. It is not proof of none.
{refund(view, n)}""".encode()


def files(view, fonts):
    s, n = spec(as_posted(view)), recount(view)                # the tables hold the corrected count, the picture stays as it was
    old, new = recount(as_posted(view)), n
    facts = labels(spec(view)) + (f"Corrected on December 30, 2026: {new['own']['giving']} of {new['own']['members']} members and {exact(new['own']['total'])}; all of the {view['committee']['chamber']} {usd(new['chamber']['average'])} a member. "
                                  f"The picture of December 30 shows this in whole dollars. The picture {view['posted']['when'].removeprefix('as ')} shows {old['own']['giving']}, {usd(old['own']['total'])} and {usd(old['chamber']['average'])}.\n").encode()
    image, boxes = committee_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    committee_art.render(spec(view), fonts)[0].save(fixed, format="PNG")
    count = {}
    for l in view["lines"]:
        count[l["bioguide"]] = count.get(l["bioguide"], 0) + 1
    own, ch = n["own"], n["chamber"]
    return {"CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts,
            "README.md": readme(view, s), "LIMITS.md": limits(view, s), "AMOUNTS.tsv": table(AMOUNTS, view["amounts"]),
            "MEMBERS.tsv": table(MEMBERS, [dict({k: r[k] for k in AMOUNTS if k != "chamber"}, rank=i, role=r["role"],
                                                gift_lines=count.get(r["bioguide"], 0)) for i, r in enumerate(n["members"], 1)]),
            "GIFT_LINES.tsv": table(LINES, view["lines"]), "SOURCES.tsv": table(SOURCES, view["sources"]),
            "RECOUNT.tsv": table(RECOUNT, [dict(measure=m, committee=a, chamber=b) for m, a, b in (
                ("members", own["members"], ch["members"]), ("members with such gifts", own["giving"], ch["giving"]),
                ("total usd", f"{own['total'] / 100:.2f}", f"{ch['total'] / 100:.2f}"),
                ("average usd per member", f"{own['average'] / 100:.2f}", f"{ch['average'] / 100:.2f}"))])}
