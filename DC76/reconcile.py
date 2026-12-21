"""Recount a single member's gift components from signed allocations in cents."""

from collections import defaultdict
from datetime import date
import re
from urllib.parse import urlsplit

import amounts


ACCOUNTING_COLUMNS = (
    "allocation_id member_key bioguide category gift_key donor recipient_id bucket "
    "signed_usd gross_record_ids record_ids treatment tags reason"
).split()
CITATION_COLUMNS = (
    "record_id member_key bioguide category source_key saved_locator saved_sha256 "
    "public_url public_locator"
).split()
QUALIFICATION_COLUMNS = (
    "member_key bioguide category measure since cutoff record_ids qualification"
).split()
RECOUNT_COLUMNS = "category component calculated_usd reported_usd difference_usd".split()

_DIRECT = ("direct_campaign", "direct_leadership")
_JOINT = ("joint_campaign", "joint_leadership", "joint_party", "joint_other", "joint_pending")
_OTHER = ("additional_campaign_share", "additional_leadership_share", "payer_only")
_BASE = (*_DIRECT, *_JOINT, *_OTHER)
_BUCKETS = frozenset((*_BASE, "excluded"))
_COMPONENTS = ("reported", *_DIRECT, "joint_whole", *_JOINT, *_OTHER,
               "own_campaign", "own_leadership", "own")
_MONEY = frozenset(k + "_usd" for k in _COMPONENTS)


def _required(row, *fields):
    for name in fields:
        if not isinstance(row.get(name), str) or not row[name].strip():
            raise ValueError(f"missing {name}")


def _rows(view, name, columns=None):
    rows = view.get(name)
    if not isinstance(rows, list):
        raise ValueError(f"expected a list of {name}")
    fields = set(columns) if columns else None
    for row in rows:
        if (not isinstance(row, dict) or (fields and row.keys() != fields)
                or not all(isinstance(k, str) and isinstance(v, str) for k, v in row.items())):
            raise ValueError(f"invalid {name} row")
        if columns:
            _required(row, "member_key", "bioguide", "category")
        for field in ("member_key", "bioguide"):
            if field in row and row[field] != view["member"][field]:
                raise ValueError(f"{name} {field} mismatch")
    return rows


def _unique(rows, key):
    result = {}
    for row in rows:
        _required(row, key)
        value = row[key]
        if value in result or value != value.strip():
            raise ValueError(f"invalid or repeated {key} {value}")
        result[value] = row
    return result


def _ids(row, field, *, optional=False):
    value = row.get(field)
    if optional and value == "":
        return set()
    _required(row, field)
    values = [s.strip() for s in value.split(",")]
    unique = set(values)
    if "" in unique or len(values) != len(unique):
        raise ValueError(f"empty or repeated item in {field}")
    return unique


def _public(url):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.netloc or any(c.isspace() for c in url):
        raise ValueError("invalid public URL")


def _evidence(view, gifts, ads):
    """Bind each record to one category, one saved input and one public citation."""
    records = _unique(_rows(view, "records"), "record_id")
    sources = _unique(_rows(view, "sources"), "source_key")
    citations = _unique(_rows(view, "citations", CITATION_COLUMNS), "record_id")
    if citations.keys() != records.keys():
        raise ValueError("incomplete or extra citation coverage")
    scope = {cat: _ids(row, "source_rows") for cat, row in gifts.items()}
    if ads:
        scope["ads"] = set().union(*(_ids(ad, "source_rows") for ad in ads))
    for cat, refs in scope.items():
        for rid in refs:
            if rid not in records or records[rid].get("category") != cat:
                raise ValueError(f"{cat} record mismatch for {rid}")
    if records.keys() != set().union(*scope.values()):
        raise ValueError("unlinked record")
    if sources.keys() != {r.get("source_key") for r in records.values()}:
        raise ValueError("missing or unused source")
    for source in sources.values():
        if not re.fullmatch("[0-9a-f]{64}", source.get("sha256", "")):
            raise ValueError("invalid source hash")
        if source.get("public_url"):
            _public(source["public_url"])
    for rid, record in records.items():
        citation = citations[rid]
        _required(citation, "saved_locator", "public_locator", "public_url")
        source = sources[record["source_key"]]
        if (citation["category"] != record["category"]
                or citation["source_key"] != record["source_key"]
                or citation["saved_sha256"] != source["sha256"]):
            raise ValueError(f"citation identity mismatch for {rid}")
        # The saved input can be an index or a page of search results. Its
        # hash belongs to that object. The public locator addresses the filing.
        _public(citation["public_url"])
        if citation["public_url"] != record.get("link"):
            raise ValueError(f"citation link mismatch for {rid}")
    return scope


def _qualifications(view, scope):
    qualified = set()
    cited = set()
    for row in _rows(view, "qualifications", QUALIFICATION_COLUMNS):
        _required(row, "measure", "qualification")
        cat = row["category"]
        refs = _ids(row, "record_ids")
        if cat not in scope or not refs <= scope[cat]:
            raise ValueError(f"{cat} qualification record mismatch")
        since, cutoff = row["since"], row["cutoff"]
        if (date.fromisoformat(since).isoformat() != since
                or date.fromisoformat(cutoff).isoformat() != cutoff or since > cutoff):
            raise ValueError(f"{cat} qualification date range")
        qualified.add(cat)
        cited.update(refs)
    if qualified != scope.keys():
        raise ValueError("missing category qualification")
    return cited


def _allocations(view, gifts, scope):
    rows = _unique(_rows(view, "accounting", ACCOUNTING_COLUMNS), "allocation_id")
    totals = {cat: dict.fromkeys(_BASE, 0) for cat in gifts}
    supported = set()
    gross = defaultdict(set)
    joint = defaultdict(int)
    receipts = set()
    adjustments = set()
    cited = set()
    for aid, row in rows.items():
        cat, bucket = row["category"], row["bucket"]
        if cat not in gifts or bucket not in _BUCKETS:
            raise ValueError(f"unknown gift category or bucket for {aid}")
        _required(row, "treatment", "reason")
        _ids(row, "tags", optional=True)
        refs = _ids(row, "record_ids")
        underlying = _ids(row, "gross_record_ids", optional=True)
        if not (refs | underlying) <= scope[cat]:
            raise ValueError(f"{cat} allocation record mismatch for {aid}")
        cited.update(refs, underlying)
        cents = amounts.money_cents(row["signed_usd"])
        if bucket == "excluded":
            if cents:
                raise ValueError(f"nonzero excluded allocation {aid}")
            supported.add(cat)
            continue
        _required(row, "gift_key")
        key = (cat, row["gift_key"])
        if bucket in _JOINT:
            gross[key].update(underlying)
            joint[key] += max(0, cents)
        if cents:
            supported.add(cat)
            (receipts if cents > 0 else adjustments).add((key, bucket))
        # Receipt references may overlap across a gift's allocations. Only
        # the signed amount of each allocation, including a refund, adds.
        totals[cat][bucket] += cents
    if supported != gifts.keys():
        raise ValueError("missing accounting or zero control for a gift category")
    if any(not gross[key] for key in joint):
        raise ValueError("joint gift lacks gross record evidence")
    # A gross reference may support several allocations. Check the split
    # once per group without including the face amount in the gift total.
    by_id = {item["record_id"]: item for item in view["records"]}
    for group, positive in joint.items():
        face = sum(amounts.money_cents(by_id[rid]["usd"]) for rid in gross[group])
        if face != positive:
            raise ValueError("joint gift allocations disagree with distinct gross references")
    if adjustments - receipts:
        raise ValueError("adjustment lacks the original gift and bucket")
    return totals, cited


def _dollars(cents):
    units, fraction = divmod(abs(cents), 100)
    return ("-" if cents < 0 else "") + f"{units}.{fraction:02d}"


def recount(view):
    """Return every base and derived comparison, or raise ValueError on disagreement."""
    if not isinstance(view, dict) or not isinstance(view.get("member"), dict):
        raise ValueError("missing member")
    member = view["member"]
    _required(member, "member_key", "bioguide")
    gifts = {}
    for row in _rows(view, "gifts"):
        cat = row.get("category")
        if cat not in amounts.CATEGORIES or cat in gifts:
            raise ValueError("unknown or repeated gift category")
        if amounts._date(row, "since") > amounts._date(row, "cutoff"):
            raise ValueError("inverted gift dates")
        for field in ("recipient_ids", "joint_ids", "other_ids", "source_rows"):
            if not isinstance(row.get(field), str):
                raise ValueError("missing gift route")
        for total, parts in amounts._IDENTITIES.items():
            if amounts.money_cents(row[total + "_usd"]) != sum(
                    amounts.money_cents(row[k + "_usd"]) for k in parts):
                raise ValueError(f"{cat} {total}_usd does not reconcile")
        gifts[cat] = row
    ads = _rows(view, "ads")
    if ads or not gifts:
        raise ValueError("expected gifts only")
    scope = _evidence(view, gifts, ads)
    qualified = _qualifications(view, scope)
    totals, allocated = _allocations(view, gifts, scope)
    for cat in gifts:
        missing = scope[cat] - qualified - allocated
        if missing:
            raise ValueError(f"{cat} record lacks allocation or qualification: {min(missing)}")
    result = []
    for cat, row in gifts.items():
        if {k for k in row if k.endswith("_usd")} != _MONEY:
            raise ValueError(f"unexpected {cat} money columns")
        values = totals[cat]
        values["reported"] = sum(values[k] for k in _BASE)
        values["joint_whole"] = sum(values[k] for k in _JOINT)
        for kind in ("campaign", "leadership"):
            values["own_" + kind] = (values["direct_" + kind] + values["joint_" + kind]
                                     + values["additional_" + kind + "_share"])
        values["own"] = values["own_campaign"] + values["own_leadership"]
        for key in _COMPONENTS:
            field = key + "_usd"
            calculated, reported = values[key], amounts.money_cents(row[field])
            difference = calculated - reported
            if difference:
                raise ValueError(f"{cat} {field} differs by {_dollars(difference)}")
            result.append(dict(category=cat, component=field, calculated_usd=_dollars(calculated),
                               reported_usd=_dollars(reported), difference_usd=_dollars(difference)))
    return result
