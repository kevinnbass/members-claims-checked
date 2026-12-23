# Jack Reed’s campaign and leadership PAC reported $52,000 in gifts from people listed with Anthropic as their employer

![Jack Reed, $52,000: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$52,000** |
| To the campaign committee | $47,000 |
| To the leadership PAC | $5,000 |
| Separate · AnthroPAC payments to the campaign · Payments dated Jan. 1, 2025 to Nov. 23, 2026 | $3,500 |

The campaign listed Elizabeth Edwards-Appell as not employed. ActBlue listed Anthropic. The count excludes her $6,500 gift. The other gifts were made directly to his committees. FEC filings.

Jack Reed sits in the Senate (D-RI). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2005024](https://docquery.fec.gov/dcdev/posted/2005024.fec), [1954800](https://docquery.fec.gov/dcdev/posted/1954800.fec), [2034264](https://docquery.fec.gov/dcdev/posted/2034264.fec), [2031402](https://docquery.fec.gov/dcdev/posted/2031402.fec), [2037713](https://docquery.fec.gov/dcdev/posted/2037713.fec). The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Jack Reed in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$52,000 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

The campaign listed Elizabeth Edwards-Appell as not employed. ActBlue listed Anthropic.

The count excludes her $6,500 gift. The other gifts were made directly to his committees.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $47,000.
- Leadership PACs (1) · $5,000.
- This category at the member’s own committees · $52,000.
- Direct to a campaign committee · $47,000.
    - Recipient C00238907 · $47,000 · gifts dated May 21, 2026 through June 22, 2026.
- Direct to a leadership PAC · $5,000.
    - Recipient C00403592 · $5,000 · gifts dated Feb. 17, 2026.
- Not counted (exclude) · allocation F00016 · The two campaign entries and the ActBlue earmark are excluded. The recipient did not name Anthropic.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- Campaign committees (1) · $3,500.
- This category at the member’s own committees · $3,500.
- Direct to a campaign committee · $3,500.
    - Recipient C00238907 · $3,500 · payments dated Sept. 25, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00018 · No dated personal item in the study's named-lobbyist LD-203 table for R000122 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The campaign listed Not Employed for Elizabeth Edwards-Appell’s $6,500 on June 16, 2026. ActBlue listed Anthropic. The total excludes this gift. Two June 16 entries split the excluded gift between the primary and general elections.

Evidence · V00001, V00002, V00003, V00004, V00005, V00006, V00007, V00008, V00009, V00010, V00011, V00012, V00013, V00014, V00015, V00016, V00017, V00018

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-09-25 to The Reed Committee (C00238907). The recipient listed the same amount dated 2026-10-05. These two reports support one amount.

Evidence · V00019, V00020

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00021

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
