# Ben Ray Luján · Senate · D-NM

## What the picture counts

$76,000 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

The campaign flagged $5,000 for refund or reattribution. Leaving it out gives $71,000.

That $5,000 includes $3,500 from Adly Templeton. The campaign listed Anthropic and ActBlue listed Facebook.

FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $42,000.
- Leadership PACs (1) · $34,000.
- This category at the member’s own committees · $76,000.
- Direct to a campaign committee · $42,000.
    - Recipient C00443689 · $42,000 · gifts dated Aug. 27, 2026 through Oct. 23, 2026.
- Direct to a leadership PAC · $34,000.
    - Recipient C00517235 · $34,000 · gifts dated Aug. 27, 2026 through Sept. 30, 2026.
- Adjustment F00176 (add) · $3,500 · bucket direct_campaign at recipient C00443689 · records dated Oct. 21, 2026 · counted once, inside the bucket line above. Count once under the employer shown in the recipient committee’s report.
- Adjustment F00177 (add) · $1,500 · bucket direct_campaign at recipient C00443689 · records dated Oct. 21, 2026 · counted once, inside the bucket line above. Count once under the employer shown in the recipient committee’s report.
- Not counted (exclude) · allocation F00187 · Count the campaign report once. The ActBlue record is a conflicting employer label for that gift.
- Not counted (exclude) · allocation F00188 · The $3,500 earmark covers both receipts. Only the $1,500 line carries the refund or reattribution notation.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- Campaign committees (1) · $3,500.
- This category at the member’s own committees · $3,500.
- Direct to a campaign committee · $3,500.
    - Recipient C00443689 · $3,500 · payments dated Sept. 25, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $3,500.
- This category at the member’s own committees · $3,500.
- Direct to a campaign committee · $3,500.
    - Recipient C00443689 · $3,500 · gifts dated March 4, 2025 through March 30, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The October 21 receipts of $3,500 from Adly Templeton and $1,500 from Daniel Ziegler carry a note about a refund or reattribution in the following period. The later outcome is unresolved. Holding both out leaves $71,000. ActBlue lists Facebook for the October Templeton gift. The two other Templeton receipts total $7,500. Omitting all three Templeton entries leaves $65,000. The campaign reports end November 23, 2026. The outcome of the flagged entries was not available at the cutoff.

Evidence · V00270, V00271, V00272, V00273, V00274, V00275, V00276, V00277, V00278, V00279, V00280, V00281, V00282, V00283, V00284, V00285, V00286, V00287, V00288, V00289, V00290, V00291

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-09-25 to People for Ben (C00443689). The recipient listed the same amount dated 2026-10-27. These two reports support one amount.

Evidence · V00292, V00293

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts. AMY TEJRAL. The LD-203 dates the gift 2026-02-23. The committee dates its receipt 2026-05-14, 80 days apart. The match rests on donor, committee and amount. The LD-203 date sets the period.

Evidence · V00294, V00295, V00296, V00297, V00298, V00299, V00300, V00301, V00302

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
