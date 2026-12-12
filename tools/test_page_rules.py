#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Rules 1.3 and 5.10 of docs/developer/about-these-docs/page-contents.md: every page written here says what it is and who
it is for, and every picture has alternative text that a screen reader can read out in one go.

A copied page's text belongs to its own repository, so only its pictures are looked at here.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import datetime
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sync_repos as sync  # noqa: E402

DOCS = Path(__file__).resolve().parent.parent / "docs"
# superpowers holds plans, and generated the parts that pages include: neither is a page.
NOT_PAGES = {"superpowers", "_build", "_templates", "generated"}
TYPES = {"tutorial", "how-to", "reference", "explanation", "landing"}
KEYS = ("type", "owner", "reader", "review")
ALT_LIMIT = 150

FRONT_MATTER = re.compile(r"\A\s*---\n(.*?)\n---\n", re.S)
COMMENTS = re.compile(r"\A(?:% .*\n|\s*\n)+")
FENCE = re.compile(r"^[ >]*(`{3,}|~{3,}|:{3,})\s*(?:\{([\w-]+)\})?(.*)$")
# The directives whose content is code, where a picture's Markdown is an example and not a picture.
CODE = {"code", "code-block", "code-cell", "literalinclude", "mermaid"}
PICTURE = {"figure", "image"}
ALT = re.compile(r"^[ >]*:alt:(.*)$")
OPTION_OR_END = re.compile(r"^[ >]*(?::[\w-]+:.*)?$")
IMAGE = re.compile(r"!\[((?:[^\[\]]|\[[^\]]*\])*)\]\(")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")
HTML_IMAGE = re.compile(r"<img\b[^>]*>?")
# Ways to show a picture whose text this file does not read. No page uses one.
UNREAD = re.compile(r"!\[[^\]]*\]\[|<img\b[^>]*$|^[ >]*\.\. (?:image|figure)::")
HTML_ALT = re.compile(r"""\balt=(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""")


def front_matter_faults(text: str) -> list[str]:
    """What is wrong with the front matter of a page, in words."""
    m = FRONT_MATTER.match(COMMENTS.sub("", text))
    if not m:
        return ["no front matter"]
    values = dict(line.split(":", 1) for line in m[1].splitlines() if ":" in line)
    values = {key: value.strip() for key, value in values.items()}
    faults = [f"no {key}" for key in KEYS if not values.get(key)]
    if values.get("type") and values["type"] not in TYPES:
        faults.append(f"type {values['type']} is none of {', '.join(sorted(TYPES))}")
    if values.get("review"):
        try:
            datetime.date.fromisoformat(values["review"])
        except ValueError:
            faults.append(f"review {values['review']} is no date like 2027-01-31")
    return faults


def alternative_texts(text: str) -> list[tuple[int, str]]:
    """The line and the alternative text of each picture outside code; an empty text when it has none.

    Fences are followed line by line: the closing fence of one picture looks like the opening fence of a code block."""
    found = []
    open_fences = []  # (fence, directive) of each block this line is in
    in_alt = False
    for number, line in enumerate(text.splitlines(), 1):
        fence = FENCE.match(line)
        inside = open_fences[-1] if open_fences else ("", None)
        closes = fence and not fence[2] and not fence[3].strip() and inside[0] and fence[1].startswith(inside[0])
        if closes:
            open_fences.pop()
            in_alt = False
        elif inside[0] and (inside[1] is None or inside[1] in CODE):
            continue
        elif fence and (fence[2] or fence[1][0] != ":"):
            open_fences.append((fence[1], fence[2]))
            if fence[2] in PICTURE:
                found.append([number, ""])
        elif inside[1] in PICTURE and (alt := ALT.match(line)):
            found[-1][1] = alt[1]
            in_alt = True
        elif in_alt and not OPTION_OR_END.match(line):
            found[-1][1] += " " + line.strip(" >")
        else:
            in_alt = False
            line = INLINE_CODE.sub("", line)
            if UNREAD.search(line):
                raise ValueError(f"line {number}: write the picture as a {{figure}} or {{image}}, or as ![text](file), "
                                 "so that its alternative text can be checked")
            found += [[number, m[1]] for m in IMAGE.finditer(line)]
            for m in HTML_IMAGE.finditer(line):
                alt = HTML_ALT.search(m[0])
                found.append([number, (alt[1] or alt[2] or alt[3] or "") if alt else ""])
    return [(number, " ".join(alt.split())) for number, alt in found]


def picture_faults(path: Path) -> list[str]:
    """What is wrong with the alternative texts of a file, in words."""
    name = path.relative_to(DOCS)
    try:
        texts = alternative_texts(path.read_text(encoding="utf-8"))
    except ValueError as error:
        return [f"{name}: {error}"]
    return [f"{name}:{line}: " + (f"the alternative text has {len(alt)} characters; the limit is {ALT_LIMIT}" if alt else
                                  "the picture has no alternative text")
            for line, alt in texts if not 0 < len(alt) <= ALT_LIMIT]


def files(*patterns: str) -> list[Path]:
    """The files under docs/ that a page is made of."""
    return sorted(p for pattern in patterns for p in DOCS.rglob(pattern) if not NOT_PAGES & set(p.relative_to(DOCS).parts))


def copied(text: str) -> bool:
    """Whether the sync wrote this file: its comment stands at the top, after the front matter and not in the text."""
    return bool(sync.OUR_COMMENT.search(re.split(r"(?m)^# ", text, maxsplit=1)[0]))


class FrontMatter(unittest.TestCase):
    GOOD = "---\ntype: how-to\nowner: us\nreader: a visitor\nreview: 2027-01-12\n---\n\n# T\n"

    def test_a_whole_one_is_good_below_a_comment_too(self):
        self.assertEqual(front_matter_faults(self.GOOD), [])
        self.assertEqual(front_matter_faults("% Ours.\n\n" + self.GOOD), [])

    def test_each_fault_is_found(self):
        self.assertEqual(front_matter_faults("# T\n\n---\n"), ["no front matter"])
        self.assertEqual(front_matter_faults(self.GOOD.replace("a visitor", "")), ["no reader"])
        self.assertEqual(front_matter_faults(self.GOOD.replace("how-to", "guide")), ["type guide is none of explanation, how-to, landing, reference, tutorial"])
        self.assertEqual(front_matter_faults(self.GOOD.replace("2027-01-12", "12 Jan 2027")), ["review 12 Jan 2027 is no date like 2027-01-31"])

    def test_a_page_that_shows_the_sync_s_comment_is_not_taken_for_a_copy(self):
        comment = sync.marker(sync.INFRA, "docs/a.md", "This page", "main")
        self.assertTrue(copied(comment + "# T\n"))
        self.assertFalse(copied("# T\n\n" + comment))

    def test_every_page_written_here_has_it(self):
        ours = [p for p in files("*.md") if not copied(p.read_text(encoding="utf-8"))]
        self.assertTrue(ours)
        found = [f"{p.relative_to(DOCS)}: {', '.join(faults)}" for p in ours
                 if (faults := front_matter_faults(p.read_text(encoding="utf-8")))]
        self.assertEqual(found, [])


class AlternativeText(unittest.TestCase):
    def test_every_way_to_show_a_picture_is_read(self):
        text = ("```{figure} a.png\n:alt: One\n  two\n:width: 3\n\nA caption.\n```\n"
                "1. Step\n\n   :::{image} b.png\n   :alt: Three\n   :::\n"
                "![Four [4]](c.png) <img src=\"d.png\" alt=\"Five\">\n")
        self.assertEqual(alternative_texts(text), [(1, "One two"), (10, "Three"), (13, "Four [4]"), (13, "Five")])

    def test_a_picture_without_it_is_found_and_code_is_left_alone(self):
        self.assertEqual(alternative_texts("```{figure} a.png\nA caption.\n```\n![](b.png)\n<img src=\"c\">\n"),
                         [(1, ""), (4, ""), (5, "")])
        self.assertEqual(alternative_texts("```text\n![](b.png)\n```\n"), [])
        self.assertEqual(alternative_texts("```{code-block} md\n![](b.png)\n```\n"), [])
        self.assertEqual(alternative_texts("Write `![](b.png)` or `<img`.\n"), [])

    def test_a_picture_after_another_is_read(self):
        """The first one's closing fence must not open a code block that hides the second."""
        one = "```{image} a.svg\n:alt: Light\n:class: only-light\n```\n"
        self.assertEqual(alternative_texts(one + "\n" + one.replace("Light", "Dark") + "\n```text\n![](b.png)\n```\n![](c.png)\n"),
                         [(1, "Light"), (6, "Dark"), (14, "")])

    def test_a_way_to_show_a_picture_that_is_not_read_is_refused(self):
        for text in ("![a][r]\n", "<img\n src=\"a.svg\" alt=\"A\">\n", "```{eval-rst}\n.. image:: a.svg\n```\n"):
            with self.assertRaisesRegex(ValueError, "write the picture as"):
                alternative_texts(text)
        self.assertEqual(alternative_texts("<img src=a.svg alt=A>\n"), [(1, "A")])

    def test_a_picture_inside_a_note_is_read(self):
        self.assertEqual(alternative_texts("````{note}\n```{figure} a.png\n```\n![](b.png)\n````\n"), [(2, ""), (4, "")])

    def test_every_picture_has_one_that_is_short_enough(self):
        parts = files("*.md", "*.inc")
        self.assertTrue(any(alternative_texts(p.read_text(encoding="utf-8")) for p in parts if p.suffix == ".md"))
        self.assertTrue(any(alternative_texts(p.read_text(encoding="utf-8")) for p in parts if p.suffix == ".inc"))
        self.assertEqual([fault for p in parts for fault in picture_faults(p)], [])


if __name__ == "__main__":
    unittest.main()
