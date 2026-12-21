# House Energy and Commerce Committee

$862,186.55 in gifts whose donors list Anthropic as the employer went to the campaign committees and leadership PACs of 30 of the committee's 54 members. Gifts since Jan. 1, 2025, in reports received through Dec. 9, 2026.

| Measure | Committee | All of the House |
| --- | ---: | ---: |
| Members | 54 | 432 |
| Members with such gifts | 30 (56%) | 143 (33%) |
| Total | $862,186.55 | $3,217,671.10 |
| Average per member | $15,966 | $7,448 |

The House column counts every sitting member of the House, this committee's own members included. The card rounds to the dollar.

## Members with such gifts

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Brett Guthrie | R-KY | $110,000 | $56,500 | $53,500 |
| 2 | Jay Obernolte | R-CA | $97,757.18 | $72,257.18 | $25,500 |
| 3 | Frank Pallone Jr. | D-NJ | $68,300 | $68,300 | $0 |
| 4 | Jennifer McClellan | D-VA | $54,500 | $54,500 | $0 |
| 5 | Jake Auchincloss | D-MA | $46,250 | $12,250 | $34,000 |
| 6 | Troy Carter | D-LA | $44,500 | $10,500 | $34,000 |
| 7 | Doris Matsui | D-CA | $43,000 | $27,000 | $16,000 |
| 8 | Kevin Mullin | D-CA | $39,000 | $39,000 | $0 |
| 9 | Darren Soto | D-FL | $38,500 | $38,500 | $0 |
| 10 | Lori Trahan | D-MA | $38,500 | $38,500 | $0 |
| 11 | Russell Fry | R-SC | $35,000 | $0 | $35,000 |
| 12 | Debbie Dingell | D-MI | $34,000 | $0 | $34,000 |
| 13 | Kim Schrier | D-WA | $34,000 | $34,000 | $0 |
| 14 | Greg Landsman | D-OH | $32,611.11 | $15,611.11 | $17,000 |
| 15 | Laurel Lee | R-FL | $29,000 | $12,000 | $17,000 |
| 16 | Kathy Castor | D-FL | $16,111.11 | $16,111.11 | $0 |
| 17 | Erin Houchin | R-IN | $15,300 | $0 | $15,300 |
| 18 | Yvette Clarke | D-NY | $14,000 | $14,000 | $0 |
| 19 | Diana DeGette | D-CO | $12,000 | $12,000 | $0 |
| 20 | Mariannette Miller-Meeks | R-IA | $11,000 | $11,000 | $0 |
| 21 | Richard Hudson | R-NC | $8,500 | $0 | $8,500 |
| 22 | Troy Balderson | R-OH | $8,500 | $0 | $8,500 |
| 23 | August Pfluger | R-TX | $5,000 | $0 | $5,000 |
| 24 | Lizzie Fletcher | D-TX | $5,000 | $5,000 | $0 |
| 25 | Paul Tonko | D-NY | $5,000 | $5,000 | $0 |
| 26 | Scott Peters | D-CA | $4,500 | $0 | $4,500 |
| 27 | Alexandria Ocasio-Cortez | D-NY | $3,500 | $3,500 | $0 |
| 28 | Dan Crenshaw | R-TX | $3,500 | $3,500 | $0 |
| 29 | Morgan Griffith | R-VA | $3,500 | $3,500 | $0 |
| 30 | Tom Kean Jr. | R-NJ | $1,857.15 | $0 | $1,857.15 |

No such gift was found in these reports for Bob Latta (R-OH), Buddy Carter (R-GA), Cliff Bentz (R-OR), Craig Goldman (R-TX), Diana Harshbarger (R-TN), Gabe Evans (R-CO), Gary Palmer (R-AL), Gus Bilirakis (R-FL), Jan Schakowsky (D-IL), John James (R-MI), John Joyce (R-PA), Julie Fedorchak (R-ND), Kat Cammack (R-FL), Marc Veasey (D-TX), Michael Rulli (R-OH), Nanette Barragán (D-CA), Neal Dunn (R-FL), Nick Langworthy (R-NY), Randy Weber (R-TX), Raul Ruiz (D-CA), Rick Allen (R-GA), Rob Menendez (D-NJ), Robin Kelly (D-IL) and Russ Fulcher (R-ID). That is not proof of none.

## What counts

- Personal gifts of people who list Anthropic as their employer, counting the filers' typing errors ANTRHOPIC and ANTRHOPIC PBC. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, as those committees reported them, with refunds taken off.
- Shares from joint fundraising committees as allocated, before shared costs. What a member keeps of one donor's share after costs is not known.
- No PAC, ad or lobbyist money. Gifts already on a lobbyist's own LD-203 report are left out.
- Members sit on several committees, so totals of different committees must not be added.

## Files

MEMBERS.tsv ranks the committee. AMOUNTS.tsv holds every sitting member of the House on the same basis. GIFT_LINES.tsv holds the 237 filing lines behind the committee's total, each with its filing number, line and address. They add to every member's figure. RECOUNT.tsv repeats the four measures.

- clerk: https://clerk.house.gov/xml/lists/MemberData.xml · MemberData publish-date December 3, 2026; committee-assignments of each member
- house_ranking: https://raw.githubusercontent.com/unitedstates/congress-legislators/c02ec2a4974f7c965b4cd2e3142fe384b000648f/committee-membership-current.json · title Ranking Member of the House committees, which the Clerk file does not mark
- gift_lines: https://docquery.fec.gov/dcdev/ · each line of GIFT_LINES.tsv names its own filing and line

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds the gift lines again, recounts both columns and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
