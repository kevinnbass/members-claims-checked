# The rules behind the card

- $18,685: sum of with_shares_of_joint_funds, 1 row in tables/by_year.tsv, where year is "2024". Exactly $18,685.
- $5.1 million: sum of with_shares_of_joint_funds, 1 row in tables/by_year.tsv, where year is "2026". Exactly $5,126,233.98.
- $458,037: sum of with_shares_of_joint_funds, 1 row in tables/by_year.tsv, where year is "2025". Exactly $458,037.12.
- $15,385: sum of direct_gifts_alone, 1 row in tables/by_year.tsv, where year is "2024". Exactly $15,385.
- $348,787: sum of direct_gifts_alone, 1 row in tables/by_year.tsv, where year is "2025". Exactly $348,787.12.
- $2.8 million: sum of direct_gifts_alone, 1 row in tables/by_year.tsv, where year is "2026". Exactly $2,812,103.40.
- 274: b divided by a. Exactly 274.3502.
- 182: db divided by da. Exactly 182.7822.
- The bars stand on one scale that begins at zero. No bar is drawn longer than its sum.

`build/claim.json` says what is counted and what the card and the page say. `build/count.py --check` counts it with its own rules. `build/redraw.py` makes the numbers, the card and the page again and compares.
