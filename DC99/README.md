# Jill Tokuda’s campaign and leadership PAC reported $44,500 in gifts from people listed with Anthropic as their employer

![Jill Tokuda, $44,500: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$44,500** |
| To the campaign committee | $24,500 |
| To the leadership PAC | $20,000 |

These gifts went directly to Tokuda’s campaign and leadership PAC. The count uses the employers reported by those two committees. FEC filings.

Jill Tokuda sits in the House (D-HI). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [1921186](https://docquery.fec.gov/dcdev/posted/1921186.fec), [1941319](https://docquery.fec.gov/dcdev/posted/1941319.fec), [2022548](https://docquery.fec.gov/dcdev/posted/2022548.fec), [1955128](https://docquery.fec.gov/dcdev/posted/1955128.fec), [2032145](https://docquery.fec.gov/dcdev/posted/2032145.fec), [1976505](https://docquery.fec.gov/dcdev/posted/1976505.fec), [1983765](https://docquery.fec.gov/dcdev/posted/1983765.fec), [1999114](https://docquery.fec.gov/dcdev/posted/1999114.fec) and 5 more. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Jill Tokuda in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$44,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

These gifts went directly to Tokuda’s campaign and leadership PAC.

The count uses the employers reported by those two committees.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $24,500.
- Leadership PACs (1) · $20,000.
- This category at the member’s own committees · $44,500.
- Direct to a campaign committee · $24,500.
    - Recipient C00813758 · $24,500 · gifts dated Aug. 28, 2025 through Sept. 16, 2026.
- Direct to a leadership PAC · $20,000.
    - Recipient C00903476 · $20,000 · gifts dated Feb. 7, 2026 through Sept. 16, 2026.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00150 · No AnthroPAC contribution to the listed committees in the payment series for T000487. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00151 · No dated personal item in the study's named-lobbyist LD-203 table for T000487 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. No joint allocations enter this employer figure.

Evidence · V00195, V00196, V00197, V00198, V00199, V00200, V00201, V00202, V00203, V00204, V00205

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00206, V00207, V00208, V00209, V00210, V00211, V00212, V00213, V00214

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00215

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
