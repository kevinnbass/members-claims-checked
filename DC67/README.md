# Maggie Hassan · Senate · D-NH

## What the picture counts

$64,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

All the gifts counted here went directly to her campaign or leadership PAC.

The campaign reports run through Sept. 30, 2026. The leadership PAC reports run through Nov. 23.

FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $59,500.
- Leadership PACs (1) · $5,000.
- This category at the member’s own committees · $64,500.
- Direct to a campaign committee · $59,500.
    - Recipient C00588772 · $59,500 · gifts dated June 7, 2025 through Sept. 17, 2026.
- Direct to a leadership PAC · $5,000.
    - Recipient C00629311 · $5,000 · gifts dated Feb. 17, 2026.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00231 · No AnthroPAC contribution to the listed committees in the payment series for H001076. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $4,000.
- Leadership PACs (1) · $2,000.
- This category at the member’s own committees · $6,000.
- Direct to a campaign committee · $4,000.
    - Recipient C00588772 · $4,000 · gifts dated Jan. 30, 2026 through Feb. 6, 2026.
- Direct to a leadership PAC · $2,000.
    - Recipient C00629311 · $2,000 · gifts dated June 1, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

A registration or quarterly report names the lobbyist for the client in the gift quarter. LD-203 lists personal contributions reported by that lobbyist.

Avenue Solutions’ [registration](https://lda.gov/api/v1/filings/c252e4d1-6aa3-42e5-b21d-b4e6caf9c393/) took effect January 1, 2026 and was posted January 20. Its [first-quarter report](https://lda.gov/api/v1/filings/c6733db4-0079-4046-9e73-2755bb4f4879/) was posted April 20. Across all three activities it names only Amy Tejral and Jordan LaCrosse.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. No joint allocation enters this employer count.

Evidence · V00298, V00299, V00300, V00301, V00302, V00303, V00304, V00305, V00306, V00307, V00308, V00309, V00310, V00311, V00312, V00313, V00314, V00315

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00316, V00317, V00318, V00319, V00320, V00321, V00322, V00323, V00324

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. Registration and quarterly report dates are posting dates. Avenue Solutions named Tracy Spicer for Anthropic on its LD-1 registration effective January 1, 2026. Its first-quarter LD-2 report omits her. The registration qualifies under the study rule. Count the personal item once, using matched recipient lines for the own amounts. TRACY SPICER reported a single $2,000 item. The recipient listed $1,500 and $500. Count the item once.

Evidence · V00325, V00326, V00327, V00328, V00329, V00330, V00331, V00332, V00333, V00334

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
