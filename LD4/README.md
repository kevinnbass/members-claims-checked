# 58 senators from outside California have gifts from people who list Anthropic as their employer, and not one gift came from the senator's own state

![The card of December 30, 2026: 58 senators from outside California have gifts from people who list Anthropic as their employer, and not one gift came from the senator's own state](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** it is 58 senators and $2,195,850. The page said 57 and $2,182,850, because [one report](https://docquery.fec.gov/dcdev/posted/2050797.fec) of Mike Lee's leadership PAC, received Nov. 30, 2026, has employer and job in each other's columns, and the count had looked for Anthropic in the employer column only. Three gifts, $13,000, are added. For the same reason it is 128 House members and $2,787,306.77, not 125 and $2,732,306.77: 16 gift lines, $55,000, in reports of nine House members have the same fault. The picture above has the numbers of December 30; [the picture as posted on December 21, 2026](#the-card-as-posted-on-december-21-2026) stands further down.

58 senators from outside California have $2,195,850 from people who list Anthropic as their employer. Not one of those gifts came from the senator's own state, by the address on the filing. Gifts since Jan. 1, 2025, to the senators' campaign committees and leadership PACs, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the companies](COMPANIES.tsv), [the 58 senators](SENATORS_57.tsv), [every filing line with the giver's state](LINES.tsv), [the gifts from home](FROM_HOME.tsv), [where the givers live](WHERE_THE_GIVERS_LIVE.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that Anthropic is the only such company: Jane Street's people have no gift from home either. Every small gift: a committee must name a giver only above $200 in total. Why anyone gave. That the company gave: the gifts are the people's own. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| Employer the givers list | State left out | Senators with gifts | Senators with a gift from home | Gifts from home |
| --- | --- | ---: | ---: | ---: |
| Anthropic | California | 58 | 0 | $0 |
| Google | California | 50 | 13 | $26,728.01 |
| Amazon | Washington | 41 | 16 | $30,484.89 |
| Microsoft | Washington | 57 | 10 | $19,019 |
| Apollo | New York | 42 | 6 | $30,443.56 |
| Blackstone | New York | 49 | 3 | $10,300 |
| KKR | New York | 27 | 1 | $1,000 |
| Jane Street | New York | 44 | 0 | $0 |

Each company's own state is left out, because its people live there.

## The 58

30 Republicans, 27 Democrats and 1 independent, from 47 states.

| | Senator | | From Anthropic's people | From the senator's own state |
| ---: | --- | --- | ---: | ---: |
| 1 | Mike Rounds | R-SD | $161,600 | $0 |
| 2 | Ashley Moody | R-FL | $113,000 | $0 |
| 3 | Dan Sullivan | R-AK | $110,000 | $0 |
| 4 | Pete Ricketts | R-NE | $101,500 | $0 |
| 5 | Richard Blumenthal | D-CT | $100,000 | $0 |
| 6 | Mark Warner | D-VA | $96,000 | $0 |
| 7 | Dave McCormick | R-PA | $91,000 | $0 |
| 8 | John Hickenlooper | D-CO | $91,000 | $0 |
| 9 | Jon Ossoff | D-GA | $86,500 | $0 |
| 10 | Chris Van Hollen | D-MD | $84,000 | $0 |
| 11 | Tom Cotton | R-AR | $81,500 | $0 |
| 12 | Ben Ray Luján | D-NM | $76,000 | $0 |
| 13 | Shelley Moore Capito | R-WV | $67,500 | $0 |
| 14 | Maggie Hassan | D-NH | $64,500 | $0 |
| 15 | Brian Schatz | D-HI | $62,500 | $0 |
| 16 | Deb Fischer | R-NE | $60,000 | $0 |
| 17 | Ted Budd | R-NC | $55,500 | $0 |
| 18 | Kirsten Gillibrand | D-NY | $55,000 | $0 |
| 19 | Jack Reed | D-RI | $52,000 | $0 |
| 20 | Patty Murray | D-WA | $49,500 | $0 |
| 21 | Cory Booker | D-NJ | $48,000 | $0 |
| 22 | Roger Wicker | R-MS | $42,000 | $0 |
| 23 | Raphael Warnock | D-GA | $40,000 | $0 |
| 24 | Ron Wyden | D-OR | $39,000 | $0 |
| 25 | Ed Markey | D-MA | $36,000 | $0 |
| 26 | Jerry Moran | R-KS | $30,000 | $0 |
| 27 | Christopher Coons | D-DE | $25,000 | $0 |
| 28 | Sherrod Brown | D-OH | $20,250 | $0 |
| 29 | John Thune | R-SD | $20,000 | $0 |
| 30 | Mark Kelly | D-AZ | $19,000 | $0 |
| 31 | Jim Banks | R-IN | $15,000 | $0 |
| 32 | Katie Britt | R-AL | $15,000 | $0 |
| 33 | Roger Marshall | R-KS | $14,000 | $0 |
| 34 | Mike Lee | R-UT | $13,000 | $0 |
| 35 | Eric Schmitt | R-MO | $12,000 | $0 |
| 36 | Jacky Rosen | D-NV | $12,000 | $0 |
| 37 | Ted Cruz | R-TX | $12,000 | $0 |
| 38 | Catherine Cortez Masto | D-NV | $10,000 | $0 |
| 39 | Chuck Grassley | R-IA | $10,000 | $0 |
| 40 | Darline Graham Nordone | R-SC | $8,500 | $0 |
| 41 | Kevin Hern | R-OK | $8,500 | $0 |
| 42 | Martin Heinrich | D-NM | $7,500 | $0 |
| 43 | Tammy Baldwin | D-WI | $7,500 | $0 |
| 44 | Bill Hagerty | R-TN | $7,000 | $0 |
| 45 | John Barrasso | R-WY | $7,000 | $0 |
| 46 | John Cornyn | R-TX | $7,000 | $0 |
| 47 | Josh Hawley | R-MO | $7,000 | $0 |
| 48 | Kevin Cramer | R-ND | $7,000 | $0 |
| 49 | Elissa Slotkin | D-MI | $5,500 | $0 |
| 50 | Angus King | I-ME | $5,000 | $0 |
| 51 | Lisa Blunt Rochester | D-DE | $5,000 | $0 |
| 52 | Peter Welch | D-VT | $5,000 | $0 |
| 53 | Tammy Duckworth | D-IL | $5,000 | $0 |
| 54 | Bill Cassidy | R-LA | $3,500 | $0 |
| 55 | James Risch | R-ID | $3,500 | $0 |
| 56 | James Lankford | R-OK | $3,000 | $0 |
| 57 | Tim Sheehy | R-MT | $2,000 | $0 |
| 58 | Andy Kim | D-NJ | $500 | $0 |

## Where the givers live

CA $1,815,500, IL $84,000, DE $71,000, WA $58,250, NH $56,100, NC $31,000, NY $25,500, MA $20,500, DC $14,500, FL $9,000, VA $8,500, AK $2,000. California is 82.7%.

Of the 606 gifts to the 58, the middle one is $3,500. Of the 415 gifts that Google's and Amazon's people gave to senators from home, 81% are $50 or less.

## The House

128 House members from outside California have $2,787,306.77 from people who list Anthropic. Three have anything from their own state: Tom Emmer $10,000, Pramila Jayapal $4,000, Don Davis $3,500.

## The card as posted on December 21, 2026

![The card as posted on December 21, 2026: 57 senators from outside California have gifts from people who list Anthropic as their employer, and not one gift came from the senator's own state](CARD.png)

## What counts

- Gifts of people, by the employer and the address on the recipient's report. They are not gifts of the company, and the filings do not show why anyone gave.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off. A gift marked for refund is left out.
- Subsidiaries are counted with their company, for example Whole Foods and One Medical with Amazon, LinkedIn with Microsoft.
- On three lines of FEC report 2050797, Mike Lee's leadership PAC, and on 16 lines in the reports of nine House members, employer and job stand in each other's columns. The tables here show the employer as the employer.
- No PAC or ad money.

## Files

LINES.tsv holds the 13,525 filing lines of the eight companies outside their own states, both chambers, each with the giver's city, state and ZIP code and the member's state. They add to every number here. NAME_RULES.tsv lists every spelling counted under each company. FROM_HOME.tsv names every member with a gift from home, for each company.

- reports: https://docquery.fec.gov/dcdev/ · each line names its own filing

RECOUNT.tsv holds the numbers of the card as corrected on December 30, 2026, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the three Senate lines added since, which INPUT.json names. The picture has no number of the House. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
