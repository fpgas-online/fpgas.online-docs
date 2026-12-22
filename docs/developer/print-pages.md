---
type: how-to
owner: documentation maintainers
reader: someone who needs pages of docs.fpgas.online on paper
review: 2027-06-22
---

# How to print pages of these docs

This page makes one PDF, on A4 or US Letter, from pages of docs.fpgas.online. It is for someone who needs them at the
bench. The pages come from the live site, so to change the print you [change the page](../contributing.md) and publish it.

## What you need

- A clone of [fpgas.online-docs](https://github.com/fpgas-online/fpgas.online-docs), and [uv](https://docs.astral.sh/uv/).
- `google-chrome-stable`.
- `pdftotext`, `pdfinfo` and `pdfunite`, from the package `poppler-utils`.

## Steps

1. Name the pages by their paths on the site, adding `#` and the anchors of sections, with commas, to print only those.

2. From the root of your clone, run the tool:

   ```console
   $ uv run tools/print_pages.py --paper A4 --title "Wiring an Acorn to a Raspberry Pi 5" \
       --output acorn-pi5.pdf boards/acorn/setup/rpi-5/parts "boards/acorn/setup/rpi-5/wiring#p2-serial-pair-and-spare-gpios,p1-jtag"
   ```

Other options of the tool are listed by `uv run tools/print_pages.py --help`. An added PDF keeps its own page numbers,
and must already be on the paper you chose. The table gives each option and what it does.

| Option | What it does |
|---|---|
| `--cover-notes FILE` | adds a box to the cover: the file's first line is its heading, and each later line an item |
| `--last-sheet FILE` | adds a sheet after the pages, with a box in the same form |
| `--append PDF` | puts a PDF after the printed pages, unchanged; it may be given more than once |
| `--no-link-lists` | leaves the links unnumbered, with no list of addresses at each chapter's end |
| `--keep-html` | keeps the joined page beside the PDF: `x.pdf.html` for `x.pdf` |

## Check

The run ends with `wrote` and the full path of the `--output` file, such as `wrote /home/you/fpgas.online-docs/acorn-pi5.pdf`. Chrome may print lines that start
`ERROR:dbus` before it, and the PDF is still written. Then look for these in the PDF:

- The cover lists the sheet that each chapter starts on.
- Each chapter carries its page's address and the commit the site was built from. The foot of every sheet carries the
  commit and a page number.
- The links in a chapter are numbered, with their addresses at its end.
- A wide drawing is small in the text, and once at full size on a landscape sheet at the end of its chapter. The line
  under the small one names that sheet. Wide is 1200 pixels for an SVG, or for a picture linked to an SVG that wide, and 2400 for any other picture.

## If it fails

- The run stops with `… no section #<anchor>`: the page has no such anchor. Open the page and copy the anchor from the
  heading's link.
- The run stops with `--append …: page 1 is … not A4`: the added PDF is not on the paper you chose.

## Next

- [How to change these docs](../contributing.md)
