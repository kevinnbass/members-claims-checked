"""The people of one employer who gave to members of both parties, counted from the gift lines beside this file."""
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from io import BytesIO

import people_art
from common import cents, finish, need, read, rows_of, table, text, usd

ALSO = ("people_art.py", "pairs_art.py")            # the second drew the first version and stays because it is public
TABLES = {"GIVERS_24.tsv": "place giver names_as_filed to_democrats_usd democrats to_republicans_usd republicans",
          "BOTH_CUTS.tsv": "giver to_democrats_usd to_republicans_usd direct_to_democrats_usd direct_to_republicans_usd",
          "GIVERS_ALL.tsv": "place giver names_as_filed gave_to to_democrats_usd democrats to_republicans_usd republicans to_independents_usd",
          "LINES.tsv": "giver party member state chamber bioguide committee_id filing filing_line kind donor employer signed_usd date transaction_id public_url",
          "MEMBERS.tsv": "bioguide member party state chamber from_the_givers_to_both_usd",
          "NAMES.tsv": "giver name_as_filed lines zip_codes jobs_as_filed",
          "COMPANIES.tsv": ("company people gifts_usd people_who_gave_to_both their_gifts_to_democrats_usd their_gifts_to_republicans_usd "
                            "share_from_givers_to_both_pct the_same_share_by_exact_name_pct")}
TEXTS = ("README.md", "LIMITS.md")
KINDS = ("direct", "joint", "moved", "refund")      # refunds and moved gifts are of direct gifts


def whole(c):
    """Whole dollars, rounded to the nearest."""
    return usd(int((Decimal(c) / 100).quantize(Decimal(1), ROUND_HALF_UP)) * 100)


def recount(t, case):
    straight = defaultdict(lambda: defaultdict(int))             # direct gifts alone
    gave, reach, member, spelled, seen = defaultdict(lambda: defaultdict(int)), defaultdict(int), defaultdict(int), defaultdict(lambda: defaultdict(int)), set()
    for l in t["LINES.tsv"]:
        c = cents(l["signed_usd"])
        need((l["filing"], l["filing_line"]) not in seen, "a line appears twice")
        seen.add((l["filing"], l["filing_line"]))
        need(c and l["date"] >= "20250101" and l["party"] in "DRI" and l["employer"].startswith(("ANTHROPIC", "ANTRHOPIC", "ANTROPIC")), "a line outside the count")
        need(l["kind"] in KINDS, "a line of another kind")
        gave[l["giver"]][l["party"]] += c
        straight[l["giver"]][l["party"]] += c if l["kind"] != "joint" else 0
        reach[l["giver"], l["party"], l["bioguide"]] += c
        spelled[l["giver"]][l["donor"]] += 1
    reached = lambda g, p: sum(v > 0 for (a, b, _), v in reach.items() if (a, b) == (g, p))
    listed = {r["giver"]: r for r in t["GIVERS_ALL.tsv"]}
    need({g for g, v in gave.items() if sum(v.values()) > 0} == set(listed) and len(listed) == len(t["GIVERS_ALL.tsv"]), "the givers differ")
    side = lambda v: "both" if v["D"] > 0 and v["R"] > 0 else "Democrats" if v["D"] > 0 else "Republicans"
    for g, r in listed.items():
        need((cents(r["to_democrats_usd"]), cents(r["to_republicans_usd"]), cents(r["to_independents_usd"]), int(r["democrats"]), int(r["republicans"]), r["gave_to"]) ==
             (gave[g]["D"], gave[g]["R"], gave[g]["I"], reached(g, "D"), reached(g, "R"), side(gave[g])), "a giver's sums differ: " + g)
    both = [r["giver"] for r in t["GIVERS_ALL.tsv"] if r["gave_to"] == "both"]
    people = t["GIVERS_24.tsv"]
    need([p["giver"] for p in people] == both and len(both) == case["people"], "the people who gave to both parties differ")
    need(all(p[k] == listed[p["giver"]][k] for p in people for k in ("names_as_filed", "to_democrats_usd", "democrats", "to_republicans_usd", "republicans")), "a row of the 24 differs")
    need([(q["giver"], *(cents(q[k]) for k in ("to_democrats_usd", "to_republicans_usd", "direct_to_democrats_usd", "direct_to_republicans_usd"))) for q in t["BOTH_CUTS.tsv"]] ==
         [(g, gave[g]["D"], gave[g]["R"], straight[g]["D"], straight[g]["R"]) for g in both], "the two cuts of the 24 differ")
    total = lambda p: cents(p["to_democrats_usd"]) + cents(p["to_republicans_usd"])
    need([total(p) for p in people] == sorted(map(total, people), reverse=True), "order of the people")
    names = defaultdict(dict)
    for r in t["NAMES.tsv"]:
        names[r["giver"]][r["name_as_filed"]] = int(r["lines"])
    need({g: dict(spelled[g]) for g in both} == dict(names), "the spellings of the 24 differ")
    for (g, _, b), v in reach.items():
        if g in set(both):
            member[b] += v
    need({m["bioguide"]: cents(m["from_the_givers_to_both_usd"]) for m in t["MEMBERS.tsv"]} == {b: v for b, v in member.items() if v > 0}, "the members differ")
    party = {l["bioguide"]: l["party"] for l in t["LINES.tsv"]}
    everything = sum(sum(v.values()) for v in gave.values())
    d, r = (sum(gave[g][p] for g in both) for p in "DR")
    need(t["COMPANIES.tsv"][0]["company"] == case["employer"] and (int(t["COMPANIES.tsv"][0]["people_who_gave_to_both"]), cents(t["COMPANIES.tsv"][0]["their_gifts_to_democrats_usd"]),
         cents(t["COMPANIES.tsv"][0]["their_gifts_to_republicans_usd"]), cents(t["COMPANIES.tsv"][0]["gifts_usd"])) == (len(both), d, r, everything), "the company row differs")
    dd, dr = (sum(straight[g][p] for g in both) for p in "DR")
    return dict(people=people, d=d, r=r, everything=everything, straight=straight, dd=dd, dr=dr, every_direct=sum(sum(v.values()) for v in straight.values()),
                both_direct=sum(straight[g]["D"] > 0 and straight[g]["R"] > 0 for g in both), givers=len(listed), only_d=sum(x["gave_to"] == "Democrats" for x in listed.values()),
                only_r=sum(x["gave_to"] == "Republicans" for x in listed.values()), md=sum(party[b] == "D" and v > 0 for b, v in member.items()),
                mr=sum(party[b] == "R" and v > 0 for b, v in member.items()), all_d=sum(v["D"] for v in gave.values()), all_r=sum(v["R"] for v in gave.values()))


def as_posted(t, case, n):
    """The count as the posted picture shows it: the same lines without those added since."""
    since, every, straight = {tuple(k) for k in case["posted"]["lines_added_since"]}, defaultdict(lambda: defaultdict(int)), defaultdict(lambda: defaultdict(int))
    need(len(since & {(l["filing"], l["filing_line"]) for l in t["LINES.tsv"]}) == len(since), "a line added since the posting is missing")
    for l in t["LINES.tsv"]:
        if (l["filing"], l["filing_line"]) not in since:
            every[l["giver"]][l["party"]] += cents(l["signed_usd"])
            straight[l["giver"]][l["party"]] += cents(l["signed_usd"]) if l["kind"] != "joint" else 0
    both = sorted((g for g, v in every.items() if v["D"] > 0 and v["R"] > 0), key=lambda g: -every[g]["D"] - every[g]["R"])
    money = lambda c: f"{Decimal(c) / 100:.2f}"
    d, r, dd, dr = (sum(of[g][p] for g in both) for of in (every, straight) for p in "DR")
    need((len(both), d + r) == (case["people"], cents(case["posted"]["usd"])), "the numbers as posted differ")
    return {**n, "people": [dict(giver=g, to_democrats_usd=money(every[g]["D"]), to_republicans_usd=money(every[g]["R"])) for g in both], "straight": straight, "d": d, "r": r, "dd": dd, "dr": dr}


def spec(case, n):
    side = lambda g, p: whole(n["straight"][g][p])
    return dict(group=f"{len(n['people'])} people", total=whole(n["d"] + n["r"]),
                people=[dict(name=p["giver"], first=whole(cents(p["to_democrats_usd"])), second=whole(cents(p["to_republicans_usd"])),
                             first_direct=side(p["giver"], "D"), second_direct=side(p["giver"], "R")) for p in n["people"]],
                direct=case["direct"].format(d=whole(n["dd"]), r=whole(n["dr"])), sentence=case["sentence"].format(n=len(n["people"])),
                **{k: case[k] for k in ("key_first", "key_second", "key_light", "principle", "source")})


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda v: " ".join(v.splitlines())
    return ("\n".join([s["group"].upper(), s["total"], flat(s["sentence"]), s["key_first"], s["key_second"], s["key_light"]] +
                      [p["name"] for p in s["people"]] + [flat(s[k]) for k in ("principle", "direct", "source")]) + "\n").encode()


def readme(raw, t, case, n):
    page = raw["README.md"].decode("utf-8")
    pictures = [x for x in page.splitlines() if x.startswith("![")]
    need(len(pictures) == 2 and pictures[0] == f"![The card of December 30, 2026: {page.splitlines()[0][2:]}](CARD_2026-12-30.png)" and
         pictures[1].startswith(f"![The card as posted on {case['posted']['day']}: ") and pictures[1].endswith("](CARD.png)"), "the README does not show both pictures")
    first = [f"| {p['place']} | {p['giver']} | {usd(cents(p['to_democrats_usd']))} | {p['democrats']} | {usd(cents(p['to_republicans_usd']))} | {p['republicans']} |" for p in n["people"]]
    second = [f"| {c['company']} | {c['people']} | {c['people_who_gave_to_both']} | {c['share_from_givers_to_both_pct']}% |" for c in t["COMPANIES.tsv"]]
    exact = lambda c: f"${c // 100:,}.{c % 100:02d}"
    cuts = [f"| With shares of joint funds | {exact(n['d'])} | {exact(n['r'])} | {len(n['people'])} |", f"| Direct gifts alone | {exact(n['dd'])} | {exact(n['dr'])} | {n['both_direct']} |"]
    need(rows_of(page) == cuts + first + second, "a README table differs from the recount")
    line, was = [x for x in page.splitlines() if x.startswith("**Corrected on December 30, 2026:** ")], as_posted(t, case, n)
    need(len(line) == 1 and f"the same {len(n['people'])} people gave {usd(n['d'] + n['r'])}: {usd(n['d'])} to Democrats and {usd(n['r'])} to Republicans. "
         f"The page said {usd(was['d'] + was['r'])}, {usd(was['d'])} and {usd(was['r'])}, because" in line[0], "the README does not say what was corrected")
    need(page.startswith(f"# {len(n['people'])} people who list {case['employer']} as their employer gave to both parties, {usd(n['d'] + n['r'])} in all"), "the README title differs from the recount")
    share = (Decimal(100) * (n["d"] + n["r"]) / n["everything"]).quantize(Decimal("0.1"), ROUND_HALF_UP)
    alone = (Decimal(100) * (n["dd"] + n["dr"]) / n["every_direct"]).quantize(Decimal("0.1"), ROUND_HALF_UP)
    for words in (f"gave {usd(n['d'] + n['r'])} to members of Congress, and every one of them gave to both parties", f"and {alone}% of the {usd(n['every_direct'])} in direct gifts",
                  f"{n['givers']} people who list {case['employer']} gave to sitting members. {n['only_d']} gave to Democrats and to no Republican, {n['only_r']} to Republicans and to no Democrat",
                  f"gave {share}% of the {usd(n['everything'])}, and {alone}% of the {usd(n['every_direct'])} in direct gifts. Their gifts reached {n['md']} Democrats and {n['mr']} Republicans", f"the {len(t['LINES.tsv']):,} filing lines"):
        need(words in page, "the README does not say: " + words)
    need(f"gave {usd(n['all_d'])} to Democrats and {usd(n['all_r'])} to Republicans" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name what all givers gave")
    need(f"{exact(n['dd'])} and {exact(n['dr'])} by direct gifts alone. {n['both_direct']} of the {len(n['people'])} gave to both parties by direct gifts" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not name the direct cut")
    if case["retired"] not in page:
        page = page.rstrip("\n") + "\n\n" + case["retired"] + "\n"
    return finish(page).encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    n = recount(t, case)
    now, s = spec(case, n), spec(case, as_posted(t, case, n))      # the tables hold the corrected count, the picture stays as posted
    facts = labels(now) + f"Corrected on December 30, 2026: {now['total']}. The picture of December 30 shows this. The picture posted on {case['posted']['day']} shows {s['total']}.\n".encode()
    image, boxes = people_art.render(s, fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    fixed = BytesIO()                                          # the same card with the corrected count
    people_art.render(now, fonts)[0].save(fixed, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD_2026-12-30.png": fixed.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": facts,
            "README.md": readme(raw, t, case, n), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["giver", "to_democrats_usd", "to_republicans_usd"], [{k: p[k] for k in ("giver", "to_democrats_usd", "to_republicans_usd")} for p in n["people"]])}
