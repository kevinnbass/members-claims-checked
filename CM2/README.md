# 13 of the 24 members of the House Select Committee on China have gifts from people who list Anthropic as their employer, $318,718.26 in all

![The card of December 30, 2026: 13 of the 24 members of the House Select Committee on China have gifts from people who list Anthropic as their employer, $318,718.26 in all](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** it is 13 of the 24 members and $318,718.26, with Greg Stanton ($2,500). The page said 12 and $316,218.26, because on 17 gift lines in the reports of 10 House members employer and job stand in each other's columns, and the count had looked for Anthropic in the employer column only. One of the lines is Stanton's. With the others all of the House is 146 members, $3,276,171.10 in all and $7,584 a member, not 143, $3,217,671.10 and $7,448. The picture above has the numbers of December 30; [the picture as posted on December 22, 2026](#the-card-as-posted-on-december-22-2026) stands further down.

$318,718.26 in gifts whose donors list Anthropic as the employer went to the campaign committees and leadership PACs of 13 of the committee's 24 members. Gifts since Jan. 1, 2025, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the committee's members](MEMBERS.tsv), [every sitting member of the House](AMOUNTS.tsv), [every filing line](GIFT_LINES.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing. Who sits on the committee: [the House clerk's list of members](https://clerk.house.gov/xml/lists/MemberData.xml) and [a list of committee members, for the ranking members](https://raw.githubusercontent.com/unitedstates/congress-legislators/c02ec2a4974f7c965b4cd2e3142fe384b000648f/committee-membership-current.json). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** why anyone gave, or that it was because of the committee or its work. That the company gave: the gifts are the people's own. That the other members got none: none was found in these reports. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| Measure | Committee | All of the House |
| --- | ---: | ---: |
| Members | 24 | 432 |
| Members with such gifts | 13 (54%) | 146 (34%) |
| Total | $318,718.26 | $3,276,171.10 |
| Average per member | $13,280 | $7,584 |

The House column counts every sitting member of the House, this committee's own members included. The card rounds to the dollar.

## Members with such gifts

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Nathaniel Moran | R-TX | $60,500 | $31,000 | $29,500 |
| 2 | Ro Khanna | D-CA | $52,250 | $52,250 | $0 |
| 3 | Jill Tokuda | D-HI | $44,500 | $44,500 | $0 |
| 4 | Raja Krishnamoorthi | D-IL | $37,000 | $35,000 | $2,000 |
| 5 | John Moolenaar | R-MI | $31,750 | $31,750 | $0 |
| 6 | Rob Wittman | R-VA | $31,000 | $0 | $31,000 |
| 7 | Darin LaHood | R-IL | $30,500 | $0 | $30,500 |
| 8 | Kathy Castor | D-FL | $16,111.11 | $16,111.11 | $0 |
| 9 | Ashley Hinson | R-IA | $7,000 | $7,000 | $0 |
| 10 | Tom Suozzi | D-NY | $3,500 | $3,500 | $0 |
| 11 | Greg Stanton | D-AZ | $2,500 | $2,500 | $0 |
| 12 | Young Kim | R-CA | $1,857.15 | $0 | $1,857.15 |
| 13 | Seth Moulton | D-MA | $250 | $250 | $0 |

No such gift was found in these reports for André Carson (D-IN), Andy Barr (R-KY), Carlos Gimenez (R-FL), Dan Newhouse (R-WA), Dusty Johnson (R-SD), Gus Bilirakis (R-FL), Haley Stevens (D-MI), Neal Dunn (R-FL), Ritchie Torres (D-NY), Shontel Brown (D-OH) and Zach Nunn (R-IA). That is not proof of none.

## The card as posted on December 22, 2026

![The card as posted on December 22, 2026: 12 of the 24 members of the House Select Committee on China have gifts from people who list Anthropic as their employer, $316,218.26 in all](CARD.png)

## What counts

- Personal gifts of people who list Anthropic as their employer, counting the filers' typing errors ANTRHOPIC and ANTROPIC. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, as those committees reported them, with refunds taken off.
- Shares from joint fundraising committees as allocated, before shared costs. What a member keeps of one donor's share after costs is not known.
- No PAC, ad or lobbyist money. Gifts already on a lobbyist's own LD-203 report are left out.
- Members sit on several committees, so totals of different committees must not be added.

## Files

MEMBERS.tsv ranks the committee. AMOUNTS.tsv holds every sitting member of the House on the same basis. GIFT_LINES.tsv holds the 109 filing lines behind the committee's total, each with its filing number, line and address. They add to every member's figure. RECOUNT.tsv repeats the four measures.

- clerk: https://clerk.house.gov/xml/lists/MemberData.xml · MemberData publish-date December 3, 2026; committee-assignments of each member
- house_ranking: https://raw.githubusercontent.com/unitedstates/congress-legislators/c02ec2a4974f7c965b4cd2e3142fe384b000648f/committee-membership-current.json · title Ranking Member of the House committees, which the Clerk file does not mark
- gift_lines: https://docquery.fec.gov/dcdev/ · each line of GIFT_LINES.tsv names its own filing and line

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds the gift lines again, recounts both columns and compares every table, label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 22, 2026, with the sums and without the lines that INPUT.json names under "posted". It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
