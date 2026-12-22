# Chang Guang's paper says its model was trained on 16 Nvidia A800 chips, a chip Nvidia made for China in 2022 that the license rule reached in Oct. 2023

![The card: the Nvidia chips, by date](cards/card.png)

[Every text element (elements.tsv)](elements.tsv) · [Every quotation (quotations.tsv)](quotations.tsv) · [The pages it rests on, with their addresses (record/sources.tsv)](record/sources.tsv) · [What this does not show (LIMITS.md)](LIMITS.md) · [How to check it (REPRODUCE.md)](REPRODUCE.md)

Sources: the post, https://x.com/SenatorSlotkin/status/2133985896714145996; Chang Guang Satellite Technology's paper, https://arxiv.org/abs/2507.00356; the other pages, each with its address, in record/sources.tsv.

## Sen. Elissa Slotkin's post of Dec. 18, 2026: the Nvidia chips, by date

One card (`cards/card.png`, 3000 by 3701 px; `cards/card.html` is the same card as positioned text and page slices).

The post (https://x.com/SenatorSlotkin/status/2133985896714145996): "The threat of China getting their hands on NVIDIA chips isn't theoretical. We're seeing these chips used in Chinese satellites to target Americans in Iran. This is what happens when the President of the United States decides to enrich himself instead of protecting our country."

The card sets the chips on a dated line, each row with the date, the source's own words and the President in office:

- Oct. 7, 2022: the Commerce Department's export rule on advanced chips takes effect (Federal Register 2022-21658).
- 2022: Nvidia's A800 for China goes into production; Nvidia, Nov. 2022: "The A800 meets the US government's clear test for reduced export control" (The Register, Nov. 8, 2022).
- Oct. 23, 2023: Nvidia's Form 8-K: "the United States Government informed NVIDIA" that the license rule is "effective immediately, impacting shipments of the Company's A100, A800, H100, H800, and L40S products".
- Sept. 2024: TEE-01B: Iran's Revolutionary Guard "agreed to pay about Rmb250mn ($36.6mn) to acquire control over the satellite system" (Financial Times, Apr. 15, 2026, as reprinted by The Irish Times).
- Jan. 20, 2025: President Trump takes office.
- July 1, 2025: Chang Guang Satellite Technology's paper (CGEarthEye, arXiv 2507.00356): "The experiment was conducted over 150 days using 16 NVIDIA A800 GPUs (80GB)".

Two marked slices of the original pages stand under the line: page 16 of the paper (the sentence and Table 2, "GPU: 16× NVIDIA A800 GPU / 80GB VRAM" with its CPU and RAM lines) and Item 8.01 of Nvidia's Form 8-K of Oct. 24, 2023.

Files
- `elements.tsv`: every text element of the card, its kind, size, colour and box; a quotation carries its saved page and its offsets there.
- `quotations.tsv`: every quotation, its saved page and offsets (curly marks set straight, runs of spaces made one; for a news article the page is its excerpt file).
- `crops.tsv`: each page slice: the page picture, its pixel box, the boxes of the marked words, its scale and place on the card.
- `layout.tsv`: rules, panel, bars and slices as drawn.
- `record/`: the pages the card rests on (`record/pages`: the paper, the Form 8-K, the Federal Register rule and the post's saved record whole; the three news articles, CNBC, The Irish Times's reprint of the Financial Times and The Register, as excerpt files `<name>__excerpts.txt` that give each article's address and only the passages this entry quotes or rests on; all listed with address, date read and sha256 in `record/sources.tsv`), the page pictures (`record/page_images`), and the checked chains `CHAIN_CHIPS.tsv`, `CLAIMS_CHIPS.tsv`, `CHAIN_IRAN.tsv`.
- `build/`: the scripts and the two type families with their licences (Inter, Newsreader; SIL Open Font License).
- `views/`: the card at 1200, 430 and 390 px wide.
- `LIMITS.md`: what this entry does not establish. `REPRODUCE.md`: how to draw it again.

## What this does not show

[LIMITS.md](LIMITS.md) lists what this entry does not establish, among them: when Chang Guang Satellite Technology got the 16 A800 chips, from whom, or how; when the 150 days of training ran; whether the model, or anything it produced, reached Iran or was used on TEE-01B imagery; whether any sale of these chips was lawful.

## How to check it

[REPRODUCE.md](REPRODUCE.md) gives each step; the card itself is drawn by `python3 -I build/build.py`, which stops when a quotation is not found letter for letter in its saved page. `MANIFEST.sha256` lists every file of this entry with its sha256 (`sha256sum -c MANIFEST.sha256` in this folder).
