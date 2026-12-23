# Patty Murray’s campaign and leadership PAC reported $49,500 in gifts from people listed with Anthropic as their employer

![Patty Murray, $49,500: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$49,500** |
| To the campaign committee | $44,500 |
| To the leadership PAC | $5,000 |
| Separate · AnthroPAC payments to the campaign · Payments dated Jan. 1, 2025 to Nov. 23, 2026 | $3,500 |

The campaign listed Anthropic for Todor Markov’s $2,500. ActBlue listed OpenAI. Without it the total is $47,000. The campaign reports here end Sept. 30, 2026. The leadership PAC reports end Nov. 23. FEC filings.

Patty Murray sits in the Senate (D-WA). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [1941892](https://docquery.fec.gov/dcdev/posted/1941892.fec), [2024646](https://docquery.fec.gov/dcdev/posted/2024646.fec), [1953818](https://docquery.fec.gov/dcdev/posted/1953818.fec), [1953256](https://docquery.fec.gov/dcdev/posted/1953256.fec), [1999114](https://docquery.fec.gov/dcdev/posted/1999114.fec). The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Patty Murray in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$49,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

The campaign listed Anthropic for Todor Markov’s $2,500. ActBlue listed OpenAI. Without it the total is $47,000.

The campaign reports here end Sept. 30, 2026. The leadership PAC reports end Nov. 23.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $44,500.
- Leadership PACs (1) · $5,000.
- This category at the member’s own committees · $49,500.
- Direct to a campaign committee · $44,500.
    - Recipient C00257642 · $44,500 · gifts dated Dec. 12, 2025 through Aug. 10, 2026.
- Direct to a leadership PAC · $5,000.
    - Recipient C00365270 · $5,000 · gifts dated Feb. 13, 2026.
- Not counted (exclude) · allocation F00207 · Count the campaign filing once. Omitting Markov’s disputed contribution leaves $47,000.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- Campaign committees (1) · $3,500.
- This category at the member’s own committees · $3,500.
- Direct to a campaign committee · $3,500.
    - Recipient C00257642 · $3,500 · payments dated June 29, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00211 · No dated personal item in the study's named-lobbyist LD-203 table for M001111 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The campaign reports in this count end September 30, 2026. The leadership PAC reports end November 23. ActBlue lists OpenAI for the $2,500 Markov gift. The employer field comes from the campaign or leadership PAC, even where a conduit differs.

Evidence · V00303, V00304, V00305, V00306, V00307, V00308, V00309, V00310, V00311, V00312, V00313, V00314, V00315, V00316, V00317

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-06-29 to People for Patty Murray (C00257642). The payer lists P2026. The recipient listed the same amount dated 2026-07-13. These two reports support one amount. The campaign lists P2028. The amounts agree after the following offset, but the election codes differ. The recipient listed a second $3,500 receipt from AnthroPAC dated 2026-07-13. The second receipt and the refund carry G2028. AnthroPAC lists one payment. The recipient listed a $3,500 refund to AnthroPAC dated 2026-07-14. It offsets the second receipt. AnthroPAC's reports show no refund received. Counted once.

Evidence · V00318, V00319, V00320, V00321

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00322

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
