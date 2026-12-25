---
type: reference
owner: documentation maintainers
reader: someone writing a docs.fpgas.online page
review: 2027-06-20
---

# Markdown on this site

This page lists what differs here from plain Markdown. It is for someone writing a page. It does not say what belongs on
a page, which is on [What a page contains](page-contents.md). Pages are read by
[MyST](https://myst-parser.readthedocs.io/): ordinary Markdown works, and Sphinx's directives are there as well.

## Admonitions

An admonition is fenced with colons, so its text needs no indentation:

```markdown
:::{warning}
Reconfiguring the FPGA while its PCIe endpoint is enumerated crashes the host.
:::
```

## Links to a section

Headings get anchors down to four levels (`myst_heading_anchors` in `docs/conf.py`), so a link can go to a section of another page. A fifth-level heading, which rule 5.8 allows, has no anchor:

```markdown
See [the steps](../../contributing.md#steps).
```

## Wide tables

A wide table scrolls sideways. A table of identifiers, such as MAC addresses and serial numbers, is also told not to wrap.
Without that, each row is several lines tall. Leave it off a table whose cells hold sentences.

````markdown
```{rst-class} nowrap
```

| Host | RPi MAC | RPi Model |
|---|---|---|
````

A command longer than 20 characters goes in a code block below the table, not in a table cell. The cell says what it does,
and the block is labelled with its row's name when several rows have one. A command in a table cell does not wrap, because
a wrapped command could read as two. So a long one makes the table scroll sideways, or scroll in a narrow box of its own.

## Drawings: one for each theme

The site has a light and a dark theme, and a drawing on white paper is a bright slab on the dark one. So every
PNG or SVG drawing comes in two, made by its generator from one palette. `<name>` is on
light paper, and `<name>-dark` is on the dark theme's background. The page shows both, each with the class for its theme:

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

The theme shows the one that fits its mode, and the printed booklet takes the light one.

| Picture | How |
|---|---|
| one that links to its full-size file | the class goes on the link, so that the hidden one's link is hidden too: `[![What it shows](sheet.png)](sheet.svg){.only-light}` |
| a `{figure}` | the class goes in `:figclass:`, so that its caption goes with it |
| a photograph with labels or a caption band drawn on it | a drawing: it has a dark twin |
| a plain photograph | the same in both themes, as a `.jpg`: `tools/test_dark_twins.py` asks a dark twin of every `.svg`, and of every `.png` outside `screenshots/` |
| a screenshot of one of our sites | one picture, in a directory named `screenshots/` |

`tools/test_dark_twins.py` fails if a drawing on a page has no dark twin.

## To do notes

The `{todo}` directive is not loaded, so a page that uses it does not build. An open question is
[an issue](../../contributing.md#if-it-fails).
