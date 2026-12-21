# Nvidia's own words on the chip bills (card C2, R-454 wave, Dec. 21, 2026; private until the desk's checks)

## What the picture shows (redrawn Dec. 21, 2026 under D15)
Huang: Nvidia supports many elements of two chip bills, but some features can work against national security.

Huang's two points stand together as two typeset excerpts with two marked crops (page 85, lines 1-2 and 15-16; locator: the question at page 84, lines 23-24, read at the page image; the answers at page 85, lines 1-21). The 10-Q is shown as possible benefits for anti-diversion tools and a separate MATCH risk, with its hedge; the foot says neither source endorses S. 6088. Under desk decision D16 (Dec. 21, 2026) one separate dated row stands at the foot of the rows, on its own panel: "Dec. 20, 2026: the Senate passed S. 6088 by unanimous consent." Nothing else about S. 6088 is on the card.

- Nvidia's Form 10-Q for the quarter ended Oct. 25, 2026, filed Dec. 9, 2026, names three chip bills. Of the Chip Security Act it says the bill "could help us accelerate the roll-out of features and services that combat the risk of diversion and misuse." Of the AI Overwatch Act it says it "could reduce the risks and uncertainties stemming from changing export control rules." Of the MATCH Act it says it "could expand controls on semiconductor manufacturing equipment, components and related servicing", in a passage on risks. The count panel: 2 of the 3 named bills are described as a possible help.
- The same paragraph frames both helps: "Future rule changes may also be beneficial to our business, though the ultimate outcome and effect of any proposed legislation is subject to uncertainty."
- Dec. 1, 2026: Rep. Meeks asked Jensen Huang whether "Nvidia opposes the AI OVERWATCH Act and the Chip Security Act" (transcript p. 84, lines 23-24). Huang: "We support many elements of them. There are some specifics that we would caution and appreciate the opportunity to discuss." (p. 85, lines 1-2; the card shows a marked crop of those lines and, above it, a large typeset excerpt of the same words: "We support many elements of them. There are some specifics that we would caution ...", each word read again at the saved transcript's page image on Dec. 21, 2026; the PDF's text layer drops the "ti" ligature and reads "cau on" for "caution"). He also said "these bills are complex, and they have features that sometimes we believe are counterproductive to ultimately the national security of our country" (p. 85, lines 15-16).
- Dec. 20, 2026: the Senate passed S. 6088 by unanimous consent (Congressional Record of Dec. 19, 2026, page S6844; the desk dates the passage Dec. 20, 2026, legislative day Dec. 19). Nothing on the card describes the bill's contents or the House's action.

What the card does not say: that Nvidia supports or opposes any bill as a lobbying position (a 10-Q is a disclosure to investors), or that the 10-Q's words were said about S. 6088 (they were written before it passed and concern the bills as proposed).

## Files
- ROWS.tsv: every text on the card (the row `excerpt` is the typeset quotation of Huang's words), by role, with its date, kind (ORIGINAL) and source key; the crop row holds the crop file and the marked boxes.
- SOURCES.tsv: each source's document, public address, saved copy, sha256, locator and the exact text checked.
- crops/huang_transcript_p85_lines15-16.png: page 85 lines 15-16, rendered at 300 dpi (pdftoppm), unmarked.
- crops/huang_transcript_p85_lines1-2.png: lines 1-2 of page 85 of the transcript PDF, rendered at 300 dpi, unmarked; redraw.py adds the marks.
- fonts/: Inter and Newsreader with their licences.
- redraw.py, CARD.png, SHA256SUMS.

## Reproduce the image
Python 3 with Pillow (RAQM), run from anywhere:

~~~sh
python3 -IB redraw.py --check            # redraws in memory, compares with CARD.png byte for byte
python3 -IB redraw.py --out NEW_DIRECTORY
~~~
