# 47 members of Congress have $40,000 or more from people who list Anthropic as their employer, and no member has that much from people who list Nvidia

![The card of December 30, 2026: 47 members of Congress have $40,000 or more from people who list Anthropic as their employer, and no member has that much from people who list Nvidia](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** it is 47 members and $5,584,271.10 for Anthropic. The page said 45 and $5,512,771.10, because on 20 gift lines in 12 reports, of Mike Lee's leadership PAC and of 10 members of the House, employer and job stand in each other's columns, and the count had looked for Anthropic in the employer column only. New at $40,000 are Brian Mast ($54,000) and Don Beyer ($45,000). The picture above has the numbers of December 30; [the picture as posted on December 21, 2026](#the-card-as-posted-on-december-21-2026) stands further down.

47 members of Congress have $40,000 or more in campaign gifts from people who list Anthropic as their employer. For Nvidia it is no member. Gifts since Jan. 1, 2025, to the campaign committees and leadership PACs of the 532 sitting members, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the two companies](COMPANIES.tsv), [every filing line](LINES.tsv), [the same count at nine levels](THRESHOLDS.tsv), [the names counted](NAME_RULES.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that Nvidia's people gave nothing: 82 members have gifts from them, the highest $25,026.90. Why anyone gave. That the company gave: the gifts are the people's own. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| Company the givers list | Members at $40,000 or more | Members with any such gift | All gifts | Highest member |
| --- | ---: | ---: | ---: | ---: |
| Anthropic | 47 | 206 | $5,584,271.10 | $161,600 |
| Nvidia | 0 | 82 | $256,542.81 | $25,026.90 |

The card rounds the two sums to whole dollars.

## At other amounts

| Members at or above | Anthropic | Nvidia |
| ---: | ---: | ---: |
| $1,000 | 203 | 54 |
| $5,000 | 170 | 15 |
| $10,000 | 133 | 6 |
| $20,000 | 101 | 3 |
| $30,000 | 75 | 0 |
| $40,000 | 47 | 0 |
| $50,000 | 34 | 0 |
| $75,000 | 16 | 0 |
| $100,000 | 6 | 0 |

## Where the numbers come from

There is no new count here. The rows are those of the two companies in the [entry on the 47 members](../LD1/), byte for byte: COMPANIES.tsv, THRESHOLDS.tsv and NAME_RULES.tsv from the files of the same name, LINES.tsv from ../LD1/LINES_TOP_COMPANIES.tsv. To take them out again:

    head -1 ../LD1/COMPANIES.tsv; awk -F'\t' '$2=="Anthropic" || $2=="Nvidia"' ../LD1/COMPANIES.tsv
    head -1 ../LD1/LINES_TOP_COMPANIES.tsv; awk -F'\t' '$1=="Anthropic" || $1=="Nvidia"' ../LD1/LINES_TOP_COMPANIES.tsv

LINES.tsv holds 2,374 filing lines, 1,642 for Anthropic and 732 for Nvidia, each with its filing, line and address. The script below adds them up by member and gets every number above.

## Name rules

| Company | Employer as filed | Gifts |
| --- | --- | ---: |
| Anthropic | ANTHROPIC | $4,077,233.98 |
| Anthropic | ANTHROPIC PBC | $1,470,037.12 |
| Anthropic | ANTRHOPIC | $19,000 |
| Anthropic | ANTROPIC | $11,000 |
| Anthropic | ANTRHOPIC PBC | $3,500 |
| Anthropic | ANTHROPIC MACHINE LEARNING | $3,500 |
| Nvidia | NVIDIA | $181,573.65 |
| Nvidia | NVIDIA CORP | $37,027.50 |
| Nvidia | NVIDIA CORPORATION | $30,525 |
| Nvidia | NVDIA CORP | $7,166.66 |
| Nvidia | NVIDIA COPORATION | $250 |

## The card as posted on December 21, 2026

![The card as posted on December 21, 2026: 45 members of Congress have $40,000 or more from people who list Anthropic as their employer, and no member has that much from people who list Nvidia](CARD.png)

## What counts

- Personal gifts of people, by the employer on the recipient's report. They are not gifts of the company, and the filings do not show why anyone gave.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off.
- No PAC or ad money.

RECOUNT.tsv holds the numbers of the card as corrected on December 30, 2026, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the 21 lines added since, which INPUT.json names. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
