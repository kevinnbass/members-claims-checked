# Lisa Blunt Rochester (D-DE) has $10,000 from people who list Anthropic as their employer and its lobbyists since Jan. 1, 2025, in filings received to Dec. 9, 2026, and $2,500 from Nvidia's side

<!-- page standard -->

![The card: Lisa Blunt Rochester, gifts from Anthropic's side and from Nvidia's side](CARD.png)

**Corrected:** Anthropic's PAC voided its $3,500 gift of Aug. 6, 2026, in the report it filed on Dec. 3, 2026. Without it the total is $10,000. The rank on this card goes with the older total.

[Every number on the card (DATA.tsv)](DATA.tsv) · [The members' table it comes from (rows/tables/member_money_both_sides.tsv)](rows/tables/member_money_both_sides.tsv) · [The post this card answers (POST.md)](POST.md) · [What this does not show](#what-this-does-not-show) · [How to check it](#draw-it-again)

Sources: the member's post, https://x.com/SenLBR/status/2133621730476515737; the gifts and the rank are the member's row in the tables of https://github.com/kevinnbass/times-nvidia-influence-claims-checked (campaign finance filings), copied here in rows/ with their SHA256SUMS.

## Lisa Blunt Rochester: a donations card, and how to draw it again

CARD.png is drawn from the rows in `rows/` alone. Each number on it is a line of DATA.tsv: what it is, its value, the table, the row and the column it comes from.

## Draw it again

```
python3 -I member_card.py redraw . --out redrawn --fonts FONTS_DIR   # needs Python 3 and Pillow
```

It checks `rows/SHA256SUMS`, computes the card from the rows and compares the new CARD.json with this one (exit 0 when equal, 1 when not). The fonts are Newsreader and Inter (SIL Open Font License): FONTS_DIR is a folder that holds them as `newsreader.woff2` and `inter.woff2`. Without `--fonts` the numbers and words are still computed and compared; only the picture is not drawn.

First drawn from a frozen copy of the tables (its sums: SNAPSHOT_SHA256SUMS) with `member_card.py make --member bluntrochester`.

## What each number is

| on the card | what it is | table | column |
|---|---|---|---|
| $5,000 | gifts from people who name Anthropic as employer | tables/member_money_both_sides.tsv | a_employees |
| $3,500 | gifts from Anthropic's PAC | tables/member_money_both_sides.tsv | a_pac |
| $5,000 | gifts from lobbyists on Anthropic's reports | tables/member_money_both_sides.tsv | a_lobbyists |
| $13,500 | Anthropic's side, the three kinds together | tables/member_money_both_sides.tsv | a_direct |
| $0 | gifts from people who name Nvidia as employer | tables/member_money_both_sides.tsv | n_employees |
| $0 | gifts from Nvidia's PAC | tables/member_money_both_sides.tsv | n_pac |
| $2,500 | gifts from lobbyists on Nvidia's reports | tables/member_money_both_sides.tsv | n_lobbyists |
| $2,500 | Nvidia's side, the three kinds together | tables/member_money_both_sides.tsv | n_direct |
| 143rd | rank by Anthropic's side among the 533 (1 = most; ties share a rank) | tables/member_money_both_sides.tsv | a_direct |
| 533 | members of Congress in the table | tables/member_money_both_sides.tsv | * |
| $40 | Anthropic's announced sum to Public First Action, in the owner's sentence | tables/card_spending_texts.tsv | text |
| d00fd4739f08 | Frontier Ledger release the ads come from | scripts/member_join.py | text |
| Jan. 1, 2025 | gifts counted from this date | scripts/member_join.py | text |
| Dec. 9, 2026 | filings received to this date | README.md | text |
| 2 | other members tied at this rank | tables/member_money_both_sides.tsv | a_direct |

## The rows

- `rows/tables/member_money_both_sides.tsv`: whole (the rank is over all 533 sitting members).
- `rows/tables/spending_committees.tsv`: whole (the number of committees prints).
- the other tables: the header and this card's rows only, cut by script.
- `rows/README.md`, `rows/scripts/member_join.py`: only the lines the card reads its dates from, at their line numbers.

## What this does not show

- A person's gift is that person's own money.
- Gifts are counted from Jan. 1, 2025, in filings received to Dec. 9, 2026; later filings are not in it.
