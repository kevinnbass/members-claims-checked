# People who list Anthropic as their employer gave $43,500 to Sam T. Liccardo’s campaign and leadership PAC

![Sam T. Liccardo, $43,500: Gifts from people whose employer was listed as Anthropic](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts from people whose employer was listed as Anthropic** | **$43,500** |
| Employee gifts to campaign | $24,500 |
| Employee gifts to leadership PAC | $19,000 |

Gifts to the campaign and Innovation for Good PAC, net of a $500 refund. Joint allocations account for $24,500 of the total. The $500 refund reduced one $9,000 gift to $8,500.

The card answers [a post of Dec. 20, 2026](https://x.com/sliccardo/status/2134711030466912669) by Sam T. Liccardo (House, D-CA). Gifts are counted since Jan. 1, 2025, in reports received through Dec. 9, 2026.

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2024494](https://docquery.fec.gov/dcdev/posted/2024494.fec), [1978536](https://docquery.fec.gov/dcdev/posted/1978536.fec), [1995433](https://docquery.fec.gov/dcdev/posted/1995433.fec), [2008060](https://docquery.fec.gov/dcdev/posted/2008060.fec), [2024472](https://docquery.fec.gov/dcdev/posted/2024472.fec), [2032116](https://docquery.fec.gov/dcdev/posted/2032116.fec). The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Sam T. Liccardo in person: a gift to a committee is none. Why anyone gave. A statement by Anthropic: the employer is the one listed in the filings, and the money is the givers’ own.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$43,500 · Gifts from people whose employer was listed as Anthropic

Gifts to the campaign and Innovation for Good PAC, net of a $500 refund.

- The fund allocated $10,500 to the campaign and $14,000 to the leadership PAC. Those are the donor allocations. Cash transfers have their own amounts.
- For the $9,000 gift, the $3,500 and $5,000 allocations stand in full. The $500 remainder and the $500 refund offset each other in joint_pending. No pending gift or open balance was reported.
- People whose employer was listed as Anthropic · Gifts since Jan. 1, 2025 · Reports received through Dec. 9, 2026.
- Direct to the campaign committee · $14,000.
- Direct to the leadership PAC · $5,000.
- Joint share allocated to the campaign committee · $10,500.
- Joint share allocated to the leadership PAC · $14,000.
- Campaign committee, including allocated shares · $24,500.
- Leadership PAC, including allocated shares · $19,000.
- This category at the member’s own committees · $43,500.

Campaign committees and leadership PACs file separately. A traced joint share is already included in the recipient amount. Allocations to parties, other recipients and unallocated joint proceeds stay outside it. A committee receipt establishes no personal payment or motive. The filings identify the individual contributors and their listed employers.

## Dated qualifications

### Gifts classified by employer · Jan. 1, 2025 through Dec. 9, 2026

From January 1, 2025, in reports received through December 9, 2026. The measure uses individual gifts classified by the employer listed in filings. Recipient amounts include the traced shares once. A joint fund’s other allocations and unallocated shares stay outside the own-committee amounts. The $43,500 counts employee gifts alone. Joint allocations of $10,500 for the campaign and $14,000 for Innovation for Good PAC are included. They differ from the fund’s cash transfers. A $500 refund reduced a $9,000 joint gift to $8,500. The paired joint_pending amounts measure the computed residual and refund. No balance remains.

Evidence in RECORDS.tsv and CITATIONS.tsv · P0118, P0119, EPN0593, EPN0594, EPN0595, EPN0596, EPN0597, EPN0598, EPN0599, EPN0600, ESM0329, ESM0330, ESM0331, ESM0332, ESM0333, ESM0334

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
