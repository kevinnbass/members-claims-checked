# Five trade groups asked Congress to keep three chip bills out of the defense bill; Anthropic's chief urged Congress to pass them

![Card 1 of 2: the letter of the five trade groups](CARD.png)

![Card 2 of 2: the two sides](CARD_2.png)

[Every line drawn (ROWS.tsv)](ROWS.tsv) · [Sources with their addresses (SOURCES.tsv)](SOURCES.tsv) · [What this does not show](#what-this-does-not-show-limits) · [How to check it](#how-to-check-it)

Sources: the groups' letter of Sept. 3, 2026, https://www.itic.org/documents/NDAAExportControlsLetter.pdf; Axios, Sept. 8, 2026, https://www.axios.com/2026/09/08/anthropic-breaks-tech-group-chips; ITI's member page as archived, https://web.archive.org/web/20260505195644/https://www.itic.org/about/membership/iti-members and https://web.archive.org/web/20261002124632/https://www.itic.org/about/membership/iti-members; Dario Amodei, https://darioamodei.com/post/we-must-pace-the-frontier-part-2; the Congressional Record, page S6844, https://www.govinfo.gov/content/pkg/CREC-2026-12-19/html/CREC-2026-12-19-pt1-PgS6844.htm

## Who asked Congress for what on the three chip bills (card C1, two pictures)

Two pictures, posted together in this order (desk decision D14, Dec. 21, 2026: an enlarged crop of the letter and the signers as rows did not fit one card under 1.25 times as tall as wide):
- `CARD.png`, 1 / 2, the letter: the 5 signers set as rows and an enlarged, marked crop of the letter's ask (page 1), cut at word breaks into five strips so the original type reads at 390 pixels wide. The crop of the signers (page 3) is dropped.
- `CARD_2.png`, 2 / 2, the two sides: the count (5 and 1) and the dated rows; the letter's ask is typeset there word for word.

Headlines (redrawn Dec. 21, 2026 under D15): card 1 "Five trade groups asked Congress to keep three chip bills out of the defense bill."; card 2 "Five trade groups opposed adding three chip bills to the defense bill. Anthropic's chief urged Congress to pass them." The letter concerns three earlier Senate amendments to the defense bill and is kept separate from S. 6088; no company signed it, and a company on a group's roster need not have supported it; ITI's statement is marked as ITI's words reported by Axios; Senate passage is dated Dec. 20, 2026 (legislative day Dec. 19).

The three bills: the Chip Security Act, the AI OVERWATCH Act and the MATCH Act.

## What the card counts
- **5**: the trade groups that signed the letter of Sept. 3, 2026 to the Armed Services leaders of both chambers: the Information Technology Industry Council (ITI), the Computer and Communications Industry Association (CCIA), the Consumer Technology Association (CTA), the Telecommunications Industry Association (TIA) and the United States Council for International Business (USCIB). No company signed it (letter, page 3). A member of one of these groups is not a signer of the letter.
- **1**: the company that left ITI over the bills, in the words of an ITI spokesperson reported by Axios on Sept. 8, 2026: Anthropic. These are ITI's words, not Anthropic's. ITI's member page (archived) lists Anthropic on May 5, 2026 and not on Oct. 2, 2026.

## The rows
| date | what the record shows | kind |
|---|---|---|
| Sept. 3, 2026 | The groups' letter: "we urge you to reject the addition of the Chip Security Act (S.Amdt. 6105), AI OVERWATCH Act (S.Amdt. 6575), and MATCH Act (S.Amdt. 6585) as included in the Senate manager's package." | original (card 1 / 2: enlarged crop of page 1, sentence marked; card 2 / 2: typeset) |
| Sept. 8, 2026 | An ITI spokesperson, in a statement reported by Axios: "Anthropic informed us of its decision to leave ITI because of the broad consensus position of the ITI membership that the Chip Security Act, AI OVERWATCH Act, and MATCH Act should not advance in the NDAA." | press (ITI's words, via Axios) |
| May 5 and Oct. 2, 2026 | ITI's member page lists Anthropic on May 5 and not on Oct. 2. | original (archived page) |
| Nov. 30, 2026 | Dario Amodei, Anthropic's chief executive, in "We Must Pace the Frontier, Part 2": "I urge Congress to pass the bipartisan MATCH, AI OVERWATCH, and Chip Security acts as part of the National Defense Authorization Act" | original |
| Dec. 20, 2026 | The Senate passed S. 6088 by unanimous consent (Congressional Record for the legislative day of Dec. 19, page S6844). Card 2 / 2 sets this row apart, at the foot of the rows: it is not about the letter. | original |

## What this does not show (limits)
- The card shows who asked Congress for what; it does not show every company's position, and Anthropic was not the only voice for the bills.
- Nothing here states the House's result.
- The Sept. 3 letter asked about three Senate amendments to the defense bill; it is not a position on S. 6088.

## How to check it

```
python3 -IB redraw.py --out NEW_DIRECTORY --check
```

## Files
- `CARD.png`: card 1 / 2, the letter (3000 by 3404 pixels).
- `CARD_2.png`: card 2 / 2, the two sides (3000 by 3402 pixels).
- `ROWS.tsv`: every line drawn, with its key, the card it is on (1 or 2), date, kind (ORIGINAL or PRESS), text, quotation and crop.
- `CARD_TEXT.json`: each card's kicker, head line, count panel and foot.
- `SOURCES.tsv`: each row's public address, saved copy, its sha256 and where on the page.
- `crops/`: the five strips of the letter's marked ask (page 1); `make_crops.py` cuts them again from the letter's PDF (`python3 -I make_crops.py <letter.pdf> crops`; needs pdftoppm).
- `redraw.py`: draws the card again from the rows (`python3 -IB redraw.py --out NEW_DIRECTORY --check`; Python 3 with Pillow and RAQM, fonts in `fonts/`). `--check` compares both new pictures byte for byte with `CARD.png` and `CARD_2.png`.
- `fonts/`: Inter and Newsreader with their licences.
- `SHA256SUMS`: the hash of every file here.
