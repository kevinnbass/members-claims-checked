# Sam T. Liccardo (D-CA) has $46,000 from people who list Anthropic as their employer, its PAC and its lobbyists since Jan. 1, 2025, in filings received to Dec. 9, 2026, and $11,000 from Nvidia's side

<!-- page standard -->

![The card: Sam T. Liccardo, gifts from Anthropic's side and from Nvidia's side](CARD.png)

A [newer card](../liccardo_testing_and_verification_with_china_post_dec20_2026/) counts only gifts from people who list Anthropic as their employer and prints $43,500. The rest of this total is $2,000 from Anthropic's PAC and $500 from Anthropic's lobbyists. Nothing was recounted.

[Every number on the card (DATA.tsv)](DATA.tsv) · [The members' table it comes from (rows/tables/member_money_both_sides.tsv)](rows/tables/member_money_both_sides.tsv) · [The study's rows behind the gifts (rows/study/employee_gifts.tsv)](rows/study/employee_gifts.tsv) · [The post this card answers (POST.md)](POST.md) · [What this does not show](#what-this-does-not-show) · [How to check it](#draw-it-again)

Sources: the member's post, https://x.com/RepLiccardo/status/2134071639868354966; the gifts are the published rows of the study at https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts, copied here in rows/study/, and the rank is the member's row of the members' table in rows/tables/ with their SHA256SUMS.

## Sam T. Liccardo: a donations card, and how to draw it again

CARD.png is drawn from the rows in `rows/` alone. Each number on it is a line of DATA.tsv: what it is, its value, the table, the row and the column it comes from.

## Draw it again

```
python3 -I member_card.py redraw . --out redrawn --fonts FONTS_DIR   # needs Python 3 and Pillow
```

It checks `rows/SHA256SUMS`, computes the card from the rows and compares the new CARD.json with this one (exit 0 when equal, 1 when not). The fonts are Newsreader and Inter (SIL Open Font License): FONTS_DIR is a folder that holds them as `newsreader.woff2` and `inter.woff2`. Without `--fonts` the numbers and words are still computed and compared; only the picture is not drawn.

First drawn from a frozen copy of the tables (its sums: SNAPSHOT_SHA256SUMS) with `member_card.py make --member liccardo`.

## What each number is

| on the card | what it is | table | column |
|---|---|---|---|
| $43,500 | gifts from people who name Anthropic as employer | study/employee_gifts.tsv | usd |
| $2,000 | gifts from Anthropic's PAC | study/anthropac_gifts.tsv | amount |
| $500 | gifts from lobbyists on Anthropic's reports | study/anthropic_lobbyist_gifts.tsv | amount_usd |
| $46,000 | Anthropic's side, the three kinds together | tables/member_money_both_sides.tsv | a_direct |
| $7,500 | gifts from people who name Nvidia as employer | study/nvidia_by_corrected_rule.tsv | nvidia_by_the_corrected_lines_rule |
| $0 | gifts from Nvidia's PAC | tables/member_money_both_sides.tsv | n_pac |
| $3,500 | gifts from lobbyists on Nvidia's reports | tables/member_money_both_sides.tsv | n_lobbyists |
| $11,000 | Nvidia's side, the three kinds together | tables/member_money_both_sides.tsv | n_direct |
| 66th | rank by Anthropic's side among the 533 (1 = most; ties share a rank) | tables/member_money_both_sides.tsv | a_direct |
| 533 | members of Congress in the table | tables/member_money_both_sides.tsv | * |
| $40 | Anthropic's announced sum to Public First Action, in the owner's sentence | tables/card_spending_texts.tsv | text |
| d00fd4739f08 | Frontier Ledger release the ads come from | scripts/member_join.py | text |
| Jan. 1, 2025 | gifts counted from this date | scripts/member_join.py | text |
| Dec. 9, 2026 | filings received to this date | README.md | text |
| Nov. 23, 2026 | last day covered by the reports of Nvidia's PAC on file | CHECKED.json | through |
| Sept. 30, 2026 | end date: pac_through | CHECKED.json | pac_through |
| June 30, 2026 | end date: lob_study_through | CHECKED.json | study_through |

## The rows

- `rows/tables/member_money_both_sides.tsv`: whole (the rank is over all 533 sitting members).
- `rows/tables/spending_committees.tsv`: whole (the number of committees prints).
- the other tables: the header and this card's rows only, cut by script.
- `rows/README.md`, `rows/scripts/member_join.py`: only the lines the card reads its dates from, at their line numbers.
- `rows/study/`: the Congress study's own published rows behind the printed gifts (its corrected employees table of Dec. 18, 2026, note PN3, `figures/PN3-note-on-the-members-table-corrected-on-dec-18/employee_gifts.tsv`; its `data/money/anthropac_gifts.tsv`; its `data/money/anthropic_lobbyist_gifts.tsv`): whole, because the rank and the counts over the 533 were checked against every member's rows; this member's rows are those with member_key `liccardo` dated 2025-01-01 or later. They sum to the printed employees, PAC and lobbyists figures; `redraw` sums them again and refuses if they do not.
- `rows/CHECKED.json`: which column of the members table equals the study's rows for all 533 members, written by the freeze from the study's files (their sha256 are in it).
- `rows/study/nvidia_by_corrected_rule.tsv`: whole: the Congress study owner's Nvidia series (nvidia_by_the_corrected_lines_rule, the printed Nvidia employees line, and its four parts).
- `rows/nvidia/`: this member's Nvidia lines behind the first three parts (lines_two_companies.tsv, company nvidia: the one method; amended_away.tsv: the first-filed lines; joint_single_member.tsv: joint committees of a single member); the shares of shared joint committees have no line table by member, so for that part the entry carries the member's row of the series. pac_reports.tsv and pac_run.out: Nvidia's PAC, its reports and the date they cover.
- `rows/site/contributions.csv`: this member's rows of the Frontier Ledger's public contribution ledger; summed by line since the date, negative rows included, they give each printed line to within a dollar (`redraw` checks).
- The lobbyists' line (study): the study's rows (rows/study/anthropic_lobbyist_gifts.tsv), the lobbyists' own reports through June 30, 2026.

## METHOD

Anthropic's side: the sum of the Congress study's own rows dated 2025-01-01 or later, by line. Nvidia's employees: the study owner's series on the same rule. Both sides keep a gift as first filed and count gifts to a member's joint fundraising committees.

## LIMITS

Nvidia's side rests on the R-329 count plus the three additions (first-filed lines, joint committees of a single member, the member's share of a shared joint committee as the member's own report gives it), not on a hand-ruled record. It cannot see a line whose employer is withheld or misspelled in every version of its report, nor four small joint committees with no participants on file (the largest 13,500.00). Gifts before 2025 are not in it. (The Congress study owner, Dec. 19, 2026.)

## What this does not show

- A person's gift is that person's own money.
- The reports of Nvidia's PAC on file cover through Nov. 23, 2026.
- Gifts are counted from Jan. 1, 2025, and each line of Anthropic's side covers its own period: employees, reports received through Dec. 9, 2026; Anthropic's PAC, its gifts through Sept. 30, 2026; lobbyists, their reports through June 30, 2026.
- The study owner's limits are in the LIMITS part above.
