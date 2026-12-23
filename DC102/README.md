# Raphael Warnock’s leadership PAC reported $40,000 in gifts from people listed with Anthropic as their employer

![Raphael Warnock, $40,000: Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026](CARD.png)

| On the card | Amount |
|---|---:|
| **Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026** | **$40,000** |
| To the leadership PAC | $40,000 |

REV UP PAC listed Anthropic on eight $5,000 gifts. It listed OpenAI for Markov and Stripe for Maxwell. ActBlue listed Anthropic for both names. The two Maxwell records have different addresses. Both names are excluded. FEC filings.

Raphael Warnock sits in the Senate (D-GA). Every card on a member of Congress, by name, is on [the front page](../README.md#members-a-to-z).

- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), [where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv).
- **The sources:** reports filed with the Federal Election Commission: filings [2038118](https://docquery.fec.gov/dcdev/posted/2038118.fec), [2058894](https://docquery.fec.gov/dcdev/posted/2058894.fec), [2038132](https://docquery.fec.gov/dcdev/posted/2038132.fec). The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.
- **What it does not show:** a payment to Raphael Warnock in person: a gift to a committee is none. Why anyone gave. A gift of the company or a statement by it: the employer is the one listed in the filings, and those gifts are reported as personal ones.
- **Who made it:** scripts and AI models. Not checked by a person.

The full account of the count follows.

## What the picture counts

$40,000 · Gifts listing Anthropic as the employer · Since Jan. 1, 2025 · reports received through Dec. 9, 2026

REV UP PAC listed Anthropic on eight $5,000 gifts. It listed OpenAI for Markov and Stripe for Maxwell.

ActBlue listed Anthropic for both names. The two Maxwell records have different addresses. Both names are excluded.

FEC filings.

## Committee amounts and dates

### Individual gifts by reported employer

- Individual gifts listing Anthropic as employer · From Jan. 1, 2025, in campaign and leadership PAC reports received through Dec. 9, 2026.
- Leadership PACs (1) · $40,000.
- This category at the member’s own committees · $40,000.
- Direct to a leadership PAC · $40,000.
    - Recipient C00767871 · $40,000 · gifts dated Oct. 6, 2026 through Nov. 22, 2026.
- Not counted (exclude) · allocation F00181 · The earmark goes to the leadership PAC itself. The recipient lists OpenAI. Exclude this gift.
- Not counted (exclude) · allocation F00182 · Exclude both records. The recipient line lists Stripe. ActBlue lists Anthropic but that field alone does not qualify the earmark. The addresses differ.

### Personal contributions reported on LD-203

- Personal contributions on LD-203 by people named for Anthropic in the gift quarter · Jan. 1, 2025 through June 30, 2026.
- No qualifying gift appears in this table for the stated period.
- Not counted (exclude) · allocation F00183 · No dated personal item in the study's named-lobbyist LD-203 table for W000790 in this window. The same test finds a Lieu item at line 292. This is a table result only.

Each category stands alone. The individual figure uses the employer listed by the recipient. A gift to a committee establishes no personal payment or motive.

An LD-2 filing links a lobbyist to the client for a quarter. LD-203 lists personal contributions reported by that lobbyist.

## Dated qualifications

### Individual gifts classified by the listed employer · Gifts since Jan. 1, 2025 · reports received through Dec. 9, 2026

Count individual contributions from January 1, 2025 in campaign and leadership PAC reports received by December 9, 2026. Use the employer in the recipient filing after amendments. Deduct applicable returns once. Joint shares are individual allocations before expenses. An amount allocated does not establish the cash retained. REV UP PAC listed OpenAI for Todor Markov’s $5,000 gift on October 12, 2026. ActBlue listed Anthropic. This gift is outside the eight contributions counted. For October 7, the PAC's $5,000 Timothy Maxwell line lists Stripe. ActBlue lists Anthropic under that name at another address. Both lines stay out. The leadership PAC reports cover November 23, 2026. Campaign coverage ends on September 30.

Evidence · V00242, V00243, V00244, V00245, V00246, V00247, V00248, V00249, V00250, V00251, V00252, V00253

### Personal gifts reported on LD-203 · Jan. 1, 2025 through June 30, 2026

Personal contributions reported on LD-203 through June 30, 2026 by people named for Anthropic in the gift quarter. The dates attached to the LD-2 evidence are posting dates. Count the personal item once, using matched recipient lines for the own amounts.

Evidence · V00254

## How to repeat the count

1. In ACCOUNTING.tsv group by category and gift_key. Each allocation_id adds its signed_usd once. A negative row reduces its original bucket. Excluded rows add zero.
2. Follow gross_record_ids and record_ids into RECORDS.tsv and the same record_id into CITATIONS.tsv. References may repeat across recipients. Adding their amounts would double count.
3. Sum signed rows by bucket. own_usd is the campaign plus the leadership amounts. The value joint_whole_usd is the five joint buckets. Compare each component in RECOUNT.tsv with DATA.tsv.
4. Read public_url with public_locator in CITATIONS.tsv. saved_sha256 covers the stored input named in SOURCES.tsv. A saved extract can have a different hash from the filing.

## Redraw the picture

Use Python 3 with Pillow, RAQM and WOFF2 font support. In this folder run `python3 -IB redraw.py --out ../redrawn` with a new output directory. The program checks the entry files, recounts the amounts and compares the saved pixels.
