# Ro Khanna’s campaign reported $52,250 in gifts from people listed with Anthropic as their employer

![Ro Khanna, $52,250: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$52,250** |
| To the campaign committee | $52,250 |

The campaign reattributed $7,000 to Kate Jensen and listed Anthropic as her employer. The total includes that amount and deducts a $3,500 refund to Abdul Jandali. FEC filings.

Ro Khanna sits in the House (D-CA). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [1886959](https://docquery.fec.gov/dcdev/posted/1886959.fec), [1901934](https://docquery.fec.gov/dcdev/posted/1901934.fec), [1920491](https://docquery.fec.gov/dcdev/posted/1920491.fec), [2025567](https://docquery.fec.gov/dcdev/posted/2025567.fec), [2055012](https://docquery.fec.gov/dcdev/posted/2055012.fec), [1909062](https://docquery.fec.gov/dcdev/posted/1909062.fec), [1976505](https://docquery.fec.gov/dcdev/posted/1976505.fec), [1983765](https://docquery.fec.gov/dcdev/posted/1983765.fec) and 6 more. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Ro Khanna in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$52,250 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

The campaign reattributed $7,000 to Kate Jensen and listed Anthropic as her employer.

The total includes that amount and deducts a $3,500 refund to Abdul Jandali.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $52,250.
- This category at the member’s own committees · $52,250.
- Direct to a campaign committee · $52,250.
    - Recipient C00503185 · $52,250 · gifts dated March 5, 2025 through Oct. 16, 2026.
- Adjustment F00118 (offset) · −$3,500 · bucket direct_campaign at recipient C00503185 · records dated Oct. 16, 2026 · counted once, inside the bucket line above. Offset the same donor’s positive item at that committee once. Never add this face amount.
- Refund or amendment records cited for this category · V00154.
- Not counted (exclude) · allocation F00119 · The original giver and transfer out list a different employer. Count only the two resulting Kate Jensen lines in this series.
- Not counted (exclude) · allocation F00120 · Recipient employer is Google DeepMind on these lines.
- Not counted (exclude) · allocation F00121 · No corresponding receipt with the qualifying employer in the campaign’s itemized records. Do not add the conduit figure.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00122 · No AnthroPAC contribution to the listed committees in the payment series for K000389. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00123 · No dated personal item in the study's named-lobbyist LD-203 table for K000389 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The campaign reattributed $7,000 to Kate Jensen in May 2025. Count those two $3,500 entries once. Subtract the October 2026 Jandali refund of $3,500 once. The earlier receipt and its promise of a correction are distinct from the refund. The campaign lists Google DeepMind for David Orr. A separate $50 ActBlue earmark lacks a matching itemized recipient line.

Evidence · V00136, V00137, V00138, V00139, V00140, V00141, V00142, V00143, V00144, V00145, V00146, V00147, V00148, V00149, V00150, V00151, V00152, V00153, V00154, V00155, V00156, V00157, V00158, V00159, V00160, V00161

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00162, V00163, V00164, V00165, V00166, V00167, V00168, V00169, V00170

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00171

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
