# Training

```console
$ pip install torch numpy scipy opencv-python-headless pillow playwright transformers pypdfium2
$ make check        # builds the C code and compares it with PyTorch
$ make export       # owlglass.pt -> the CSS, the SVG, the bookmark, the extension's script
```

| file | |
|---|---|
| [`svgnet.py`](svgnet.py) | the filter primitives as differentiable functions with 8-bit rounding, and the writer of the `<filter>` |
| [`nets.py`](nets.py) | the layouts. `v14` is the one that ships |
| [`tone.py`](tone.py) | the dark version of a colour: one matrix that turns the lightness over and keeps the hue |
| [`fast.c`](fast.c), [`seg.c`](seg.c), [`fastrun.py`](fastrun.py) | the same steps in C, with gradients. Runs of per-pixel steps are done in tiles, which makes training five times faster |
| [`init.py`](init.py) | the start: random mixtures, scaled on real pages |
| [`train.py`](train.py), [`validate.py`](validate.py), [`audit.py`](audit.py) | training, validation, and the search for wrong labels |
| [`export.py`](export.py) | network → `owlglass.css` and everything else, and the tree that the page draws |

## The data

The pages belong to others, so they are not here. The scripts in [`data/`](data) fetch and label them again. They will not be the same pages.

```console
$ cd data
$ python crawl.py 0 1                       # the pages in sites.txt, with labels from gt.js
$ SITES=sites2.txt python crawl.py 0 1      # sites with many banners, which came a day later
$ (mkdir -p fonts && cd fonts && npm i @fontsource/{anton,bebas-neue,inter,roboto,merriweather,poppins,playfair-display})
$ mkdir -p pdf scans scans2 lab && python synth.py 230 3          # pages with giant letters, bars and charts
$ python synth.py 70 5 "[1,2,2,0.4,1,5,0.4]"                       # more bars, with search boxes and coloured buttons
$ python pdfs.py; python scans.py; python scans2.py               # arXiv papers and old books, slowly
$ python label.py; python pdflab.py; python scanlab.py; python scanlab2.py
$ python pack.py; python relabel.py         # one file; small things follow the ground they lie on
$ cd .. && python train.py v14 mine 8000
$ python audit.py v14 mine.pt               # drop the labels that it flatly contradicts, then go on:
$ BATCH=4 SCAN=5 python train.py v14 mine2 6000 2.5e-3 1 mine.pt
```

`sites.txt` is the list. A hash of the site's name decides whether a page is for training, validation or the final comparison ([`data.py`](data.py)).
I stopped the crawl after three quarters of the list, and the rest became part of the final comparison.
The network that ships went through five stages. The first two were trained before the last changes of the label rule, and their numbers were
averaged, 30 to 70. Then came 8,000 steps with `SCAN=3` and 6,000 with `SCAN=8`, and, after the pages of `sites2.txt` and the present label rule, 8,000 more with `SCAN=8 BANNER=.15`,
which pastes artificial banners into the pages.
