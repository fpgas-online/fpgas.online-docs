#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""A file that the sync copied here has the text that the sync wrote: a change made to the copy by hand would be
undone by the next sync without a word.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import hashlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_repos as s  # noqa: E402


def wrong(sums, root):
    """[what is wrong] with the copied files under `root`, by the text of a SUMS file."""
    found = []
    for path, digest in s.read_sums(sums).items():
        file = root / path
        if not file.is_file():
            found.append(f"{path} is gone")
        elif hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            found.append(f"{path} was changed here")
    return found


class CopiedFiles(unittest.TestCase):
    def test_no_copied_file_was_changed_by_hand(self):
        found = wrong(s.SUMS.read_text(), s.DOCS)
        self.assertEqual(found, [], "\nThese files are copies, and the next sync undoes a change made here. Change the "
                                    "file that the comment at its top, or the SOURCE file beside it, names. Then run "
                                    "`python tools/sync_repos.py`:\n  " + "\n  ".join(found))

    def test_every_copied_file_is_listed(self):
        wrappers = {w.dest for repo in s.REPOS.values() for w in repo.WRAPPERS}
        copied = {d for repo in s.REPOS.values() for d in repo.dests()} - wrappers
        self.assertEqual(sorted(s.read_sums(s.SUMS.read_text())), sorted(copied), "\nA row of tools/sync_repos.py was added "
                         "or removed. Run `python tools/sync_repos.py` and commit what it writes, with docs/copied-files.sha256.")

    def test_a_change_and_a_missing_file_are_found(self):
        path = next(iter(s.read_sums(s.SUMS.read_text())))
        self.assertEqual(wrong(f"{'0' * 64}  {path}\n{'0' * 64}  docs/not-there.md\n", s.DOCS),
                         [f"{path} was changed here", "docs/not-there.md is gone"])

    def test_a_repository_that_failed_keeps_its_lines_and_a_wrapper_gets_none(self):
        repo = next(r for r in s.REPOS.values() if r.WRAPPERS)
        kept = next(iter(s.read_sums(s.SUMS.read_text())))
        new, wrapper = s.DOCS / "docs/zz-new.md", s.DOCS / repo.WRAPPERS[0].dest
        text = s.sums_text(f"{'1' * 64}  {kept}\n{'2' * 64}  docs/zz-removed.md\n", [(repo, {new: b"x", wrapper: b"y"})])
        self.assertEqual(s.read_sums(text), {kept: "1" * 64, "docs/zz-new.md": hashlib.sha256(b"x").hexdigest()})


if __name__ == "__main__":
    unittest.main()
