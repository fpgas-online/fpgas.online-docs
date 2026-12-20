#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Tests for tools/review_dates.py, which lists the pages past their review date (rule 10.32).

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import datetime
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_dates as rd  # noqa: E402
import sync_repos as sync  # noqa: E402

D = datetime.date


def page(review: str) -> str:
    return f"---\ntype: how-to\nowner: us\nreader: a visitor\nreview: {review}\n---\n\n# T\n"


class ReviewDates(unittest.TestCase):
    def test_the_date_is_read_from_the_front_matter_only(self):
        self.assertEqual(rd.review_date(page("2027-01-12")), D(2027, 1, 12))
        self.assertEqual(rd.review_date("% a comment\n\n" + page("2027-01-12")), D(2027, 1, 12))
        self.assertIsNone(rd.review_date("# T\n\nreview: 2020-01-01\n"))
        with self.assertRaises(ValueError):
            rd.review_date(page("12 Jan 2027"))

    def test_only_pages_written_here_and_past_their_date_are_listed_oldest_first(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            root = Path(tmp)
            texts = {"a.md": page("2026-12-19"), "b.md": page("2026-12-20"), "c.md": page("2026-11-10"),
                     "d.md": sync.marker(sync.INFRA, "docs/d.md", "This page", "main") + page("2020-01-01"),
                     "e.md": "# No front matter\n"}
            for name, text in texts.items():
                (root / name).write_text(text, encoding="utf-8")
            with mock.patch.object(rd, "DOCS", root):
                found = rd.overdue(sorted(root.glob("*.md")), D(2026, 12, 20))
        self.assertEqual(found, [(D(2026, 11, 10), "c.md"), (D(2026, 12, 19), "a.md")])

    def test_copied_pages_past_their_date_are_counted_apart_by_where_the_date_comes_from(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parent) as tmp:
            root = Path(tmp)
            texts = {"a.md": page("2026-11-10"),
                     "w.md": sync.wrapper_marker(sync.INFRA) + page("2026-11-10"),
                     "v.md": sync.wrapper_marker(sync.INFRA) + page("2027-06-20"),
                     "c.md": sync.marker(sync.INFRA, "docs/c.md", "This page", "main") + page("2026-11-10"),
                     "n.md": sync.marker(sync.INFRA, "docs/n.md", "This page", "main") + "# No front matter\n"}
            for name, text in texts.items():
                (root / name).write_text(text, encoding="utf-8")
            pages = sorted(root.glob("*.md"))
            self.assertEqual(rd.copied_overdue(pages, D(2026, 12, 20)), (1, 1))

    def test_the_report_names_the_copied_pages_that_an_edit_here_cannot_renew(self):
        line, summary = rd.report([(D(2026, 11, 10), "c.md")], 9, (28, 3))
        self.assertTrue(line.endswith(" Besides these, 31 copied pages are past their date, which an edit here cannot "
                                      "renew: 28 wrappers (WRAPPER_REVIEW in tools/sync_repos.py) and 3 copies "
                                      "(their owning repository's file)."), line)
        self.assertIn("31 copied pages", summary)
        self.assertEqual(rd.report([(D(2026, 11, 10), "c.md")], 9, (0, 0))[0],
                         rd.report([(D(2026, 11, 10), "c.md")], 9)[0])

    def test_the_report_has_one_line_and_a_list_by_date(self):
        line, summary = rd.report([(D(2026, 11, 10), "c.md"), (D(2026, 11, 10), "f.md"), (D(2026, 12, 19), "a.md")], 9)
        self.assertEqual(line, "3 of 9 pages written here are past their review date; the oldest is 2026-11-10. "
                               "`python tools/review_dates.py` lists them, as does the job's summary.")
        self.assertIn("### 2026-11-10, 2 pages\n\n- `c.md`\n- `f.md`\n\n", summary)
        self.assertIn("### 2026-12-19, 1 page\n\n- `a.md`\n", summary)
        self.assertEqual(rd.report([], 9), ("", ""))


if __name__ == "__main__":
    unittest.main()
