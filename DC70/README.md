# A station affidavit in the FCC’s files lists gross charges of $51,100 for 194 spots labeled Gets It- Hamadeh

![The card: A station affidavit in the FCC’s files lists gross charges of $51,100 for 194 spots labeled Gets It- Hamadeh](CARD.png)

An FCC affidavit of performance lists gross charges of $51,100 for 194 spots labeled Gets It- Hamadeh, aired from Aug. 6 to Aug. 25, 2026.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [every spot](RECOUNT.tsv), [every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv).
- **The sources:** [the affidavit](https://files.fcc.gov/download/e995c583-c9b6-496f-b1c7-b26ee17fd963.pdf) in the public files at the FCC. Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. Who paid, or that it was paid. What was said on the air, or for or against whom.
- **Who made it:** scripts and AI models. Not checked by a person.

The affidavit logs air dates from Aug. 6 to Aug. 25, 2026, after Anthropic’s two announcements (Feb. 12 and July 21, 2026). It lists a gross charge for each of the 194 spots under the client PUBLIC FIRST ACTION - AZ, spot label PFA26AZ08TV01H Gets It- Hamadeh, North Phoenix, system 6692, contract 1245412, estimate 9223.

These are gross charges on the affidavit. It names no payee and shows no payment, script or direction. None of these is inferred here, and no station, vendor or payer is named beyond what the page prints.

## The counted lines

| Network | Spots | Gross charges |
| --- | ---: | ---: |
| FXNC | 102 | $42,590 |
| CNN | 46 | $4,892 |
| MNOW | 46 | $3,618 |

Every spot is one row of RECOUNT.tsv, with its air date and its page of the [affidavit](https://files.fcc.gov/download/e995c583-c9b6-496f-b1c7-b26ee17fd963.pdf).

Each line counts once. AD_DETAIL.tsv holds all 208 rows behind this entry; only the 194 counted rows carry money. RECOUNT.tsv repeats the count.


## What was left out, and the limits of these records

Dates are the logged air dates. Charges carry no direction. The zone is North Phoenix. No station, payee, payment, script or agency commission inferred. Exclude the separate $2,300 in KPNX and KSAZ invoices, $4,600 of orders and all platform figures. The client field gives the printed name only. December 19 is the date of the study record set. The FCC documents have their own dates. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic said both donations were exclusively for public education and policy and could not be used to influence the election of any candidate for federal, state or local office. No donation is traced to any ad.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

The [first announcement](https://www.anthropic.com/news/donate-public-first-action) is dated Feb. 12, 2026. The [second](https://www.anthropic.com/news/donation-public-first-action) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate. No donation is traced to these ads.

## The original on the card

SOURCE_CROP.png is an unmarked crop of page 1 of the [FCC affidavit](https://files.fcc.gov/download/e995c583-c9b6-496f-b1c7-b26ee17fd963.pdf), PDF SHA256 e7c8af83b029f39a6a973b19b7d7026719f53bc882d71ae20df8401617ac5283. The rectangle runs from (311.5, 133.4) to (437.5, 150.8) in points from the upper left. The card lays a tint behind the printed spot label and changes no letter. With that PDF saved as original.pdf:

    pdftoppm -f 1 -l 1 -singlefile -r 1440 -x 6230 -y 2668 -W 2520 -H 348 -png original.pdf SOURCE_CROP

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the lines and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
