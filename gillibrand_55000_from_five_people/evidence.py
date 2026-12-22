"""Reproduce a member's dated evidence notes and plain text equivalents."""
from collections import defaultdict
from datetime import date
import re

import amounts
import reconcile

# card_view imports this module, so card_view is never imported here.

CATEGORY_ORDER = ("employee", "pac", "lobbyist")
_TITLES = {
    "employee": "Individual gifts listing Anthropic as employer · From {since}, in campaign and leadership PAC reports received through {until}",
    "pac": "AnthroPAC payments · Payment dates {since} through {until}",
    "lobbyist": "Personal contributions on LD-203 by people named for Anthropic in the gift quarter · {since} through {until}",
}
_CAMPAIGN = ("direct_campaign", "joint_campaign", "additional_campaign_share")
_LEADERSHIP = ("direct_leadership", "joint_leadership", "additional_leadership_share")
_OUTSIDE = ("joint_party", "joint_other", "joint_pending")
_BUCKET_LABEL = {
    "direct_campaign": "Direct to a campaign committee",
    "direct_leadership": "Direct to a leadership PAC",
    "joint_campaign": "Joint share allocated to a campaign committee, before shared expenses",
    "joint_leadership": "Joint share allocated to a leadership PAC, before shared expenses",
    "additional_campaign_share": "Separate campaign allocation, already in the reported total",
    "additional_leadership_share": "Separate leadership allocation, already in the reported total",
    "joint_party": "Joint share allocated to party committees, outside the member’s committees",
    "joint_other": "Joint share allocated to other recipients, outside the member’s committees",
    "joint_pending": "Unassigned joint proceeds outside the member’s committees",
    "payer_only": "Reported by the payer alone (payer_only_usd); no committee receipt is shown",
}
_ADJUST_WORDS = re.compile(r"refund|amend|redesignat|reattribut", re.I)
_LAYOUT = ("display_name", "image_qualification", "net_limit")


def _usd(cents):
    if not isinstance(cents, int):
        raise ValueError("integer cents required")
    n, c = divmod(abs(cents), 100)
    return ("−" if cents < 0 else "") + f"${n:,}" + (f".{c:02d}" if c else "")


def _when(s):
    d = date.fromisoformat(s)
    if d.isoformat() != s:
        raise ValueError("date must be YYYY-MM-DD")
    month = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.", "Sept.", "Oct.",
             "Nov.", "Dec.")[d.month - 1]
    return f"{month} {d.day}, {d.year}"


def _span(dates):
    dates = sorted(set(dates))
    if not dates:
        return "undated"
    return _when(dates[0]) if len(dates) == 1 else f"{_when(dates[0])} through {_when(dates[-1])}"


def _ids(value):
    return [i.strip() for i in value.split(",") if i.strip()]


_MONTHS = "January February March April May June July August September October November December".split()
_PRINTED = re.compile(r"from ([A-Z][a-z]+) (\d{1,2}) to (?:([A-Z][a-z]+) )?(\d{1,2}), (\d{4})")


def _gift_dates(view, row):
    """Every date the filings give one counted gift: the joint fund's own receipt and each committee's line for its share.
    The transfer between committees is no gift, its date is left out."""
    records = {r["record_id"]: r for r in view["records"]}
    return {records[i]["date"] for i in (*_ids(row["gross_record_ids"]), *_ids(row["record_ids"]))
            if records[i].get("date") and records[i]["component"] != "transfer_context"}


def check_spans(view, text):
    """A printed span of gift dates holds for the fund's date and for the share's date of every gift it speaks of."""
    gifts = [_gift_dates(view, r) for r in view["accounting"] if r["category"] == "employee" and r["bucket"] != "excluded" and not r["signed_usd"].startswith("-")]
    found = _PRINTED.findall(text)
    for a, d, b, e, year in found:
        first, last = (date(int(year), _MONTHS.index(m) + 1, int(n)).isoformat() for m, n in ((a, d), (b or a, e)))
        inside = [g for g in gifts if any(first <= x <= last for x in g)]
        if not inside or any(not first <= x <= last for g in inside for x in g):
            raise ValueError(f"a printed span cuts through a gift: {first} to {last}")
        if (min(min(g) for g in inside), max(max(g) for g in inside)) != (first, last):
            raise ValueError(f"a printed span is wider than its gifts: {first} to {last}")
        if "gave all of it, from " + f"{a} {d} to" in text and len(inside) != len(gifts):
            raise ValueError("the span leaves out a gift, but the text says all of it")
    return len(found)


def _check_view(view):
    """Check the view's shape, then recount every component in cents."""
    if not isinstance(view, dict) or not isinstance(view.get("member"), dict):
        raise ValueError("missing member")
    m = view["member"]
    for field in ("member_key", "bioguide", "name", "office", "state", "party"):
        if not isinstance(m.get(field), str) or not m[field].strip():
            raise ValueError("missing member " + field)
    if set(m) - {"member_key", "bioguide", "name", "office", "state", "party"}:
        raise ValueError("unexpected member field")
    layout = view.get("layout", {})
    if (not isinstance(layout, dict) or set(layout) != set(_LAYOUT) | {"before_costs"}
            or type(layout["before_costs"]) is not bool
            or any(not isinstance(layout[k], str) for k in _LAYOUT)):
        raise ValueError("layout")
    for name in ("records", "citations", "qualifications", "accounting", "gifts", "ads", "sources"):
        rows = view.get(name)
        if not isinstance(rows, list):
            raise ValueError("missing " + name)
        for row in rows:
            if not isinstance(row, dict):
                raise ValueError("invalid " + name + " row")
            if "category" in row and row["category"] not in (*CATEGORY_ORDER, "ad", "ads"):
                raise ValueError("unknown category in " + name)
    reconcile.recount(view)
    gifts = {r["category"]: r for r in view["gifts"]}
    order = [c for c in CATEGORY_ORDER if c in gifts]
    if len(order) != len(gifts):
        raise ValueError("unknown gift category")
    return gifts, order


def _check_spec(view, spec, gifts):
    for key in ("amount", "label", "subtitle", "note", "source", "rows"):
        if key not in spec:
            raise ValueError("drawing spec lacks " + key)
    for key in ("amount", "label", "subtitle", "note", "source"):
        if not isinstance(spec[key], str):
            raise ValueError("drawing spec field must be text: " + key)
    if not isinstance(spec["rows"], list) or not all(
            isinstance(r, dict) and isinstance(r.get("label"), str) and isinstance(r.get("value"), str)
            for r in spec["rows"]):
        raise ValueError("drawing spec rows")
    funding = spec.get("funding", [])
    if not isinstance(funding, list) or not all(isinstance(x, str) for x in funding):
        raise ValueError("drawing spec funding")
    supported = {_usd(amounts.money_cents(r["own_usd"])) for r in gifts.values()}
    supported |= {_usd(amounts.money_cents(a["amount_usd"])) for a in view["ads"] if a.get("amount_usd")}
    if spec["amount"] in ("$0", "−$0") or any(r["value"] == "$0" for r in spec["rows"]):
        raise ValueError("a zero is not drawn")
    if spec["amount"] not in supported:
        raise ValueError("rendered amount is not a supported figure of this entry")
    shown = set()
    for r in gifts.values():
        for k, v in r.items():
            if k.endswith("_usd"):
                shown.add(_usd(amounts.money_cents(v)))
    for row in spec["rows"]:
        if row["value"] and row["value"] not in shown:
            raise ValueError("a drawn row value is not a component of this entry")
    return funding


def _splits(view, cat):
    """Signed sums by bucket and recipient, dated from the linked records."""
    records = {r["record_id"]: r for r in view["records"]}
    by = defaultdict(lambda: [0, set()])
    adjustments = []
    excluded = []
    for row in sorted(view["accounting"], key=lambda r: r["allocation_id"]):
        if row["category"] != cat:
            continue
        own = _ids(row["gross_record_ids"]) or _ids(row["record_ids"])
        dates = [records[i]["date"] for i in own if records[i].get("date")]
        if row["bucket"] == "excluded":
            excluded.append(row)
            continue
        cents = amounts.money_cents(row["signed_usd"])
        slot = by[(row["bucket"], row["recipient_id"])]
        slot[0] += cents
        # One amount can appear on the payment, receipt and a reversing pair.
        # Use only the payer's clock for PAC payments and the contributor's
        # LD-203 date for personal gifts, including those through a joint fund.
        if cat in {"pac","lobbyist"}:
            component = "payment" if cat == "pac" else "ld203_item"
            slot[1].update(records[i]["date"] for i in _ids(row["record_ids"])
                           if records[i]["component"] == component)
        else:
            slot[1].update(_gift_dates(view, row))
        tagged = _ADJUST_WORDS.search(row["tags"] + " " + row["treatment"])
        if cat == "pac" and row["treatment"].startswith("offset pair"):
            # Both signs remain in the ledger. Explain them together below.
            continue
        if cents < 0 or tagged:
            adjustments.append((row, cents, dates))
    return by, adjustments, excluded, records


def _category_lines(view, cat, r):
    by, adjustments, excluded, records = _splits(view, cat)
    out = [_TITLES[cat].format(since=_when(r["since"]), until=_when(r["cutoff"])) + "."]
    cents = {k: amounts.money_cents(r[k + "_usd"]) for k in
             (*_CAMPAIGN, *_LEADERSHIP, *_OUTSIDE, "payer_only", "own_campaign", "own_leadership", "own",
              "reported")}
    camp = sorted({rid for (b, rid) in by if b in _CAMPAIGN})
    lead = sorted({rid for (b, rid) in by if b in _LEADERSHIP})
    for label, recipients, side in [("Campaign committees", camp, "campaign"),
                                      ("Leadership PACs", lead, "leadership")]:
        value = cents["own_" + side]
        if value:
            basis = ", including allocated shares" if cents["joint_" + side] or cents["additional_" + side + "_share"] else ""
            out.append(f"{label} ({len(recipients)}){basis} · {_usd(value)}.")
    if cents["own"]:
        out.append(f"This category at the member’s own committees · {_usd(cents['own'])}.")
    else:
        out.append("No qualifying gift appears in this table for the stated period.")
    for bucket in (*_CAMPAIGN, *_LEADERSHIP, *_OUTSIDE, "payer_only"):
        if not cents[bucket]:
            continue
        out.append(f"{_BUCKET_LABEL[bucket]} · {_usd(cents[bucket])}.")
        if bucket == "joint_pending":
            continue
        for (b, rid), (total, dates) in sorted(by.items()):
            if b == bucket:
                kind = "payments" if cat == "pac" else "gifts"
                out.append(f"    Recipient {rid} · {_usd(total)} · {kind} dated {_span(dates)}.")
    if cents["reported"] != cents["own"]:
        out.append(f"All reported in this category, inside and outside the member’s committees · {_usd(cents['reported'])}.")
    for row, c, dates in adjustments:
        if row["bucket"] == "joint_pending":
            if c > 0 and row["treatment"] == "balance before refund":
                out.append(f"Calculated remainder from {row['record_ids']} · {_usd(c)} · {_span(dates)}. "
                           "This is the difference between the joint receipt and the recorded shares.")
            elif c < 0 and row["treatment"] == "offset":
                out.append(f"Refund {row['record_ids']} · {_usd(c)} · {_span(dates)}. "
                           "It offsets the remainder once. Both allocations to the member’s committees stay intact.")
            else:
                raise ValueError("unexpected joint balance adjustment")
            continue
        out.append(f"Adjustment {row['allocation_id']} ({row['treatment']}) · {_usd(c)} · "
                   f"bucket {row['bucket']} at recipient {row['recipient_id']} · "
                   f"records dated {_span(dates)} · counted once, inside the bucket line above. {row['reason'].strip()}")
    amended = sorted(rid for rid in records if records[rid]["category"] == cat
                     and _ADJUST_WORDS.search(records[rid].get("component", "")))
    if amended:
        out.append("Refund or amendment records cited for this category · " + ", ".join(amended) + ".")
    for row in excluded:
        out.append(f"Not counted ({row['treatment']}) · allocation {row['allocation_id']} · {row['reason'].strip()}")
    return out


def _ad_lines(view):
    out = []
    for ad in view["ads"]:
        if not ad.get("start") or not ad.get("end_date") or ad["start"] > ad["end_date"]:
            raise ValueError("ad dates")
        figure = _usd(amounts.money_cents(ad["amount_usd"])) + " · " if ad.get("amount_usd") else "No price assigned · "
        dates = _when(ad["start"]) + ("" if ad["start"] == ad["end_date"] else " through " + _when(ad["end_date"]))
        parts = [f"{ad['kind']} · {ad['spender']} · {figure}{dates}. Records through {_when(ad['cutoff'])}."]
        parts += [ad[k].strip().rstrip(".") + "." for k in ("basis", "label", "speech_ask") if ad.get(k, "").strip()]
        out.append(" ".join(parts))
    return out


def _clean(text):
    if "\x00" in text:
        raise ValueError("refused: control character in output")
    return text


def facts(view, spec):
    """Plain accessible labels for the drawing, in reading order."""
    gifts, order = _check_view(view)
    funding = _check_spec(view, spec, gifts)
    m = view["member"]
    lay = view.get("layout", {})
    lines = [f"{lay.get('display_name') or m['name']}, {m['office']} · {m['party']}-{m['state']}.",
             spec["amount"] + " · " + spec["label"].replace("\n", " · ")]
    if funding:
        lines += [funding[0], spec["subtitle"].replace("\n", " "), *funding[1:]]
    else:
        lines.append(spec["subtitle"].replace("\n", " "))
    lines += [row["label"].replace("\n", " · ") + (" · " + row["value"] if row["value"] else "")
              for row in spec["rows"]]
    lines += [spec["note"].replace("\n", " ")]
    # The subtitle and note already include the two scope qualifications.
    lines.append(spec["source"].replace("\n", " "))
    check_spans(view, "\n".join(lines))
    return _clean("\n".join(lines) + "\n")


def lobbying_explanation(records):
    terms = {r["component"] for r in records if r["category"] == "lobbyist"}
    if "ld1_registration" in terms:
        return ("A registration or quarterly report names the lobbyist for the client in the gift quarter. "
                "LD-203 lists personal contributions reported by that lobbyist.")
    return ("An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal "
            "contributions reported by that lobbyist.")


def qualification_text(q):
    # Preserve the signed qualification and accounting rows byte for byte.
    # The supervisor requests a single mention of the payer code in prose.
    text = q["qualification"].strip()
    if q["bioguide"] == "M001111" and q["category"] == "pac":
        phrase = "The payer lists P2026."
        repeat = "The campaign lists P2028. " + phrase
        if text.count(phrase) == 2 and text.count(repeat) == 1:
            text = text.replace(repeat, "The campaign lists P2028.")
        if text.count(phrase) != 1:
            raise ValueError("unresolved payer code")
    return text


def _page(view, spec, gift):
    """What a reader meets first: the finding as the title, the card, the numbers, the tables, the sources, how to check, what it does not show."""
    lay, m = view["layout"], view["member"]
    who, cents = lay["display_name"] or m["name"], {k: amounts.money_cents(gift[k + "_usd"]) for k in ("own_campaign", "own_leadership", "own", "direct_campaign", "direct_leadership")}
    sides = [(cents["own_campaign"], "campaign"), (cents["own_leadership"], "leadership PAC")]
    to = " and ".join(name for value, name in sides if value)
    people = re.match(r"(One person|[A-Z][a-z-]+ people) gave all of it\b", spec["subtitle"])
    title = f"{people[1] if people else 'People'} who list{'s' if people and people[1] == 'One person' else ''} Anthropic as their employer gave {spec['amount']} to {who}’s {to}"
    direct = cents["direct_campaign"] + cents["direct_leadership"]
    share, funds = cents["own"] - direct, {r["committee_id"] for r in view["records"] if r["category"] == "employee" and r["component"] == "joint_whole"}
    numbers = [" ".join(x.replace("\n", " ").strip() for x in (spec["subtitle"], spec["note"]) if x.strip())]
    split = " and ".join(f"{_usd(value)} is for the {name}" for value, name in sides if value) + "."
    if share:
        given = f"Of the {_usd(cents['own'])}, {_usd(direct)} was given direct and {_usd(share)} is" if direct else f"All of it is"
        split += f" {given} allocated from gifts to {'a joint fundraising committee' if len(funds) == 1 else 'joint fundraising committees'}, before shared costs."
    numbers.append(split + f" {who} is a {'U.S. senator' if m['office'] == 'Senate' else 'member of the U.S. House'}, {m['party']}-{m['state']}. The count covers gifts since {_when(gift['since'])} in reports received through {_when(gift['cutoff'])}.")
    filings = []
    for r in view["records"]:
        if r["category"] == "employee" and r["link"].startswith("https://") and (r["committee"], r["filing"], r["link"]) not in filings:
            filings.append((r["committee"], r["filing"], r["link"]))
    if not filings:
        raise ValueError("no filing with an address")
    return [f"# {title}", "", f"![{who}, {spec['amount']} in gifts listing Anthropic as the employer](CARD.png)", "", numbers[0], "", numbers[1], "",
            "- **The tables behind the card:** [every gift, counted once](ACCOUNTING.tsv), [the filing lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the totals](DATA.tsv) and [the same totals counted again](RECOUNT.tsv).",
            "- **The sources:** reports filed with the Federal Election Commission: " + ", ".join(f"[{c}, filing {n}]({u})" for c, n, u in filings) + ". The hash of every saved file is in [SOURCES.tsv](SOURCES.tsv).",
            "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.",
            "- **What it does not show:** why anyone gave" + (", and how much of the gifts the committees kept after shared costs" if share else "") + ". A gift to a committee is no payment to the member. The employer is the one the giver listed.", "",
            "The full account of the count follows.", ""]


def readme(view, spec):
    """The entry's README: the page a reader meets first, then what is counted, dated splits, qualifications, how to repeat it."""
    gifts, order = _check_view(view)
    _check_spec(view, spec, gifts)
    m = view["member"]
    lay = view.get("layout", {})
    body = [*_page(view, spec, gifts["employee"]), "## What the picture counts", "",
            spec["amount"] + " · " + spec["label"].replace("\n", " · "), "",
            spec["subtitle"].replace("\n", " "), ""]
    body += [spec["note"].replace("\n", " "), "", spec["source"].replace("\n", " "), "",
             "## Committee amounts and dates", ""]
    for cat in order:
        section = {"employee":"Individual gifts by reported employer", "pac":"AnthroPAC payments",
                   "lobbyist":"Personal contributions reported on LD-203"}[cat]
        body += ["### " + section, ""]
        body += ["- " + line if not line.startswith("    ") else "    - " + line.strip()
                 for line in _category_lines(view, cat, gifts[cat])]
        if cat == "lobbyist":
            share = sum(amounts.money_cents(gifts[cat][k + "_usd"]) for k in
                        ("joint_campaign", "joint_leadership", "additional_campaign_share", "additional_leadership_share"))
            if share:
                body.append(f"- The LD-203 figure includes {_usd(share)} allocated before shared costs.")
        body.append("")
    body += ["Each category stands alone. The individual figure uses the employer listed by the recipient. "
             "A gift to a committee establishes no personal payment or motive.", ""]
    if any(amounts.money_cents(g["joint_whole_usd"]) for g in gifts.values()):
        body += ["Each donor’s allocation is counted once, before shared fundraising costs. "
                 "The campaign and leadership amounts already include their shares. "
                 "Amounts allocated to parties or other recipients and unallocated proceeds are outside "
                 "the member’s figure. The records do not show how much of each donor’s gift the committees kept.", ""]
    if any(amounts.money_cents(g["payer_only_usd"]) for g in gifts.values()):
        body += ["A payer’s report alone does not establish receipt.", ""]
    if "lobbyist" in order:
        body += [lobbying_explanation(view["records"]), ""]
    if view["ads"]:
        body += ["## Advertising, kept apart from the gifts", "", *["- " + a for a in _ad_lines(view)], "",
                 "Station labels, orders, invoices, video content and independent expenditures have separate "
                 "sources. The evidence traces no particular ad to a donor.", ""]
    body += ["## Dated qualifications", ""]
    for q in sorted(view["qualifications"], key=lambda q: (CATEGORY_ORDER.index(q["category"])
                    if q["category"] in CATEGORY_ORDER else 9, q["since"], q["measure"])):
        dates = _when(q["since"]) + ("" if q["cutoff"] == q["since"] else " through " + _when(q["cutoff"]))
        if q["category"] == "employee":
            dates = f"Gifts since {_when(q['since'])} · reports received through {_when(q['cutoff'])}"
        elif q["category"] == "pac":
            dates = "Payment dates " + dates
        body += [f"### {q['measure']} · {dates}", "", qualification_text(q), "",
                 "Evidence · " + ", ".join(_ids(q["record_ids"])), ""]
    body += ["## How to repeat the count", "",
             "1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. "
             "A negative row reduces its original bucket. Excluded rows add zero.",
             "2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. "
             "References may repeat across recipients. Adding their amounts would double count.",
             "3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd "
             "is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.",
             "4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input "
             "named in SOURCES.tsv. A saved extract can have a different hash from the filing.", "",
             "## Redraw the picture", "",
             "Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run "
             "`python3 -IB redraw.py --out ../redrawn` with a new output directory. "
             "The program checks the entry files, recounts the amounts and compares the saved pixels.", ""]
    check_spans(view, "\n".join(body))
    return _clean("\n".join(body))
