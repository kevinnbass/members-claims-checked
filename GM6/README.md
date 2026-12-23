# A bill naming Public First Action as the advertiser charges $42,554 gross for cable TV time labeled AL CD-03, Mike Rogers’s district

![The card: A bill naming Public First Action as the advertiser charges $42,554 gross for cable TV time labeled AL CD-03, Mike Rogers’s district](CARD.png)

One Spectrum Reach bill, [520073855](https://publicfiles.fcc.gov/api/manager/download/8b2f76f3-400d-800a-670b-654fb68ec05d/3475a3ad-7b84-4ce3-a6df-2eebfac6f2f7.pdf), charges $42,554 gross for 993 cable TV spots that aired from Aug. 5 to Aug. 25, 2026. It names the advertiser as “ISS/Public First Action” (pages 3 and 5) and the client code as “AL CD-03” (pages 5 and 6). It is addressed to Ampersand and prints $31,468.68 due after $6,383.10 of agency discount and $4,702.22 of rep firm discount.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [the spots by network](RECOUNT.tsv), [every spot](SPOTS.tsv), [every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv) and [the gifts, kept apart](DATA.tsv).
- **The sources:** [the bill](https://publicfiles.fcc.gov/api/manager/download/8b2f76f3-400d-800a-670b-654fb68ec05d/3475a3ad-7b84-4ce3-a6df-2eebfac6f2f7.pdf) in the public files at the FCC. Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. Who paid, or that it was paid. What was said on the air, or for or against whom. A sum of the ads and the gifts: they are separate money and are never added.
- **Who made it:** scripts and AI models. Not checked by a person.

AL CD-03 is the client code as the bill prints it. It stands for Alabama’s 3rd Congressional District, which U.S. Rep. Mike Rogers (R000575) represents. The bill does not print his name.

## The spots

SPOTS.tsv lists every aired spot as the bill does on pages 11 to 34, with its network, date, time, program and charge. The 993 charges add up to the bill. The bill lists four cable zones: Piedmont (259 spots), Talladega (258 spots), Gadsden Comcast (241 spots) and Anniston Cable One (235 spots).

| Network code | Kind | Spots | Gross | Programs named most often |
| --- | --- | ---: | ---: | --- |
| FXNC | News, Fox News | 370 | $26,370 | FOX and Friends (Live); America's Newsroom (Live); America Reports (Live) |
| CNN | News, CNN | 244 | $6,919 | CNN News Central (Live); The Situation Room (Live); Erin Burnett OutFront (Live) |
| MNOW | News, MS NOW | 256 | $6,652 | Morning Joe (Live); Money, Power, Politics With; Deadline: White House (Live) |
| GOLF | Sports | 62 | $1,129 | PGA Tour Golf (Live) LPGA; PGA Tour Golf (Live); PGA Tour Champions Golf (Live) |
| BRVS | Sports | 25 | $855 | CT ATLB- MLB 5HR |
| TBSC | Sports | 8 | $230 | MLB Baseball (Live) MLB on; MLB on TBS: Leadoff (Live) |
| FS1 | Sports | 16 | $192 | ARCA Menards Series (Live); NASCAR Craftsman Truck Series |
| USA | Sports | 9 | $122 | NASCAR Cup Series (Live) USA; NASCAR Cup Series (Live) |
| TRU | Sports | 3 | $85 | MLB Baseball (Live) MLB on |

The bill says that its program titles are estimates. Every spot on the six channels marked Sports ran in golf, baseball or motor racing. For 60 spots the program title covers the charge column. There the rate of the same order line (pages 6 to 11) stands in, and SPOTS.tsv marks it.

AD_DETAIL.tsv holds all 15 rows behind this count. Only the bill carries money. RECOUNT.tsv repeats the table above.

## The sponsor’s own words

Public First Action wrote on July 17, 2026 that it would be “rolling out advertisements highlighting the strong records of 12 Republican members of Congress”. The first name on its list is “Rep. Mike Rogers, AL-03” ([release](https://publicfirstaction.us/news/public-first-action-launches-15-million-conservative-ai-consensus-project)). The release names no station, price or spot code. Its list, as saved, prints eleven names.

A [WRBL station form](https://publicfiles.fcc.gov/api/manager/download/1187cc65-7c8e-d79e-f877-db62aabab23b/a580d694-d011-4ce1-b1bf-5975d536a2b5.pdf) with the bill’s spot code, PFA26AL03TV01H, names Public First Action as the sponsor. It names no candidate.

## Left out

- [WLTZ](https://files.fcc.gov/download/8faca248-723d-4fb2-8c44-7cddf92a640e.pdf): WLTZ contract 4509062 for product AL-03, estimate 9239, one spot, August 5 to 11, 2026, $2,000. Order only, no invoice in the study set. Never added to the invoice and never described as aired.
- [WRBL](https://files.fcc.gov/download/ced8d71e-5d1f-48cc-8c13-cdfad873f1cb.pdf): WRBL order 5357734 for product AL-03, estimate 9239, one spot, August 5 to 18, 2026, $2,500. Order only, no invoice in the study set. Never added to the invoice and never described as aired.
- [WTVM](https://files.fcc.gov/download/81dce2fd-e76c-4d82-9c85-5f67b9f79136.pdf): WTVM contract 4507877 for product AL-03, estimate 9239, one spot, August 12 to 18, 2026, $1,200. Order only, no invoice in the study set. Never added to the invoice and never described as aired.

These are orders without a bill in the record set. They are not in the $42,554.

## What the records do not say

The dates are the first and last aired spots on the invoice. Both announcements preceded it. The cable invoice was issued by Spectrum Reach and billed to Ampersand. AL CD-03 is the client code on the invoice and Mike Rogers represents that district. The invoice does not print his name. A Public First Action release of July 17, 2026 lists him by name and district among 12 members its ads would highlight. The agency discount of $6,383.10 and the rep firm discount of $4,702.22 are inside the gross. Three Columbus, Georgia station orders for product AL-03, $5,700 in all, have no invoice in the study set and are left out. No direction, script or payment inferred. December 19 is the date of the study record set. The FCC documents have their own dates. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic said both donations were exclusively for public education and policy and could not be used to influence the election of any candidate for federal, state or local office. No donation is traced to any ad.

## Gifts, kept apart

This is separate money. It is not part of the amount above, and the lines are not added to each other.

- $45,000, donors listing Anthropic as employer. $35,000 to his campaign and $10,000 to American Security PAC, his leadership PAC.
- $6,500, AnthroPAC. $2,500 to his campaign and $4,000 to American Security PAC, his leadership PAC.
- $3,500, Anthropic’s lobbyist, to June 30, 2026. $3,500 to American Security PAC, his leadership PAC.

DATA.tsv gives each category with its dates and recipient committees. RECORDS.tsv and CITATIONS.tsv give each filing line.

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. WinRed lists the two $5,000 gifts to American Security PAC with the same employer, dated June 22 and 23, 2026. The committee dates both June 28.

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-07-07 to Mike Rogers for Congress (C00367862). The recipient listed the same amount dated 2026-06-23. These two reports support one amount. The recipient listed a second $2,500 receipt from AnthroPAC dated 2026-07-27. AnthroPAC lists one payment to this committee. The recipient listed a $2,500 refund to AnthroPAC dated 2026-07-23. It offsets one of the two receipts. AnthroPAC's reports show no refund received. Counted once. AnthroPAC listed a payment dated 2026-07-07 to AMERICAN SECURITY PAC (C00439521). The recipient listed the same amount dated 2026-06-23. These two reports support one amount. The recipient listed a second $4,000 receipt from AnthroPAC dated 2026-07-16. AnthroPAC lists one payment to this committee. The recipient listed a $4,000 refund to AnthroPAC dated 2026-08-14. It offsets one of the two receipts. AnthroPAC's reports show no refund received. Counted once.

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts. STONEY BURKE. The LD-203 dates the gift 2025-06-11. The committee dates its receipt 2025-07-21, 40 days apart. The match rests on donor, committee and amount. The LD-203 date sets the period. The campaign also lists $2,500 from Stoney Burke dated May 18, 2026. Burke's LD-203 for that half year does not list it. It is left out here.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

The [first announcement](https://www.anthropic.com/news/donate-public-first-action) is dated Feb. 12, 2026. The [second](https://www.anthropic.com/news/donation-public-first-action) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate.

## The original on the card

SOURCE_CROP.png is an unmarked crop of page 5 of the bill, PDF SHA256 a2bdd1cc64e826e6c454346748a1b20e68968f51da9860ae3f9683cd4c9114df. The rectangle runs from (35, 168.5) to (238, 217.5) in points from the upper left. The card underlines the advertiser, lays a tint behind the client code and changes no letter. With that PDF saved as original.pdf:

    pdftoppm -f 5 -l 5 -singlefile -r 1440 -x 700 -y 3370 -W 4060 -H 980 -png original.pdf SOURCE_CROP

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, adds up the spots and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops. To read the spots again from the saved bill (needs pdftotext):

    python3 -IB bill.py original.pdf ../SPOTS_again.tsv
