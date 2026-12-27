# 15 of the 51 members of the House Foreign Affairs Committee in 2025 and 2026 have $351,250 from people who list Anthropic as their employer

![House Foreign Affairs Committee: $351,250, 15 of 51 members in 2025 and 2026, and the five largest](CARD.png)

The gifts went to the members' own campaign committees and leadership PACs since Jan. 1, 2025, in reports received through Dec. 9, 2026. The committee does not stand out: its members average less than the whole House, with joint fundraising shares and by direct gifts alone.

- **The tables behind the card:** [the committee, ranked](MEMBERS.tsv), [every gift with its filing and line](GIFT_LINES.tsv), [every sitting member of the House on the same basis](AMOUNTS.tsv) and [the measures](RECOUNT.tsv).
- **The sources:** the campaign reports at the [Federal Election Commission](https://docquery.fec.gov/dcdev/) and the [roster of the House Clerk](https://clerk.house.gov/xml/lists/MemberData.xml). All addresses are in [SOURCES.tsv](SOURCES.tsv).
- **What it does not show:** why anyone gave, or that the committee did anything for it. The gifts are from people, not from the company. See [LIMITS.md](LIMITS.md).

## The committee beside the House

| Measure | Committee | All of the House |
| --- | ---: | ---: |
| Members | 51 | 432 |
| Members with such gifts | 15 (29%) | 143 (33%) |
| Total | $351,250 | $3,217,671.10 |
| Average per member | $6,887 | $7,448 |
| Total, direct gifts alone | $217,750 | $2,134,290.52 |
| Average per member, direct gifts alone | $4,270 | $4,940 |

The House column counts every sitting member of the House, this committee's own members included. The card rounds to the dollar.

## Members with such gifts

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Ted Lieu | D-CA | $77,000 | $47,000 | $30,000 |
| 2 | Gregory Meeks | D-NY | $53,000 | $28,000 | $25,000 |
| 3 | Mike Lawler | R-NY | $51,357.14 | $0 | $51,357.14 |
| 4 | Brian Mast | R-FL | $33,000 | $26,000 | $7,000 |
| 5 | Bill Huizenga | R-MI | $30,000 | $21,000 | $9,000 |
| 6 | Gabe Amo | D-RI | $29,250 | $29,250 | $0 |
| 7 | Pramila Jayapal | D-WA | $21,500 | $21,500 | $0 |
| 8 | Sarah McBride | D-DE | $21,000 | $21,000 | $0 |
| 9 | Madeleine Dean | D-PA | $17,000 | $17,000 | $0 |
| 10 | Anna Paulina Luna | R-FL | $5,357.14 | $3,500 | $1,857.14 |
| 11 | Scott Perry | R-PA | $5,357.14 | $3,500 | $1,857.14 |
| 12 | Tom Kean Jr. | R-NJ | $1,857.15 | $0 | $1,857.15 |
| 13 | Young Kim | R-CA | $1,857.15 | $0 | $1,857.15 |
| 14 | Maria Elvira Salazar | R-FL | $1,857.14 | $0 | $1,857.14 |
| 15 | Ryan Mackenzie | R-PA | $1,857.14 | $0 | $1,857.14 |

No such gift was found in these reports for Ami Bera (D-CA), Andy Barr (R-KY), Bill Keating (D-MA), Brad Schneider (D-IL), Brad Sherman (D-CA), Chris Smith (R-NJ), Cory Mills (R-FL), Darrell Issa (R-CA), Debbie Wasserman Schultz (D-FL), Dina Titus (D-NV), George Latimer (D-NY), Greg Stanton (D-AZ), James Gallagher (R-CA), Jared Moskowitz (D-FL), Jim Baird (R-IN), Jim Costa (D-CA), Joaquin Castro (D-TX), Joe Wilson (R-SC), Johnny Olszewski (D-MD), Jonathan Jackson (D-IL), Julie Johnson (D-TX), Keith Self (R-TX), Kweisi Mfume (D-MD), Mark Pocan (D-WI), Max Miller (R-OH), Michael Baumgartner (R-WA), Michael McCaul (R-TX), Randy Fine (R-FL), Ronny Jackson (R-TX), Ryan Zinke (R-MT), Sara Jacobs (D-CA), Sheri Biggs (R-SC), Sydney Kamlager-Dove (D-CA), Tim Burchett (R-TN), Warren Davidson (R-OH) and Wesley Bell (D-MO). That is not proof of none. For Jared Moskowitz and Greg Stanton the filings print Anthropic in the occupation box only. See [LIMITS.md](LIMITS.md).

## What counts

- Personal gifts of people who list Anthropic as their employer. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, as those committees reported them, with refunds taken off.
- Shares from joint fundraising committees as allocated, before shared costs. What a member keeps of one donor's share after costs is not known.
- No PAC, ad or lobbyist money. Gifts already on a lobbyist's own LD-203 report are left out.
- Members sit on several committees, so totals of different committees must not be added.

## Files

MEMBERS.tsv ranks the committee. AMOUNTS.tsv holds every sitting member of the House on the same basis. GIFT_LINES.tsv holds the 107 filing lines behind the committee's total, each with its filing number, line and address. They add to every member's figure. RECOUNT.tsv repeats the measures of the first table.

- clerk: https://clerk.house.gov/xml/lists/MemberData.xml · MemberData publish-date December 3, 2026; committee-assignments of each member
- house_ranking: https://raw.githubusercontent.com/unitedstates/congress-legislators/c02ec2a4974f7c965b4cd2e3142fe384b000648f/committee-membership-current.json · title Ranking Member of the House committees, which the Clerk file does not mark
- gift_lines: https://docquery.fec.gov/dcdev/ · each line of GIFT_LINES.tsv names its own filing and line

## Check and redraw

```sh
python3 -IB redraw.py --out ../redrawn
```

The script checks SHA256SUMS, adds the gift lines again, recounts both columns and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
