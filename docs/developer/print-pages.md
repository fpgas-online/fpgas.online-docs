---
type: how-to
owner: documentation maintainers
reader: someone who needs pages of docs.fpgas.online on paper
review: 2026-11-10
---

# How to print pages of these docs

This page makes one PDF, on A4 or US Letter, from pages of docs.fpgas.online. It is for someone who needs them at the
bench. The pages come from the live site, so to change the print you [change the page](../contributing.md) and publish it.

## What you need

- A clone of [fpgas.online-docs](https://github.com/fpgas-online/fpgas.online-docs), and [uv](https://docs.astral.sh/uv/).
- `google-chrome-stable`.
- `pdftotext`, `pdfinfo` and `pdfunite`, from the package `poppler-utils`.

## Steps

1. Name the pages by their paths on the site. To print only some sections of a page, add `#` and the anchors of those
   sections, with commas between them.

2. Run the tool:

   ```console
   $ uv run tools/print_pages.py --paper A4 --title "Wiring an Acorn to a Raspberry Pi 5" \
       --output acorn-pi5.pdf boards/acorn/setup/rpi-5/parts "boards/acorn/setup/rpi-5/wiring#p2-serial-pair-and-spare-gpios,p1-jtag"
   ```

3. For notes on the cover, a last sheet, or other PDFs added at the end, see the options in
   `uv run tools/print_pages.py --help`. An added PDF keeps its own page numbers, and must already be on the paper you
   chose.

## Check

- The cover lists the sheet that each chapter starts on.
- Each chapter carries its page's address and the commit the site was built from. The foot of every sheet carries the
  commit and a page number.
- The links in a chapter are numbered, with their addresses at its end.
- A wide drawing is small in the text, and once at full size on a landscape sheet at the end of its chapter. The line
  under the small one names that sheet. Wide is 1200 pixels for an SVG, or for a picture linked to an SVG that wide, and 2400 for any other picture.

## If it fails

- The run stops at a section: the page has no such anchor. Open the page and copy the anchor from the heading's link.
- The run stops at an added PDF: it is not on the paper you chose.

## Next

- [How to change these docs](../contributing.md)
