# Jobs and Democracy PAC reported $599,445 of spending against Gabe Evans on two FEC lines, disseminated Oct. 21, 2026

![The card: Jobs and Democracy PAC reported $599,445 of spending against Gabe Evans on two FEC lines, disseminated Oct. 21, 2026](CARD.png)

Jobs and Democracy PAC reported $599,445 of spending against Gabe Evans on two FEC lines, disseminated Oct. 21, 2026.

73.24% of the PAC’s reported receipts came from Public First Action: $15,398,985.04 of $21,025,723.37 (all receipts, Jan. 1–Nov. 23, 2026). Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [the counted lines](RECOUNT.tsv), [every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv).
- **The sources:** reports filed with the Federal Election Commission: [2056692](https://docquery.fec.gov/dcdev/posted/2056692.fec). The share rests on the reports named below. Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. What the ads said: the filings give only their purpose, and support or oppose is the spender’s own code. Which dollars paid for any of them: the share of the receipts is that of the whole period, money that came after these ads included.
- **Who made it:** scripts and AI models. Not checked by a person.

The PAC reported both disbursements to Bryson Gillette, LLC on Oct. 20, 2026 and dissemination on Oct. 21, 2026. Both dates fall after Anthropic’s two announcements (Feb. 12 and July 21, 2026).

The PAC coded both lines O (oppose) for Gabe Evans (H4CO08034, CO-08 general). AGAINST on the card is that code.

## The counted lines

| Filing line | Purpose as filed | Payee | Disbursed | Disseminated | Amount |
| --- | --- | --- | --- | --- | ---: |
| [FEC 2056692, line 30 (SE.4634)](https://docquery.fec.gov/dcdev/posted/2056692.fec) | Digital Ad Buy | Bryson Gillette, LLC | 2026-10-20 | 2026-10-21 | $581,445 |
| [FEC 2056692, line 31 (SE.4637)](https://docquery.fec.gov/dcdev/posted/2056692.fec) | Ad Production | Bryson Gillette, LLC | 2026-10-20 | 2026-10-21 | $18,000 |

On the card the lines are grouped by their filed purpose:

| Part | Lines | Amount |
| --- | ---: | ---: |
| Digital ad buy | 1 | $581,445 |
| Ad production | 1 | $18,000 |

Each line counts once. AD_DETAIL.tsv holds all 59 rows behind this entry; only the 2 counted rows carry money. RECOUNT.tsv repeats the count.

## The receipts share on the card

Jobs and Democracy PAC reported total receipts of $21,025,723.37 from Jan. 1, 2026 to Nov. 23, 2026, on the summary pages of its five reports for that period (FEC filings 2020738, 2027566, 2056692, 2056808, 2056821). Public First Action is listed for $15,398,985.04 of them: 73.24%. The total is the summary line of total receipts, offsets included. Public First PAC is a separate committee, not Public First Action; its $4,239,000 to the PAC is in the total and not in the Public First Action figure.

The bar on the card draws these two figures to scale. The share describes the PAC’s money over the whole period, including receipts after these ads. It does not say which dollars paid for any ad. The record row (V00078 in AD_DETAIL.tsv) carries the study window start of Jan. 1, 2025. The PAC’s reports in the window begin with the period from Jan. 1, 2026, which is the period stated here.

## What was left out, and the limits of these records

The PAC reported paying Bryson Gillette, LLC $581,445 for the digital ad buy and $18,000 for production, both on October 20, 2026. October 21 is dissemination. The 24-hour notice adds nothing. None of this spending counts as support for Evans. The receipt period ends November 23, 2026. The study used the filing index through December 9, 2026. Public First Action accounted for $15,398,985.04 of $21,025,723.37 (73.24%) of Jobs and Democracy PAC’s total reported receipts, January 1 through November 23, 2026. This denominator includes offsets. Public First PAC is a separate entity. Its $4,239,000.00 is in total receipts and outside the Public First Action numerator. The full-period share includes later receipts. No share of a particular buy is established. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic said both donations were exclusively for public education and policy and could not be used to influence the election of any candidate for federal, state or local office. No donation is traced to any ad.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

The [first announcement](https://www.anthropic.com/news/donate-public-first-action) is dated Feb. 12, 2026. The [second](https://www.anthropic.com/news/donation-public-first-action) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate. No donation is traced to these ads.

## No original page on the card

No page image is shown. The FEC’s document site refused automated access on Dec. 21, 2026. SOURCES.tsv and RECORDS.tsv name the filing, line and address of each counted row.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the lines and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
