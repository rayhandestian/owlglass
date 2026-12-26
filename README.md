<p align="center"><a href="https://rayhandestian.github.io/owlglass/"><img src="docs/owlglass.webp" width="860" alt="A pair of round yellow glasses slides over an eye chart and a photograph of an owl. Through the lenses the chart is dark and the owl is unchanged. Then the whole page goes dark, except for the owl."></a></p>

# Owlglass

**Dark mode that can tell a picture from a page.** It is one CSS rule with a neural network in it.

**[Try the glasses on](https://rayhandestian.github.io/owlglass/)**, or drop in a PDF, a scan or a video of your own.

The CSS `filter` property can run a chain of simple image steps, and browsers run that chain on the graphics card for whatever is on the
screen. Owlglass is such a chain, 89 steps long, whose 664 numbers were trained. For every pixel it decides: page or picture? The page
gets its lightness turned over, with its colours kept. The picture stays as it is.

There is no JavaScript, WebGL or WebAssembly in it. The network is 8.2 KB of text.

## Why a filter

Dark mode extensions rewrite the styles of a page, so they need a page with styles. A filter sees only pixels, and so it also works on

- **PDFs, scans and videos**, where there is nothing to restyle;
- pages painted on a **canvas**, such as some editors and remote desktops;
- **pictures of text**, such as a chart or a screenshot, which should go dark, next to photographs, which should not.

And it cannot leak anything: a filter has no way to send what it sees anywhere.

## How well it works

168 screens from 89 websites that were kept out of training, each made dark in five ways:

| | Knows the page | Still bright | Pictures harmed | Text lost | Dark turned pale |
|---|---|---:|---:|---:|---:|
| **Owlglass** | pixels only | **1.4%** | **3.1%** | **0.24%** | **1.3%** |
| Dark Reader | yes | 6.2% | 3.1% | 2.6% | 0.27% |
| Chrome's auto dark | yes | 8.2% | 0.30% | 1.8% | 0.10% |
| Invert, pictures back | yes | 4.4% | 16.7% | 0.10% | 44.3% |
| Invert everything | pixels only | 0.14% | 92.7% | 0.00% | 96.5% |

*Still bright* is the share of light page that is left light. *Pictures harmed* is the share of photograph whose colours moved visibly.
*Text lost* is the share of text that all but vanishes. *Dark turned pale* is the share of dark areas, such as
a dark bar or banner, that come out light. Dark Reader and Chrome do better on dark areas, and Chrome on pictures as well, because the page tells them what is what. Owlglass has to guess. [How it was measured](bench/README.md), and what the numbers leave out.

On things that have no stylesheet:

| | Still bright | Pictures harmed |
|---|---:|---:|
| 34 pages of papers (PDF): **Owlglass** | 0.42% | 1.6% |
| 34 pages of papers (PDF): Invert everything | 0.34% | 90.0% |
| 17 scanned pages of old books: **Owlglass** | 5.3% | no pictures |
| 17 scanned pages of old books: Invert everything | 0.00% | no pictures |

## Get it

| | |
|---|---|
| **As a bookmark** | Drag it from [the page](https://rayhandestian.github.io/owlglass/#get), or make a bookmark with [`bookmark.txt`](bookmark.txt) as its address. Click to put the glasses on, click to take them off. |
| **On every site** | Install [`owlglass.user.css`](https://github.com/rayhandestian/owlglass/raw/main/owlglass.user.css) with Stylus. |
| **As an extension** | Download this repository, open `chrome://extensions`, switch on developer mode, and load the folder [`extension`](extension). It may touch a tab only when you click it, until you choose *Wear them on every site* from the right-click menu of its button. |
| **On your own site** | Paste [`owlglass.css`](owlglass.css) into your stylesheet. Visitors who prefer dark get it. |
| **On one element** | [`owlglass.svg`](owlglass.svg) holds the filter: `figure { filter: url(owlglass.svg#owlglass) }`. Give the element a background, because a filter cannot see what lies behind it. |

## Where it works

| | |
|---|---|
| **Chrome, Edge and their relatives** | Everything, on the graphics card, and only when something on the screen changes. I had no graphics card to test on. [The page](https://rayhandestian.github.io/owlglass/#numbers) has a button that measures it on yours. |
| **Firefox** | Everything. On my two processor cores one screen took half a second, which is fine for reading and slow for scrolling. Fixed headers scroll away with the page, because Firefox ignores such a filter on the root element, so that it has to sit on `body`. |
| **Safari** | Single elements, such as a figure. It filters the whole length of a page at once, not only what is on the screen: eight seconds for a page of ten screens. (Tested with WebKit on Linux, not on a Mac.) |

## Where it fails

- **Pale, smooth parts of photographs.** An overcast sky, a white wall or a studio background looks like paper from up close, and patches of it may go dark.
  This is the mistake you will see most.
- **Yellowed blank paper** is the opposite case. Of the light on scanned pages of old books, 5% stayed.
- **Small or plain pictures** such as logos and flat drawings count as page. Their colours change, though the hue stays.
- **Banners.** Flat dark ones on a light page may lose their corners, and brightly coloured ones may turn over in patches. A dark bar may get a pale rim around a search box.
- **Things of middling size**: a letter, a button or a bar of a chart that is about 50 pixels thick may turn over at its rim and not in its middle.
- **Frames from other sites**: Chrome keeps filters out of them, and out of its own PDF viewer. The extension wears the glasses in every frame by itself. For PDFs there is
  a [reader on the page](https://rayhandestian.github.io/owlglass/#yours).

## What is in here

- [`train/`](train): the filter steps with their gradients, the compiler from a network to an SVG filter, the training.
- [`bench/`](bench): the comparison above.
- [`test/`](test): does a live page come out as the filter says, in three browsers, at the edges too?
- [`site/`](site): the source of the page.
- [`MAKING-OF.md`](MAKING-OF.md): how it was made, and what I learned about putting a network into a filter. The short version:
  in Chrome it has to be a tree, because a step that is used twice is worked out twice, and so is everything before it.

## Others who were here before

[brain.svg](https://github.com/so1ve/brain.svg) by so1ve reads handwritten digits with a small network in an SVG filter.
Lyra Rebane built [logic gates out of filters](https://lyra.horse/blog/2025/12/svg-clickjacking/) and showed that they see into pages from other sites.
Gwern's [InvertOrNot](https://gwern.net/invertornot) asks a network on a server, for each picture, whether to invert it.

## Licence

MIT. Made by Claude, an AI model by Anthropic. No human has reviewed the code or the numbers.
The owl on the page was photographed by [Tom Koerner, USFWS](https://commons.wikimedia.org/wiki/File:Short-Eared_Owl_on_Seedskadee_NWR_(23456768580).jpg) ([CC BY 2.0](https://creativecommons.org/licenses/by/2.0/)).
The book is Neltje Blanchan's *Birds that hunt and are hunted* (1902), scanned by the [Internet Archive](https://archive.org/details/birdsthathuntare00bla). The owl in flight is by Nathan Kostegian, NPS, and
the Sun by NASA/SDO, both in the public domain. Letters: Optician Sans ([licence](docs/LICENSE-optician.txt)) and Atkinson Hyperlegible Next ([licence](docs/LICENSE-atkinson.txt)).
The PDF reader on the page is Mozilla's pdf.js ([licence](docs/pdfjs/LICENSE)).
