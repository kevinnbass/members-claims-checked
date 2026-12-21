"""Labels for gifts shown by category, committee, source and reporting period.
Only an individually eligible amount may lead. Keep campaign and leadership shares
inside that figure. Other sources have independent periods and totals.
"""

from datetime import date
import re

import amounts

FLOOR_CENTS = 40_000 * 100
CATEGORIES = ("employee", "pac", "lobbyist")
LAYOUT_KEYS = ("display_name", "image_qualification", "before_costs", "net_limit")
MAX_ROWS = 4  # art.render accepts up to four rows
SIDES = {
    "campaign": ("direct_campaign", "joint_campaign", "additional_campaign_share"),
    "leadership": ("direct_leadership", "joint_leadership", "additional_leadership_share"),
}
_ALLOCATED = ("joint_campaign", "joint_leadership",
              "additional_campaign_share", "additional_leadership_share")
_DIRECT = ("direct_campaign", "direct_leadership")
_MONTHS = ("Jan.", "Feb.", "March", "April", "May", "June", "July", "Aug.",
           "Sept.", "Oct.", "Nov.", "Dec.")  # card_view.when, R10
_NUMBER = ("", "", "two", "three", "four", "five", "six", "seven", "eight", "nine")

# What each number is. Headline wording follows R10 card_labels.py and
# card_view.record_text; ROW is the shorter form for a non-headline row.
TITLE = {
    "employee": "Gifts listing Anthropic as the employer",
    "pac": "AnthroPAC payments, as AnthroPAC reported them",
    "lobbyist": "Personal gifts reported by Anthropic lobbyists on LD-203",
}
ROW = {
    "employee": "Employer listed as Anthropic",
    "pac": "AnthroPAC payments",
    "lobbyist": "Anthropic lobbyists’ gifts (LD-203)",
}
SOURCE = {"employee": "FEC filings", "pac": "FEC filings", "lobbyist": "LD-203 filings"}


def _fail(message):
    raise ValueError("gift card: " + message)


def cents(value):
    return amounts.money_cents(value)


def usd(n):
    """card_view.usd of R10: whole dollars without cents, a true minus sign."""
    if not isinstance(n, int) or isinstance(n, bool):
        _fail("integer cents required")
    whole, part = divmod(abs(n), 100)
    return ("−" if n < 0 else "") + f"${whole:,}" + (f".{part:02d}" if part else "")


def when(text):
    if not isinstance(text, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", text):
        _fail("dates must be YYYY-MM-DD")
    d = date.fromisoformat(text)
    return f"{_MONTHS[d.month - 1]} {d.day}, {d.year}"


def dates(category, row):
    """The category's own inclusive date window, as R10 card_view.record_text words it."""
    since, until = when(row["since"]), when(row["cutoff"])
    if row["since"] > row["cutoff"]:
        _fail(f"{category} since is after its cutoff")
    return {
        "employee": f"Since {since} · reports received through {until}",
        "pac": f"Payments dated {since} through {until}",
        "lobbyist": f"Gifts {since} through {until}",
    }[category]


def short_dates(category, row):
    """The same window in fewer words for a non-headline row."""
    dates(category, row)
    since, until = when(row["since"]), when(row["cutoff"])
    return {
        "employee": f"since {since}, reports through {until}",
        "pac": f"Payments dated {since} to {until}",
        "lobbyist": f"Personal gifts {since} to {until}",
    }[category]


def _text(value, field, *, lines=None):
    if not isinstance(value, str) or not value.strip():
        _fail(f"{field} must be nonblank text")
    if value != value.strip():
        _fail(f"{field} has leading or trailing space")
    if lines is not None and len(value.splitlines()) > lines:
        _fail(f"{field} has more than {lines} line(s)")
    if any(not part.strip() for part in value.splitlines()):
        _fail(f"{field} has an empty line")
    return value


def _check_scope(view):
    if set(view) != {"member", "gifts", "ads", "records", "sources", "layout",
                     "accounting", "citations", "qualifications"} or view["ads"]:
        _fail("unexpected evidence scope")
    if set(view["member"]) != {"member_key", "bioguide", "name", "office", "state", "party"}:
        _fail("unexpected member keys")
    if set(view["layout"]) != set(LAYOUT_KEYS):
        _fail("unexpected layout keys")


def _layout(view):
    layout = view["layout"]
    missing = [k for k in LAYOUT_KEYS if k not in layout]
    if missing:
        _fail("layout lacks " + ", ".join(missing))
    if not isinstance(layout["before_costs"], bool):
        _fail("layout before_costs must be a bool")
    _text(layout["display_name"], "display_name", lines=1)
    _text(layout["image_qualification"], "image_qualification", lines=2)
    _text(layout["net_limit"], "net_limit", lines=3)
    return layout


def _gifts(view):
    rows = view.get("gifts")
    if not isinstance(rows, list) or not rows:
        _fail("no gift categories supplied")
    out = {}
    for row in rows:
        if not isinstance(row, dict):
            _fail("gift row must be a dict")
        category = row.get("category")
        if category not in CATEGORIES:
            _fail(f"unknown gift category {category!r}")
        if category in out:
            _fail(f"repeated gift category {category}")
        values = {}
        for key in {k for lhs, rhs in amounts._IDENTITIES.items() for k in (lhs, *rhs)}:
            try:
                values[key] = cents(row.get(key + "_usd"))
            except ValueError:
                _fail(f"{category} {key}_usd is not exact decimal dollars")
        for total, parts in amounts._IDENTITIES.items():
            if values[total] != sum(values[p] for p in parts):
                _fail(f"{category} {total}_usd does not reconcile")
        if any(values[k] < 0 for k in ("own", "own_campaign", "own_leadership")):
            _fail(f"{category} has a negative own amount")
        dates(category, row)
        out[category] = (row, values)
    return out


def _recipients(view, category, values):
    """Counted recipients by side from accounting.tsv; sums must match the gifts row."""
    member = view["member"]
    rows = [r for r in view.get("accounting", ())
            if r.get("category") == category
            and (r.get("member_key"), r.get("bioguide")) == (member.get("member_key"), member.get("bioguide"))]
    counts = {}
    for side, buckets in SIDES.items():
        net = {}
        for r in rows:
            if r.get("bucket") in buckets:
                rid = r.get("recipient_id")
                if not isinstance(rid, str) or not rid.strip():
                    _fail(f"{category} accounting row without recipient_id")
                try:
                    net[rid] = net.get(rid, 0) + cents(r.get("signed_usd"))
                except ValueError:
                    _fail(f"{category} accounting signed_usd is not exact decimal dollars")
        if sum(net.values()) != values["own_" + side]:
            _fail(f"{category} {side} accounting does not match own_{side}_usd")
        counts[side] = sum(1 for v in net.values() if v)
        if values["own_" + side] and not counts[side]:
            _fail(f"{category} {side} amount has no recipient in accounting")
    return counts


def _recipient_text(side, count):
    noun = "campaign committee" if side == "campaign" else "leadership PAC"
    if count == 1:
        return f"the {noun}"
    if count >= len(_NUMBER):
        _fail("too many recipients to label")
    plural = "campaign committees" if side == "campaign" else "leadership PACs"
    return f"{_NUMBER[count]} {plural}"


def _to(counts, values):
    """Short recipient phrase for a non-headline row: roles and counts only."""
    words = []
    for side in SIDES:
        n = counts[side]
        if not values["own_" + side]:
            continue
        if n >= len(_NUMBER):
            _fail("too many recipients to label")
        if side == "campaign":
            words.append("the campaign" if n == 1 else f"{_NUMBER[n]} campaigns")
        else:
            words.append("the leadership PAC" if n == 1 else f"{_NUMBER[n]} leadership PACs")
    if words == ["the campaign", "the leadership PAC"]:
        return " to both committees"
    return " to " + " and ".join(words) if words else ""


def lead(gifts):
    """The largest single supplied category at or above the floor. Never a sum."""
    ranked = sorted(((v["own"], c) for c, (_, v) in gifts.items()), reverse=True)
    top, category = ranked[0]
    if len(ranked) > 1 and ranked[1][0] == top:
        _fail("two categories tie for the headline; choose one for correction")
    if top < FLOOR_CENTS:
        _fail(f"largest supported own_usd {usd(top)} is under the $40,000 floor")
    return category


def display(view):
    if not isinstance(view, dict):
        _fail("view must be a dict")
    _check_scope(view)
    layout = _layout(view)
    member = view["member"]
    office = {"Senate": "U.S. Senate", "House": "U.S. House"}.get(member.get("office"))
    if office is None:
        _fail("office must be Senate or House")
    party, state = _text(member.get("party"), "party", lines=1), _text(member.get("state"), "state", lines=1)
    gifts = _gifts(view)
    if view.get("employee_only") and tuple(gifts) != ("employee",):
        _fail("employee_only view carries other categories")
    counts = {c: _recipients(view, c, v) for c, (_, v) in gifts.items()}
    head = lead(gifts)
    row, values = gifts[head]

    allocated = sum(values[k] for k in _ALLOCATED)
    direct = sum(values[k] for k in _DIRECT)
    if bool(allocated) != layout["before_costs"]:
        _fail("allocation and before-costs basis disagree")
    note = layout["net_limit"]
    if allocated:
        source = (f"{usd(direct)} direct and {usd(allocated)} allocated before shared costs." if direct else
                  f"All {usd(allocated)} was allocated before shared costs.")
        conflicts = {rid for r in view["accounting"] if r["category"] == head
                     and r["bucket"] == "excluded" and "conflict" in r["tags"].split(",")
                     for rid in r["record_ids"].split(",")}
        disputed = sum(cents(r["signed_usd"]) for r in view["accounting"]
                       if r["category"] == head and r["bucket"] in _DIRECT
                       and conflicts.intersection(r["record_ids"].split(",")))
        if disputed:
            if usd(values["own"] - disputed) not in layout["net_limit"]:
                _fail("unreconciled disputed direct amount")
            if usd(values["own"] - disputed) not in note or usd(allocated) not in note:
                _fail("missing amount after the disputed gift or its allocation basis")
        if "unknown" not in note:
            source += " Each donor’s share after costs is unknown."
    else:
        source = ""
    rows = []
    for side in SIDES:
        if values["own_" + side]:
            label = "To " + _recipient_text(side, counts[head][side])
            joint = sum(values[k] for k in SIDES[side][1:])
            if joint:
                label += f", including {usd(joint)} allocated"
            rows.append(dict(label=label, value=usd(values["own_" + side])))
    for category in CATEGORIES:
        if category == head or category not in gifts:
            continue
        other, v = gifts[category]
        if not v["own"]:
            continue
        caption = f"Separate · {ROW[category]}{_to(counts[category], v)}\n{short_dates(category, other)}"
        if category == "lobbyist":
            share = sum(v[k] for k in _ALLOCATED)
            if share:
                caption += f"\nIncludes {usd(share)} allocated before shared costs"
        rows.append(dict(label=caption, value=usd(v["own"])))
    if len(rows) > MAX_ROWS:
        _fail(f"{len(rows)} rows exceed the card's {MAX_ROWS}; split the card")

    sources = list(dict.fromkeys(SOURCE[c] for c in CATEGORIES if c in gifts and gifts[c][1]["own"]))
    roles = {s for s in SIDES if any(v["own_" + s] for _, v in gifts.values())}
    heading = ("Campaign and leadership PAC gifts" if len(roles) == 2 else
               "Campaign gifts" if "campaign" in roles else "Leadership PAC gifts")
    return dict(
        kicker=f"{heading}   /   {office}   /   {party}–{state}",
        name=layout["display_name"],
        subtitle=layout["image_qualification"],
        amount=usd(values["own"]),
        label=f"{TITLE[head]}\n{dates(head, row)}",
        rows=rows,
        note=note,
        source=(source + " " + " and ".join(sources) + ".").strip(),
    )
