# Reproduce the card

Needs Python 3 with Pillow and numpy, poppler-utils (pdftoppm, pdftotext) and Google Chrome (headless).

1. `python3 -I build/pdf_words.py`: draws page 10 of `record/pages/arxiv_2507.00356.pdf` (printed page 16) at 300 dpi and writes the word boxes of its text layer (no OCR) to `record/page_images/cgeartheye_pdf_p10_words.tsv`.
2. `python3 -I build/render_8k.py SCRATCH_FOLDER`: draws the saved Form 8-K (`record/pages/sec_nvda_8k_20231023__heldcopy_ms-gf-origin-135.html`) with headless Chrome at 500 css px wide and device scale 5.46 (2730 px), and finds where the two quoted passages stand by drawing a second copy in which only those words carry a green background (`record/page_images/nvidia_8k_marks.tsv`). The card uses the first drawing, with its own tint over those boxes.
3. `python3 -I build/build.py`: draws `cards/card.png` and `cards/card.html` and writes `elements.tsv`, `crops.tsv`, `quotations.tsv`, `layout.tsv`. The news articles are read from their excerpt files (`record/pages/<name>__excerpts.txt`). A quotation not found letter for letter in its saved page stops the build; so do a string under 70 px, a colour outside the table at the top of `build.py`, a card higher than 3750 px and a mark outside its slice.
4. `python3 -I build/views.py`: the views at 1200, 430 and 390 px.

Steps 1 and 3 give the same bytes on rerun. Step 2 depends on the fonts and the Chrome version installed: a different Chrome may wrap the filing's lines elsewhere, and then the slice boxes in `CROPS` of `build.py` (the y ranges of the filing's lines) need to be read again from `nvidia_8k_marks.tsv`.
`MANIFEST.sha256` lists every file of this entry with its sha256.
