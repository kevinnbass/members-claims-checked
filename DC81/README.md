# Five TV invoices labeled Public First Action bill $240,640 gross for TV time labeled TX-01, Moran’s seat

![The card: Five TV invoices labeled Public First Action bill $240,640 gross for TV time labeled TX-01, Moran’s seat](CARD.png)

Five TV invoices under Public First Action labels bill $240,640 gross for flights from July 11 to July 24, 2026. Five invoices print TX-01 in the product field ($240,640).

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [the invoices](RECOUNT.tsv), [every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv) and [the gifts, kept apart](DATA.tsv).
- **The sources:** the stations’ public files at the FCC. Every invoice is linked in the table below, the station form on the card is [here](https://files.fcc.gov/download/fcb92f2c-b43d-47e5-b970-506bb702cbd5.pdf). Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. Who paid, or that it was paid. What was said on the air, or for or against whom. A sum of the ads and the gifts: they are separate money and are never added.
- **Who made it:** scripts and AI models. Not checked by a person.

TX-01 is the district as the invoices print it. The heading refers to U.S. Rep. Nathaniel Moran of Texas (M001224), who holds that seat. Three station forms with the same estimate and ad code answer “Name(s) of every candidate referred to” with his name.

## The invoices

| Station | Gross billed | Advertiser as printed | Product as printed | Flight | Invoice |
| --- | ---: | --- | --- | --- | --- |
| KLTV and KTRE | $123,420 | Public First Action | TX-01 | July 11 to July 24 | [PQ4483530-1](https://files.fcc.gov/download/1c2694e6-0347-4b6f-8589-cf8432acf77f.pdf), p. 10 |
| KSLA | $43,930 | Public First Action | TX-01 | July 11 to July 24 | [4483657-1](https://files.fcc.gov/download/492797d3-b5e0-4d35-8cd8-ef373b938e80.pdf), p. 7 |
| KTAL | $38,900 | POL/Public First Action PAC | TX-01 | July 11 to July 24 | [5337436-1](https://files.fcc.gov/download/84d2515b-e6e3-474f-bc18-9c0470e18d21.pdf), p. 10 |
| KETK | $33,150 | POL/Public First Action PAC | TX-01 | July 11 to July 24 | [5337411-1](https://files.fcc.gov/download/ee57f6bf-7ee0-4c79-beb2-fe2be67de203.pdf), p. 7 |
| KMSS | $1,240 | POL/Public First Action PAC | TX-01 | July 12 to July 19 | [5337426-1](https://files.fcc.gov/download/e5b2e2c2-6e86-44d2-a42c-a94fcf723a89.pdf), p. 1 |

Each invoice counts once. AD_DETAIL.tsv holds all 57 rows behind this count: 30 identity, 10 control, 9 exclusion, 5 invoice, 2 announcement and 1 restriction. Only the 5 invoice rows carry money. Orders, contracts, agreements, deposits, copies, commissions and net amounts are listed there with zero. RECOUNT.tsv repeats the count.

## What the records do not say

The dates identify the flight. The July 21 announcement came during it. The station forms link the code to a named candidate. The invoices print the district. A duplicate copy adds nothing. No direction, script or payment inferred. The invoices show Total Video Placements as agency or bill-to. The station labels do not establish the legal payer. A station label ending in PAC does not establish a link to the separate Public First PAC. No direction or beneficiary is inferred. December 19 is the date of the study record set. The FCC documents have their own dates. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic said both donations were exclusively for public education and policy and could not be used to influence the election of any candidate for federal, state or local office. No donation is traced to any ad.

## Gifts, kept apart

This is separate money. It is not part of the amount above, and the lines are not added to each other.

- $60,500 from donors listing Anthropic as employer, of which $29,500 came as shares allocated by joint fundraising committees before shared costs.
- $2,500 from AnthroPAC.
- $1,500 from Anthropic’s lobbyists, personal gifts through June 30, 2026.

DATA.tsv gives each category with its dates and recipient committees. RECORDS.tsv and CITATIONS.tsv give each filing line. What a joint fundraising committee kept back for costs is not known for a single donor.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

The [first announcement](https://www.anthropic.com/news/donate-public-first-action) is dated Feb. 12, 2026. The [second](https://www.anthropic.com/news/donation-public-first-action) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate.

## The original on the card

SOURCE_CROP.png is an unmarked crop of page 1 of [KETK station form for this ad](https://files.fcc.gov/download/fcb92f2c-b43d-47e5-b970-506bb702cbd5.pdf), PDF SHA256 28e41d195a67c7f1b723f332f37ebae1170dd51d18a2bfa3a249cfd1a664b61c. The rectangle runs from (38, 598) to (292, 618) in points from the upper left. The card lays a tint behind the printed words and changes no letter. With that PDF saved as original.pdf:

    pdftoppm -f 1 -l 1 -singlefile -r 1440 -x 760 -y 11960 -W 5080 -H 400 -png original.pdf SOURCE_CROP

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the invoices and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
