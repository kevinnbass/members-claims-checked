# Andy Kim and the Senate Banking Committee

Andy Kim (D-NJ) has $500 from people who list Anthropic as their employer. The five highest on his committee have $161,600 to $84,000. Gifts since Jan. 1, 2025, to each senator's own campaign committees and leadership PACs, in reports received through Dec. 9, 2026.

## The 24 members of the committee

14 of them have such gifts.

| | Senator | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Mike Rounds | R-SD | $161,600 | $61,600 | $100,000 |
| 2 | Pete Ricketts | R-NE | $101,500 | $500 | $101,000 |
| 3 | Mark Warner | D-VA | $96,000 | $61,000 | $35,000 |
| 4 | Dave McCormick | R-PA | $91,000 | $0 | $91,000 |
| 5 | Chris Van Hollen | D-MD | $84,000 | $0 | $84,000 |
| 6 | Jack Reed | D-RI | $52,000 | $52,000 | $0 |
| 7 | Raphael Warnock | D-GA | $40,000 | $40,000 | $0 |
| 8 | Jim Banks | R-IN | $15,000 | $7,000 | $8,000 |
| 9 | Katie Britt | R-AL | $15,000 | $15,000 | $0 |
| 10 | Catherine Cortez Masto | D-NV | $10,000 | $10,000 | $0 |
| 11 | Bill Hagerty | R-TN | $7,000 | $0 | $7,000 |
| 12 | Kevin Cramer | R-ND | $7,000 | $7,000 | $0 |
| 13 | Lisa Blunt Rochester | D-DE | $5,000 | $5,000 | $0 |
| 14 | Andy Kim | D-NJ | $500 | $0 | $500 |
| 15 | Angela Alsobrooks | D-MD | $0 | $0 | $0 |
| 16 | Bernie Moreno | R-OH | $0 | $0 | $0 |
| 17 | Cynthia Lummis | R-WY | $0 | $0 | $0 |
| 18 | Elizabeth Warren | D-MA | $0 | $0 | $0 |
| 19 | John Kennedy | R-LA | $0 | $0 | $0 |
| 20 | Mike Crapo | R-ID | $0 | $0 | $0 |
| 21 | Ruben Gallego | D-AZ | $0 | $0 | $0 |
| 22 | Thom Tillis | R-NC | $0 | $0 | $0 |
| 23 | Tim Scott | R-SC | $0 | $0 | $0 |
| 24 | Tina Smith | D-MN | $0 | $0 | $0 |

A zero means that no such gift was found in these reports. It is not proof of none.

## What counts

- Personal gifts of people who list Anthropic as their employer. They are not gifts of the company, and the filings do not show why anyone gave.
- Shares from joint fundraising committees as allocated, before shared costs. Refunds are taken off.
- No PAC or ad money. Gifts on a lobbyist's own LD-203 report are left out.

Andy Kim's $500 is one line: filing 1993965, line 1841.

## Files

MEMBERS.tsv holds the 24 members. GIFT_LINES.tsv holds the 147 filing lines behind the six senators on the card, each with its filing number, line and address. They add to every amount on the card.

- gift_lines: https://docquery.fec.gov/dcdev/ · each line of GIFT_LINES.tsv names its own filing and line
- senate_sban: https://www.senate.gov/general/committee_membership/committee_memberships_SSBK.xml · committees/members, server date Dec. 21, 2026
- senators: https://www.senate.gov/general/contact_information/senators_cfm.xml · whole list, server date Dec. 15, 2026

RECOUNT.tsv repeats the numbers on the card, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
