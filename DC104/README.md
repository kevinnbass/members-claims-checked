# Six Indiana TV orders labeled IN-Banks come to $251,485 gross, all naming Public First Action as the advertiser

![The card: Six Indiana TV orders labeled IN-Banks come to $251,485 gross, all naming Public First Action as the advertiser](CARD.png)

Six Indiana TV orders carried the label IN-Banks. The latest gross amounts totaled $251,485, including agency commissions. The scheduled dates span Sept. 30 to Oct. 27, 2026. The only matching invoice in these files was for $9,450 at WFFT. That order is already in the total.

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21. Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.

- **The tables behind the card:** [the six orders and the one invoice](RECOUNT.tsv), [every record read, counted or not](TV_RECORDS.tsv).
- **The sources:** the stations’ public files at the FCC. Every order is linked in the table below. Anthropic’s announcements of [Feb. 12](https://www.anthropic.com/news/donate-public-first-action) and [July 21, 2026](https://www.anthropic.com/news/donation-public-first-action). [SOURCES.tsv](SOURCES.tsv) has the hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. That the orders were aired or paid: an order can change or be cancelled, and one matching invoice was found, for $9,450. Who is the legal payer. What the ads said, or a position on Banks.
- **Who made it:** scripts and AI models. Not checked by a person.

## What the station files say

Public First Action appears in all six advertiser fields. The label groups the orders. It does not establish a common legal payer, a position on Jim Banks or what the ads said. The name in the heading refers to U.S. Senator Jim Banks of Indiana (B001299). The link to him is the printed label alone. The records do not show that Banks asked for these orders or received money from them. An order can change or be cancelled.

| Printed station | Gross ordered | Advertiser as printed | Product as printed | FCC order |
| --- | ---: | --- | --- | --- |
| WTHR | $79,550 | ISS/ Public First Action | IN-Banks WTHR | [3343036](https://files.fcc.gov/download/273bf8ee-861b-4371-8e8d-27462ff1274f.pdf) |
| WXIN | $74,100 | POL/Public First Action PAC | IN-Banks Indianapolis WXIN | [5419853](https://files.fcc.gov/download/bb8ca7f7-cec6-490f-be07-31fe915370e3.pdf) |
| WPTA | $37,700 | Public First Action | IN-Banks WPTA | [4577465](https://files.fcc.gov/download/7b66908f-8777-4654-b0d3-80ad0c5df4b9.pdf) |
| WTTV | $30,685 | POL/Public First Action PAC | IN-Banks Indianapolis WTTV | [5419864](https://files.fcc.gov/download/1ef5cc29-e41c-4f2b-8959-d199f4eed7f6.pdf) |
| EPTA | $20,000 | Public First Action | IN-Banks EPTA | [4577446](https://files.fcc.gov/download/f3ed4ad2-c908-42ee-b443-50e24a4700de.pdf) |
| WFFT | $9,450 | Public First Action | IN-Banks WFFT | [4577504](https://files.fcc.gov/download/a1c6d83b-9727-47e1-9be5-b27a11005b74.pdf) |

The orders share estimate 9723 and overlapping flight dates. The WTHR agency field reads “Total Video Placements / POL”. The other five read “Total Video Placements”. The Capitol Hill Access index places the WXIN and WTTV orders under Public First Action and WTHR under ISS Public First Action. The advertiser variants do not establish that a committee called Public First PAC placed any of the orders.

## Count each order once

The eleven station documents contain six latest orders, three earlier versions, a parallel filing and a matching invoice. PF1 refers to the dated TV records in the linked study tables. Sum ordered_counted_usd in TV_RECORDS.tsv. Read invoiced_counted_usd separately. RECOUNT.tsv lists the six orders and one invoice on separate measures. Gross amounts include the agency commission. Blank fields stand for unavailable or inapplicable information.

- WXIN’s [earlier order](https://files.fcc.gov/download/59c28f5f-803d-47ab-8bb3-3e4d9a444caa.pdf) listed $74,725 for 42 spots. The [version printed Oct. 30](https://files.fcc.gov/download/bb8ca7f7-cec6-490f-be07-31fe915370e3.pdf) credited one $625 spot and lists $74,100 for 41. Its printed original date belongs to the replacement.
- The three WTHR versions carry the same $79,550. The product coding changed. The Oct. 21 revision counts once.
- EPTA is printed on order 4577446 in the WPTA file. WPTA order 4577465 is a different contract.
- WTTV and WTTK have different PDF files for one contract, 5419864, with identical order text and alternate order 25020667. The amount counts once.
- Other Indiana orders labeled IN-04 with estimate 9227 are outside this count.

## The one matching invoice

The [WFFT invoice](https://files.fcc.gov/download/fce3f7f3-f6a3-4c19-8aba-0adef930fd08.pdf) is 4577504-1 for [order 4577504](https://files.fcc.gov/download/a1c6d83b-9727-47e1-9be5-b27a11005b74.pdf). The alternate order is WOC15911370. The scheduled WFFT flight was Oct. 7–27. The invoice period was Sept. 28–Oct. 25. Its date was Oct. 25 and its index date was Oct. 27. The invoice shows $9,450 gross, $1,417.50 agency commission and $8,032.50 net due. The remaining five orders total $242,035 gross. The absence of matching invoices for those five in the files checked through Dec. 19 does not establish what eventually happened.

The invoice lists three spot times on Oct. 11 and 25, including an Oct. 25 replacement for Oct. 18. The reported balance was $0.00 on Oct. 27. These entries alone do not identify a payment or establish the content of any ad. The total above measures ordered time.

## Funding context

Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.

Anthropic said in July that both donations were restricted to public education and policy and could not be used to influence the election of any candidate. Neither announcement traces a donation to these orders.

The [Feb. 12 announcement](https://www.anthropic.com/news/donate-public-first-action) gives the first amount. The [July 21 announcement](https://www.anthropic.com/news/donation-public-first-action) gives the second and states the restriction on both. The dates refer to the announcements.

## Check the records and redraw

TV_RECORDS.tsv includes the FCC document identifiers, PDF hashes, public links, dates and page locators. SOURCES.tsv identifies the order files, the Dec. 19 index, the dated study tables and the two announcements. PDF line references use the pdftotext layout option. The underlying records keep order, revision, printing, filing, schedule and invoice dates separate.

SOURCE_CROP.png comes from page 1 of the WFFT order. Coordinates are points from the upper left of the 612 by 792 point page. The source rectangle runs from (82, 68) to (230, 158). The left view ends below Estimate. The outlined area is enlarged on the right and the printed IN-Banks label at (171, 116) to (205, 126) is underlined. The marks preserve the printed ink.

The WFFT PDF SHA256 is 16d8487f088d0f163648c0e34c59c29520da1dfe0372c99e8cb59e3297855a89. With that PDF saved locally as order.pdf, the source crop can be reproduced in a new directory using Poppler.

    pdftoppm -f 1 -l 1 -singlefile -r 1440 -x 1640 -y 1360 -W 2960 -H 1800 -png order.pdf SOURCE_CROP

The included crop and fonts suffice to redraw the figure offline. Python 3 and Pillow with RAQM, variable font and WOFF2 support are required. From this entry use a fresh output directory outside it.

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the two measures and compares the labels, geometry, tables and picture bytes before writing. Different font or rendering libraries may produce different pixels and stop the comparison.
