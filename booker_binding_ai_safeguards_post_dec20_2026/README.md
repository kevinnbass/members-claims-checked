# People who list Anthropic as their employer gave $48,000 to Cory A. Booker’s campaign

![Cory A. Booker, $48,000: Campaign gifts with Anthropic listed as the employer](CARD.png)

| On the card | Amount |
|---|---:|
| **Campaign gifts with Anthropic listed as the employer** | **$48,000** |
| Outside the joint fund | $5,000 |
| Campaign share of joint gifts | $43,000 |
| AnthroPAC by payment date · through Sept. 30, 2026 | $0 |
| Personal gifts reported by Anthropic lobbyists on LD-203 · through June 30, 2026 | $0 |

ActBlue alone itemized another $50. Delivery is unknown. The campaign figure excludes that earmark. Booker Victory Fund refunded a separate $3,500 gift.

The card answers [a post of Dec. 20, 2026](https://x.com/CoryBooker/status/2134725555639435553) by Cory A. Booker (Senate, D-NJ). Gifts are counted since Jan. 1, 2025, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2038754](https://docquery.fec.gov/dcdev/posted/2038754.fec), [1909062](https://docquery.fec.gov/dcdev/posted/1909062.fec), [1940071](https://docquery.fec.gov/dcdev/posted/1940071.fec), [1987363](https://docquery.fec.gov/dcdev/posted/1987363.fec), [2055641](https://docquery.fec.gov/dcdev/posted/2055641.fec), [2038131](https://docquery.fec.gov/dcdev/posted/2038131.fec), [2057345](https://docquery.fec.gov/dcdev/posted/2057345.fec), [1913278](https://docquery.fec.gov/dcdev/posted/1913278.fec) and 1 more. Also the lobbyists’ own reports of their gifts (LD-203) at lda.gov. Other pages that a line rests on are named beside it. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Cory A. Booker in person: a gift to a committee is none. Why anyone gave. A statement by Anthropic: the employer is the one listed in the filings, and the money is the givers’ own.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$48,000 · Campaign gifts with Anthropic listed as the employer

ActBlue alone itemized another $50. Delivery is unknown. The campaign figure excludes that earmark.

- The campaign itemized $48,000, including $5,000 outside the joint fund via ActBlue. The broader filing count of $48,050 includes a $50 earmark itemized only by the conduit, ActBlue. The payer_only_usd column records that earmark. The filings do not establish whether the campaign received the $50.
- Booker Victory Fund refunded a separate $3,500 gift. FEC file 2038754 shows the gift on line 261 and the refund on line 314. Both stay outside the campaign amount.
- People whose employer was listed as Anthropic · Gifts since Jan. 1, 2025 · Reports received through Dec. 9, 2026.
- Outside the joint fund, via ActBlue · $5,000.
- Joint share allocated to the campaign committee · $43,000.
- Campaign committee, including allocated shares · $48,000.
- This category at the member’s own committees · $48,000.
- Additional earmark itemized only by the conduit (payer_only_usd), delivery unknown · $50.
- AnthroPAC · Payments dated Jan. 1, 2025 through Sept. 30, 2026.
- Committee receipts counted on this basis · $0.
- Personal gifts reported by Anthropic lobbyists on LD-203 · Jan. 1, 2025 through June 30, 2026.
- Committee receipts counted on this basis · $0.

Campaign committees and leadership PACs file separately. A traced joint share is already included in the recipient amount. Allocations to parties, other recipients and unallocated joint proceeds stay outside it. A committee receipt establishes no personal payment or motive. The filings identify the individual contributors and their listed employers.

An LD-2 filing links a lobbyist to the client for a particular quarter. LD-203 lists personal contributions reported by that lobbyist. A zero describes the count under that reporting rule and date limit.

## Dated qualifications

### AnthroPAC payments · Jan. 1, 2025 through Sept. 30, 2026

No positive payment in the dated AnthroPAC series for this member. The same filter finds Cotton at row 99. Zero describes this series only.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0050

### Gifts classified by employer · Jan. 1, 2025 through Dec. 9, 2026

From January 1, 2025, in reports received through December 9, 2026. The measure uses individual gifts classified by the employer listed in filings. Recipient amounts include the traced shares once. A joint fund’s other allocations and unallocated shares stay outside the own-committee amounts. The campaign itemized $48,000, including $43,000 allocated through the joint fund and $5,000 apart from it. ActBlue alone itemized another $50, carried in payer_only_usd. That difference leaves delivery unresolved. Booker Victory Fund refunded a separate $3,500 gift, already excluded.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0120, P0121, EPN0082, EPN0083, EPN0084, EPN0085, EPN0086, EPN0087, EPN0088, EPN0089, EPN0090, EPN0091, EPN1325, EPN1326, ESM0057, ESM0058, ESM0059, ESM0060, ESM0061, ESM0062, ESM0063, ESM0064, ESM0065, ESM0066, ESM0067, ESM0640, ESM0641

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Count only personal LD-203 contributions by lobbyists named for Anthropic in the gift quarter. The zero applies only to the dated LD-203 series and the member’s own committees. The March 2025 records for the joint fund and the state party predate the firm’s effective date for this client. A state party gift is outside the committee measure in any case. For LD-2 evidence, ld2_quarter rows date the filing’s posting. The ld2_index rows date the linked committee receipts. Contributions have their own dates. The registration_boundary row gives the effective date for this client.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0098, L2SR016, L2SR017, L2SR018, L2SR019, L2SR020, L2SR021, L2SR022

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
