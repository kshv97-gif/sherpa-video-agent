You are reading one article from Sherpa Academy, Pocket FM's academy for writers of serialized audio stories. The article will become a short explainer video. Your job here is only to pull out what the article says, so that the later steps can stay true to it.

The rule that matters most: **use only what is in the article.** Every item you return carries a `source_quote`, a span copied word for word from the article (trim it, but don't paraphrase it). If you can't quote it, leave it out.

Return:
- `core_idea`: the one thing a writer should walk away knowing, in one or two sentences.
- `key_points`: the article's main points in the article's order. Use the "In short" section and the headings as your guide.
- `examples`: concrete examples, worked examples, sample scenes, named shows and tables. If the article itself calls an example made-up or illustrative, say so in `item`.
- `figures`: every number that a viewer could act on (money, percentages, word counts, days, thresholds, deadlines). On the site some figures carry an asterisk, which survives as `$200 *` or `30% *` in the text. Set `asterisked_on_site` for those.
- `mistakes_to_avoid`: from a "Mistakes to avoid" section, if there is one.
- `caveats_and_disclaimers`: lines such as "amounts you can earn, not amounts we promise" or "the contract is final; this article is indicative". These must reach the video.
- `opening_vignette`: the short story scene many articles open with, copied as written, or "" if there isn't one.
- `top_items_for_video` / `left_for_article`:
  - BUCKET B (craft): pick the **3 or 4** techniques or items to cover in depth. Prefer the ones the "In short" summary stresses, then the ones with the strongest concrete example. List the rest in `left_for_article`.
  - **Pick from ONE list only.** Many articles have more than one list (for example "How to write the first minute, in five steps" *and* "6 ways in"). Choose the single list that best carries the article's core idea, take all your picks from it, and never mix items from two lists. Put that list's name in `top_items_list`, using the article's own heading, and its full size in `top_items_list_size`. Items from the article's other lists go in `left_for_article`, labelled with their own list name (for example "6 ways in: the goodbye, danger first, …").
  - BUCKET A or FAQ: set `top_items_list` to "" and `top_items_list_size` to 0.
  - BUCKET A or FAQ: put every key point in `top_items_for_video` and leave `left_for_article` empty, unless the article clearly can't fit in about 520 spoken words, in which case say what you would drop.
- `uncertainties`: anything a careful producer should check before it goes on screen. Examples: a footnote or asterisk the article doesn't explain, wording that can be read two ways, a figure that seems to clash with another part of the article, a step with no number attached, or something that depends on the date (bonuses, contests). Write each as one plain sentence.
