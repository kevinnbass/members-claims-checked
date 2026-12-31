# 47 members of Congress have $40,000 or more from people who list Anthropic as their employer

![The card of December 30, 2026: 47 members of Congress have $40,000 or more from people who list Anthropic as their employer](CARD_2026-12-30.png)

**Corrected on December 30, 2026:** it is 47 members, with Brian Mast ($54,000) and Don Beyer ($45,000). The page said 45, because on 20 gift lines in 12 reports, of Mike Lee's leadership PAC and of 10 members of the House, employer and job stand in each other's columns, and the count had looked for Anthropic in the employer column only. With these lines 206 members have a gift from people who list Anthropic, $5,584,271.10 in all. The page said 202 and $5,512,771.10. The picture above has the numbers of December 30; [the picture as posted on December 21, 2026](#the-card-as-posted-on-december-21-2026) stands further down.

No other company has more than 18. (The other companies are counted by the employer column alone. On 32 gift lines of theirs employer and job are swapped as well, see [LIMITS.md](LIMITS.md): with those lines Apollo would have 19.) Gifts since Jan. 1, 2025, to the campaign committees and leadership PACs of the 532 sitting members, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the companies](COMPANIES.tsv), [the 47 members](MEMBERS_45.tsv), [the 62 people who gave](GIVERS_45.tsv), [every filing line of the seven employers on the card](LINES_TOP_COMPANIES.tsv), [the same count at nine levels](THRESHOLDS.tsv), [the count made again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission, in [its folder of filings](https://docquery.fec.gov/dcdev/). Every line names its own filing, and [REPORTS.tsv](REPORTS.tsv) lists every report read.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** why anyone gave. That the company gave: the gifts are the people's own. The same order at small sums: at $1,000 a lobbying firm's people reach more members. How much a member keeps of a joint fund's shares after its costs. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| Employer the givers list | Members at $40,000 or more | Members with any gift | All gifts |
| --- | ---: | ---: | ---: |
| Anthropic | 47 | 206 | $5,584,271.10 |
| Blackstone | 18 | 197 | $3,398,701.80 |
| Apollo | 18 | 134 | $2,684,495.27 |
| KKR | 15 | 92 | $1,689,319.53 |
| Jane Street | 12 | 161 | $2,564,743.43 |
| Google (Alphabet) | 11 | 208 | $1,820,689.73 |
| Marquis, all firms of the name | 10 | 100 | $1,268,296.05 |
| University of California | 7 | 198 | $1,354,394.94 |
| Microsoft | 6 | 191 | $1,542,066.17 |
| Capital Group | 6 | 101 | $1,140,024.22 |
| BGR Group | 5 | 293 | $2,150,057.11 |
| Andreessen Horowitz | 5 | 138 | $1,874,364.75 |
| Coinbase | 5 | 145 | $1,565,373.56 |
| Kirkland & Ellis | 4 | 176 | $1,720,209.02 |
| AT&T | 4 | 135 | $505,704.19 |
| Harvard | 3 | 126 | $722,436.69 |
| Ares | 3 | 80 | $691,230.43 |
| Stanford | 3 | 122 | $544,046.30 |
| Cornerstone Government Affairs | 2 | 254 | $1,449,932.44 |
| Miller Strategies | 2 | 92 | $857,600 |
| Comcast | 2 | 136 | $776,706.64 |
| Goldman Sachs | 2 | 101 | $712,009.44 |
| Apple | 2 | 143 | $499,121.23 |
| Brownstein | 1 | 211 | $1,284,452.46 |
| Palantir | 1 | 98 | $944,675.49 |
| JPMorgan Chase | 1 | 157 | $821,214.68 |
| Elliott | 1 | 91 | $667,789.92 |
| Amazon | 1 | 189 | $631,714.29 |
| Akin | 0 | 282 | $1,160,582.02 |
| Meta | 0 | 142 | $499,291.56 |
| OpenAI | 0 | 74 | $289,869.48 |
| SpaceX, Tesla, X and xAI | 0 | 82 | $286,333.82 |
| Nvidia | 0 | 82 | $256,542.81 |
| Citadel | 0 | 57 | $225,422.12 |

## The 47 members

24 senators and 23 members of the House. 30 Democrats and 17 Republicans. Together $3,179,244.90.

| | Member | | Total | Given directly | Allocated by joint fundraisers |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | Mike Rounds | R-SD | $161,600 | $61,600 | $100,000 |
| 2 | Ashley Moody | R-FL | $113,000 | $5,000 | $108,000 |
| 3 | Brett Guthrie | R-KY | $110,000 | $56,500 | $53,500 |
| 4 | Dan Sullivan | R-AK | $110,000 | $21,000 | $89,000 |
| 5 | Pete Ricketts | R-NE | $101,500 | $500 | $101,000 |
| 6 | Richard Blumenthal | D-CT | $100,000 | $36,000 | $64,000 |
| 7 | Jay Obernolte | R-CA | $97,757.18 | $72,257.18 | $25,500 |
| 8 | Mark Warner | D-VA | $96,000 | $61,000 | $35,000 |
| 9 | Dave McCormick | R-PA | $91,000 | $0 | $91,000 |
| 10 | John Hickenlooper | D-CO | $91,000 | $31,000 | $60,000 |
| 11 | Jon Ossoff | D-GA | $86,500 | $5,500 | $81,000 |
| 12 | Chris Van Hollen | D-MD | $84,000 | $0 | $84,000 |
| 13 | Tom Cotton | R-AR | $81,500 | $38,500 | $43,000 |
| 14 | Adam Schiff | D-CA | $80,500 | $44,500 | $36,000 |
| 15 | Ted Lieu | D-CA | $77,000 | $47,000 | $30,000 |
| 16 | Ben Ray Luján | D-NM | $76,000 | $76,000 | $0 |
| 17 | Frank Pallone Jr. | D-NJ | $68,300 | $68,300 | $0 |
| 18 | Shelley Moore Capito | R-WV | $67,500 | $54,000 | $13,500 |
| 19 | Adam Smith | D-WA | $65,000 | $65,000 | $0 |
| 20 | Maggie Hassan | D-NH | $64,500 | $64,500 | $0 |
| 21 | Chris Pappas | D-NH | $64,400 | $50,400 | $14,000 |
| 22 | Brian Schatz | D-HI | $62,500 | $62,500 | $0 |
| 23 | Nathaniel Moran | R-TX | $60,500 | $31,000 | $29,500 |
| 24 | Deb Fischer | R-NE | $60,000 | $0 | $60,000 |
| 25 | Ted Budd | R-NC | $55,500 | $0 | $55,500 |
| 26 | Kirsten Gillibrand | D-NY | $55,000 | $7,000 | $48,000 |
| 27 | Jennifer McClellan | D-VA | $54,500 | $54,500 | $0 |
| 28 | Brian Mast | R-FL | $54,000 | $40,000 | $14,000 |
| 29 | Bill Foster | D-IL | $53,000 | $53,000 | $0 |
| 30 | Gregory Meeks | D-NY | $53,000 | $28,000 | $25,000 |
| 31 | Ro Khanna | D-CA | $52,250 | $52,250 | $0 |
| 32 | Jack Reed | D-RI | $52,000 | $52,000 | $0 |
| 33 | Mike Lawler | R-NY | $51,357.14 | $0 | $51,357.14 |
| 34 | Tom Emmer | R-MN | $50,330.58 | $0 | $50,330.58 |
| 35 | Patty Murray | D-WA | $49,500 | $49,500 | $0 |
| 36 | Cory Booker | D-NJ | $48,000 | $5,000 | $43,000 |
| 37 | Jake Auchincloss | D-MA | $46,250 | $12,250 | $34,000 |
| 38 | Don Beyer | D-VA | $45,000 | $45,000 | $0 |
| 39 | Mike Rogers | R-AL | $45,000 | $45,000 | $0 |
| 40 | Henry Cuellar | D-TX | $44,500 | $44,500 | $0 |
| 41 | Jill Tokuda | D-HI | $44,500 | $44,500 | $0 |
| 42 | Troy Carter | D-LA | $44,500 | $10,500 | $34,000 |
| 43 | Sam Liccardo | D-CA | $43,500 | $19,000 | $24,500 |
| 44 | Doris Matsui | D-CA | $43,000 | $27,000 | $16,000 |
| 45 | Katherine Clark | D-MA | $42,500 | $14,000 | $28,500 |
| 46 | Roger Wicker | R-MS | $42,000 | $37,000 | $5,000 |
| 47 | Raphael Warnock | D-GA | $40,000 | $40,000 | $0 |

## Who gave it

62 people gave all of it. Ten of them gave $1,583,344.26, 50%. GIVERS_45.tsv names each of them with the 74 spellings on the filings. Spellings were joined where the ZIP code and the job agree or only a hyphen or space differs. Anthropic had approximately 5,300 employees on Sept. 30, 2026, by its prospectus.

## The card as posted on December 21, 2026

![The card as posted on December 21, 2026: 45 members of Congress have $40,000 or more from people who list Anthropic as their employer](CARD.png)

## What counts

- Personal gifts of people, by the employer the giver listed on the recipient's report. They are not gifts of the company, and the filings do not show why anyone gave.
- Gifts to the member's own campaign committees and leadership PACs, with refunds taken off. Gifts a committee says it will refund are left out.
- Shares from joint fundraising committees as allocated, before shared costs, by the date of the donor's gift. Gifts made in 2023 and 2024 are out, also where a joint fund passed them on in 2025.
- One set of name rules for every company. Misspellings and subsidiaries are counted with their company: Athene with Apollo, Global Atlantic with KKR, YouTube, Waymo, DeepMind and Verily with Google, LinkedIn and GitHub with Microsoft. NAME_RULES.tsv lists every spelling. Without the subsidiaries the counts of the first six are the same.
- On 20 gift lines of people at Anthropic, $75,000, employer and job stand in each other's columns: three in FEC report 2050797 of Mike Lee's leadership PAC, and 17 in reports of House members: Brian Mast (2043226), Don Beyer (1994264), Jared Moskowitz (2024027, 2055661), Vince Fong (1994385, with a refund of $3,500), Vicente Gonzalez (2057576), Emilia Sykes (2055440), Shomari Figures (2057540), Nellie Pou (2057513), Madeleine Dean (2038641) and Greg Stanton (1952424). The tables here show the employer as the employer.
- Retired, self-employed and unnamed employers are left out. LEFT_OUT.tsv lists those entries.
- No PAC or ad money. Two $500 gifts of Jared Powell, a registered lobbyist who lists Anthropic, stay in the count by employer, for Brett Guthrie and Jay Obernolte. The table of the 47 leaves them out.

## How it was tested

- Two programs, written apart, counted the raw reports. They name the same members for each of the first six companies.
- No company hides behind its spellings. WORD_TEST.tsv throws together every employer that shares a word, and every employer that shares two words side by side. Apart from general words such as GROUP or CAPITAL PARTNERS, no other word reaches more than 12 members, and no other pair more than 11.
- EVERY_EMPLOYER_5000.tsv holds every employer as filed with every member who has $5,000 or more from its people.

## Files

LINES_TOP_COMPANIES.tsv holds 9,983 filing lines: every gift counted for Anthropic, Blackstone, Apollo, KKR, Jane Street and Google, and the 732 for Nvidia, each with filing number, line and address. They add to the counts. MEMBERS_OTHER_COMPANIES.tsv names the members at $40,000 for the other five. THRESHOLDS.tsv repeats the count at nine levels. REPORTS.tsv lists the 11,460 reports read. MEMBERS_45.tsv and COMPANIES.tsv hold the tables above.

- reports: https://docquery.fec.gov/dcdev/ · each line names its own filing
- house: https://clerk.house.gov/xml/lists/MemberData.xml · published Dec. 3, 2026
- senate: https://www.senate.gov/general/contact_information/senators_cfm.xml · read Dec. 21, 2026
- employees: https://www.sec.gov/Archives/edgar/data/2130357/000162828026074944/anthropicpbc-424b4.htm · prospectus of Nov. 19, 2026

RECOUNT.tsv holds the count of the seven employers on the card as corrected on December 30, 2026, made from LINES_TOP_COMPANIES.tsv by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds up every gift line again, compares each table and the tables above with it, and compares every label and picture byte before it writes. It draws two pictures: CARD_2026-12-30.png from the tables as they are, and CARD.png as posted on December 21, 2026, by leaving out the 21 lines added since (20 gifts and a refund), which INPUT.json names. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
