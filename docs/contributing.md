---
type: how-to
owner: documentation maintainers
reader: someone who wants to correct or add to a docs.fpgas.online page
review: 2027-06-20
---

# How to change these docs

This page takes you from a sentence that is wrong to its correction on docs.fpgas.online. It is for anyone: you need
no access to our repositories. A new page also needs [How to add a page](developer/about-these-docs/add-page.md).

## What you need

- A GitHub account.
- To build the docs on your computer: git, and Python 3.12 or newer with its `venv` module. A fix of a few words needs neither.

## Steps

(find-the-file)=

1. Find the file to change. Many pages here are copies from the repository they are about, and a change made to a copy
   is refused by a test, because the next copy would undo it. A line at the foot of the page, above the links to the previous and the next
   page, tells you which kind you have:

   | The line at the foot | Change |
   |---|---|
   | there is none | the page's file in [fpgas.online-docs](https://github.com/fpgas-online/fpgas.online-docs). Its path under `docs/` is that of the page's address: `packages.html` is `docs/packages.md` |
   | "This page is copied from ..." | the file that the line links to, in that repository |
   | "Part of this page is copied from ..." | for that part, the file or the repository that the line links to; for the rest, the page's file in fpgas.online-docs |
   | "This page is generated from ..." | the file in that repository that holds the words. Search the repository for them. The title and the first paragraph are in [`tools/sync_repos.py`](https://github.com/fpgas-online/fpgas.online-docs/blob/main/tools/sync_repos.py): change them there and in the page alike, because a test compares the two |

   Does the file you found begin with a line that says it is generated? Change what that line names. The Acorn's wiring
   sheets, pin tables and parts lists all come from one such file:
   [Changing the wiring](https://github.com/fpgas-online/fpgas.online-test-designs/blob/main/docs/wiring/acorn/README.md#changing-the-wiring).

2. For a fix of a few words, press the pencil at the top of the page. GitHub opens the right file. If it asks you to
   fork the repository, agree: a fork is your own copy. Change the words, press **Commit changes...**, then **Propose changes**, and go on
   with step 7. Where a part or the whole page is made from another file, open that file on GitHub and press the pencil there.

3. For anything larger, press **Fork** on the repository's page on GitHub. Then clone your fork and make a branch. The
   address here is for fpgas.online-docs:

   ```console
   $ git clone https://github.com/<you>/fpgas.online-docs.git
   $ cd fpgas.online-docs
   $ git switch -c fix-<what>
   ```

4. Change the file. How a link, a wide table or a drawing is written is on
   [Markdown on this site](developer/about-these-docs/markdown.md). The words we avoid are in
   [What a page contains](developer/about-these-docs/page-contents.md#6-words).

5. For a file in fpgas.online-docs, install the tools once, then run the two commands that the check of your pull request
   runs. For a file in another repository, GitHub's **Preview** tab is enough for a change of words, and that repository
   runs its own checks on your pull request.

   ```console
   $ python3 -m venv .venv && . .venv/bin/activate
   $ pip install -r docs/requirements.txt
   $ python -m unittest discover -s tools -p 'test_*.py'
   $ sphinx-build -b html -W --keep-going docs docs/_build/html
   ```

   The tests end with `OK`, the build with `build succeeded`. With `-W` a warning is an error, as it is for us.

6. Start a web server, and look at your page as a reader sees it at `http://localhost:8000`. Stop the server with Ctrl+C:

   ```console
   $ python -m http.server -d docs/_build/html
   ```

   Then commit, and push the branch to your fork. In another repository, name the files you changed in place of
   `docs tools`:

   ```console
   $ git add docs tools
   $ git commit -m "<what was wrong>"
   $ git push -u origin fix-<what>
   ```

7. Open a pull request against `main` of the repository you forked. Say what was wrong and how you know. That is all a
   [small fix](developer/about-these-docs/review.md#a-small-fix) needs.

## Check

What happens after you open a pull request in fpgas.online-docs:

- **The checks run.** On your first pull request they wait until a maintainer lets them start. `build` runs the two commands
  above, then follows every link. A broken link into our own repositories and sites fails it.
- **You can see your page.** The check `docs/readthedocs.org:fpgasonline-docs` links to the whole site built with your change.
- **A maintainer reviews it and merges it**, with a merge commit. You have nothing more to do.
- **It is published.** Read the Docs builds `main` after each merge, as <https://docs.fpgas.online/en/latest/>.

A pull request for a copied page is reviewed and merged in the repository you changed. A daily workflow then copies
the page and opens a pull request here. Your change is published when a maintainer merges that one.

A contributor can skip this paragraph. A maintainer may copy pages by hand instead, from a machine that reaches GitHub
by ssh only. Without `--ssh`, the tool reads GitHub over https. Run it in the docs checkout, with the source clone
beside it, fetched first; its origin must be its `git@github.com:` address. It ends with `up to date`, or with the files it changed and `N file(s) changed`:

```console
$ git -C ../fpgas.online-test-designs fetch origin
$ python tools/sync_repos.py --ssh --repo test-designs --checkout test-designs=../fpgas.online-test-designs
```

## If it fails

- `document isn't included in any toctree`: a new page has no entry on the page above it. See
  [How to add a page](developer/about-these-docs/add-page.md).
- `'myst' cross-reference target not found`: a link to a page or a heading that does not exist, often one that was renamed.
- `test_dark_twins` fails: a drawing has no version for the dark theme. See
  [Drawings](developer/about-these-docs/markdown.md#drawings-one-for-each-theme).
- A fact you could not settle: leave it out of the page. Open an issue in the repository that owns the page, and say what
  would settle it.

## Next

- [How to add a page](developer/about-these-docs/add-page.md)
- [What a page contains](developer/about-these-docs/page-contents.md)
- [Repositories](repositories.md)
- [The roadmap](roadmap.md), where every line has an issue you can work on
