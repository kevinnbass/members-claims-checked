"""One federal-filing or affidavit ad entry, computed from the public records in INPUT.json alone."""
import csv
from collections import OrderedDict
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
import json
import re

from PIL import Image


SENTENCE = ("Anthropic announced $20 million for Public First Action on Feb. 12, 2026, "
            "and another $20 million on July 21.")
RESTRICTION = ("Anthropic says both donations were for public education and policy only "
               "and could not be used to influence any candidate’s election.")
TRACING = "No donation is traced to these ads."
NO_PAGE = ("No page image is shown. The FEC’s document site refused automated access on Dec. 21, 2026. "
           "SOURCES.tsv and RECORDS.tsv name the filing, line and address of each counted row.")
FIRST, SECOND = date(2026, 2, 12), date(2026, 7, 21)
MONTHS = "Jan. Feb. March April May June July Aug. Sept. Oct. Nov. Dec.".split()
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen".split()
# The reporting period of each spender's receipts share, as reviewed against its report summaries.
PERIODS = {"C00928374": ("Jobs and Democracy PAC", "2026-01-01", "2026-11-23", 5),
           "C00928390": ("Defending Our Values PAC", "2025-07-01", "2026-11-23", 10),
           "C00562777": ("Latino Victory Fund", "2025-01-01", "2026-11-23", 23)}
STUDY_PERIOD = "January 1, 2025 through November 23, 2026"
MEASURES = {"fec_form9": ("f93", "unspecified", ("REPORTED",)), "fec_oppose": ("se", "oppose", ("AGAINST",)),
            "fec_support": ("se", "support", ("IN SUPPORT", "SUPPORT")), "pf1_affidavit": ("spot", "unspecified", ("CHARGED",))}
DIRECTION = re.compile(r"\b(for|against|support|supporting|oppose|opposing|opposition)\b", re.I)
ADS = "member_key bioguide source_type spender spender_id kind basis amount_usd start end_date cutoff position label speech_ask source_rows".split()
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
GIFT_WORDS = {"employee": "Donors listing Anthropic as employer", "pac": "AnthroPAC",
              "lobbyist": "Anthropic’s lobbyists, personally, through June 30, 2026"}
RECOUNT = "part record_id purpose_as_filed payee network spots disbursement_date dissemination_date usd public_url public_locator".split()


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


def day(d, year=False):
    return f"{MONTHS[d.month - 1]} {d.day}" + (f", {d.year}" if year else "")


def span(a, b):
    if a == b:
        return day(a, True)
    if a.year == b.year:
        return f"{day(a)} to {day(b, True)}"
    return f"{day(a, True)} to {day(b, True)}"


def dash(a, b):
    """Short period for the receipts bar: Jan. 1–Nov. 23, 2026 or July 1, 2025–Nov. 23, 2026."""
    return (f"{day(a)}–{day(b, True)}" if a.year == b.year else f"{day(a, True)}–{day(b, True)}")


def timing(start, end):
    if start > SECOND:
        return "after both announcements"
    if end < FIRST:
        return "before both announcements"
    if start >= FIRST and end < SECOND:
        return "before the July 21 announcement"
    return "across an announcement"


def table(columns, rows):
    out = StringIO(newline="")
    w = csv.DictWriter(out, columns, delimiter="\t", lineterminator="\n", extrasaction="raise")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def text(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def share(view):
    """The spender's reported receipts that came from Public First Action, over its own reviewed period."""
    if "report" not in view:
        need(view["detail"][0]["measure"] in ("fec_form9", "pf1_affidavit"), "a committee card needs its receipts share")
        return None
    rep, ad = view["report"], view["ad"]
    need(rep["spender_id"] == ad["spender_id"] and ad["spender_id"] in PERIODS, "receipts of another committee")
    name, start, end, reports = PERIODS[ad["spender_id"]]
    need(rep.get("start", start) == start and rep.get("end", end) == end, "wrong receipt period")
    [row] = [r for r in view["detail"] if r["record_id"] == rep["record_id"]]
    need(row["role"] == "receipt_total" and row["receipt_start"] == "2025-01-01" and row["receipt_end"] == end and
         (row["pfa_usd"], row["total_receipts_usd"]) == (rep["pfa_usd"], rep["total_receipts_usd"]), "receipt totals changed")
    filings = row["filing"].split(";")
    need(len(filings) == len(set(filings)) == reports, "report count differs")
    num, den = cents(rep["pfa_usd"]), cents(rep["total_receipts_usd"])
    pct = (Decimal(num) * 100 / Decimal(den)).quantize(Decimal("0.01"))
    need(f"{pct}%" == rep["share"], "share differs")
    return dict(name=name, start=date.fromisoformat(start), end=date.fromisoformat(end), reports=reports, filings=filings,
                num=num, den=den, share=rep["share"], pac=cents(row["public_first_pac_usd"] or "0.00"), record=row["record_id"])


def recount(view):
    """Every counted line once. Nothing else enters the amount."""
    member, ad, detail, card = view["member"], view["ad"], view["detail"], view["card"]
    need(view["layout"]["funding"] == SENTENCE, "announcement wording")
    need(member["office"] in ("House", "Senate"), "unknown seat")
    need(ad["source_rows"].split(",") == [r["record_id"] for r in detail], "detail differs from the signed row list")
    measures = {r["measure"] for r in detail}
    need(len(measures) == 1 and next(iter(measures)) in MEASURES, "one known measure per card")
    measure = next(iter(measures))
    role, position, tag = MEASURES[measure]
    # An amount that fills its line goes without the tag; spec() then finds the same word in the label.
    need(ad["position"] == position and card.get("tag", tag[0]) in tag, "direction differs from the filer's code")
    counted = [r for r in detail if r["counted"] == "true"]
    for r in detail:
        need(r["counted"] in ("true", "false"), "counted flag")
        if r["counted"] == "false":
            need(cents(r["counted_usd"]) == 0, "an uncounted row carries money")
    need(counted and all(r["role"] == role and r["position"] == position and cents(r["counted_usd"]) > 0 for r in counted),
         "a counted row is not one line of this measure")
    total = sum(cents(r["counted_usd"]) for r in counted)
    need(total == cents(ad["amount_usd"]) >= 4000000, "line sum differs from the signed amount")
    if role == "spot":
        need(all(r["charge_usd"] == r["counted_usd"] and r["client"] == ad["spender"] for r in counted), "charge or client differs")
        days = [date.fromisoformat(r["air_date"]) for r in counted]
        parts = OrderedDict()
        for r in counted:
            n, c = parts.get(r["network"], (0, 0))
            parts[r["network"]] = (n + 1, c + cents(r["counted_usd"]))
        rows = [dict(part=k, n=n, usd=c) for k, (n, c) in parts.items()]
        lines = [dict(part=r["network"], record_id=r["record_id"], purpose_as_filed="", payee="", network=r["network"],
                      spots="1", disbursement_date="", dissemination_date=r["air_date"], usd=r["counted_usd"],
                      public_url=r["public_url"], public_locator=r["public_locator"]) for r in counted]
    else:
        need(all(r["spender_id"] == ad["spender_id"] and r["candidate_id"] in ad["label"] for r in counted), "spender or candidate differs")
        need(len({r["transaction"] for r in counted}) == len(counted), "a line appears twice")
        days = [date.fromisoformat(r["dissemination_date"]) for r in counted]
        parts = OrderedDict()
        for r in counted:
            need(r["purpose_as_filed"] in card["groups"], "unknown purpose " + r["purpose_as_filed"])
            g = card["groups"][r["purpose_as_filed"]]
            n, c = parts.get(g, (0, 0))
            parts[g] = (n + 1, c + cents(r["counted_usd"]))
        rows = [dict(part=k, n=n, usd=c) for k, (n, c) in parts.items()]
        lines = [dict(part=card["groups"][r["purpose_as_filed"]], record_id=r["record_id"], purpose_as_filed=r["purpose_as_filed"],
                      payee=r["payee"], network="", spots="", disbursement_date=r["disbursement_date"],
                      dissemination_date=r["dissemination_date"], usd=r["counted_usd"], public_url=r["public_url"],
                      public_locator=r["public_locator"]) for r in counted]
    need(sum(r["usd"] for r in rows) == total, "parts do not sum to the amount")
    start, end = min(days), max(days)
    need((start.isoformat(), end.isoformat()) == (ad["start"], ad["end_date"]), "spending dates differ")
    rows.sort(key=lambda r: (-r["usd"], r["part"]))
    return dict(total=total, rows=rows, lines=lines, counted=counted, start=start, end=end, measure=measure, role=role,
                position=position, share=share(view))


def gifts(view):
    """Signed categories with money, each on its own. Never added to the ads or to each other."""
    out = []
    for g in view.get("gifts", []):
        own = cents(g["own_usd"])
        need(own == cents(g["own_campaign_usd"]) + cents(g["own_leadership_usd"]), "gift split")
        shared = sum(cents(g[k]) for k in ("joint_campaign_usd", "joint_leadership_usd",
                                           "additional_campaign_share_usd", "additional_leadership_share_usd"))
        need(shared in (0, own), "a gift total mixes direct gifts and allocated shares, and the label cannot say so")
        if own:
            out.append((g["category"], own, shared))
    need(len({c for c, *_ in out}) == len(out) and ("gifts" in view) == bool(out), "gift categories")
    return sorted(out, key=lambda g: -g[1])


def spec(view):
    n = recount(view)
    member, card = view["member"], view["card"]
    title = "U.S. Rep." if member["office"] == "House" else "U.S. Senator"
    count = len(n["counted"])
    label = card["label"].replace("{n}", str(count) if n["role"] == "spot" else word(count))
    if n["position"] == "oppose":
        need(re.search(r"\bagainst\b", label), "the label needs the direction word")
    elif n["position"] == "support":
        need(re.search(r"\bsupport\b", label), "the label needs the direction word")
    else:
        need(not DIRECTION.search(label), "no direction word for an unspecified line")
    if "tag" not in card and n["position"] == "unspecified":
        need(n["measure"] == "fec_form9" and label.startswith("Reported "), "the label says that the amount is reported")
    if n["role"] == "spot":
        need(re.search(r"\bgross\b", label) and not re.search(r"\b(paid|spent)\b", label), "a station measure says gross")
    rows = []
    for r in n["rows"]:
        what = r["part"] + (f" · {r['n']} spots" if n["role"] == "spot" else f" · {word(r['n'])} lines" if r["n"] > 1 and "gifts" not in view else "")
        rows.append(dict(label=what, value=usd(r["usd"])))
    s = n["share"]
    if s:
        noun = card["noun"]
        note = f"{s['share']} of the {noun}’s reported receipts came from Public First Action"
    else:
        note = card["note"]
    out = dict(kicker=f"{title} {view['layout']['display_name']}   /   {card['state']}   /   2026", name=card["name"],
               label=label, amount=usd(n["total"]), funding=view["layout"]["funding"],
               dates=f"{card['verb']} {span(n['start'], n['end'])}, {timing(n['start'], n['end'])}",
               rows=rows, bars=card["bars"], note=note, restriction=RESTRICTION, tracing=TRACING, source=card["source"])
    need(view["ad"]["spender"].lower() in (out["name"] + " " + out["note"]).lower(), "the spender as filed stands on the card")
    if "tag" in card:
        out["tag"] = card["tag"]
    if s:
        out["flow"] = [dict(label="From Public First Action", value=usd(s["num"])),
                       dict(label=f"All receipts, {dash(s['start'], s['end'])}", value=usd(s["den"]))]
    cells = [dict(label=GIFT_WORDS[c] + (", before shared costs" if shared else ""), value=usd(own)) for c, own, shared in gifts(view)]
    if cells:
        out.update(gifts_head=f"Separate from the ads: gifts to {card['surname']}’s committees since Jan. 1, 2025", gifts=cells,
                   source=card["source_gifts"])
    if "crop" in view:
        out.update(crop_label=card["crop_label"])
        if "excerpt" in card:
            out["excerpt"] = card["excerpt"]
    for k in ("name", "label", "dates", "note", "tracing", "source") + tuple(r["label"] for r in rows):
        t = out.get(k, k)
        need(not re.search(r"Anthropic (spent|paid|bought)", t), "Anthropic is said to have spent")
    return out


def labels(member, s):
    """Every text on the card once, in card order, from CARD.json."""
    flat = lambda t, by=" ": by.join(t.splitlines())
    line = [f"{member['name']}, {member['office']} · {member['party']}-{member['state']}.",
            f"{s['amount']}{' ' + s['tag'] if 'tag' in s else ''} · {flat(s['label'], ' · ')}", s["funding"], s["dates"]]
    line += [f"{flat(r['label'])} · {r['value']}" for r in s["rows"]]
    line.append(flat(s["note"]))
    line += [f"{r['label']} · {r['value']}" for r in s.get("flow", [])]
    if s.get("gifts"):
        line.append(s["gifts_head"])
        line += [f"{r['label']} · {r['value']}" for r in s["gifts"]]
    if "excerpt" in s:
        line.append("“" + flat(s["excerpt"]) + "”")
    if "crop_label" in s:
        line.append(flat(s["crop_label"]))
    line += [flat(s[k]) for k in ("restriction", "tracing", "source")]
    return ("\n".join(line) + "\n").encode()


def draw(view, fonts, crop):
    s = spec(view)
    if "crop" in view:
        need(crop is not None and sha256(crop).hexdigest() == view["crop"]["png_sha256"], "source crop differs")
        with Image.open(BytesIO(crop)) as im:
            import ad_art
            import source_panel
            image, boxes = ad_art.render(s, fonts, source_panel.panel(im, view["crop"]))
        need("no_page" not in view, "an entry says both that it shows a page and that it does not")
    else:
        need(crop is None, "a crop without its record")
        need(view.get("no_page") == NO_PAGE and s["tag" if "tag" in s else "label"] != "CHARGED", "an entry without a page must say so")
        import ad_art2
        image, boxes = ad_art2.render(s, fonts)
    out = BytesIO()
    image.save(out, format="PNG")
    return out.getvalue(), s, boxes


def qualifications(view):
    """The signed ads qualifications, with the share's period set to the spender's reviewed period."""
    s, out = share(view), []
    for q in view["qualifications"]:
        q = dict(q)
        if s and STUDY_PERIOD in q["qualification"] and s["start"] != date(2025, 1, 1):
            need(q["qualification"].count(STUDY_PERIOD) == 1, "different period wording")
            new = (f"{s['start'].strftime('%B')} {s['start'].day} through November 23, 2026" if s["start"].year == 2026 else
                   f"{s['start'].strftime('%B')} {s['start'].day}, {s['start'].year} through November 23, 2026")
            q["qualification"] = q["qualification"].replace(STUDY_PERIOD, new)
        out.append(q)
    return out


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
    member, ad, card = view["member"], view["ad"], view["card"]
    news = [r for r in view["detail"] if r["role"] == "announcement"]
    need(len(news) == 2, "two announcements")
    first, second = (r["public_url"] for r in news)
    who = view["layout"]["display_name"]
    parts = "\n".join(f"| {r['part']} | {r['n']} | {usd(r['usd'])} |" for r in n["rows"])
    if n["role"] == "spot":
        head = (f"An FCC affidavit of performance lists gross charges of {usd(n['total'])} for {len(n['counted'])} spots "
                f"labeled Gets It- Hamadeh, aired from {day(n['start'])} to {day(n['end'], True)}.")
        lines = ("| Network | Spots | Gross charges |\n| --- | ---: | ---: |\n" + parts +
                 f"\n\nEvery spot is one row of RECOUNT.tsv, with its air date and its page of the "
                 f"[affidavit]({n['counted'][0]['public_url']}).")
    else:
        verb = {"support": "in support of", "oppose": "against", "unspecified": "referring to"}[n["position"]]
        head = (f"{ad['spender']} reported {usd(n['total'])} of spending {verb} {who} "
                f"on {word(len(n['counted']))} FEC line{'s' if len(n['counted']) > 1 else ''}, "
                f"disseminated {span(n['start'], n['end'])}.")
        rows = "\n".join(f"| [{r['public_locator']}]({r['public_url']}) | {r['purpose_as_filed']} | {r['payee']} | "
                         f"{r['disbursement_date']} | {r['dissemination_date']} | {usd(cents(r['usd']))} |" for r in n["lines"])
        lines = ("| Filing line | Purpose as filed | Payee | Disbursed | Disseminated | Amount |\n"
                 "| --- | --- | --- | --- | --- | ---: |\n" + rows +
                 "\n\nOn the card the lines are grouped by their filed purpose:\n\n| Part | Lines | Amount |\n| --- | ---: | ---: |\n" + parts)
    sh = n["share"]
    if sh:
        filings = ", ".join(sh["filings"])
        pac = (f" Public First PAC is a separate committee, not Public First Action; its {usd(sh['pac'])} to the {card['noun']} "
               f"is in the total and not in the Public First Action figure." if sh["pac"] else
               " Public First PAC is a separate committee, not Public First Action, and is not in the Public First Action figure.")
        window = ("" if sh["start"] == date(2025, 1, 1) else
                  f"The record row ({sh['record']} in AD_DETAIL.tsv) carries the study window start of Jan. 1, 2025. "
                  f"The {card['noun']}’s reports in the window begin with the period from {day(sh['start'], True)}, "
                  "which is the period stated here.")
        share_text = f"""## The receipts share on the card

{sh['name']} reported total receipts of {usd(sh['den'])} from {day(sh['start'], True)} to {day(sh['end'], True)}, on the summary pages of its {word(sh['reports'])} reports for that period (FEC filings {filings}). Public First Action is listed for {usd(sh['num'])} of them: {sh['share']}. The total is the summary line of total receipts, offsets included.{pac}

The bar on the card draws these two figures to scale. The share describes the {card['noun']}’s money over the whole period, including receipts after these ads. It does not say which dollars paid for any ad. {window}
"""
    else:
        share_text = ""
    limits = "\n\n".join(q["qualification"] for q in qualifications(view) if q["category"] == "ads")
    gift_text = ""
    if gifts(view):
        items = "\n".join(f"- {usd(own)} · {GIFT_WORDS[c]}" + (". All of it came as shares allocated by joint fundraising committees before shared costs"
                          if shared else "") + "." for c, own, shared in gifts(view))
        gift_text = f"""
## Gifts, kept apart

This is separate money. It is not part of the amount above, and the lines are not added to each other. The gifts are personal gifts and the PAC's own, not payments of the company.

{items}

DATA.tsv gives each category with its dates and recipient committees, also where nothing was found. RECORDS.tsv and CITATIONS.tsv give each filing line. What a joint fundraising committee kept back for costs is not known for a single donor.
"""
    extra = "\n\n".join(view["readme"])
    crop_text = ""
    if "no_page" in view:
        crop_text = f"\n## No original page on the card\n\n{view['no_page']}\n"
    if "crop" in view:
        c = view["crop"]
        x, y, x2, y2 = c["rectangle_pt"]
        px = [round(v * c["dpi"] / 72) for v in (x, y, x2 - x, y2 - y)]
        crop_text = f"""
## The original on the card

SOURCE_CROP.png is an unmarked crop of page {c['page']} of the [FCC affidavit]({c['public_url']}), PDF SHA256 {c['pdf_sha256']}. The rectangle runs from ({x}, {y}) to ({x2}, {y2}) in points from the upper left. The card lays a tint behind the printed spot label and changes no letter. With that PDF saved as original.pdf:

    pdftoppm -f {c['page']} -l {c['page']} -singlefile -r {c['dpi']} -x {px[0]} -y {px[1]} -W {px[2]} -H {px[3]} -png original.pdf SOURCE_CROP
"""
    out = f"""# {' '.join(s['name'].splitlines())}

{head}

{extra}

## The counted lines

{lines}

Each line counts once. AD_DETAIL.tsv holds all {len(view['detail'])} rows behind this entry; only the {len(n['counted'])} counted rows carry money. RECOUNT.tsv repeats the count.

{share_text}
## What was left out, and the limits of these records

{limits}
{gift_text}
## Funding context

{view['layout']['funding']}

The [first announcement]({first}) is dated Feb. 12, 2026. The [second]({second}) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate. No donation is traced to these ads.
{crop_text}
## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the lines and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
"""
    return page_head(view, s, out).encode()


def files(view, fonts, crop):
    png, s, boxes = draw(view, fonts, crop)
    n = recount(view)
    more = {"DATA.tsv": table(DATA, view["gifts"])} if "gifts" in view else {}
    return {**more, "CARD.png": png, "CARD.json": text(s), "ARTWORK.json": text(boxes),
            "CAPTION_FACTS.txt": labels(view["member"], s), "README.md": readme(view, s),
            "ADS.tsv": table(ADS, [view["ad"]]), "RECOUNT.tsv": table(RECOUNT, n["lines"]),
            "AD_DETAIL.tsv": table(DETAIL, view["detail"]),
            "RECORDS.tsv": table(RECORDS, view["records"]),
            "CITATIONS.tsv": table(CITATIONS, view["citations"]),
            "QUALIFICATIONS.tsv": table(QUALIFICATIONS, qualifications(view)),
            "SOURCES.tsv": table(SOURCES, view["sources"])}
