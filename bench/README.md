# The comparison

[`bench.py`](bench.py) opened 159 pages in Chromium, one or two screens of each at 1280 × 800, and photographed them as they are and under

- **invert**: `filter: invert(1) hue-rotate(180deg)` on the whole page;
- **invert, pictures back**: the same, with `img`, `video`, `canvas` and so on inverted a second time, as many small scripts do;
- **Chrome's auto dark**: the browser's own setting for dark pages, switched on through its debugging protocol;
- **Dark Reader** 4.9.135: the engine of the extension, with its default settings, given 2.5 seconds, and allowed to fetch stylesheets from other sites as the extension is.

No page is from a site that was in the training set. 65 of the 89 sites were never opened before the comparison. Pages that showed only a
block or a robot check were left out, as were screens that moved, and near duplicates: [`skip.txt`](skip.txt). That leaves 168 screens.
Owlglass ran in Chromium on the untouched photograph, which gives the same as running on the page.

[`score.py`](score.py) then counts, over all screens together:

- **still bright**: of the pixels that belong to light page and not to a picture, how many are still lighter than L* 50?
- **pictures harmed**: of the pixels in photographs, paintings and the like, how many have changed by more than 20 of 255 in some channel?
- **text lost**: of the squares of 16 × 16 pixels with text in them, how many had a contrast of more than 40 L* and now have less than 20?
- **dark turned pale**: of the dark pixels that should stay (L* below 45, in a dark panel, bar or picture), how many are now lighter than L* 60? I added this one a day later, after
  [a page showed that it was missing](../MAKING-OF.md#then-somebody-wore-them).

Which pixels are what comes from [`gt.js`](../train/data/gt.js), the trick with the flooded pictures, and CLIP. Some labels are wrong. White ground around the subject of a product photograph counts as page.

What the numbers leave out: whether it is pretty; how fast it is; that Dark Reader and Chrome know which pixels are a photograph, as the page tells them, and that their
mistakes there are mostly background pictures; and that Owlglass's mistakes look worse than theirs. Dark Reader leaves a white box. Owlglass can leave a cloud of darkness in a pale sky.

The screens are not here, since they show other people's pages. [`results.json`](results.json) has the counts for each.

`score2.py` does the same for pages of papers and old books that were kept out of training. `tree.py` measures what a shared step costs in Chrome.
