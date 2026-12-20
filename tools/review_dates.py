#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Rule 10.32 of docs/developer/about-these-docs/page-contents.md: list each page written here whose review date has
passed. A page past its date fails nothing: it is still a page, and the run only says which ones are due.

In a GitHub Actions run it writes one warning on the run and the list into the job's summary; elsewhere it prints the
list. A review date that is no date fails `tools/test_page_rules.py`, and stops this script.

Run: python tools/review_dates.py
"""

import datetime
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_page_rules import DOCS, FRONT_MATTER, COMMENTS, copied, files  # noqa: E402
import sync_repos  # noqa: E402

REVIEW = re.compile(r"(?m)^review:(.*)$")
WRAPPER = "from its row in WRAPPERS"  # in the comment tools/sync_repos.py puts on a wrapper page


def review_date(text: str) -> datetime.date | None:
    """The review date in a page's front matter; None for a page without one."""
    m = FRONT_MATTER.match(COMMENTS.sub("", text))
    found = REVIEW.search(m[1]) if m else None
    return datetime.date.fromisoformat(found[1].strip()) if found else None


def overdue(pages: list[Path], today: datetime.date) -> list[tuple[datetime.date, str]]:
    """The review date and the name of each page written here whose review date is before today, oldest first."""
    found = []
    for page in pages:
        text = page.read_text(encoding="utf-8")
        if copied(text):
            continue
        date = review_date(text)
        if date and date < today:
            found.append((date, str(page.relative_to(DOCS))))
    return sorted(found)


def copied_overdue(pages: list[Path], today: datetime.date) -> tuple[int, int]:
    """How many pages the sync wrote are past their review date: the wrappers, whose date is WRAPPER_REVIEW in
    tools/sync_repos.py, and the other copies, whose date is their owning repository's. An edit here renews neither."""
    wrappers = copies = 0
    for page in pages:
        text = page.read_text(encoding="utf-8")
        if not copied(text):
            continue
        date = review_date(text)
        if date and date < today:
            if WRAPPER in text.split("\n# ", 1)[0]:
                wrappers += 1
            else:
                copies += 1
    return wrappers, copies


def report(found: list[tuple[datetime.date, str]], total: int, copies: tuple[int, int] = (0, 0)) -> tuple[str, str]:
    """The one-line warning and the Markdown list for the summary; copies is what copied_overdue() counts."""
    if not found:
        return "", ""
    besides = ""
    if sum(copies):
        besides = (f" Besides these, {sum(copies)} copied pages are past their date, which an edit here cannot renew: "
                   f"{copies[0]} wrappers (WRAPPER_REVIEW in tools/sync_repos.py) and {copies[1]} copies (their "
                   f"owning repository's file).")
    dates = {}
    for date, name in found:
        dates.setdefault(date, []).append(name)
    line = (f"{len(found)} of {total} pages written here are past their review date; the oldest is "
            f"{found[0][0].isoformat()}. `python tools/review_dates.py` lists them, as does the job's summary.{besides}")
    lines = ["## Pages past their review date", "", f"{len(found)} of {total} pages written here.{besides}", ""]
    for date, names in dates.items():
        lines += [f"### {date.isoformat()}, {len(names)} page{'' if len(names) == 1 else 's'}", ""]
        lines += [f"- `{name}`" for name in names] + [""]
    return line, "\n".join(lines)


def main() -> int:
    pages = files("*.md")
    total = sum(not copied(p.read_text(encoding="utf-8")) for p in pages)
    today = datetime.date.today()
    line, summary = report(overdue(pages, today), total, copied_overdue(pages, today))
    if not line:
        print(f"No page of the {total} written here is past its review date.")
        return 0
    summary_file = os.environ.get("GITHUB_STEP_SUMMARY")
    if os.environ.get("GITHUB_ACTIONS") == "true" and summary_file:
        print(f"::warning title=Review dates::{line}")
        with open(summary_file, "a", encoding="utf-8") as f:
            f.write(summary)
    else:
        print(line)
        print(summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
