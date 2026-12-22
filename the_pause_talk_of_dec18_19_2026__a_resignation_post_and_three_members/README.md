# Within 25 hours of Neel Nanda's resignation post, three members of Congress called for a pause on AI; people who list Anthropic as their employer gave $84,000 to one's joint fundraising committee and $52,300 to another's campaign committee

![The two gifts cards: Senator Van Hollen](pictures/3_van_hollen_gifts_card.png)

![The two gifts cards: Congressman Khanna](pictures/4_khanna_gifts_card.png)

[The third party's posts, by address and time (record/third_party_posts.tsv)](record/third_party_posts.tsv) · [Where each picture is copied from (pictures/SOURCES.tsv)](pictures/SOURCES.tsv) · [The text (TEXT.md)](TEXT.md) · [What this does not show](#what-this-does-not-show-limits) · [How to check it](#how-to-check-it)

Sources: Neel Nanda's post, https://x.com/NeelNanda5/status/2134011578966216936; the other posts by address in record/third_party_posts.tsv; the earlier public entries named in the table below.

## The pause talk of Dec. 18 and 19, 2026: a resignation post and three members of Congress

References for one long text (TEXT.md), an answer to Neel Nanda's post of Dec. 18, 2026. Nothing here is a new count: every fact stands in a post, a page or a table that is already public, and this folder says where.

| what the text says | where it stands |
|---|---|
| Neel Nanda posted that he had resigned from Google, that he ran the interpretability team for 3 years, "We urgently need to slow AI development and speed up safety.", and a minute later "We urgently need to pace."; the second post names RSI | `record/third_party_posts.tsv`: the two posts by address, time, sha256 of the saved record (FxTwitter) and the sentences; the posts are a third party's and are not copied whole |
| more than 14 million people have seen the post | the saved record's view count at the read time in `record/third_party_posts.tsv` (14,587,923) |
| Dario Amodei's essay "We Must Pace the Frontier, Part 2", dated November 2026; "an early outline of possible frontier AI legislation focused on five principles: ... speed limits to prevent full recursive self-improvement, and pacing the frontier of AI" | https://github.com/kevinnbass/nvidia-doj-letter-network/tree/main/figures/SL1-anthropics-five-elements-against-the-laws-and-the-bills (claims.tsv rows Q02 and Q28; the passages as printed on its card 6, copied here as `pictures/1_...`) |
| Anthropic's page of Dec. 18, 2026: it supports laws with "government power to block training runs or model releases" | the same entry, claims.tsv row Q06, and figures/SM3-anthropic-in-2024-and-in-2026-in-numbers (the crop on its card 2, copied here as `pictures/2_...`) |
| Senator Chris Van Hollen, Dec. 18, 2026: "We need a pause on frontier AI to put safeguards in place." | this repository, `van_hollen_pause_on_frontier_ai_post_dec18_2026/post/` (his post saved whole) |
| Congressman Ro Khanna, Dec. 19, 2026, quoting Nanda: "We need to pause new AI model development." | this repository, `khanna_pause_new_ai_model_development_post_dec19_2026/post/` |
| Senator Bernie Sanders, Dec. 19, 2026, quoting Nanda: the new majority must "pause advanced AI" | `post/fx_status_2134386515488969056.json` here (his post saved whole) |
| $84,000 to Senator Van Hollen's joint fundraising committee and $52,300 to Congressman Khanna's campaign committee from people who listed Anthropic as their employer, since Jan. 1, 2025 | the two gifts cards and their rows: `van_hollen_pause_on_frontier_ai_post_dec18_2026/` and `khanna_pause_new_ai_model_development_post_dec19_2026/` (each number a line of its DATA.tsv; the study's rows in `rows/study/`); copied here as `pictures/3_...` and `pictures/4_...` |
| "within 25 hours": from Nanda's first post (Dec. 18, 19:43 UTC) to Senator Sanders's (Dec. 19, 20:32 UTC) | the posts' own times |

The four pictures in `pictures/` are byte-for-byte copies of cards of entries that are already public (`pictures/SOURCES.tsv` gives each sha256 and its entry).

## What this does not show (limits)
- The text sets dated posts and pages side by side. Nothing here says the researcher, the company or the three members acted together, and no page says anyone asked anyone for anything.
- Senator Van Hollen's post does not quote Nanda; the posts of Congressman Khanna and Senator Sanders do.
- RSI (recursive self-improvement) is a term of the field, not of one company; "pace" stands in the title of Amodei's essay and in Nanda's second post, and nothing says where Nanda took the word from.
- A person's gift is that person's own money. Gifts since Jan. 1, 2025, as the two cards' feet date them.
- Anthropic's page says its laws "would apply to every frontier developer, including us"; it is a page, not a bill.
- The Van Hollen gifts card prints "the 19th most of the 533 members of Congress". That rank uses the earlier combined count (18 members higher). By the corrected combined count (employees, the company's committee and its lobbyists together) 21 members are higher, so he is 22nd; by employees' gifts alone 19 are higher, so he is 20th, in a tie. The 84,000 dollars to his joint fundraising committee is unchanged. The card stands here as it was posted on Dec. 18 and 19, 2026; a card with the corrected rank is not in this folder.
- "More than 14 million people have seen his post": the figure is the post's view count when read (14,587,923 views), not a count of people.
- The text was posted on Dec. 19, 2026 with its closing question as "Who sets the pace?" (without the name before it).

## How to check it

The pictures are byte-for-byte copies; in `pictures/`, `sha256sum *.png` gives the sha256 that `pictures/SOURCES.tsv` lists for each, and each number on the two gifts cards is a line of the DATA.tsv of its own entry in this repository.

Made by scripts and AI models; not checked by a person.
