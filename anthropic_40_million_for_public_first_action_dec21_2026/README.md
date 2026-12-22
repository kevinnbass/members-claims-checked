# Anthropic announced $40 million for Public First Action, a group that names no donors

![The card: Anthropic announced $40 million for Public First Action](CARD.png)

[The seven committees (COMMITTEES.tsv)](COMMITTEES.tsv) · [Every text on the card (ROWS.tsv)](ROWS.tsv) · [Sources with their addresses (SOURCES.tsv)](SOURCES.tsv) · [What this does not show](#what-this-does-not-show) · [How to check it](#how-to-check-it)

Sources: Anthropic's two announcements, https://www.anthropic.com/news/donate-public-first-action and https://www.anthropic.com/news/donation-public-first-action; the committees' own FEC reports, as published in https://github.com/kevinnbass/times-nvidia-influence-claims-checked/blob/main/tables/spending_committees.tsv

## Public First Action: what Anthropic announced

**Anthropic announced $40 million for Public First Action, a group that names no donors.**

- Under the amount: "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21." (R-443 line, word for word.)
- Anthropic, July 21, 2026: "Both of our donations were made exclusively to support Public First Action's public education and policy mission, and cannot be used to influence the election of any candidate for federal, state, or local office."
- Separately, as their own list: what seven political committees report receiving from Public First Action, first receipt Dec. 24, 2025, by their own FEC reports covering through Nov. 30, 2026 (COMMITTEES.tsv; $30,384,053 in all). Public First Action files no donor list.
- No bar, flow arrow, common pot or percentage sets the committees' amounts against the $40 million. Announcement dates do not show when money moved. Nothing traces Anthropic's money to any committee's receipts or to any ad. The July 17 advertising row of the earlier draft is left off.

The committee figures were published before in https://github.com/kevinnbass/times-nvidia-influence-claims-checked (tables/spending_committees.tsv, column from_public_first_action_usd). The card has no crop (desk decision D14).

## Files
- CARD.png, CARD_390px.png, CARD_430px.png. ROWS.tsv: every text on the card by key. COMMITTEES.tsv: the list. SOURCES.tsv. fonts/.
- `python3 -IB redraw.py --check` redraws and compares with CARD.png byte for byte; `--out NEW_DIRECTORY` writes the picture and phone views.

## What this does not show

- No bar, flow arrow, common pot or percentage sets the committees' amounts against the $40 million.
- Announcement dates do not show when money moved.
- Nothing traces Anthropic's money to any committee's receipts or to any ad.
- Public First Action files no donor list.
- Anthropic, July 21, 2026, says both donations "cannot be used to influence the election of any candidate for federal, state, or local office."

## How to check it

```
python3 -IB redraw.py --check
```

It redraws the card from ROWS.tsv and COMMITTEES.tsv and compares it with CARD.png byte for byte. The sum of COMMITTEES.tsv must round to $30,384,053, or the script stops. `python3 -IB redraw.py --out NEW_DIRECTORY` writes the picture and the phone views. Needs Python 3 with Pillow (RAQM layout) and the fonts in fonts/.
