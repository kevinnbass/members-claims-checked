# Pete Ricketts: a donations card, and how to draw it again

CARD.png is drawn from the rows in `rows/` alone. Each number on it is a line of DATA.tsv: what it is, its value, the table, the row and the column it comes from.

## Draw it again

```
python3 -I member_card.py redraw . --out redrawn --fonts FONTS_DIR   # needs Python 3 and Pillow
```

It checks `rows/SHA256SUMS`, computes the card from the rows and compares the new CARD.json with this one (exit 0 when equal, 1 when not). The fonts are Newsreader and Inter (SIL Open Font License): FONTS_DIR is a folder that holds them as `newsreader.woff2` and `inter.woff2`. Without `--fonts` the numbers and words are still computed and compared; only the picture is not drawn.

First drawn from a frozen copy of the tables (its sums: SNAPSHOT_SHA256SUMS) with `member_card.py make --member ricketts --lead ads_for`.

## What each number is

| on the card | what it is | table | column |
|---|---|---|---|
| $200,500 | gifts from people who name Anthropic as employer | tables/member_money_both_sides.tsv | a_employees |
| $2,000 | gifts from Anthropic's PAC | tables/member_money_both_sides.tsv | a_pac |
| $1,000 | gifts from lobbyists on Anthropic's reports | tables/member_money_both_sides.tsv | a_lobbyists |
| $203,500 | Anthropic's side, the three kinds together | tables/member_money_both_sides.tsv | a_direct |
| $0 | gifts from people who name Nvidia as employer | tables/member_money_both_sides.tsv | n_employees |
| $0 | gifts from Nvidia's PAC | tables/member_money_both_sides.tsv | n_pac |
| $2,000 | gifts from lobbyists on Nvidia's reports | tables/member_money_both_sides.tsv | n_lobbyists |
| $2,000 | Nvidia's side, the three kinds together | tables/member_money_both_sides.tsv | n_direct |
| 2nd | rank by Anthropic's side among the 533 (1 = most; ties share a rank) | tables/member_money_both_sides.tsv | a_direct |
| 533 | members of Congress in the table | tables/member_money_both_sides.tsv | * |
| $262,625 | ads for Pete Ricketts by committees with half or more of their money from Public First Action | tables/spending_politicians.tsv | ads_for_counted_usd |
| four | committees with half or more of their money from Public First Action (share_public_first_action_pct >= 50) | tables/spending_committees.tsv | share_public_first_action_pct |
| Abundant Future | a committee the rule keeps: Abundant Future | tables/spending_committees.tsv | share_public_first_action_pct |
| Defending Our Values PAC | a committee the rule keeps: Defending Our Values PAC | tables/spending_committees.tsv | share_public_first_action_pct |
| Jobs and Democracy PAC | a committee the rule keeps: Jobs and Democracy PAC | tables/spending_committees.tsv | share_public_first_action_pct |
| Latino Victory Fund | a committee the rule keeps: Latino Victory Fund | tables/spending_committees.tsv | share_public_first_action_pct |
| $40 | Anthropic's announced sum to Public First Action, in the owner's sentence | tables/card_spending_texts.tsv | text |
| d00fd4739f08 | Frontier Ledger release the ads come from | scripts/member_join.py | text |
| Jan. 1, 2025 | gifts counted from this date | scripts/member_join.py | text |
| Dec. 9, 2026 | filings received to this date | README.md | text |
| $40,000,000 | Anthropic's announced sum to Public First Action, written out | tables/card_spending_texts.tsv | text |

## The rows

- `rows/tables/member_money_both_sides.tsv`: whole (the rank is over all 533 sitting members).
- `rows/tables/spending_committees.tsv`: whole (the number of committees prints).
- the other tables: the header and this card's rows only, cut by script.
- `rows/README.md`, `rows/scripts/member_join.py`: only the lines the card reads its dates from, at their line numbers.
