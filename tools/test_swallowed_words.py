#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""A placeholder such as <serial> in running text is an HTML tag to a browser, which shows nothing in its place. Inside
code it is safe. The build does not warn, so this test finds each one.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import re
import unittest
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
NOT_PAGES = {"superpowers", "_build", "_templates"}
# The HTML that a page may use on purpose.
HTML = set("a b br details div em figcaption figure i img kbd li ol p pre small span strong sub summary sup svg table tbody "
           "td th thead tr u ul".split())
TAG = re.compile(r"(?<!\\)</?([A-Za-z][\w-]*)(?![\w-]*:)[^>\n]*>")


def _blank(m: re.Match) -> str:
    return re.sub(r"[^\n]", " ", m[0])


def swallowed(text: str) -> list[tuple[int, str]]:
    """The line and the text of each tag outside code and comments that is no HTML we use."""
    text = re.sub(r"(?ms)^[ >]*(`{3,}|~{3,}).*?^[ >]*\1", _blank, text)
    text = re.sub(r"(?s)<!--.*?-->", _blank, text)
    text = re.sub(r"(?m)^% .*", "", text)
    text = re.sub(r"(?s)(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)", _blank, text)
    return [(text.count("\n", 0, m.start()) + 1, m[0]) for m in TAG.finditer(text) if m[1].lower() not in HTML]


class SwallowedWords(unittest.TestCase):
    def test_a_placeholder_in_running_text_is_found(self):
        self.assertEqual(swallowed('One\na link "<shuttle> chip page"\n'), [(2, "<shuttle>")])

    def test_code_comments_links_and_our_html_are_left_alone(self):
        self.assertEqual(swallowed("`tt-<serial>` ``a ` <b-c>``\n\n```\n<you>\n```\n<!-- <x> -->\n% <y>\n"
                                   "<https://fpgas.online> <br> <a id=\"x\"></a> \\<z>\n"), [])

    def test_no_page_has_one(self):
        pages = [p for p in sorted(DOCS.rglob("*")) if p.suffix in (".md", ".inc")
                 and not NOT_PAGES & set(p.relative_to(DOCS).parts)]
        self.assertTrue(pages)
        found = [f"{p.relative_to(DOCS)}:{line}: {tag}" for p in pages for line, tag in swallowed(p.read_text(encoding="utf-8"))]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
