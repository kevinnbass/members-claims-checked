# 38 senators whose seats were not up in 2026 got $1,088,500 from people who list Anthropic as their employer, the most of any employer

![The card of December 30, 2026: 38 senators whose seats were not up in 2026 got $1,088,500 from people who list Anthropic as their employer, the most of any employer](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** it is 38 senators and $1,088,500. The page said 37 and $1,075,500, because [one report](https://docquery.fec.gov/dcdev/posted/2050797.fec) of Mike Lee's leadership PAC, received Nov. 30, 2026, has employer and job in each other's columns, and the count had looked for Anthropic in the employer column only. Three gifts, $13,000, are added; Lee's seat is up in 2028. The picture above has the numbers of December 30; [the picture as posted on December 21, 2026](#the-card-as-posted-on-december-21-2026) stands further down.

People who list Anthropic as their employer gave $1,088,500 to 38 senators whose seats are not up until 2028 or 2030. That is the most of any employer, with the shares of joint funds and without them. With them BGR Group is second at $482,425. By direct gifts alone it is $508,500, and Arnold Ventures is second at $435,200. The people of Google, Microsoft, Amazon, Apple, Meta and Nvidia together gave less as well: $521,106.61, or $455,525.93 by direct gifts alone. Gifts since Jan. 1, 2025, to the senators' campaign committees and leadership PACs, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the employers](RANK.tsv), [the senators](SENATORS.tsv), [every filing line of people who list Anthropic](LINES.tsv), [the seats that were up](SEATS_2026.tsv), [the names joined](FIRST_15_BY_NAME_AND_SENATOR.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing. The year of each seat is from [the commission's candidate file](https://www.fec.gov/files/bulk-downloads/2026/cn26.zip).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** why anyone gave, or what a senator needs the money for. That the company gave: the gifts are the people's own. That these givers differ from others in this: 47% of their money for senators went to seats that were not up, against 59% at BGR Group and 38% for all givers together. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| | Employer the givers list | To senators not up in 2026 | Direct gifts alone | Senators |
| ---: | --- | ---: | ---: | ---: |
| 1 | Anthropic | $1,088,500 | $508,500 | 38 |
| 2 | BGR Group | $482,425 | $371,425 | 41 |
| 3 | Arnold Ventures | $437,533.33 | $435,200 | 30 |
| 4 | Apollo | $431,302.13 | $408,302.13 | 23 |
| 5 | Andreessen Horowitz | $387,000 | $348,500 | 23 |
| 6 | Blackstone | $334,105.08 | $267,105.08 | 25 |
| 7 | Jane Street | $308,700 | $223,500 | 22 |
| 8 | Akin | $249,110.24 | $211,610.24 | 43 |
| 9 | Cornerstone Government Affairs | $237,066.66 | $188,200 | 36 |
| 10 | Marquis (all firms of the name) | $236,563 | $210,563 | 15 |
| 11 | Coinbase | $206,850 | $145,350 | 14 |
| 12 | Microsoft | $195,565.36 | $158,694.70 | 35 |
| 13 | Brownstein | $173,207.04 | $122,707.04 | 30 |
| 14 | Pivotal Ventures | $172,000 | $172,000 | 19 |
| 15 | 1St Financial Bank Usa | $151,300 | $78,000 | 16 |

## The senators, first 15

| Senator | | Seat up | From people who list Anthropic |
| --- | --- | --- | ---: |
| Richard Blumenthal | D-CT | 2028 | $100,000 |
| Dave McCormick | R-PA | 2030 | $91,000 |
| Chris Van Hollen | D-MD | 2028 | $84,000 |
| Adam Schiff | D-CA | 2030 | $80,500 |
| Maggie Hassan | D-NH | 2028 | $64,500 |
| Brian Schatz | D-HI | 2028 | $62,500 |
| Deb Fischer | R-NE | 2030 | $60,000 |
| Ted Budd | R-NC | 2028 | $55,500 |
| Kirsten Gillibrand | D-NY | 2030 | $55,000 |
| Patty Murray | D-WA | 2028 | $49,500 |
| Roger Wicker | R-MS | 2030 | $42,000 |
| Raphael Warnock | D-GA | 2028 | $40,000 |
| Ron Wyden | D-OR | 2028 | $39,000 |
| Alex Padilla | D-CA | 2028 | $30,000 |
| Jerry Moran | R-KS | 2028 | $30,000 |

## The card as posted on December 21, 2026

![The card as posted on December 21, 2026: 37 senators whose seats were not up in 2026 got $1,075,500 from people who list Anthropic as their employer, the most of any employer](CARD.png)

## What counts

- Gifts of people, by the employer on the recipient's report. They are not gifts of the company, and the filings do not show why anyone gave.
- 65 of the 100 senators in office in December 2026 hold seats that are up in 2028 or 2030. The year is the election year in the FEC's candidate file for each of them. The other 35 seats, two of them by special election, were on the ballot in 2026.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off. The rule is the same for every employer.
- Every employer named on the reports was ranked. Retired and self-employed people and entries that name no employer are left out.
- On three lines of FEC report 2050797, Mike Lee's leadership PAC, employer and job stand in each other's columns. The tables here show the employer as the employer.
- No PAC or ad money.

## Files

RANK.tsv (every employer at $25,000 or more), SENATORS.tsv (all 65), SEATS_2026.tsv (the other 35), LINES.tsv (308 filing lines of people who list Anthropic), FIRST_15_BY_NAME_AND_SENATOR.tsv (every spelling behind the first 15 and the six tech giants, by senator).

- reports: https://docquery.fec.gov/dcdev/ · each line names its own filing
- candidate file: https://www.fec.gov/files/bulk-downloads/2026/cn26.zip · read Nov. 28, 2026

RECOUNT.tsv holds the numbers of the card as corrected on December 30, 2026, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the three lines added since, which INPUT.json names. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
