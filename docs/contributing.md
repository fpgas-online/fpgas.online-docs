# Contributing to these docs

Pages are Markdown, parsed by [MyST](https://myst-parser.readthedocs.io/), so
ordinary Markdown works and the Sphinx-specific pieces are available when you
want them.

## Build locally

```console
$ python3 -m venv .venv && . .venv/bin/activate
$ pip install -r docs/requirements.txt
$ sphinx-build -b html docs docs/_build/html
$ python3 -m http.server -d docs/_build/html
```

Read the Docs builds with `fail_on_warning: true`, so a warning locally is a
failed build there. The usual causes are a page missing from a `toctree` and a
link to a file that has moved.

## The MyST bits worth knowing

Admonitions use colon fences, so they need no indentation:

```markdown
:::{warning}
Reconfiguring the FPGA while its PCIe endpoint is enumerated crashes the host.
:::
```

Directives that take content use the same form with backticks:

````markdown
```{toctree}
:maxdepth: 2

sites/index
```
````

Headings get anchors down to three levels, so you can link to a section of
another page directly:

```markdown
See [the steps](boards/acorn/checks/compute-blade-jtag-by-hand.md#steps).
```

Wide tables scroll sideways rather than being split. A table of dense
identifier data — MAC addresses, device DNAs, serial numbers, board models —
should also be told not to wrap, or the browser shreds every column to a few
characters wide and each row becomes several lines tall:

````markdown
```{rst-class} nowrap
```

| Host | RPi MAC | RPi Model |
|---|---|---|
````

Leave the class off tables whose cells hold prose; those should wrap normally.

## Drawings: one for each theme

The site has a light and a dark theme, and a drawing made on white paper is a
bright slab on the dark one. So every drawing (a PNG or SVG diagram, not a
photograph) comes in two, made by its generator from one palette: `<name>` on
light paper and `<name>-dark` on the dark theme's background, and a page shows
both, each with the theme's class for it:

````markdown
![What the drawing shows](picture.png){.only-light}
![What the drawing shows](picture-dark.png){.only-dark}

```{image} picture.svg
:alt: What the drawing shows
:class: only-light
```

```{image} picture-dark.svg
:alt: What the drawing shows
:class: only-dark
```
````

A picture that links to its full-size file carries the class on the link,
`[![What it shows](sheet.png)](sheet.svg){.only-light}`, so that the hidden
one's link is hidden too; a `{figure}` carries it as `:figclass:`, so that its
caption goes with it. An annotated photograph (labels or a caption band drawn
on it) is a drawing in this sense and has a dark twin too.

The theme shows the one that fits its mode, and the printed booklet takes the
light one. `tools/test_dark_twins.py` fails if a drawing on a page has no dark
twin. A plain photograph is the same in both themes.

## What belongs here

This site is for things that outlive a single change: how the hardware is
wired, why a setting is the way it is, and what to do when something breaks.

Things that do **not** belong here:

- Anything the code already states plainly. Document the surprise, not the
  syntax.
- Per-host inventory that a tool generates. Link to the generator instead.
- Secrets, or anything that is only true until the next deploy.

When a page records a measurement — a pinout, a device ID, a fault — say when
it was taken and on which host. A pinout with no date is impossible to trust
later.

## Printing pages

`tools/print_pages.py` renders published pages to one PDF, on A4 or US Letter,
for the bench or for someone who needs it on paper. It fetches the pages from
the live site, so the paper says what the site says: to change the print, change
the page and publish it.

```console
$ uv run tools/print_pages.py --paper A4 --title "Wiring an Acorn to a Raspberry Pi 5" \
    --output acorn-pi5.pdf boards/acorn/setup/rpi-5/parts "boards/acorn/setup/rpi-5/wiring#p2-serial-pair-and-spare-gpios,p1-jtag"
```

A page is given by its path, and may be cut down to sections named by their
anchors. Chapters are numbered; each carries its source URL and the commit the
site was built from, the cover lists the sheet each starts on, and every sheet's
foot carries the commit and a page number. Links are numbered, with their
addresses listed at the end of each chapter. An image drawn at least 1200 px wide (a
wiring sheet; for a PNG, which the site renders at double size, 2400 px) stays
in the text at the column's width as an overview, and is printed once at full
size on a landscape sheet of its own at the end of its chapter; the line under
each small copy names that sheet. A paragraph that holds only a picture is kept
whole, and on the sheet of the paragraph before it, so a step and its picture
are not parted. `--help` lists the rest:
boxes of notes on the cover (several in one file, separated by a line of
dashes; a box whose lines are written `1.`, `2.`, ... prints as a numbered
list), a last sheet, PDFs to append. Appended PDFs are not renumbered and must
already be on the chosen paper, or the run stops. The tool needs
`google-chrome-stable` and `pdftotext` (poppler-utils, for the cover's sheet
numbers), `pdfinfo` (also poppler-utils) to find a wide picture's sheet, and
`pdfunite` and `pdfinfo` for `--append`.

## Changing the Acorn's wiring

The Acorn's wiring sheets, cable pictures, pin tables and parts lists are generated in fpgas.online-test-designs from one
file, `docs/wiring/acorn/wiring.toml`. Change that file there, never the generated files here. The commands are in
[Changing the wiring](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/wiring/acorn/README.md#changing-the-wiring). The daily sync then opens
a pull request here with the changed pages and pictures. A new picture or page also needs its row in
`tools/sync_repos.py`.

## Something you could not settle

A page holds no open questions. File each one as an issue in the repository that owns the page, and say in it what
would settle the question. The `{todo}` directive is not loaded, so a page that uses it does not build.
