"""Reconcile one member’s itemized gifts and traced joint allocations in exact cents."""

from collections.abc import Mapping
from datetime import date
import re


CATEGORIES = ("employee", "pac", "lobbyist")
EMPLOYEE_FLOOR_CENTS = 40_000 * 100
# Read all operands independently. Joint allocations are already in reported_usd.
_IDENTITIES = {
    "own_campaign": ("direct_campaign", "joint_campaign", "additional_campaign_share"),
    "own_leadership": ("direct_leadership", "joint_leadership", "additional_leadership_share"),
    "own": ("own_campaign", "own_leadership"),
    "joint_whole": ("joint_campaign", "joint_leadership", "joint_party",
                    "joint_other", "joint_pending"),
    "reported": ("own", "joint_party", "joint_other", "joint_pending", "payer_only"),
}
_FIELDS = tuple(dict.fromkeys(k for lhs, rhs in _IDENTITIES.items() for k in (lhs, *rhs)))


def money_cents(value):
    """Convert a decimal dollar string to signed integer cents without rounding."""
    match = isinstance(value, str) and re.fullmatch(r"([+-]?)([0-9]+)(?:\.([0-9]{1,2})0*)?", value)
    if not match:
        raise ValueError("expected decimal dollars in whole cents")
    sign, units, fraction = match.groups()
    cents = int(units) * 100 + int((fraction or "").ljust(2, "0"))
    return -cents if sign == "-" else cents


def _date(row, field):
    value = row.get(field)
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        raise ValueError(f"{field} must be a calendar date in YYYY-MM-DD form")
    return date.fromisoformat(value)


def _check_amounts(row, category):
    cents = {}
    for key in _FIELDS:
        try:
            cents[key] = money_cents(row.get(key + "_usd"))
        except ValueError as exc:
            raise ValueError(f"{category} {key}_usd requires exact cents") from exc
    for total, parts in _IDENTITIES.items():
        if cents[total] != sum(cents[key] for key in parts):
            raise ValueError(f"{category} {total}_usd does not reconcile")
    if category == "employee" and cents["own"] < EMPLOYEE_FLOOR_CENTS:
        raise ValueError("employee own_usd is below the $40,000 floor")


def validate_gifts(rows, *, employee_only=False):
    """Return the original rows by category after checking one member's gifts."""
    required = ('employee',) if employee_only else CATEGORIES
    by_category = {}
    member = None
    try:
        iterator = iter(rows)
    except TypeError as exc:
        raise ValueError("expected an iterable of gifts.tsv rows") from exc
    for row in iterator:
        if not isinstance(row, Mapping):
            raise ValueError("expected a gifts.tsv row")
        category = row.get("category")
        if category not in required or category in by_category:
            raise ValueError("unknown or repeated gifts category")
        key = (row.get("member_key"), row.get("bioguide"))
        if any(not isinstance(v, str) or not v.strip() for v in key):
            raise ValueError("member_key and bioguide must be nonempty strings")
        if member is not None and key != member:
            raise ValueError("gifts rows span multiple member_key and bioguide pairs")
        member = key
        for field in ("recipient_ids", "joint_ids", "other_ids", "source_rows"):
            if not isinstance(row.get(field), str):
                raise ValueError(f"{field} must be a string")
        if _date(row, "since") > _date(row, "cutoff"):
            raise ValueError(f"{category} since exceeds cutoff")
        _check_amounts(row, category)
        by_category[category] = row
    if len(by_category) != len(required):
        raise ValueError('missing category for the study scope')
    return by_category
