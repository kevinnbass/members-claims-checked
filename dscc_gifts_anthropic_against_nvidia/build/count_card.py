"""What the card says, added up from tables/lines.tsv and held against tables/totals.tsv: one row a receipt line of the DSCC's own reports to the FEC.
A direct gift is a line of the committee itself, a share is a memo line for the committee's part of a gift to a joint fund. Each is counted once."""
from decimal import Decimal
from words import need, rows, rule, text

TABLES = ("lines", "totals")
SHARE = "share of a joint fund"
COMPANIES = ("Anthropic", "Nvidia")
SINCE = "2025-01-01"


def usd(value):
    need(value == value.to_integral_value(), "not whole dollars")
    return f"${int(value):,}"


def sums(tables):
    lines = rows(tables["lines"])
    need({r["company"] for r in lines} == set(COMPANIES) and {r["cut"] for r in lines} == {"direct", SHARE}, "another company or cut")
    need(len({(r["filing"], r["line_of_the_file"]) for r in lines}) == len(lines), "a filing line twice")
    need(all(r["date"].replace("-", "") >= SINCE.replace("-", "") and Decimal(r["amount"]) > 0 for r in lines), "a gift before 2025 or without a sum")
    need(all(("nthropic" in r["employer_as_filed"].lower()) if r["company"] == "Anthropic" else ("nvidia" in r["employer_as_filed"].lower()) for r in lines), "a line whose employer is not the company")
    out = {(c, k): [Decimal(r["amount"]) for r in lines if (r["company"], r["cut"]) == (c, k)] for c in COMPANIES for k in ("direct", SHARE)}
    people = {(c, k): len({" ".join(r["name"].upper().split()[:2]) for r in lines if (r["company"], r["cut"]) == (c, k)}) for c in COMPANIES for k in ("direct", SHARE)}
    given = {(r["company"], r["cut"]): (Decimal(r["usd"]), int(r["people"]), int(r["lines"])) for r in rows(tables["totals"]) if r["committee"] == "DSCC" and r["cut"] != "together"}
    need(given == {k: (sum(v), people[k], len(v)) for k, v in out.items()}, "the lines differ from tables/totals.tsv")
    return {k: sum(v) for k, v in out.items()}, people, {k: len(v) for k, v in out.items()}


def card(tables, pictures=None):
    total = sums(tables)[0]
    direct, both = ([total[c, "direct"] for c in COMPANIES], [total[c, "direct"] + total[c, SHARE] for c in COMPANIES])
    need(direct[0] > direct[1] and both[0] > both[1], "the order turns round when the shares are added")
    return [text("Who paid to elect Senate Democrats?", 64, (236, 200), "bold", lines=2),
            text("Gifts to the DSCC, the Senate Democrats' campaign committee, since Jan. 1, 2025, from people who list each company as their employer.", 100, (104, 96), color="body", lines=3),
            dict(kind="duel", size=420, bar=230, after=76, sides=[dict(label=c, value=usd(v), usd=int(v), color=color, tone=tone) for c, v, color, tone in zip(COMPANIES, direct, ("emphasis", "ink"), ("accent", "ink"))]),
            rule(50), text("Gifts from people, not from the companies.", 30, (100, 90), "bold"),
            text(f"Direct gifts. With shares of joint fundraisers it is {usd(both[0])} against {usd(both[1])}.", 0, (84, 76), color="body", lines=2)]


ALT = "A question as the title, then two large dollar sums side by side with a line between them, and one bar for each on the same scale. The first bar is about eighteen times as long as the second."


def rules(tables, pictures=None):
    total, people, count = sums(tables)
    say = lambda c, k: f"{usd(total[c, k])} in {count[c, k]} lines from {people[c, k]} people"
    return f"""# The rules behind the card

- The committee is the DSCC, the Democratic Senatorial Campaign Committee, FEC number C00042366. Every number is added up from `tables/lines.tsv`, one row a receipt line of the committee's own reports, each with its filing and line.
- A gift belongs to a company when the giver's employer, as printed in the report, is that company. The companies themselves gave none of it.
- The large numbers and the bars are direct gifts: Anthropic {say('Anthropic', 'direct')}, Nvidia {say('Nvidia', 'direct')}. Both bars are on one scale.
- "Shares of joint fundraisers" are the DSCC's parts of gifts that people made to a joint fund, printed as memo lines: Anthropic {say('Anthropic', SHARE)}, Nvidia {say('Nvidia', SHARE)}. With them it is {usd(total['Anthropic', 'direct'] + total['Anthropic', SHARE])} against {usd(total['Nvidia', 'direct'] + total['Nvidia', SHARE])}. The shares are stated before the costs of the joint funds. The order is the same both ways.
- "Since Jan. 1, 2025" goes to November 23, 2026, the end of the last report counted (`tables/reports.tsv`).
- The card shows the DSCC alone. What the same people gave to the Republicans' committee, the NRSC, is in `README.md` and `tables/lines_nrsc.tsv`.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
"""
