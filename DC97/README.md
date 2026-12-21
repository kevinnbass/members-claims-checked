# Brian Schatz · Senate · D-HI

## What the picture counts

$62,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

The campaign reports cover gifts through Sept. 30, 2026. The leadership PAC reports run through Nov. 23.

All gifts in the employer count went directly to the two committees.

FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $57,500.
- Leadership PACs (1) · $5,000.
- This category at the member’s own committees · $62,500.
- Direct to a campaign committee · $57,500.
    - Recipient C00540732 · $57,500 · gifts dated Aug. 28, 2025 through July 8, 2026.
- Direct to a leadership PAC · $5,000.
    - Recipient C00567693 · $5,000 · gifts dated Feb. 13, 2026.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- Campaign committees (1) · $3,500.
- This category at the member’s own committees · $3,500.
- Direct to a campaign committee · $3,500.
    - Recipient C00540732 · $3,500 · payments dated Aug. 6, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $1,500.
- This category at the member’s own committees · $1,500.
- Direct to a campaign committee · $1,500.
    - Recipient C00540732 · $1,500 · gifts dated March 10, 2026 through March 31, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The election filings for his campaign and leadership PAC end on different dates.

Evidence · V00216, V00217, V00218, V00219, V00220, V00221, V00222, V00223, V00224, V00225, V00226, V00227, V00228, V00229, V00230, V00231, V00232, V00233

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-08-06 to Schatz for Senate (C00540732). The recipient listed the same amount dated 2026-08-18. These two reports support one amount.

Evidence · V00234, V00235

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00236, V00237, V00238, V00239, V00240, V00241

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
