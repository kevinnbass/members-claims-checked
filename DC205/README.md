# Darren Soto’s campaign and leadership PAC reported $38,500 in gifts from people listed with Anthropic as their employer

![Darren Soto, $38,500: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$38,500** |
| To the campaign committee | $23,500 |
| To the leadership PAC | $15,000 |
| Separate · People at OpenAI, Google DeepMind and Trajectory Labs, gifts to the campaign | $5,500 |
| Separate · Anthropic lobbyists’ gifts (LD-203) to the campaign · Personal gifts Jan. 1, 2025 to June 30, 2026 | $2,750 |

All of the $38,500 came in since August 2, 2026. The lobbyists’ gifts are from February and March 2026. The reports run through Nov. 23, 2026. All gifts in the employer count went directly to the two committees. FEC filings and LD-203 filings.

Darren Soto sits in the House (D-FL). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2025419](https://docquery.fec.gov/dcdev/posted/2025419.fec), [2056704](https://docquery.fec.gov/dcdev/posted/2056704.fec), [2032776](https://docquery.fec.gov/dcdev/posted/2032776.fec), [1994664](https://docquery.fec.gov/dcdev/posted/1994664.fec). Also the lobbyists’ own reports of their gifts (LD-203) at lda.gov. The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Darren Soto in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$38,500 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

All of it came in since August 2, 2026. The reports run through Nov. 23, 2026.

All gifts in the employer count went directly to the two committees.

FEC filings and LD-203 filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Campaign committees (1) · $23,500.
- Leadership PACs (1) · $15,000.
- This category at the member’s own committees · $38,500.
- Direct to a campaign committee · $23,500.
    - Recipient C00581074 · $23,500 · gifts dated Aug. 2, 2026 through Oct. 20, 2026.
- Direct to a leadership PAC · $15,000.
    - Recipient C00692590 · $15,000 · gifts dated Sept. 13, 2026 through Sept. 23, 2026.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- Campaign committees (1) · $2,750.
- This category at the member’s own committees · $2,750.
- Direct to a campaign committee · $2,750.
    - Recipient C00581074 · $2,750 · gifts dated Feb. 27, 2026 through March 9, 2026.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. No return to any of the eight people was found. The election filings of both committees end on November 23, 2026. A new joint fund, Coqui Victory Fund 2026 (C00956151), lists nobody with Anthropic as the employer; it received $35,000 through ActBlue without the givers’ names in its own reports, and those givers are not checked. AnthroPAC’s reports list no payment to either committee, and neither committee lists a receipt from it.

Evidence · V00001, V00002, V00003, V00004, V00005, V00006, V00007, V00008, V00009, V00010

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the lobbying filings are posting dates. Count the personal item once, using matched recipient lines. Lobbyists have other clients, too.

Evidence · V00011, V00012, V00013, V00014, V00015, V00016, V00017, V00018, V00019, V00020, V00021, V00022

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.

### People at other AI companies

- Individual gifts listing OpenAI, Google DeepMind or Trajectory Labs as employer, from Jan. 1, 2025, in the same reports: $5,500, all to the campaign committee. Trajectory Labs tests AI models. These gifts are in no other sum on the card. [Every one of them](OTHER_AI.tsv).
