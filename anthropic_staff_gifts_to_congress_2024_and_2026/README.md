# People who list Anthropic as their employer gave members of Congress $18,685 in 2024 and $5.1 million in 2026

![The card as first published: two large numbers with bars, $18,685 in 2024 and $5.1 million in 2026](CARD.png)

**Corrected on December 30, 2026:** 2026 is $5,126,233.98, $2,812,103.40 of it in direct gifts, and 2025 is $458,037.12 and $348,787.12. The page said $5,057,233.98 and $2,763,103.40 for 2026, $455,537.12 and $346,287.12 for 2025, and more than 270 and 179 times as much, because on 20 gift lines of Mike Lee's leadership PAC and of 10 members of the House employer and job stand in each other's columns, and the count had looked for Anthropic in the employer column only. The picture shows the bars as first published; its rounded numbers are the same.

With their shares of joint fundraisers, people who list Anthropic as their employer gave $18,685 in 2024 and $5,126,233.98 in 2026, through November 23, to those who sit in Congress today. That is more than 274 times as much.

By direct gifts alone it is $15,385 and $2,812,103.40, more than 182 times as much. The jump is there both ways.

| Year | With shares of joint fundraisers | Direct gifts alone |
| --- | ---: | ---: |
| 2024 | $18,685 | $15,385 |
| 2025 | $458,037.12 | $348,787.12 |
| 2026, through November 23 | $5,126,233.98 | $2,812,103.40 |

- **The tables behind the card:**
  - [by_year.tsv](tables/by_year.tsv): the sums by year, both ways
  - [gifts_2024.tsv](tables/gifts_2024.tsv): every gift of 2024. The gifts of 2025 and 2026 stand line by line in the September entry of this repository
  - [numbers.tsv](tables/numbers.tsv): every number of this page with the rule that makes it
- **The source** (addresses with hashes in [sources.tsv](sources.tsv)):
  - Congress study, public table of gifts to members, note PN3 (gifts of 2024): https://github.com/kevinnbass/congress-nvidia-posts-anthropic-gifts/blob/main/figures/PN3-note-on-the-members-table-corrected-on-dec-18/employee_gifts.tsv
  - Federal Election Commission, contributions by individuals, 2023-2024: https://www.fec.gov/files/bulk-downloads/2024/indiv24.zip
  - The September entry of the same repository, every gift of 2025 and 2026 with its filing and line, LINES.tsv: https://github.com/kevinnbass/members-claims-checked
- **What it does not show:** money from the company. These are people's own gifts. See [LIMITS.md](LIMITS.md).

## Check it

```sh
python3 -IB build/count.py --check
```

It counts every number of this page again from the tables, apart from the program that drew the card. The last line is `count: PASS`. It needs nothing but Python.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, makes the numbers, the card and this page again and compares them. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels. The rules behind every number are in [REPRODUCE.md](REPRODUCE.md).
