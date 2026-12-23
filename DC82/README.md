# Jennifer McClellan’s campaign and leadership PAC reported $54,500 in gifts from people listed with Anthropic as their employer

![Jennifer McClellan, $54,500: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$54,500** |
| To the campaign committee | $24,500 |
| To the leadership PAC | $30,000 |

These are direct gifts to McClellan’s campaign and leadership PAC. The count uses the employer each committee listed for its individual donors. FEC filings.

Jennifer McClellan sits in the House (D-VA). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2057393](https://docquery.fec.gov/dcdev/posted/2057393.fec), [2038425](https://docquery.fec.gov/dcdev/posted/2038425.fec), [2023766](https://docquery.fec.gov/dcdev/posted/2023766.fec), [1976505](https://docquery.fec.gov/dcdev/posted/1976505.fec), [1983765](https://docquery.fec.gov/dcdev/posted/1983765.fec), [1999114](https://docquery.fec.gov/dcdev/posted/1999114.fec), [2007147](https://docquery.fec.gov/dcdev/posted/2007147.fec), [2013792](https://docquery.fec.gov/dcdev/posted/2013792.fec) and 3 more. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Jennifer McClellan in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$54,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

These are direct gifts to McClellan’s campaign and leadership PAC.

The count uses the employer each committee listed for its individual donors.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $24,500.
- Leadership PACs (1) · $30,000.
- This category at the member’s own committees · $54,500.
- Direct to a campaign committee · $24,500.
    - Recipient C00829812 · $24,500 · gifts dated Aug. 4, 2026 through Oct. 1, 2026.
- Direct to a leadership PAC · $30,000.
    - Recipient C00893388 · $30,000 · gifts dated Aug. 27, 2026 through Sept. 30, 2026.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00137 · No AnthroPAC contribution to the listed committees in the payment series for M001227. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00138 · No dated personal item in the study's named-lobbyist LD-203 table for M001227 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. No joint allocations enter this employer figure.

Evidence · V00172, V00173, V00174, V00175, V00176, V00177, V00178, V00179, V00180, V00181, V00182, V00183, V00184

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00185, V00186, V00187, V00188, V00189, V00190, V00191, V00192, V00193

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00194

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
