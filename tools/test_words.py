#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Rules 6.1 and 6.3 of docs/developer/about-these-docs/page-contents.md: no banned word and no forbidden phrase on a
page written here. The lists are read from those two rows of the page, so the page and this test cannot disagree.

Code, comments, link targets and text in double quotes are left alone: the first three are not read as prose, and a
quotation is somebody else's words. A copied page's text belongs to its own repository, so it is not looked at here.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_page_rules import CODE, DOCS, FENCE, copied, files  # noqa: E402

RULES = DOCS / "developer" / "about-these-docs" / "page-contents.md"
# Phrases that contain a banned word and mean something else.
ALLOWED = ("as soon as",)


def _blank(m: re.Match) -> str:
    return re.sub(r"[^\n]", " ", m[0])


def listed(rule: str, text: str) -> list[str]:
    """The words in code spans on the row of rule `rule` ("6.1") of the page."""
    row = re.search(r"(?m)^\|\s*\*\*" + re.escape(rule) + r"\*\*[^|]*\|(.*)\|\s*$", text)
    if not row:
        raise ValueError(f"page-contents.md has no row for rule {rule}")
    return re.findall(r"`([^`]+)`", row[1])


def fences(text: str) -> str:
    """The text with code blocks and the fence markers of directives blanked, followed line by line.

    A directive's closing fence looks like the opening fence of a code block, so a fence closes only the block that is
    open. A directive's title, after its `{name}`, is prose and stays."""
    out = []
    open_fences = []  # (fence, directive) of each block this line is in
    for line in text.split("\n"):
        fence = FENCE.match(line)
        inside = open_fences[-1] if open_fences else ("", None)
        closes = fence and not fence[2] and not fence[3].strip() and inside[0] and fence[1].startswith(inside[0])
        if closes:
            open_fences.pop()
            out.append("")
        elif inside[0] and (inside[1] is None or inside[1] in CODE):
            out.append("")
        elif fence and (fence[2] or fence[1][0] != ":"):
            open_fences.append((fence[1], fence[2]))
            out.append("" if fence[2] is None or fence[2] in CODE else " " * (len(line) - len(fence[3])) + fence[3])
        elif fence:
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


def prose(text: str) -> str:
    """The text with everything that is not our prose blanked out, line for line."""
    text = re.sub(r"\A\s*---\n.*?\n---\n", _blank, text, flags=re.S)
    text = fences(text)
    text = re.sub(r"(?s)<!--.*?-->", _blank, text)
    text = re.sub(r"(?m)^% .*", _blank, text)
    text = re.sub(r"(?m)^\([^)\s]+\)=\s*$", _blank, text)  # a MyST label
    text = re.sub(r"(?s)(?<!`)(`+)(?!`)(?:(?!\n[ >]*\n).)+?(?<!`)\1(?!`)", _blank, text)  # within a paragraph
    text = re.sub(r"\]\([^)\n]*\)", _blank, text)  # link targets
    text = re.sub(r"(?m)^[ >]*:[\w-]+:.*$", _blank, text)  # directive options: :alt: is checked as alt text
    # A quotation, within a paragraph: it opens after a space and closes before one or a mark, so that an inch mark
    # (5" cable) does not open one.
    text = re.sub(r'(?s)(?<![^\s(\[])"(?:(?!\n[ >]*\n)[^"])+"(?=[\s.,;:!?)\]]|\Z)', _blank, text)
    text = re.sub(r"(?s)“(?:(?!\n[ >]*\n)[^”])+”", _blank, text)
    for phrase in ALLOWED:
        text = re.sub(r"\s+".join(map(re.escape, phrase.split())), _blank, text, flags=re.I)
    return text


def pattern(word: str) -> re.Pattern:
    """`word` as a whole word or phrase, in any case but for a word written in capitals, such as TODO."""
    end = r"(?![\w-])" if word[-1].isalnum() else ""
    return re.compile(r"(?<![\w-])" + re.escape(word) + end, 0 if word.isupper() else re.I)


def faults(text: str, words: list[str]) -> list[tuple[int, str]]:
    """The line and the word of each banned word or forbidden phrase in our prose."""
    clean = prose(text)
    found = [(clean.count("\n", 0, m.start()) + 1, word) for word in words for m in pattern(word).finditer(clean)]
    return sorted(found)


class Words(unittest.TestCase):
    WORDS = ["just", "e.g.", "TODO", "not yet"]

    def test_the_lists_are_read_from_the_page(self):
        text = RULES.read_text(encoding="utf-8")
        self.assertIn("simply", listed("6.1", text))
        self.assertIn("e.g.", listed("6.1", text))
        self.assertIn("TODO", listed("6.3", text))
        self.assertIn("not yet", listed("6.3", text))
        with self.assertRaisesRegex(ValueError, "no row for rule 6.9"):
            listed("6.9", text)

    def test_each_is_found_as_a_whole_word_in_any_case(self):
        self.assertEqual(faults("Just this.\nUse it, e.g. here.\nIt is not yet done.\n", self.WORDS),
                         [(1, "just"), (2, "e.g."), (3, "not yet")])
        self.assertEqual(faults("justice, adjust, just-in-time, a todo list\n", self.WORDS), [])
        self.assertEqual(faults("TODO: this\n", self.WORDS), [(1, "TODO")])

    def test_code_comments_links_quotes_and_options_are_left_alone(self):
        text = ("---\nreader: just us\n---\n`just` ``e.g. ``\n```text\njust\n```\n```{code-block} sh\njust\n```\n"
                "<!-- TODO -->\n% just\n[a page](just.md)\nhe said \"it is just so\"\n:::{figure} a.png\n:alt: just\n:::\n")
        self.assertEqual(faults(text, self.WORDS), [])

    def test_a_directive_s_text_is_read(self):
        self.assertEqual(faults("```{note}\nJust this.\n```\n", self.WORDS), [(2, "just")])
        self.assertEqual(faults("```{note}\nA.\n```\nJust prose.\n```{note}\nB.\n```\n", self.WORDS), [(4, "just")])
        self.assertEqual(faults("```{admonition} Just a title\nA.\n```\n:::{admonition} Just a title\nA.\n:::\n",
                                self.WORDS), [(1, "just"), (4, "just")])
        self.assertEqual(faults("````{note}\n```text\njust\n```\nJust prose.\n````\n", self.WORDS), [(5, "just")])

    def test_an_inch_mark_opens_no_quotation_and_a_quotation_may_break_a_line(self):
        self.assertEqual(faults('a 5" cable, just do it, a 4" wire\n', self.WORDS), [(1, "just")])
        self.assertEqual(faults('he said "it is\njust so", and (\"e.g. this\")\n', self.WORDS), [])
        self.assertEqual(faults('"one"\n\njust "two"\n', self.WORDS), [(3, "just")])

    def test_a_label_is_no_prose(self):
        self.assertEqual(faults("(just)=\n# A heading\n", self.WORDS), [])

    def test_each_allowed_phrase_is_named_on_the_page(self):
        row = re.search(r"(?m)^\|\s*\*\*6\.1\*\*.*$", RULES.read_text(encoding="utf-8"))[0]
        for phrase in ALLOWED:
            self.assertIn(phrase, row)

    def test_a_phrase_that_means_something_else_is_left_alone(self):
        self.assertEqual(faults("as soon as it connects, as\nsoon as\n", ["soon"]), [])
        self.assertEqual(faults("It comes soon.\n", ["soon"]), [(1, "soon")])

    def test_no_page_written_here_has_one(self):
        rules = RULES.read_text(encoding="utf-8")
        words = listed("6.1", rules) + listed("6.3", rules)
        ours = [p for p in files("*.md", "*.inc") if not copied(p.read_text(encoding="utf-8"))]
        self.assertTrue(ours)
        found = [f"{p.relative_to(DOCS)}:{line}: {word}" for p in ours
                 for line, word in faults(p.read_text(encoding="utf-8"), words)]
        self.assertEqual(found, [])


if __name__ == "__main__":
    unittest.main()
