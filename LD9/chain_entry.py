"""Who stands behind the groups that a bill's sponsors quote, read from the public table beside this file."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path

import chain_art
from common import finish, need, read, rows_of, table, text

ALSO = ("chain_art.py",)
TABLES = {"GROUPS.tsv": "order group who_spoke tie amount_usd date page sha256",
          "CROPS.tsv": "file page read_utc words marked_words mark marks_px sha256"}
TEXTS = ("README.md", "LIMITS.md", "CROP_LEFT.png", "CROP_RIGHT.png")


def subset(raw, case):
    """The table of the groups and the two passages cut from the pages."""
    here = Path(__file__).resolve().parent / "crops_groups"
    return {**raw, **{n: (here / n).read_bytes() for n in ("CROPS.tsv", "CROP_LEFT.png", "CROP_RIGHT.png")}}


def million(value):
    need(value % 1000000 == 0, "a sum of whole millions")
    return f"${value // 1000000} million"


def facts(t, case):
    rows = t["GROUPS.tsv"]
    order = list(dict.fromkeys((r["order"], r["group"]) for r in rows))
    need([o for o, _ in order] == [str(i) for i in range(1, len(order) + 1)] and len(order) == len(case["groups"]), "the groups and their order")
    groups = []
    for (number, group), g in zip(order, case["groups"]):
        need(group.removeprefix("The ") == g["group"], "another group in this place: " + group)
        of = [r for r in rows if r["order"] == number]
        need(len({r["who_spoke"] for r in of}) == 1 and all(r["page"] and len(r["sha256"]) == 64 for r in of), "a fact without its page")
        found = [r for r in of if r["tie"] != "none found"]
        need(bool(found) == g["found"] and (found or len(of) == 1), "a tie that the table does not have, or one left out: " + group)
        for words in g["proof"]:
            need(any(words in " | ".join((r["who_spoke"], r["tie"], r["amount_usd"], r["date"])) for r in of), f"the table does not say of {group}: {words}")
        groups.append(dict(group=g["group"], tie=g["tie"], found=g["found"]))
    first = [r for r in rows if r["order"] == "1"]
    [whole] = [r for r in first if r["tie"].startswith("Carson co-founded Public First Action. Anthropic gave Public First Action $40 million")]
    [one] = [r for r in first if '"Anthropic is donating $20 million to Public First Action"' in r["tie"]]
    need(any(r["tie"].strip('"') == "we do not take money from industry" for r in first), "the group's own words on industry money")
    for words in case["frames"]:
        need(any(words in r["tie"] for r in first), "the table does not say: " + words)
    total, part = int(whole["amount_usd"]), int(one["amount_usd"])
    day, year = one["date"].rsplit(", ", 1)
    need(whole["date"] == f"{day} and {case['second_day']}, {year}" and 0 < part < total, "the two dates of the money")
    return dict(groups=groups, total=total, part=part, date=one["date"])


def spec(t, case):
    n = facts(t, case)
    pages = {c["file"]: c for c in t["CROPS.tsv"]}
    need(list(pages) == ["CROP_LEFT.png", "CROP_RIGHT.png"] and all(c["marked_words"] in c["words"] and c["mark"] in ("tint", "line") for c in pages.values()), "the two passages")
    need(all(any(c["marked_words"] in r["tie"] for r in t["GROUPS.tsv"] if r["page"] == c["page"]) for c in pages.values()), "a passage that the table does not have")
    side = lambda key, file: {**case[key], "page": pages[file]["page"].split("//")[1].split("/")[0]}
    return dict(name=case["name"], person=case["person"], left=side("left", "CROP_LEFT.png"), right=side("right", "CROP_RIGHT.png"), left_words=case["left_words"], amount=million(n["total"]).upper(),
                giver=case["giver"], money_words=f"Anthropic announced {million(n['part'])} for Public First Action on {n['date']}, and another {million(n['total'] - n['part'])} on {case['second_day']}.",
                groups=n["groups"], principle=case["principle"].format(total=million(n["total"]), n=("no", "one", "two", "three", "four", "five", "six")[len(n["groups"])]), source=case["source"])


def labels(s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda v: " ".join(v.splitlines())
    side = lambda f: " · ".join(v for v in (f["verb"], flat(f["group"]), f["note"], f["page"]) if v)
    return ("\n".join([flat(s["name"]), s["person"].upper(), side(s["left"]), side(s["right"]), s["left_words"], f"{s['amount']} · {s['giver']}", s["money_words"]] +
                      [f"{g['group']} · {g['tie']}" for g in s["groups"]] + [flat(s["principle"]), flat(s["source"])]) + "\n").encode()


def cut(raw, t):
    out = []
    for c in t["CROPS.tsv"]:
        need(sha256(raw[c["file"]]).hexdigest() == c["sha256"], "a changed passage " + c["file"])
        out.append((raw[c["file"]], c["mark"], [tuple(map(int, m.split(","))) for m in c["marks_px"].split(";")]))
    return out


def readme(raw, t, case):
    page = raw["README.md"].decode("utf-8")
    shown = rows_of(page)
    need(len(shown) == len(case["groups"]) and all(r.split(" | ")[1] == g["group"] and (r.endswith("| none found |") != g["found"]) for r, g in zip(shown, case["groups"])), "the README table differs from the card")
    need("Four of them have a tie" in page and sum(g["found"] for g in case["groups"]) == 4, "the README counts other ties")
    need("It did not go to Americans for Responsible Innovation or to any other of the six groups" in raw["LIMITS.md"].decode("utf-8"), "the LIMITS do not say where the money went")
    if case["added"] not in page:
        page = page.rstrip("\n") + "\n\n" + case["added"] + "\n"
    return finish(page).encode()


def files(raw, case, fonts):
    t = read(raw, TABLES, TEXTS)
    s = spec(t, case)
    image, boxes = chain_art.render(s, cut(raw, t), fonts)
    png = BytesIO()
    image.save(png, format="PNG")
    return {**raw, "CARD.png": png.getvalue(), "CARD.json": text(s), "ARTWORK.json": text(boxes), "CAPTION_FACTS.txt": labels(s), "README.md": readme(raw, t, case), "INPUT.json": text(case),
            "RECOUNT.tsv": table(["group", "tie"], [dict(group=g["group"], tie=g["tie"]) for g in s["groups"]])}
