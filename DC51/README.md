# Public First Action Inc. reported $104,964.75 of spending referring to Nikki Budzinski on one FEC line, disseminated March 9, 2026

![The card: Public First Action Inc. reported $104,964.75 of spending referring to Nikki Budzinski on one FEC line, disseminated March 9, 2026](CARD.png)

Public First Action Inc. reported $104,964.75 of spending referring to Nikki Budzinski on one FEC line, disseminated March 9, 2026.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [the counted lines](RECOUNT.tsv), [every row read, counted or not](AD_DETAIL.tsv), [the records](RECORDS.tsv), [where each stands in its file](CITATIONS.tsv).
- **The sources:** reports filed with the Federal Election Commission: [1952561](https://docquery.fec.gov/dcdev/posted/1952561.fec). Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. Whether the ad was for or against Nikki Budzinski, or what it said: the notice does not tell.
- **Who made it:** scripts and AI models. Not checked by a person.

Public First Action Inc. reported the disbursement on March 5, 2026, to Bryson Gillette, LLC, and the dissemination on March 9, 2026. Both dates fall after Anthropic’s first announcement (Feb. 12, 2026) and before the second (July 21, 2026).

Form 9 states no direction. The notice names Budzinski (H2IL13153, IL-13) and reports the cost; it does not say whether the ad supported or opposed her, and this entry reads no direction into it.

This card gives no share of the spender’s receipts.

## The counted lines

| Filing line | Purpose as filed | Payee | Disbursed | Disseminated | Amount |
| --- | --- | --- | --- | --- | ---: |
| [FEC 1952561, line 4 (F93.000001)](https://docquery.fec.gov/dcdev/posted/1952561.fec) | TV- Ad Budzinski Fight for Central IL | Bryson Gillette, LLC | 2026-03-05 | 2026-03-09 | $104,964.75 |

On the card the lines are grouped by their filed purpose:

| Part | Lines | Amount |
| --- | ---: | ---: |
| TV ad, disbursed March 5, 2026 | 1 | $104,964.75 |

Each line counts once. AD_DETAIL.tsv holds all 7 rows behind this entry; only the 1 counted rows carry money. RECOUNT.tsv repeats the count.


## What was left out, and the limits of these records

The F93 disbursement was March 5, 2026. The F94 ties it to Budzinski. The start and end refer to dissemination. The summary repeats the charge. Zero donations on the notice refers to that form alone. No tie to the price of a particular saved video. This is the filed notice in the study set through November 23, 2026. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic said both donations were exclusively for public education and policy and could not be used to influence the election of any candidate for federal, state or local office. No donation is traced to any ad.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

The [first announcement](https://www.anthropic.com/news/donate-public-first-action) is dated Feb. 12, 2026. The [second](https://www.anthropic.com/news/donation-public-first-action) is dated July 21, 2026, and says of both donations that they were exclusively for public education and policy and could not be used to influence the election of any candidate. No donation is traced to these ads.

## No original page on the card

No page image is shown. The FEC’s document site refused automated access on Dec. 21, 2026. SOURCES.tsv and RECORDS.tsv name the filing, line and address of each counted row.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the lines and compares every table, label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
