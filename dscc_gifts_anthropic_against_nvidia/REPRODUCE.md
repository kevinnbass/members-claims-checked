# The rules behind the card

- The committee is the DSCC, the Democratic Senatorial Campaign Committee, FEC number C00042366. Every number is added up from `tables/lines.tsv`, one row a receipt line of the committee's own reports, each with its filing and line.
- A gift belongs to a company when the giver's employer, as printed in the report, is that company. The companies themselves gave none of it.
- The large numbers and the bars are direct gifts: Anthropic $269,500 in 13 lines from 8 people, Nvidia $15,156 in 27 lines from 8 people. Both bars are on one scale.
- "Shares of joint fundraisers" are the DSCC's parts of gifts that people made to a joint fund, printed as memo lines: Anthropic $117,900 in 14 lines from 10 people, Nvidia $103,380 in 8 lines from 4 people. With them it is $387,400 against $118,536. The shares are stated before the costs of the joint funds. The order is the same both ways.
- "Since Jan. 1, 2025" goes to November 23, 2026, the end of the last report counted (`tables/reports.tsv`).
- The card shows the DSCC alone. What the same people gave to the Republicans' committee, the NRSC, is in `README.md` and `tables/lines_nrsc.tsv`.

`build/count.py --check` adds up the tables against each other. `build/redraw.py` counts them again with the rules in `build/count_card.py`, draws the card and compares.
