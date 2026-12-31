"""Gifts to the senators whose seats were not up in 2026, by the giver's employer, counted from the tables beside this file."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO

import tiers_art
from common import cents, finish, need, read, rows_of, table, text, usd

ALSO = ("tiers_art.py",)
TABLES = {"RANK.tsv": "place employer to_senators_not_up_usd direct_usd_refunds_off senators to_senators_up_in_2026_usd",
          "SENATORS.tsv": "bioguide senator party state seat_up fec_candidate_id from_people_who_list_anthropic_usd from_people_of_six_tech_giants_usd",
          "SEATS_2026.tsv": "bioguide senator party state fec_candidate_id",
          "LINES.tsv": "senator party seat_up bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url",
          "FIRST_15_BY_NAME_AND_SENATOR.tsv": "employer employer_as_filed bioguide senator usd"}
TEXTS = ("README.md", "LIMITS.md")
KINDS = ("direct", "joint", "moved", "refund")


def whole(c):
    """Whole dollars, rounded to the nearest."""
    return usd(int((Decimal(c) / 100).quantize(Decimal(1), ROUND_HALF_UP)) * 100)


def recount(t, case):
    who, people = case["leader"], {s["bioguide"]: s for s in t["SENATORS.tsv"]}
    need(len(people) == len(t["SENATORS.tsv"]) == case["senators"] and {s["seat_up"] for s in people.values()} == {"2028", "2030"}, "the senators whose seats were not up")
    up = {s["bioguide"] for s in t["SEATS_2026.tsv"]}
    need(len(up) == len(t["SEATS_2026.tsv"]) == 100 - case["senators"] and not up & set(people), "the seats of 2026")
    rank = {r["employer"]: r for r in t["RANK.tsv"]}
    money = [cents(r["to_senators_not_up_usd"]) for r in t["RANK.tsv"]]
    need(len(rank) == len(money) and money == sorted(money, reverse=True) and [int(r["place"]) for r in t["RANK.tsv"]] == list(range(1, len(money) + 1)), "order of the employers")
    total, straight, by, seen = 0, 0, defaultdict(int), set()
    for l in t["LINES.tsv"]:
        c = cents(l["signed_usd"])
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        need(c and l["date"] >= "20250101" and l["kind"] in KINDS and l["employer"].startswith(("ANTHROPIC", "ANTRHOPIC", "ANTROPIC")) and
             l["bioguide"] in people and l["seat_up"] == people[l["bioguide"]]["seat_up"], "a line outside the count")
        total += c
        straight += c if l["kind"] != "joint" else 0
        by[l["bioguide"]] += c
    need((total, straight, sum(v > 0 for v in by.values())) == (cents(rank[who]["to_senators_not_up_usd"]), cents(rank[who]["direct_usd_refunds_off"]), int(rank[who]["senators"])), "the lines differ from the leader's row")
    need(all(cents(s["from_people_who_list_anthropic_usd"]) == by.get(b, 0) for b, s in people.items()), "a senator's sum differs")
    spelled = defaultdict(lambda: defaultdict(int))
    for r in t["FIRST_15_BY_NAME_AND_SENATOR.tsv"]:
        need(r["bioguide"] in people, "a spelling at another senator")
        spelled[r["employer"]][r["bioguide"]] += cents(r["usd"])
    need([r["employer"] for r in t["RANK.tsv"][:15]] == [e for e in rank if e in spelled][:15] and set(case["giants"]) <= set(spelled), "the first fifteen")
    need(all((sum(v.values()), sum(c > 0 for c in v.values())) == (cents(rank[e]["to_senators_not_up_usd"]), int(rank[e]["senators"])) for e, v in spelled.items()), "the spellings differ from the ranking")
    six = {b: sum(spelled[e][b] for e in case["giants"]) for b in people}
    need(all(cents(s["from_people_of_six_tech_giants_usd"]) == six[b] for b, s in people.items()), "a senator's sum from the six differs")
    need(t["RANK.tsv"][0]["employer"] == who, "another employer is first")
    order = sorted(rank, key=lambda e: -cents(rank[e]["direct_usd_refunds_off"]))
    need(order[0] == who, "another employer is first by direct gifts")
    return dict(rank=rank, people=people, total=total, straight=straight, order=order, six=sum(six.values()), six_direct=sum(cents(rank[e]["direct_usd_refunds_off"]) for e in case["giants"]))


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those added since."""
    since, by, straight = {tuple(k) for k in case["posted"]["lines_added_since"]}, defaultdict(int), 0
    need(len(since & {(l["filing"], l["filing_line"]) for l in t["LINES.tsv"]}) == len(since), "a line added since the posting is missing")
    for l in t["LINES.tsv"]:
        if (l["filing"], l["filing_line"]) not in since:
            by[l["bioguide"]] += cents(l["signed_usd"])
            straight += cents(l["signed_usd"]) if l["kind"] != "joint" else 0
    total, senators = sum(by.values()), sum(c > 0 for c in by.values())
    need((senators, total) == (case["posted"]["senators"], cents(case["posted"]["usd"])), "the numbers as posted differ")
    money = lambda c: f"{Decimal(c) / 100:.2f}"
    row = {**n["rank"][case["leader"]], "to_senators_not_up_usd": money(total), "direct_usd_refunds_off": money(straight), "senators": str(senators)}
    return {**n, "rank": {**n["rank"], case["leader"]: row}, "total": total, "straight": straight, "senators": senators}


def spec(case, n):
    row = lambda r: dict(label=case["short"].get(r["employer"], r["employer"]), value=whole(cents(r["to_senators_not_up_usd"])), direct=whole(cents(r["direct_usd_refunds_off"])))
    million = f"${(Decimal(n['total']) / 10**8).quantize(Decimal('.1'), ROUND_HALF_UP)} million"
    second = n["order"][1]
    return dict(rows=[row(r) for r in list(n["rank"].values())[:case["bars"]]], apart=dict(label=case["apart"], value=whole(n["six"]), direct=whole(n["six_direct"])), amount=million,
                principle=case["principle"].format(leader=case["leader"], first=whole(n["straight"]), second=second, second_usd=whole(cents(n["rank"][second]["direct_usd_refunds_off"]))),
                name=case["name"].format(n=len(n["people"])), **{k: case[k] for k in ("kicker", "amount_label", "key_full", "key_light", "apart_names", "limits", "source")})


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    return ("\n".join([" ".join(s["name"].splitlines()), f"{s['amount']} · {s['amount_label']}", s["key_full"], s["key_light"]] + [f"{r['label']} · {r['value']}" for r in [*s["rows"], s["apart"]]] +
                      [s["apart_names"]] + [" ".join(s[k].splitlines()) for k in ("principle", "limits", "source")]) + "\n").encode()


def readme(raw, t, case, n):
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    first = [f"| {r['place']} | {r['employer']} | {usd(cents(r['to_senators_not_up_usd']))} | {usd(cents(r['direct_usd_refunds_off']))} | {r['senators']} |" for r in t["RANK.tsv"][:15]]
    best = sorted(t["SENATORS.tsv"], key=lambda s: -cents(s["from_people_who_list_anthropic_usd"]))[:15]
    second = {f"| {s['senator']} | {s['party']}-{s['state']} | {s['seat_up']} | {usd(cents(s['from_people_who_list_anthropic_usd']))} |" for s in best}
    shown = rows_of(page)
    need(shown[:15] == first and len(shown) == 30 and {cents_of(x) for x in shown[15:]} == {cents_of(x) for x in second} and
         all(x in {f"| {s['senator']} | {s['party']}-{s['state']} | {s['seat_up']} | {usd(cents(s['from_people_who_list_anthropic_usd']))} |" for s in t["SENATORS.tsv"]} for x in shown[15:]), "a README table differs from the recount")
    r, order = n["rank"], n["order"]
    a, b = t["RANK.tsv"][:2]
    for words in (f"gave {usd(n['total'])} to {a['senators']} senators whose seats are not up until 2028 or 2030", f"{b['employer']} is second at {usd(cents(b['to_senators_not_up_usd']))}",
                  f"By direct gifts alone it is {usd(n['straight'])}, and {order[1]} is second at {usd(cents(r[order[1]]['direct_usd_refunds_off']))}",
                  f"gave less as well: {usd(n['six'])}, or {usd(n['six_direct'])} by direct gifts alone", f"{len(n['people'])} of the 100 senators", f"LINES.tsv ({len(t['LINES.tsv'])} filing lines"):
        need(words in page, "the README does not say: " + words)
    need(f"{usd(n['total'] - n['straight'])}, is shares of joint funds" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name the joint shares")
    need(page.startswith(f"# {a['senators']} senators whose seats were not up in 2026 got {usd(n['total'])} from people"), "the README title differs from the recount")
    was = as_posted(t, case, n)
    line = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")]
    need(len(line) == 1 and f"it is {a['senators']} senators and {usd(n['total'])}." in line[0] and f"said {was['senators']} and {usd(was['total'])}, because" in line[0],
         "the README does not say what was corrected")
    return finish(page).encode()


def cents_of(row):
    return row.split("|")[-2].strip()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    n = recount(t, case)
    was = as_posted(t, case, n)
    now, s = spec(case, n), spec(case, was)                    # the tables hold the corrected count, the picture stays as posted
    facts = labels(now) + (f"Corrected on December 30, 2026: {usd(n['total'])} to {n['rank'][case['leader']]['senators']} senators. The picture of December 30 shows this sum. "
                           f"The picture posted on {case['posted']['day']} shows {usd(was['total'])}, then to {was['senators']} senators.\n").encode()
    image, boxes = tiers_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    tiers_art.render(now, fonts)[0].save(fixed, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts, "README.md": readme(raw, t, case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["employer", "usd", "direct_usd"], [dict(employer=r["employer"], usd=r["to_senators_not_up_usd"], direct_usd=r["direct_usd_refunds_off"]) for r in t["RANK.tsv"][:case["bars"]]] +
                                 [dict(employer=case["apart"], usd=f"{Decimal(n['six']) / 100:.2f}", direct_usd=f"{Decimal(n['six_direct']) / 100:.2f}")])}
