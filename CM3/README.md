# 19 of the 27 members of the Senate Armed Services Committee have gifts from people who list Anthropic as their employer, $913,100 in all

![The card of December 30, 2026: 19 of the 27 members of the Senate Armed Services Committee have gifts from people who list Anthropic as their employer, $913,100 in all](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** all of the Senate is 60 members with such gifts, $2,306,350 in all and $23,064 a member. The page said 59, $2,293,350 and $22,934, because on three gift lines, $13,000, in [one report](https://docquery.fec.gov/dcdev/posted/2050797.fec) of Mike Lee's leadership PAC employer and job stand in each other's columns, and the count had looked for Anthropic in the employer column only. Lee doesn't sit on this committee, so its own numbers stay. The picture above has the numbers of December 30; [the picture as first published](#the-card-as-first-published) stands further down.

$913,100 in gifts whose donors list Anthropic as the employer went to the campaign committees and leadership PACs of 19 of the committee's 27 members. Gifts since Jan. 1, 2025, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the committee's members](MEMBERS.tsv), [every sitting member of the Senate](AMOUNTS.tsv), [every filing line](GIFT_LINES.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing. Who sits on the committee: [the Senate's list of senators](https://www.senate.gov/general/contact_information/senators_cfm.xml) and [the list of the committee](https://www.senate.gov/general/committee_membership/committee_memberships_SSAS.xml). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** why anyone gave, or that it was because of the committee or its work. That the company gave: the gifts are the people's own. That the other members got none: none was found in these reports. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| Measure | Committee | All of the Senate |
| --- | ---: | ---: |
| Members | 27 | 100 |
| Members with such gifts | 19 (70%) | 60 (60%) |
| Total | $913,100 | $2,306,350 |
| Average per member | $33,819 | $23,064 |

The Senate column counts every sitting member of the Senate, this committee's own members included. The card rounds to the dollar.

## Members with such gifts

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Mike Rounds | R-SD | $161,600 | $61,600 | $100,000 |
| 2 | Ashley Moody | R-FL | $113,000 | $5,000 | $108,000 |
| 3 | Dan Sullivan | R-AK | $110,000 | $21,000 | $89,000 |
| 4 | Richard Blumenthal | D-CT | $100,000 | $36,000 | $64,000 |
| 5 | Tom Cotton | R-AR | $81,500 | $38,500 | $43,000 |
| 6 | Deb Fischer | R-NE | $60,000 | $0 | $60,000 |
| 7 | Ted Budd | R-NC | $55,500 | $0 | $55,500 |
| 8 | Kirsten Gillibrand | D-NY | $55,000 | $7,000 | $48,000 |
| 9 | Jack Reed | D-RI | $52,000 | $52,000 | $0 |
| 10 | Roger Wicker | R-MS | $42,000 | $37,000 | $5,000 |
| 11 | Mark Kelly | D-AZ | $19,000 | $19,000 | $0 |
| 12 | Jim Banks | R-IN | $15,000 | $7,000 | $8,000 |
| 13 | Eric Schmitt | R-MO | $12,000 | $0 | $12,000 |
| 14 | Jacky Rosen | D-NV | $12,000 | $12,000 | $0 |
| 15 | Kevin Cramer | R-ND | $7,000 | $7,000 | $0 |
| 16 | Elissa Slotkin | D-MI | $5,500 | $5,500 | $0 |
| 17 | Angus King | I-ME | $5,000 | $5,000 | $0 |
| 18 | Tammy Duckworth | D-IL | $5,000 | $5,000 | $0 |
| 19 | Tim Sheehy | R-MT | $2,000 | $0 | $2,000 |

No such gift was found in these reports for Elizabeth Warren (D-MA), Gary Peters (D-MI), Jeanne Shaheen (D-NH), Joni Ernst (R-IA), Mazie Hirono (D-HI), Rick Scott (R-FL), Tim Kaine (D-VA) and Tommy Tuberville (R-AL). That is not proof of none.

## The card as first published

![The card as first published: 19 of the 27 members of the Senate Armed Services Committee have gifts from people who list Anthropic as their employer, $913,100 in all](CARD.png)

## What counts

- Personal gifts of people who list Anthropic as their employer. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, as those committees reported them, with refunds taken off.
- Shares from joint fundraising committees as allocated, before shared costs. What a member keeps of one donor's share after costs is not known.
- No PAC, ad or lobbyist money. Gifts already on a lobbyist's own LD-203 report are left out.
- Members sit on several committees, so totals of different committees must not be added.

## Files

MEMBERS.tsv ranks the committee. AMOUNTS.tsv holds every sitting member of the Senate on the same basis. GIFT_LINES.tsv holds the 246 filing lines behind the committee's total, each with its filing number, line and address. They add to every member's figure. RECOUNT.tsv repeats the four measures.

- senators: https://www.senate.gov/general/contact_information/senators_cfm.xml · whole list, server date Dec. 15, 2026
- senate_sasc: https://www.senate.gov/general/committee_membership/committee_memberships_SSAS.xml · committees/members, server date Dec. 21, 2026
- gift_lines: https://docquery.fec.gov/dcdev/ · each line of GIFT_LINES.tsv names its own filing and line

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds the gift lines again, recounts both columns and compares every table, label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as first published, with the sums and without the lines that INPUT.json names under "posted". It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
