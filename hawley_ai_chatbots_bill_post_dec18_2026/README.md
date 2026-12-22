# Josh Hawley (R-MO) has $8,000 from people who list Anthropic as their employer and its lobbyists since Jan. 1, 2025, in filings received to Dec. 9, 2026, and $0 from Nvidia's side

<!-- page standard -->

![The card: Josh Hawley, gifts from Anthropic's side and from Nvidia's side](CARD.png)

[Every number on the card (DATA.tsv)](DATA.tsv) · [The members' table it comes from (rows/tables/member_money_both_sides.tsv)](rows/tables/member_money_both_sides.tsv) · [The post this card answers (POST.md)](POST.md) · [What this does not show](#what-this-does-not-show) · [How to check it](#draw-it-again)

Sources: the member's post, https://x.com/HawleyMO/status/2134020941877551154; the gifts and the rank are the member's row in the tables of https://github.com/kevinnbass/times-nvidia-influence-claims-checked (campaign finance filings), copied here in rows/ with their SHA256SUMS.

## Josh Hawley: a donations card, and how to draw it again

CARD.png is drawn from the rows in `rows/` alone. Each number on it is a line of DATA.tsv: what it is, its value, the table, the row and the column it comes from.

## Draw it again

```
python3 -I member_card.py redraw . --out redrawn --fonts FONTS_DIR   # needs Python 3 and Pillow
```

It checks `rows/SHA256SUMS`, computes the card from the rows and compares the new CARD.json with this one (exit 0 when equal, 1 when not). The fonts are Newsreader and Inter (SIL Open Font License): FONTS_DIR is a folder that holds them as `newsreader.woff2` and `inter.woff2`. Without `--fonts` the numbers and words are still computed and compared; only the picture is not drawn.

First drawn from a frozen copy of the tables (its sums: SNAPSHOT_SHA256SUMS) with `member_card.py make --member hawley --lead tv_billed`.

## What each number is

| on the card | what it is | table | column |
|---|---|---|---|
| $7,000 | gifts from people who name Anthropic as employer | tables/member_money_both_sides.tsv | a_employees |
| $0 | gifts from Anthropic's PAC | tables/member_money_both_sides.tsv | a_pac |
| $1,000 | gifts from lobbyists on Anthropic's reports | tables/member_money_both_sides.tsv | a_lobbyists |
| $8,000 | Anthropic's side, the three kinds together | tables/member_money_both_sides.tsv | a_direct |
| $0 | gifts from people who name Nvidia as employer | tables/member_money_both_sides.tsv | n_employees |
| $0 | gifts from Nvidia's PAC | tables/member_money_both_sides.tsv | n_pac |
| $0 | gifts from lobbyists on Nvidia's reports | tables/member_money_both_sides.tsv | n_lobbyists |
| $0 | Nvidia's side, the three kinds together | tables/member_money_both_sides.tsv | n_direct |
| 164th | rank by Anthropic's side among the 533 (1 = most; ties share a rank) | tables/member_money_both_sides.tsv | a_direct |
| 533 | members of Congress in the table | tables/member_money_both_sides.tsv | * |
| $581,560 | issue ads for Josh Hawley paid for by Public First Action: TV time invoiced by stations | tables/spending_issue_ads.tsv | tv_invoiced_usd |
| $381,805 | issue ads for Josh Hawley paid for by Public First Action: TV time ordered, no invoice on file | tables/spending_issue_ads.tsv | tv_ordered_no_invoice_usd |
| $65,000 | issue ads for Josh Hawley paid for by Public First Action: Google's political-ads list, low end | tables/spending_issue_ads.tsv | google_low_usd |
| $80,000 | issue ads for Josh Hawley paid for by Public First Action: Google's political-ads list, high end | tables/spending_issue_ads.tsv | google_high_usd |
| 56 | station documents naming Public First Action as advertiser | tables/station_documents.tsv | advertiser_as_filed |
| July 11 to 24, 2026 | dates of the TV time | tables/spending_issue_ads.tsv | flight |
| MO- Hawley | the stations' label | tables/spending_issue_ads.tsv | station_label |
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

## What this does not show

- A person's gift is that person's own money.
- Gifts are counted from Jan. 1, 2025, in filings received to Dec. 9, 2026; later filings are not in it.
