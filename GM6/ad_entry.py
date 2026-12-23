"""One cable TV bill entry, computed from the public records in INPUT.json alone."""
import csv
from collections import OrderedDict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
import json
import re

from PIL import Image

import bill
import cable_art
import source_panel

SENTENCE = ("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, "
            "and another $20 million on July 21.")
RESTRICTION = ("Anthropic says both donations were for public education and policy only "
               "and could not be used to influence any candidate’s election.")
SECOND = date(2026, 7, 21)
STATES = {"AL": "Alabama"}
MONTHS = "Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.".split()
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split()
ADS = "source_type spender spender_id kind basis amount_usd start end_date cutoff position label speech_ask source_rows wording_limits".split()
DETAIL = ("bioguide record_id measure position role counted counted_usd purpose_as_filed spender spender_id payee payee_id candidate_id "
          "disbursement_date dissemination_date flight_start flight_end air_date network air_time zone spot charge_usd page contract "
          "estimate system client document_sha256 filing original_line transaction public_url public_locator receipt_start receipt_end "
          "pfa_usd total_receipts_usd public_first_pac_usd receipt_basis limit").split()
RECORDS = "record_id category component usd date committee_id committee source_key source_line filing transaction original_line link".split()
CITATIONS = "record_id member_key bioguide category source_key saved_locator saved_sha256 public_url public_locator".split()
QUALIFICATIONS = "member_key bioguide category measure since cutoff record_ids qualification".split()
SOURCES = "source_key sha256 public_url".split()
DATA = ("category since cutoff reporting_side reported_usd direct_campaign_usd direct_leadership_usd joint_whole_usd joint_campaign_usd "
        "joint_leadership_usd joint_party_usd joint_other_usd joint_pending_usd additional_campaign_share_usd "
        "additional_leadership_share_usd payer_only_usd own_campaign_usd own_leadership_usd own_usd recipient_ids joint_ids other_ids "
        "source_rows").split()
RECOUNT = "network_code kind spots gross_usd first_air_date last_air_date programs".split()
NEWS = {"FXNC": "Fox News", "CNN": "CNN", "MNOW": "MS NOW"}
SPORT = re.compile(r"\b(?:PGA|MLB|NASCAR|ARCA)\b")
SPORT_CODES = {"GOLF", "BRVS", "TBSC", "FS1", "USA", "TRU"}
GIFT_WORDS = {"employee": "Donors listing Anthropic as employer", "pac": "AnthroPAC",
              "lobbyist": "Anthropic’s lobbyist, to June 30, 2026"}


def need(ok, why):
    if not ok:
        raise ValueError(why)


def cents(value):
    need(isinstance(value, str) and re.fullmatch(r"(?:0|[1-9]\d*)\.\d\d", value), "dollars need two decimals")
    return int(Decimal(value) * 100)


def usd(c):
    return f"${c // 100:,}" if c % 100 == 0 else f"${c // 100:,}.{c % 100:02d}"


def word(n):
    return WORDS[n] if n < len(WORDS) else str(n)


def Word(n):
    return word(n)[:1].upper() + word(n)[1:]


def day(d, year=False):
    return f"{MONTHS[d.month - 1]} {d.day}" + (f", {d.year}" if year else "")


def names(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def table(columns, rows):
    out = StringIO(newline="")
    w = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n", extrasaction="raise")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def printed(row, field):
    m = re.search(field + r": (.*?) \((?:p\.|scan|image)", row["limit"])
    need(m, "missing printed " + field)
    return m[1]


def recount(view):
    """The one bill counts once. Its aired spots, by network, must add up to it. Nothing else enters the amount."""
    member, ad, detail, spots = view["member"], view["ad"], view["detail"], view["spots"]
    need(member["state"] in STATES and member["office"] in ("House", "Senate"), "unknown seat")
    need(view["layout"]["funding"] == SENTENCE, "announcement wording")
    need((ad["kind"], ad["position"], ad["source_type"]) == ("invoice", "unspecified", "PF1"), "not a station invoice card")
    need(ad["source_rows"].split(",") == [r["record_id"] for r in detail], "detail differs from the signed row list")
    for r in detail:
        need(r["measure"] == "pf1_invoice" and r["counted"] in ("true", "false"), "other measure")
        if r["counted"] == "false":
            need(cents(r["counted_usd"]) == 0 and r["role"] != "invoice", "an uncounted row carries money")
    counted = [r for r in detail if r["counted"] == "true"]
    need(len(counted) == 1, "one bill expected")
    [row] = counted
    need(row["role"] == "invoice" and row["position"] == "unspecified" and row["counted_usd"] == row["charge_usd"], "a counted row is not one gross invoice")
    need((row["flight_start"], row["flight_end"]) == (ad["start"], ad["end_date"]), "flight dates differ")
    need("public first action" in printed(row, "Advertiser as printed").lower(), "advertiser spelling")
    need(printed(row, "Client code") == row["client"] == view["label"]["printed"], "client code differs")
    total = cents(row["counted_usd"])
    need(total == cents(ad["amount_usd"]) >= 4000000, "invoice sum differs from the signed amount")
    need(all(set(s) == set(bill.COLUMNS) for s in spots), "spot columns")
    need(sum(cents(s["charge_usd"]) for s in spots) == total, "the spots do not add up to the bill")
    need(f"{len(spots)} spots aired" in row["limit"], "spot count differs")
    days = sorted(s["air_date"] for s in spots)
    need((days[0], days[-1]) == (ad["start"], ad["end_date"]), "first or last spot differs from the signed dates")
    networks = {}
    for s in spots:
        n = networks.setdefault(s["network"], dict(spots=0, usd=0, days=[], programs={}))
        n["spots"], n["usd"] = n["spots"] + 1, n["usd"] + cents(s["charge_usd"])
        n["days"].append(s["air_date"])
        n["programs"][s["program"]] = n["programs"].get(s["program"], 0) + 1
        need(s["network"] in NEWS or s["network"] in SPORT_CODES and SPORT.search(s["program"]), "a spot is neither news nor sport")
    need(set(networks) == set(NEWS) | SPORT_CODES, "networks differ")
    order = sorted(networks.items(), key=lambda kv: (-kv[1]["usd"], kv[0]))
    rows = [dict(network_code=k, kind="News, " + NEWS[k] if k in NEWS else "Sports", spots=str(v["spots"]), gross_usd=f"{v['usd'] / 100:.2f}",
                 first_air_date=min(v["days"]), last_air_date=max(v["days"]),
                 programs="; ".join(sorted(v["programs"], key=lambda p: (-v["programs"][p], p))[:3])) for k, v in order]
    return dict(total=total, rows=rows, row=row, count=len(spots), start=date.fromisoformat(ad["start"]),
                end=date.fromisoformat(ad["end_date"]))


def gifts(view):
    """Signed categories with money, each on its own. Never added to the bill or to each other."""
    out = []
    for g in view["gifts"]:
        own = cents(g["own_usd"])
        need(own == cents(g["own_campaign_usd"]) + cents(g["own_leadership_usd"]), "gift split")
        need(own == cents(g["direct_campaign_usd"]) + cents(g["direct_leadership_usd"]), "these gifts are all direct")
        if own:
            out.append((g["category"], own, cents(g["own_campaign_usd"]), cents(g["own_leadership_usd"])))
    need(out and len({c for c, *_ in out}) == len(out), "gift categories")
    return sorted(out, key=lambda g: -g[1])


def discounts(view):
    """What the bill takes off its own gross, and the net it prints."""
    off = [cents(r["usd"]) for r in view["records"] if r["component"] == "control" and r["transaction"] == recount(view)["row"]["transaction"]]
    need(len(off) == 3 and recount(view)["total"] - off[0] - off[1] == off[2], "gross less discounts differs from the printed net")
    return off


def spec(view):
    n, off = recount(view), discounts(view)
    member, label = view["member"], view["label"]
    title = "U.S. Rep." if member["office"] == "House" else "U.S. Senator"
    need(n["start"] > SECOND, "the spots do not follow both announcements")
    out = dict(kicker=f"{title} {member['name']}   /   {STATES[member['state']]}   /   2026",
               name=f"TV ads, {member['name']}’s district",
               label=f"{n['count']} cable TV spots labeled {label['printed']}, the district he represents, billed under Public First Action’s name · gross",
               amount=usd(n["total"]), tag="BILLED", funding=view["layout"]["funding"],
               dates=f"Aired {day(n['start'])} to {day(n['end'], True)}, after both announcements",
               rows=[], bars=False, note=label["sponsor"],
               crop_label=view["crop"]["label"],
               gifts_head=f"Separate: gifts to {label['surname']}’s committees since Jan. 1, 2025",
               gifts=[dict(label=GIFT_WORDS[c], value=usd(own)) for c, own, *_ in gifts(view)],
               restriction=RESTRICTION,
               tracing="No donation is traced to these ads.",
               source="FCC, FEC and LD-203 filings. Gross is before agency discounts.")
    return out


def labels(member, s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda t, by=" ": by.join(t.splitlines())
    line = [f"{member['name']}, {member['office']} · {member['party']}-{member['state']}.",
            f"{s['amount']} {s['tag']} · {flat(s['label'], ' · ')}", s["funding"], s["dates"]]
    line += [f"{flat(r['label'])} · {r['value']}" for r in s["rows"]]
    line += [flat(s["note"]), flat(s["crop_label"]), s["gifts_head"]]
    line += [f"{flat(r['label'])} · {r['value']}" for r in s["gifts"]]
    line += [flat(s[k]) for k in ("restriction", "tracing", "source")]
    return ("\n".join(line) + "\n").encode()


def draw(view, fonts, crop):
    need(sha256(crop).hexdigest() == view["crop"]["png_sha256"], "source crop differs")
    with Image.open(BytesIO(crop)) as im:
        shown = source_panel.panel(im, view["crop"])
    s = spec(view)
    image, boxes = cable_art.render(s, fonts, shown)
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue(), s, boxes


def finding(view, s, old):
    """The title: what was found, with its size, in the words of the page's own first sentence or of the card. The lines and the dates of
    reported spending stay: a spender may have reported more for the same person. Not every invoice prints the label: then it says how many."""
    first = old.split("\n\n")[1]
    if view["ad"]["kind"] == "affidavit":
        said = re.match(r"An FCC affidavit of performance (lists gross charges of .+? for \d+ spots .+?), aired from ", first)
        if not said:
            raise ValueError("the first sentence has another form")
        return "A station affidavit in the FCC’s files " + said[1]
    if view["ad"]["kind"] != "invoice":
        if not re.fullmatch(r".+ reported \$[\d,.]+ of spending .+ on [a-z]+ FEC lines?, disseminated .+ 2026\.", first):
            raise ValueError("the first sentence has another form")
        return first[:-1]
    if "spots" in view:
        return f"A bill naming Public First Action as the advertiser charges {s['amount']} gross for {old[2].lower()}{old.splitlines()[0][3:]}"
    n, name = recount(view), " ".join(s["name"].splitlines())
    some = "" if len(n["named"]) == len(n["rows"]) else f", {word(len(n['named']))} of them"
    return f"{s['label'].split(' · ')[0]} bill {s['amount']} gross{some} for {name}"


def page_head(view, s, old):
    """The page with its head: the finding, the card, the first paragraph, what the card says of the money, the tables, the sources, the
    check, the limits, the maker. The rest of the old text follows word for word."""
    kind, blocks = view["ad"]["kind"], old.split("\n\n")
    news = [r["public_url"] for r in view["detail"] if r["role"] == "announcement"]
    counted = list(dict.fromkeys(r["public_url"] for r in view["detail"] if r["counted"] == "true"))
    thing = {"invoice": "the spots by network" if "spots" in view else "the invoices", "affidavit": "every spot"}.get(kind, "the counted lines")
    tables = f"[{thing}](RECOUNT.tsv), " + ("[every spot](SPOTS.tsv), " if "spots" in view else "") + \
        "[every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv)" + \
        ("" if "gifts" not in view else " and [the gifts, kept apart](DATA.tsv)" if any(cents(g["own_usd"]) for g in view["gifts"]) else
         " and [the gifts looked for, none counted](DATA.tsv)")
    if kind == "invoice" and "spots" not in view:
        papers = f"the stations’ public files at the FCC. Every invoice is linked in the table below, the one on the card is [here]({view['crop']['public_url']})" \
            if view["crop"]["public_url"] in counted else \
            f"the stations’ public files at the FCC. Every invoice is linked in the table below, the station form on the card is [here]({view['crop']['public_url']})"
    elif kind in ("invoice", "affidavit"):
        papers = f"[the {'bill' if kind == 'invoice' else 'affidavit'}]({counted[0]}) in the public files at the FCC"
    else:
        papers = "reports filed with the Federal Election Commission: " + ", ".join(f"[{u.rsplit('/', 1)[1].removesuffix('.fec')}]({u})" for u in counted)
    ads = "ads and mailers" if "mailers" in s["name"] else "ads"
    if s.get("flow"):
        papers += ". The share rests on the reports named below"
    limits = "that a donation of Anthropic’s paid for this: none is traced."
    if kind == "electioneering":
        limits += f" Whether the ad was for or against {view['member']['name']}, or what it said: the notice does not tell."
    elif kind in ("support", "oppose"):
        limits += f" What the {ads} said: the filings give only their purpose, and support or oppose is the spender’s own code."
    else:
        limits += " Who paid, or that it was paid. What was said on the air, or for or against whom."
    if s.get("flow"):
        limits += " Which dollars paid for any of them: the share of the receipts is that of the whole period, money that came after these ads included."
    if any(cents(g["own_usd"]) for g in view.get("gifts", [])):
        limits += " A sum of the ads and the gifts: they are separate money and are never added."
    share = [f"{s['note']}: {s['flow'][0]['value']} of {s['flow'][1]['value']} ({s['flow'][1]['label'][0].lower()}{s['flow'][1]['label'][1:]})."] if s.get("flow") else []
    return "\n\n".join([
        "# " + finding(view, s, old), f"![The card: {finding(view, s, old)}](CARD.png)", blocks[1],
        " ".join(share + [" ".join(s[k].splitlines()) for k in ("funding", "restriction")]), "\n".join([
        f"- **The tables behind the card:** {tables}.",
        f"- **The sources:** {papers}. Anthropic’s announcements of [Feb. 12]({news[0]}) and [July 21, 2026]({news[1]}). [SOURCES.tsv](SOURCES.tsv) has the hashes.",
        "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). "
        "It checks every file, counts again, draws the card and compares it.",
        f"- **What it does not show:** {limits}",
        "- **Who made it:** scripts and AI models. Not checked by a person."]), *blocks[2:]])


def readme(view, s):
    n, off = recount(view), discounts(view)
    member, label, row, crop = view["member"], view["label"], n["row"], view["crop"]
    news = [r for r in view["detail"] if r["role"] in ("announcement", "restriction")]
    first, second = [r["public_url"] for r in news if r["role"] == "announcement"]
    [release] = [r for r in view["detail"] if "release of July 17, 2026" in r["limit"]]
    [form] = [r for r in view["detail"] if r["role"] == "identity" and r["limit"].startswith("Station form")]
    left_out = "\n".join(f"- [{r['network']}]({r['public_url']}): {r['limit']}" for r in view["detail"] if r["role"] == "exclusion" and "Second copy" not in r["limit"])
    x, y, x2, y2 = crop["rectangle_pt"]
    px = [round(v * crop["dpi"] / 72) for v in (x, y, x2 - x, y2 - y)]
    table_rows = "\n".join(f"| {r['network_code']} | {r['kind']} | {r['spots']} | {usd(cents(r['gross_usd']))} | {r['programs']} |" for r in n["rows"])
    regions = {}
    for q in view["spots"]:
        regions[q["region"].split("/")[1]] = regions.get(q["region"].split("/")[1], 0) + 1
    stand_in = sum(q["charge_from"] != "charges column" for q in view["spots"])
    items = "\n".join(f"- {usd(own)}, {GIFT_WORDS[c][0].lower() + GIFT_WORDS[c][1:] if c == 'employee' else GIFT_WORDS[c]}. " + " and ".join(
        f"{usd(v)} to {who}" for v, who in ((camp, "his campaign"), (pac, "American Security PAC, his leadership PAC")) if v) + "." for c, own, camp, pac in gifts(view))
    limits = "\n\n".join(q["qualification"] for q in view["qualifications"] if q["category"] == "ads")
    gift_limits = "\n\n".join(q["qualification"] for q in view["qualifications"] if q["category"] != "ads")
    out = f"""# Cable TV time labeled {label['printed']}, {member['name']}’s district

One Spectrum Reach bill, [{row['transaction']}]({row['public_url']}), charges {usd(n['total'])} gross for {n['count']} cable TV spots that aired from {day(n['start'])} to {day(n['end'], True)}. It names the advertiser as “{printed(row, 'Advertiser as printed')}” (pages 3 and 5) and the client code as “{label['printed']}” (pages 5 and 6). It is addressed to Ampersand and prints {usd(off[2])} due after {usd(off[0])} of agency discount and {usd(off[1])} of rep firm discount.

{label['identity']}

## The spots

SPOTS.tsv lists every aired spot as the bill does on pages 11 to 34, with its network, date, time, program and charge. The {n['count']} charges add up to the bill. The bill lists four cable zones: {names([f"{k} ({v} spots)" for k, v in sorted(regions.items(), key=lambda kv: -kv[1])])}.

| Network code | Kind | Spots | Gross | Programs named most often |
| --- | --- | ---: | ---: | --- |
{table_rows}

The bill says that its program titles are estimates. Every spot on the six channels marked Sports ran in golf, baseball or motor racing. For {stand_in} spots the program title covers the charge column. There the rate of the same order line (pages 6 to 11) stands in, and SPOTS.tsv marks it.

AD_DETAIL.tsv holds all {len(view['detail'])} rows behind this count. Only the bill carries money. RECOUNT.tsv repeats the table above.

## The sponsor’s own words

Public First Action wrote on July 17, 2026 that it would be “rolling out advertisements highlighting the strong records of 12 Republican members of Congress”. The first name on its list is “Rep. Mike Rogers, AL-03” ([release]({release['public_url']})). The release names no station, price or spot code. Its list, as saved, prints eleven names.

A [WRBL station form]({form['public_url']}) with the bill’s spot code, {row['spot']}, names Public First Action as the sponsor. It names no candidate.

## Left out

{left_out}

These are orders without a bill in the record set. They are not in the {usd(n['total'])}.

## What the records do not say

{limits}

## Gifts, kept apart

This is separate money. It is not part of the amount above, and the lines are not added to each other.

{items}

DATA.tsv gives each category with its dates and recipient committees. RECORDS.tsv and CITATIONS.tsv give each filing line.

{gift_limits}

## Funding context

{view['layout']['funding']}

The [first announcement]({first}) is dated Feb. 12, 2026. The [second]({second}) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate.

## The original on the card

SOURCE_CROP.png is an unmarked crop of page {crop['page']} of the bill, PDF SHA256 {crop['pdf_sha256']}. The rectangle runs from ({x}, {y}) to ({x2}, {y2}) in points from the upper left. The card underlines the advertiser, lays a tint behind the client code and changes no letter. With that PDF saved as original.pdf:

    pdftoppm -f {crop['page']} -l {crop['page']} -singlefile -r {crop['dpi']} -x {px[0]} -y {px[1]} -W {px[2]} -H {px[3]} -png original.pdf SOURCE_CROP

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds up the spots and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops. To read the spots again from the saved bill (needs pdftotext):

    python3 -IB bill.py original.pdf ../SPOTS_again.tsv
"""
    return page_head(view, s, out).encode()


def files(view, fonts, crop):
    png, s, boxes = draw(view, fonts, crop)
    n = recount(view)
    return {"CARD.png": png, "CARD.json": text(s), "ARTWORK.json": text(boxes),
            "CAPTION_FACTS.txt": labels(view["member"], s), "README.md": readme(view, s),
            "ADS.tsv": table(ADS, [view["ad"]]), "RECOUNT.tsv": table(RECOUNT, n["rows"]),
            "SPOTS.tsv": bill.table(view["spots"]), "AD_DETAIL.tsv": table(DETAIL, view["detail"]),
            "RECORDS.tsv": table(RECORDS, view["records"]),
            "CITATIONS.tsv": table(CITATIONS, view["citations"]),
            "QUALIFICATIONS.tsv": table(QUALIFICATIONS, view["qualifications"]),
            "SOURCES.tsv": table(SOURCES, view["sources"]),
            "DATA.tsv": table(DATA, view["gifts"])}
