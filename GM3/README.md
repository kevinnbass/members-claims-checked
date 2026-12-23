# Bill Foster’s campaign and leadership PAC reported $53,000 in gifts from people listed with Anthropic as their employer

![Bill Foster, $53,000: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$53,000** |
| To the campaign committee | $28,000 |
| To the leadership PAC | $25,000 |

All of it was given directly: $28,000 to his campaign and $25,000 to Fostering Progress PAC. Another $3,500 from Peter Lofgren is marked for refund and stays out. FEC filings.

Bill Foster sits in the House (D-IL). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [1966195](https://docquery.fec.gov/dcdev/posted/1966195.fec), [1995834](https://docquery.fec.gov/dcdev/posted/1995834.fec), [2056307](https://docquery.fec.gov/dcdev/posted/2056307.fec), [1955187](https://docquery.fec.gov/dcdev/posted/1955187.fec), [2055914](https://docquery.fec.gov/dcdev/posted/2055914.fec), [1976505](https://docquery.fec.gov/dcdev/posted/1976505.fec), [1983765](https://docquery.fec.gov/dcdev/posted/1983765.fec), [1999114](https://docquery.fec.gov/dcdev/posted/1999114.fec) and 5 more. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Bill Foster in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$53,000 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

All of it was given directly: $28,000 to his campaign and $25,000 to Fostering Progress PAC.

Another $3,500 from Peter Lofgren is marked for refund and stays out.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $28,000.
- Leadership PACs (1) · $25,000.
- This category at the member’s own committees · $53,000.
- Direct to a campaign committee · $28,000.
    - Recipient C00435099 · $28,000 · gifts dated March 12, 2026 through Oct. 17, 2026.
- Direct to a leadership PAC · $25,000.
    - Recipient C00571943 · $25,000 · gifts dated Feb. 26, 2026 through Oct. 17, 2026.
- Refund or amendment records cited for this category · V00009.
- Not counted (exclude) · allocation F00009 · The campaign marked this gift for refund. Its reports through November 23, 2026 list no refund yet. Leave it out and do not subtract a later refund again.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00015 · No AnthroPAC contribution to the listed committees in the payment series for F000454. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00016 · No dated personal item in the study's named-lobbyist LD-203 table for F000454 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. Peter Lofgren gave $3,500 twice for the general election, on October 15 and October 20, 2026. The campaign marked the second for refund within 60 days. It is left out here. ActBlue lists the same employer, Anthropic, for the nine October gifts. On other members' gifts ActBlue listed Facebook for Adly Templeton. Foster's campaign lists Anthropic for that name.

Evidence · V00001, V00002, V00003, V00004, V00005, V00006, V00007, V00008, V00009, V00010, V00011, V00012, V00013, V00014

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00015, V00016, V00017, V00018, V00019, V00020, V00021, V00022, V00023

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00024

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
