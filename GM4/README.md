# Henry Cuellar’s campaign reported $44,500 in gifts from people listed with Anthropic as their employer

![Henry Cuellar, $44,500: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$44,500** |
| To the campaign committee | $44,500 |

13 people gave all of it directly to his campaign between August 25 and October 26, 2026. ActBlue returned a second $3,500 from Steven Bills the same day. He is counted once. FEC filings.

Henry Cuellar sits in the House (D-TX). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2027019](https://docquery.fec.gov/dcdev/posted/2027019.fec), [2039497](https://docquery.fec.gov/dcdev/posted/2039497.fec), [2057415](https://docquery.fec.gov/dcdev/posted/2057415.fec), [2038132](https://docquery.fec.gov/dcdev/posted/2038132.fec). The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Henry Cuellar in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$44,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

13 people gave all of it directly to his campaign between August 25 and October 26, 2026.

ActBlue returned a second $3,500 from Steven Bills the same day. He is counted once.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $44,500.
- This category at the member’s own committees · $44,500.
- Direct to a campaign committee · $44,500.
    - Recipient C00371302 · $44,500 · gifts dated Aug. 25, 2026 through Oct. 26, 2026.
- Refund or amendment records cited for this category · V00016.
- Not counted (exclude) · allocation F00014 · The campaign lists one $3,500 receipt from Steven Bills for October 7. ActBlue lists two earmarks and one same-day return. One gift stands and is counted once. Do not subtract the return.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. ActBlue lists two $3,500 gifts from Steven Bills on October 7, 2026 and returned one the same day. The campaign lists one. It is counted once. ActBlue lists the same employer, Anthropic, for the twelve gifts that came through it. The campaign lists William Saunders without a conduit note.

Evidence · V00001, V00002, V00003, V00004, V00005, V00006, V00007, V00008, V00009, V00010, V00011, V00012, V00013, V00014, V00015, V00016

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
