---
type: how-to
owner: documentation maintainers
reader: someone adding a page to docs.fpgas.online
review: 2026-11-10
---

# How to add a page

This page adds a page to fpgas.online-docs and to the menu. It is for someone who has the repository on their computer, from
[How to change these docs](../../contributing.md). It does not say how to write each type of page. That is on
[What a page contains](page-contents.md).

## What you need

- A clone of your fork, and the docs' tools installed ([steps 3 and 5](../../contributing.md#steps)).
- One reader and one task or question for the page.

## Steps

1. Check that the page belongs in fpgas.online-docs. A page about one repository's code goes in that repository
   ([Where a page lives](structure.md#where-a-page-lives)). Such a page reaches this site only through a row in
   [`tools/sync_repos.py`](https://github.com/fpgas-online/fpgas.online-docs/blob/main/tools/sync_repos.py). Once the page is
   merged there, open a pull request here that adds its row, and a row for each picture on it. Some things belong on no page:

   - what the code already says plainly: write down the surprise, not the syntax;
   - a list of hosts that a tool writes: link to the tool;
   - a password or a key, and anything that is true only until the next deploy;
   - a plan, a question or a record of work ([their homes](page-contents.md#2-content-with-another-home)).

2. Choose the page's section and its type, from [The structure of the documentation](structure.md). Make the file in that section's
   directory under `docs/`, with a short name in lower case.

3. Write the front matter, then the title, then one to three sentences: what the page covers, for whom, and what it
   leaves out. The type is `tutorial`, `how-to`, `reference`, `explanation` or `landing`:

   ```markdown
   ---
   type: how-to
   owner: documentation maintainers
   reader: someone with an Arty on the bench and no cable yet
   review: 2027-06-01
   ---

   # How to make the Arty's cable
   ```

4. Open the index page above yours, the `index.md` of its directory. Add a line that links your page, in the reader's
   order of work. Add the file's name, without `.md`, to the `toctree` at the end of that page. The line shows the page on the
   index, the `toctree` entry puts it in the menu.

5. Write the page. [Markdown on this site](markdown.md) has what differs from plain Markdown.

## Check

Run the two commands of [step 5](../../contributing.md#steps). Open the page from the menu, at the width of a phone
too, in the light and the dark theme.

## If it fails

- `document isn't included in any toctree`: the `toctree` entry of step 4 is missing.
- `toctree contains reference to nonexisting document`: the entry is not the file's path from the index page, or it ends in `.md`.

## Next

- [Review of a page](review.md): what is asked of a new page
- [How to change these docs](../../contributing.md#steps): commit, push and open the pull request
