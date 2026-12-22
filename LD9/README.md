# The "key AI safety groups" behind the SAFE AI Act

On Dec. 20, 2026 Rep. Sara Jacobs wrote that the SAFE AI Act "is endorsed by key AI safety groups" (https://x.com/RepSaraJacobs/status/2134704193349079183). The sponsors' release of Dec. 2, 2026 quotes six groups. Four of them have a tie to Anthropic's money or to the man who led its first funding round. For two none was found.

| | Group | Who speaks in the release | Tie |
| ---: | --- | --- | --- |
| 1 | Americans for Responsible Innovation | Brad Carson, president | Carson also co-founded Public First Action. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21 |
| 2 | Future of Life Institute | Hamza Chaudhry | Jaan Tallinn is a co-founder. Tallinn led Anthropic's Series A in 2021 |
| 3 | Alliance for Secure AI | Brendan Steinhauser | Chris Stewart, the other founder of Public First Action, sits on its Advisory Board |
| 4 | Encode | Sunny Gandhi | $234,000 on Jaan Tallinn's own list of donations, Feb. 13, 2025 |
| 5 | AI Policy Network | Mark Beall | none found |
| 6 | Demand Progress | Colin McGlynn | none found |

GROUPS.tsv has one row for each fact, with the page and the sha256 of the saved copy.

CROPS.tsv names the two pages from which the passages on the card are cut, `CROP_LEFT.png` and `CROP_RIGHT.png`, read again on Dec. 21, 2026. The marks were added here.

RECOUNT.tsv repeats the numbers on the card, made from the tables by the script below.

## Check and redraw

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, counts again, compares each table and the tables above with the count, and compares every label and picture byte before it writes. It needs Python 3 and Pillow with RAQM and WOFF2 support. Other font libraries may give other pixels, and the comparison then stops.
