# People who list Anthropic as their employer gave the committee that elects Senate Democrats $269,500. People who list Nvidia gave it $15,156.

![Gifts to the DSCC from people who list Anthropic and from people who list Nvidia as their employer](CARD.png)

The committee is the DSCC, the Democratic Senatorial Campaign Committee. These are the gifts made directly to it since January 1, 2025, in all 23 of its monthly and election reports up to November 23, 2026. They are gifts of people, not of the two companies.

| To the DSCC, from people who list | Direct gifts | Shares of joint fundraisers | Together |
| --- | ---: | ---: | ---: |
| Anthropic | $269,500 (8 people) | $117,900 (10 people) | $387,400 (14 people) |
| Nvidia | $15,156 (8 people) | $103,380 (4 people) | $118,536 (12 people) |

A joint fundraiser is a fund that several committees share. One check goes in, and each committee gets its part. The order of the two is the same with these parts and without them.

- **Every gift:** [all 62 lines](tables/lines.tsv) with name, date, amount, employer as filed, report and line. [Each person's sum](tables/people.tsv), [all sums](tables/totals.tsv).
- **The source:** the DSCC's own reports to the Federal Election Commission, [on the Commission's site](https://www.fec.gov/data/committee/C00042366/?tab=filings), [each with its address](tables/reports.tsv). The NRSC's are [here](https://www.fec.gov/data/committee/C00027466/?tab=filings). See [sources.tsv](sources.tsv).
- **What it does not show:** why anybody gave, or what a senator did because of it. See [LIMITS.md](LIMITS.md).

## The Republicans' committee

People who list Anthropic also gave to the NRSC, the committee that elects Senate Republicans, and with joint fundraisers they gave it more than twice as much as the DSCC. Four people gave to both.

| To the NRSC, from people who list | Direct gifts | Shares of joint fundraisers | Together |
| --- | ---: | ---: | ---: |
| Anthropic | $167,900 (5 people) | $660,515.55 (11 people) | $828,415.55 (14 people) |
| Nvidia | $226.82 (1 person) | $0 | $226.82 (1 person) |

[All 45 lines](tables/lines_nrsc.tsv) are here too. Anthropic's political action committee, AnthroPAC, gave $15,000 to each of the two committees in August 2026. That is a gift of a committee and is not in these sums.

## Check it

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. It adds up the lines and compares every sum on this page. To start from the reports, save the 46 files of [tables/reports.tsv](tables/reports.tsv) from the Commission into one folder and run:

```sh
python3 build/extract.py --reports <that folder>
python3 -IB build/count.py --check
```

`extract.py` reads every receipt line of the reports, about 2.9 million, and stops if a report does not have the number of lines it should have.

## Draw the card again

```sh
python3 -m pip install -r build/requirements.txt
python3 -IB build/redraw.py
```

It checks every file against `MANIFEST.sha256`, counts the tables again with its own rules (`build/count_card.py`), draws the card and compares it with this one. The last line is `redraw: PASS`. It needs no other folder and no network. The card was drawn with Python 3.14.4 and pillow 12.1.1. With another version of pillow the picture may differ by a few pixels, `ALT.txt` may not. The rules behind every number on the card are in [REPRODUCE.md](REPRODUCE.md).
