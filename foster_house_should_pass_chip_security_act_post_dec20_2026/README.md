# People who list Anthropic as their employer gave $56,500 to Bill Foster’s campaign and leadership PAC

![Bill Foster, $56,500: Gifts from people whose employer was listed as Anthropic](CARD.png)

A newer card leaves out the $3,500 that the campaign marked for refund and shows $53,000. It stands [here](../GM3/README.md).

| On the card | Amount |
|---|---:|
| **Gifts from people whose employer was listed as Anthropic** | **$56,500** |
| Employee gifts to campaign | $31,500 |
| Employee gifts to leadership PAC | $25,000 |
| AnthroPAC by payment date · through Sept. 30, 2026 | $0 |
| Personal gifts reported by Anthropic lobbyists on LD-203 · through June 30, 2026 | $0 |

Includes $3,500 the campaign said it would refund. Reports received by Dec. 9 showed no refund for that gift. Excluding that gift would bring the employee figure to $53,000.

The card answers [a post of Dec. 20, 2026](https://x.com/RepBillFoster/status/2134673768257568975) by Bill Foster (House, D-IL). Gifts are counted since Jan. 1, 2025, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2056307](https://docquery.fec.gov/dcdev/posted/2056307.fec), [1955187](https://docquery.fec.gov/dcdev/posted/1955187.fec), [1966195](https://docquery.fec.gov/dcdev/posted/1966195.fec), [1995834](https://docquery.fec.gov/dcdev/posted/1995834.fec), [2032672](https://docquery.fec.gov/dcdev/posted/2032672.fec), [2042660](https://docquery.fec.gov/dcdev/posted/2042660.fec), [2055914](https://docquery.fec.gov/dcdev/posted/2055914.fec), [2052903](https://docquery.fec.gov/dcdev/posted/2052903.fec). Also the lobbyists’ own reports of their gifts (LD-203) at lda.gov. Other pages that a line rests on are named beside it. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Bill Foster in person: a gift to a committee is none. Why anyone gave. A statement by Anthropic: the employer is the one listed in the filings, and the money is the givers’ own.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$56,500 · Gifts from people whose employer was listed as Anthropic

Includes $3,500 the campaign said it would refund. Reports received by Dec. 9 showed no refund for that gift.

- The campaign said it would refund $3,500 within 60 days. Reports received by Dec. 9 showed no refund for that gift. The check ends Dec. 9, 2026. Excluding the gift would bring the figure to $53,000.
- Five gifts appeared on two 48-hour notices and again in the later campaign report. The dates differ. Each gift counts once.
- The September lobbyist receipt falls after the June 30, 2026 cutoff for personal gifts reported on LD-203.
- People whose employer was listed as Anthropic · Gifts since Jan. 1, 2025 · Reports received through Dec. 9, 2026.
- Direct to the campaign committee · $31,500.
- Direct to the leadership PAC · $25,000.
- Campaign committee, including allocated shares · $31,500.
- Leadership PAC, including allocated shares · $25,000.
- This category at the member’s own committees · $56,500.
- AnthroPAC · Payments dated Jan. 1, 2025 through Sept. 30, 2026.
- Committee receipts counted on this basis · $0.
- Personal gifts reported by Anthropic lobbyists on LD-203 · Jan. 1, 2025 through June 30, 2026.
- Committee receipts counted on this basis · $0.

Campaign committees and leadership PACs file separately. A traced joint share is already included in the recipient amount. Allocations to parties, other recipients and unallocated joint proceeds stay outside it. A committee receipt establishes no personal payment or motive. The filings identify the individual contributors and their listed employers.

An LD-2 filing links a lobbyist to the client for a particular quarter. LD-203 lists personal contributions reported by that lobbyist. A zero describes the count under that reporting rule and date limit.

## Dated qualifications

### AnthroPAC payments · Jan. 1, 2025 through Sept. 30, 2026

No positive payment in the dated AnthroPAC series for this member. The same filter finds Cotton at row 99. Zero describes this series only.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0049

### Gifts classified by employer · Jan. 1, 2025 through Dec. 9, 2026

From January 1, 2025, in reports received through December 9, 2026. The measure uses individual gifts classified by the employer listed in filings. Recipient amounts include the traced shares once. A joint fund’s other allocations and unallocated shares stay outside the own-committee amounts. The $56,500 includes $3,500 the campaign said it would refund within 60 days. Reports received by December 9 showed no refund for this gift. Without that item the figure is $53,000. Five gifts appeared on two 48-hour notices and again in the later campaign report. The dates differ. Each gift counts once.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0108, P0109, P0110, P0111, P0112, P0113, EPN0290, EPN0291, EPN0292, EPN0293, EPN0294, EPN0295, EPN0296, EPN0297, EPN0298, EPN0299, EPN1331, EPN1332, EPN1333, EPN1334

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Count only personal LD-203 contributions by lobbyists named for Anthropic in the gift quarter. The personal series ends June 30, 2026. The campaign reported a $500 gift dated September 16, after this cutoff. For LD-2 evidence, ld2_quarter rows date the filing’s posting. The ld2_index rows date the linked committee receipts. Contributions have their own dates.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0097, L2SR011, L2SR012, L2SR013, L2SR014, L2SR015

## How to repeat the count

1. Start in ACCOUNTING.tsv. Group by member, category and gift_key. Read the donor, recipient, treatment, tags and reason. Each allocation_id contributes signed_usd once. An adjustment reduces the original component. Rows marked excluded contribute zero, including when a filing shows a face amount.
2. Within each group follow gross_record_ids and record_ids into RECORDS.tsv, then use the same record_id in CITATIONS.tsv. The gross references can repeat across recipients. The recipient memos, amended reports and supporting notices document the count. Adding the amounts of the references would double count some gifts.
3. Sum the signed rows by bucket. For each recipient include direct gifts, allocated joint shares and separate allocations once. Add the campaign and leadership amounts to obtain own_usd. Add the five joint buckets separately to reconstruct joint_whole_usd. Reported amounts also include other, party, unallocated and payer-only amounts where applicable. Compare each component in RECOUNT.tsv with DATA.tsv. The difference is the recalculated amount less the supplied amount.
4. Read the public_url and public_locator in CITATIONS.tsv together. The saved_locator and saved_sha256 refer to the stored input identified in SOURCES.tsv. A saved search result or index may contain a filing. Its hash covers the stored object only. Where the source has no public link, follow the citation to the underlying record. QUALIFICATIONS.tsv gives the dated limits.

## Reproduce the image

INPUT.json holds this member’s evidence and drawing choices. CARD.json has the display strings. ARTWORK.json identifies each rendered text box. Run from this directory with Python, Pillow with RAQM and the enclosed Newsreader and Inter fonts. Choose an unused output directory. The command checks the tables, repeats the signed calculation and compares the image bytes before writing CARD.png and RECOUNT.tsv.

~~~sh
python3 -IB redraw.py --out NEW_DIRECTORY
~~~
