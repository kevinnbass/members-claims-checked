"""One television invoice entry, computed from the public records in INPUT.json alone."""
import csv
from collections import OrderedDict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
import json
import re

from PIL import Image

import ad_art
import source_panel

SENTENCE = ("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, "
            "and another $20 million on July 21.")
RESTRICTION = ("Anthropic says both donations were for public education and policy only "
               "and could not be used to influence any candidate’s election.")
SECOND = date(2026, 7, 21)
STATES = {"FL": "Florida", "MO": "Missouri", "TX": "Texas"}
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
RECOUNT = "station invoice_no advertiser_as_printed product_as_printed label_match flight_start flight_end gross_usd record_id page public_url".split()
GIFT_WORDS = {"employee": "from donors listing Anthropic as employer", "pac": "from AnthroPAC",
              "lobbyist": "from Anthropic’s lobbyists, personal gifts through June 30, 2026"}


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


def span(r):
    a, b = (day(date.fromisoformat(r[k])) for k in ("flight_start", "flight_end"))
    return a if a == b else f"{a} to {b}"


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


def station(row):
    """Call sign as the study names it. Two stations on one invoice stay together."""
    return names([s.removesuffix("-TV") for s in row["network"].split(";")])


def recount(view):
    """Every counted invoice once, by station. Nothing else enters the amount."""
    member, ad, detail = view["member"], view["ad"], view["detail"]
    need(member["state"] in STATES and member["office"] in ("House", "Senate"), "unknown seat")
    need(view["layout"]["funding"] == SENTENCE, "announcement wording")
    need((ad["kind"], ad["position"], ad["source_type"]) == ("invoice", "unspecified", "PF1"), "not a station invoice card")
    need(ad["source_rows"].split(",") == [r["record_id"] for r in detail], "detail differs from the signed row list")
    counted = [r for r in detail if r["counted"] == "true"]
    for r in detail:
        need(r["measure"] == "pf1_invoice" and r["counted"] in ("true", "false"), "other measure")
        if r["counted"] == "false":
            need(cents(r["counted_usd"]) == 0 and r["role"] != "invoice", "an uncounted row carries money")
    need(counted and all(r["role"] == "invoice" and r["position"] == "unspecified" and
                         r["counted_usd"] == r["charge_usd"] and cents(r["counted_usd"]) > 0 for r in counted),
         "a counted row is not one gross invoice")
    for field in ("transaction", "document_sha256"):
        need(len({r[field] for r in counted}) == len(counted), "an invoice appears twice")
    need(len({r["estimate"] for r in counted}) == 1 and len({r["spot"] for r in counted}) == 1, "estimate or ad code differs")
    start, end = min(r["flight_start"] for r in counted), max(r["flight_end"] for r in counted)
    need((start, end) == (ad["start"], ad["end_date"]), "flight dates differ")
    total = sum(cents(r["counted_usd"]) for r in counted)
    need(total == cents(ad["amount_usd"]) >= 4000000, "invoice sum differs from the signed amount")
    tag = view["label"]["printed"]
    rows, stations = [], OrderedDict()
    for r in counted:
        product, advertiser = printed(r, "Product"), printed(r, "Advertiser as printed")
        need("public first action" in advertiser.lower(), "advertiser spelling")
        by_name = tag in product
        rows.append(dict(station=station(r), invoice_no=r["transaction"], advertiser_as_printed=advertiser,
                         product_as_printed=product, label_match="printed label" if by_name else "estimate and ad code",
                         flight_start=r["flight_start"], flight_end=r["flight_end"], gross_usd=r["counted_usd"],
                         record_id=r["record_id"], page=r["page"], public_url=r["public_url"]))
        stations[station(r)] = stations.get(station(r), 0) + cents(r["counted_usd"])
    named = [r for r in rows if r["label_match"] == "printed label"]
    need(len(named) == view["label"]["invoices"] and named, "label count differs")
    order = sorted(stations.items(), key=lambda kv: (-kv[1], kv[0]))
    return dict(total=total, rows=rows, stations=order, named=named, start=date.fromisoformat(start),
                end=date.fromisoformat(end), estimate=counted[0]["estimate"], code=counted[0]["spot"])


def gifts(view):
    """Signed categories with money, each on its own. Never added to the invoices or to each other."""
    out = []
    for g in view.get("gifts", []):
        own = cents(g["own_usd"])
        need(own == cents(g["own_campaign_usd"]) + cents(g["own_leadership_usd"]), "gift split")
        shared = sum(cents(g[k]) for k in ("joint_campaign_usd", "joint_leadership_usd",
                                           "additional_campaign_share_usd", "additional_leadership_share_usd"))
        need(0 <= shared <= own or not own, "allocated share exceeds the gift total")
        if own:
            out.append((g["category"], own, shared))
    return out


def spec(view):
    n = recount(view)
    member, label = view["member"], view["label"]["printed"]
    title = "U.S. Rep." if member["office"] == "House" else "U.S. Senator"
    named, other = len(n["named"]), [r for r in n["rows"] if r["label_match"] != "printed label"]
    note = f"{Word(named) if other else 'All ' + word(named)} invoices print {label}."
    if other:
        who = list(OrderedDict.fromkeys(r["station"] for r in other))
        if len(other) == 1:
            note += f" {who[0]}’s has the same estimate and ad code."
        elif len(who) == 1:
            note += f" {who[0]}’s {word(len(other))} have the same estimate and ad code."
        else:
            note += f" The other {word(len(other))} have the same estimate and ad code."
    if view["label"].get("forms"):
        note += f" {Word(view['label']['forms'])} station forms name {member['name']}."
    when = f"Flight dates {day(n['start'])} to {day(n['end'], True)}"
    when += (", after both announcements" if n["start"] > SECOND else
             ", across the July 21 announcement" if n["end"] >= SECOND else ", before the July 21 announcement")
    pac = list(OrderedDict.fromkeys(r["station"] for r in n["rows"] if r["advertiser_as_printed"].endswith("PAC")))
    tracing = "Neither announcement links funds to this TV time. The files do not establish who paid or a position on " \
              + view["label"]["surname"] + "."
    if pac:
        tracing += f" {names(pac)} print the advertiser as POL/Public First Action PAC."
    if view["label"].get("also"):
        tracing += " " + view["label"]["also"]
    out = dict(kicker=f"{title} {member['name']}   /   {STATES[member['state']]}   /   2026",
               name=f"TV time labeled {label}" + view["label"].get("headline", ""),
               label=f"{Word(len(n['rows']))} TV invoices labeled Public First Action · gross",
               amount=usd(n["total"]), tag="BILLED", funding=view["layout"]["funding"], dates=when,
               rows=[dict(label=s, value=usd(c)) for s, c in n["stations"]], bars=True, note=note,
               crop_label=view["crop"]["label"], restriction=RESTRICTION, tracing=tracing,
               source="Gross includes agency commissions. FCC station files through Dec. 19, 2026"
                      + (", FEC and LD-203 filings." if gifts(view) else ", and Anthropic’s announcements."))
    cells = []
    for category, own, shared in gifts(view):
        words = GIFT_WORDS[category]
        if category == "employee" and shared:
            words += ", all of it" if shared == own else f", {usd(shared)} of it"
            words += " allocated before shared costs"
        cells.append(dict(label=words, value=usd(own)))
    if cells:
        out.update(gifts_head=f"Separate from the TV time: gifts to {view['label']['surname']}’s committees since Jan. 1, 2025",
                   gifts=cells)
    return out


def labels(member, s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda t, by=" ": by.join(t.splitlines())
    line = [f"{member['name']}, {member['office']} · {member['party']}-{member['state']}.",
            f"{s['amount']} {s['tag']} · {flat(s['label'], ' · ')}", s["funding"], s["dates"]]
    line += [f"{flat(r['label'])} · {r['value']}" for r in s["rows"]]
    line.append(flat(s["note"]))
    if s.get("gifts"):
        line.append(s["gifts_head"])
        line += [f"{flat(r['label'])} · {r['value']}" for r in s["gifts"]]
    if "excerpt" in s:
        line.append("“" + flat(s["excerpt"]) + "”")
    if "crop_label" in s:
        line.append(flat(s["crop_label"]))
    line += [flat(s[k]) for k in ("restriction", "tracing", "source")]
    return ("\n".join(line) + "\n").encode()


def draw(view, fonts, crop):
    need(sha256(crop).hexdigest() == view["crop"]["png_sha256"], "source crop differs")
    with Image.open(BytesIO(crop)) as im:
        shown = source_panel.panel(im, view["crop"])
    s = spec(view)
    image, boxes = ad_art.render(s, fonts, shown)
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
    n = recount(view)
    member, label, ad = view["member"], view["label"]["printed"], view["ad"]
    roles = {}
    for r in view["detail"]:
        roles[r["role"]] = roles.get(r["role"], 0) + 1
    by_sha = {r["document_sha256"]: r for r in view["detail"]}
    news = [r for r in view["detail"] if r["role"] in ("announcement", "restriction")]
    first, second = [r["public_url"] for r in news if r["role"] == "announcement"]
    crop = view["crop"]
    x, y, x2, y2 = crop["rectangle_pt"]
    px = [round(v * crop["dpi"] / 72) for v in (x, y, x2 - x, y2 - y)]
    lines = "\n".join(f"| {r['station']} | {usd(cents(r['gross_usd']))} | {r['advertiser_as_printed']} | {r['product_as_printed']} | "
                      f"{span(r)} | "
                      f"[{r['invoice_no']}]({r['public_url']}), p. {r['page']} |" for r in
                      sorted(n["rows"], key=lambda r: (-cents(r["gross_usd"]), r["invoice_no"])))
    named = sum(cents(r["gross_usd"]) for r in n["named"])
    split = f"{Word(len(n['named']))} invoices print {label} in the product field ({usd(named)})."
    if len(n["named"]) != len(n["rows"]):
        k = len(n["rows"]) - len(n["named"])
        split += (f" {Word(k)} more, {usd(n['total'] - named)}, {'prints' if k == 1 else 'print'} no name there and "
                  f"{'carries' if k == 1 else 'carry'} the same estimate {n['estimate']} and ad code {n['code']}.")
    gift_rows = gifts(view)
    gift_text = ""
    if gift_rows:
        items = "\n".join(f"- {usd(own)} {GIFT_WORDS[c]}" + (f", of which {usd(sh)} came as shares allocated by joint fundraising "
                          "committees before shared costs" if sh else "") + "." for c, own, sh in gift_rows)
        gift_text = f"""
## Gifts, kept apart

This is separate money. It is not part of the amount above, and the lines are not added to each other.

{items}

DATA.tsv gives each category with its dates and recipient committees. RECORDS.tsv and CITATIONS.tsv give each filing line. What a joint fundraising committee kept back for costs is not known for a single donor.
"""
    limits = "\n\n".join(q["qualification"] for q in view["qualifications"] if q["category"] == "ads")
    out = f"""# TV time labeled {label}

{Word(len(n['rows']))} TV invoices under Public First Action labels bill {usd(n['total'])} gross for flights from {day(n['start'])} to {day(n['end'], True)}. {split}

{view['label']['identity']}

## The invoices

| Station | Gross billed | Advertiser as printed | Product as printed | Flight | Invoice |
| --- | ---: | --- | --- | --- | --- |
{lines}

Each invoice counts once. AD_DETAIL.tsv holds all {len(view['detail'])} rows behind this count: {names([f"{v} {k}" for k, v in sorted(roles.items(), key=lambda kv: -kv[1])])}. Only the {len(n['rows'])} invoice rows carry money. Orders, contracts, agreements, deposits, copies, commissions and net amounts are listed there with zero. RECOUNT.tsv repeats the count.

## What the records do not say

{limits}
{gift_text}
## Funding context

{view['layout']['funding']}

The [first announcement]({first}) is dated Feb. 12, 2026. The [second]({second}) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate.

## The original on the card

SOURCE_CROP.png is an unmarked crop of page {crop['page']} of [{crop['label'].splitlines()[0].split(', page')[0]}]({crop['public_url']}), PDF SHA256 {crop['pdf_sha256']}. The rectangle runs from ({x}, {y}) to ({x2}, {y2}) in points from the upper left. The card lays a tint behind the printed words and changes no letter. {view['crop']['fonts']}With that PDF saved as original.pdf:

    pdftoppm -f {crop['page']} -l {crop['page']} -singlefile -r {crop['dpi']} -x {px[0]} -y {px[1]} -W {px[2]} -H {px[3]} -png original.pdf SOURCE_CROP

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the invoices and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
"""
    return page_head(view, s, out).encode()


def files(view, fonts, crop):
    png, s, boxes = draw(view, fonts, crop)
    n = recount(view)
    return {"CARD.png": png, "CARD.json": text(s), "ARTWORK.json": text(boxes),
            "CAPTION_FACTS.txt": labels(view["member"], s), "README.md": readme(view, s),
            "ADS.tsv": table(ADS, [view["ad"]]), "RECOUNT.tsv": table(RECOUNT, n["rows"]),
            "AD_DETAIL.tsv": table(DETAIL, view["detail"]),
            "RECORDS.tsv": table(RECORDS, view["records"]),
            "CITATIONS.tsv": table(CITATIONS, view["citations"]),
            "QUALIFICATIONS.tsv": table(QUALIFICATIONS, view["qualifications"]),
            "SOURCES.tsv": table(SOURCES, view["sources"]),
            "DATA.tsv": table(DATA, view["gifts"])}
