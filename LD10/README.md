# 1,112 names stand on the Gates Foundation's $5,083,176,367 for K-12 education, and none of them is a person

![The card: 1,112 names stand on the Gates Foundation's $5,083,176,367 for K-12 education, and none of them is a person](CARD.png)

This page has moved to [the Gates Foundation repository](https://github.com/kevinnbass/gates-foundation-media-grants/tree/main/figures/gates-k12-5-billion-who-the-grants-name). The copy here stays so that no link breaks.

The Gates Foundation's list of committed grants, as downloaded with the date of December 1, 2026, has 3,699 grants with "K-12 Education" among their topics. They come to $5,083,176,367, from May 2002 to November 2026, and they are committed to 1,112 names, 1,101 of them in the United States. Joined over small differences in spelling it is 1,108. All of them are organizations. None is a person.

- **The tables behind the card:** [the 3,699 grants](tables/GRANTS.tsv), [the 1,112 names](tables/GRANTEES.tsv), [the counts](tables/TOTALS.tsv), [the numbers on the card](RECOUNT.tsv).
- **The sources:** [the foundation's list of committed grants](https://github.com/kevinnbass/gates-foundation-media-grants/blob/main/data/committed/grants_committed.tsv), as downloaded with the date of Dec. 1, 2026, and [the Trump Accounts page of Dec. 21, 2026](https://trumpaccounts.gov/news/trump-accounts-receive-spacex-shares-from-elon-musk/). [sources.tsv](sources.tsv) has their hashes.
- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). It checks every file, counts again, draws the card and compares it.
- **What it does not show:** that no child got anything from it: an organization can spend a grant on children, and public school districts are on the list. A comparison by size: the grants and the SpaceX shares on the card are not the same size, and this compares only whom the money was committed to. The foundation's scholarship money, which stands under other topics. All of its limits are in [LIMITS.md](LIMITS.md).
- **Who made it:** scripts and AI models. Not checked by a person.

| | Name on the grant | Place | Committed |
| ---: | --- | --- | ---: |
| 1 | Council of Chief State School Officers | Washington, D.C. | $110,278,841 |
| 2 | New Venture Fund | Washington, D.C. | $93,355,208 |
| 3 | Khan Academy Inc. | Mountain View, California | $89,666,686 |
| 4 | Shared Learning Collaborative, LLC | Atlanta, Georgia | $87,333,334 |
| 5 | Hillsborough County Public Schools | Tampa, Florida | $85,447,153 |
| 6 | Shelby County Schools | Memphis, Tennessee | $84,982,475 |
| 7 | Advanced Education Research & Development Fund | Oakland, California | $75,297,847 |
| 8 | The Education Trust Inc. | Washington, D.C. | $71,030,815 |
| 9 | Southern Regional Education Board | Atlanta, Georgia | $67,445,873 |
| 10 | TNTP | New York, New York | $63,336,823 |

On December 21, 2026 the U.S. Treasury's Trump Accounts page wrote: "Two shares of SpaceX stock have been deposited into more than 9 million accounts". The shares were donated by Elon Musk and SpaceX to children's claimed accounts.

`tables/GRANTS.tsv` has the 3,699 grants as the foundation's list prints them, `tables/GRANTEES.tsv` the 1,112 names, `tables/TOTALS.tsv` the counts. The last two are made by `build/count.py`:

```sh
python3 -IB build/count.py --check
```

The last line is `count: PASS`. The whole list of 42,796 grants is public in https://github.com/kevinnbass/gates-foundation-media-grants, `data/committed/grants_committed.tsv`. Give its path to the script and it counts from there.

RECOUNT.tsv repeats the numbers on the card, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
