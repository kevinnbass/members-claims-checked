# Mike Rounds · Senate · R-SD

## What the picture counts

$161,600 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

Direct gifts were $61,600. Joint fundraisers allocated $100,000 more.

For $7,500 of those allocations, the filings leave more than one possible original gift.

$61,600 direct and $100,000 allocated before shared costs. Each donor’s share after costs is unknown. FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1), including allocated shares · $102,600.
- Leadership PACs (1), including allocated shares · $59,000.
- This category at the member’s own committees · $161,600.
- Direct to a campaign committee · $61,600.
    - Recipient C00532465 · $61,600 · gifts dated July 26, 2025 through June 1, 2026.
- Joint share allocated to a campaign committee, before shared expenses · $17,500.
    - Recipient C00532465 · $17,500 · gifts dated Aug. 3, 2026 through Sept. 11, 2026.
- Separate campaign allocation, already in the reported total · $23,500.
    - Recipient C00532465 · $23,500 · gifts dated July 13, 2026 through Sept. 2, 2026.
- Joint share allocated to a leadership PAC, before shared expenses · $24,000.
    - Recipient C00571976 · $24,000 · gifts dated Aug. 3, 2026 through Sept. 11, 2026.
- Separate leadership allocation, already in the reported total · $35,000.
    - Recipient C00571976 · $35,000 · gifts dated July 13, 2026 through Sept. 2, 2026.
- Not counted (exclude) · allocation F00314 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00315 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00316 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00317 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00318 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00319 · Parent of one or more memo allocations. Already represented at the donor level.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- Campaign committees (1) · $1,500.
- This category at the member’s own committees · $1,500.
- Direct to a campaign committee · $1,500.
    - Recipient C00532465 · $1,500 · payments dated July 7, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $4,500.
- This category at the member’s own committees · $4,500.
- Direct to a campaign committee · $4,500.
    - Recipient C00532465 · $4,500 · gifts dated May 19, 2026 through June 30, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

Each donor’s allocation is counted once, before shared fundraising costs. The campaign and leadership amounts already include their shares. Amounts allocated to parties or other recipients and unallocated proceeds are outside the member’s figure. The records do not show how much of each donor’s gift the committees kept.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. For $7,500 of the recorded allocations, multiple joint contributions could be the source. Use the filed allocations once. The Rounds Victory Committee allocated $41,500 and One Team Senate Majority allocated $58,500.

Evidence · V00409, V00410, V00411, V00412, V00413, V00414, V00415, V00416, V00417, V00418, V00419, V00420, V00421, V00422, V00423, V00424, V00425, V00426, V00427, V00428, V00429, V00430, V00431, V00432, V00433, V00434, V00435, V00436, V00437, V00438, V00439, V00440, V00441, V00442, V00443, V00444, V00445, V00446, V00447, V00448, V00449, V00450, V00451, V00452, V00453, V00454, V00455, V00456, V00457, V00458, V00459, V00460, V00461, V00462, V00463, V00464, V00465, V00466, V00467, V00468, V00469, V00470

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date. AnthroPAC listed a payment dated 2026-07-07 to ROUNDS FOR SENATE (C00532465). The recipient listed a later receipt of the same amount dated 2026-07-22. These two reports support one amount. The recipient first listed a $1,500 receipt from AnthroPAC dated 2026-06-23. The recipient then listed minus $1,500 dated 2026-07-09, stopping that check. Treat the later receipt as the replacement for this comparison. Count it with the payment once. Counted once.

Evidence · V00471, V00472, V00473, V00474

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00475, V00476, V00477, V00478, V00479, V00480, V00481, V00482, V00483

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
