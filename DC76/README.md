# Mike Lawler · House · R-NY

## What the picture counts

$51,357.14 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

Lawler Victory Fund allocated $49,500 and Strongest America JFC allocated $1,857.14.

These are allocations to his committees before joint fundraising expenses.

$0 direct and $51,357.14 allocated before shared costs. Each donor’s share after costs is unknown. FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1), including allocated shares · $22,857.14.
- Leadership PACs (1), including allocated shares · $28,500.
- This category at the member’s own committees · $51,357.14.
- Joint share allocated to a campaign committee, before shared expenses · $21,000.
    - Recipient C00815415 · $21,000 · gifts dated July 6, 2026 through Oct. 23, 2026.
- Separate campaign allocation, already in the reported total · $1,857.14.
    - Recipient C00815415 · $1,857.14 · gifts dated May 4, 2026.
- Joint share allocated to a leadership PAC, before shared expenses · $28,500.
    - Recipient C00817338 · $28,500 · gifts dated July 6, 2026 through Oct. 23, 2026.
- Joint share allocated to party committees, outside the member’s committees · $9,000.
    - Recipient C00075820 · $9,000 · gifts dated July 6, 2026 through Oct. 23, 2026.
- All reported in this category, inside and outside the member’s committees · $60,357.14.
- Not counted (exclude) · allocation F00081 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00082 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00083 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00084 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00085 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00086 · Parent of one or more memo allocations. Already represented at the donor level.
- Not counted (exclude) · allocation F00087 · Parent of one or more memo allocations. Already represented at the donor level.

### AnthroPAC payments

- AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00088 · No AnthroPAC contribution to the listed committees in the payment series for L000599. A positive control is the Lieu payment at 2031402 line 118.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $4,000.
- This category at the member’s own committees · $4,000.
- Direct to a campaign committee · $4,000.
    - Recipient C00815415 · $4,000 · gifts dated Dec. 31, 2025 through June 30, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

Each donor’s allocation is counted once, before shared fundraising costs. The campaign and leadership amounts already include their shares. Amounts allocated to parties or other recipients and unallocated proceeds are outside the member’s figure. The records do not show how much of each donor’s gift the committees kept.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. The other $9,000 of the Lawler Victory Fund split went to the party. The Strongest America allocation is part of a larger gift. No claim about the balance.

Evidence · V00092, V00093, V00094, V00095, V00096, V00097, V00098, V00099, V00100, V00101, V00102, V00103, V00104, V00105, V00106, V00107, V00108, V00109, V00110, V00111, V00112, V00113, V00114, V00115, V00116, V00117, V00118, V00119, V00120, V00121, V00122

### AnthroPAC payments · Payment dates Jan. 1, 2025 through Nov. 23, 2026

Payment dates through November 23, 2026. The receipt may have a different date.

Evidence · V00123, V00124, V00125, V00126, V00127, V00128, V00129, V00130, V00131

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00132, V00133, V00134, V00135, V00136, V00137, V00138, V00139, V00140, V00141, V00142, V00143, V00144, V00145, V00146, V00147, V00148, V00149

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
