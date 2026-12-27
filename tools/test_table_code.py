#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Only the code in a table's message column (its header one of MESSAGE_HEADERS) is marked message-code and may
wrap at its spaces; every other code span in a table, however long, stays on one line (docs/_ext/table_code.py).

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import re
import sys
import unittest
from pathlib import Path

try:
    from docutils import nodes
except ImportError:  # the extension runs inside Sphinx: without docutils (pip install -r docs/requirements.txt)
    raise unittest.SkipTest("needs docutils, from docs/requirements.txt")

DOCS = Path(__file__).resolve().parent.parent / "docs"
sys.path.insert(0, str(DOCS / "_ext"))
import table_code  # noqa: E402

MESSAGE = "jtag fail: device DNA over P1 JTAG reads 0x0: the DNA port is not being read"
COMMAND = "sudo fpgas-acorn-verify --no-publish --test p2-serial"


def code(text: str) -> nodes.literal:
    return nodes.literal(text, text)


def cell(*children: nodes.Node) -> nodes.entry:
    return nodes.entry("", nodes.paragraph("", "", *children))


def table(header: list[nodes.entry], *rows: list[nodes.entry], classes: tuple[str, ...] = ()) -> nodes.table:
    head = nodes.thead("", nodes.row("", *header))
    body = nodes.tbody("", *(nodes.row("", *row) for row in rows))
    return nodes.table("", nodes.tgroup("", head, body), classes=list(classes))


def marked(node: nodes.Node) -> list[str]:
    return [lit.astext() for lit in node.findall(nodes.literal) if "message-code" in lit["classes"]]


class MessageColumn(unittest.TestCase):
    def test_the_message_column_is_marked_and_the_other_is_not(self):
        t = table([cell(nodes.Text("The failing line")), cell(nodes.Text("Look at"))],
                  [cell(code(MESSAGE)), cell(code(COMMAND))])
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [MESSAGE])

    def test_a_word_without_a_space_is_not_marked(self):
        t = table([cell(nodes.Text("It says")), cell(nodes.Text("Meaning"))],
                  [cell(code("0x1ffffffffffffff"), nodes.Text(" or "), code("no device found")), cell()])
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), ["no device found"])

    def test_code_inside_a_link_is_marked(self):
        link = nodes.reference("", "", code(MESSAGE), refuri="#x")
        t = table([cell(nodes.Text("It says")), cell(nodes.Text("Meaning"))], [cell(link), cell()])
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [MESSAGE])

    def test_code_in_a_header_cell_is_not_marked(self):
        t = table([cell(nodes.Text("It says")), cell(code("rpi-hwid labels --this-host"))], [cell(), cell()])
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [])

    def test_a_nowrap_table_is_not_marked(self):
        t = table([cell(nodes.Text("It says"))], [cell(code(MESSAGE))], classes=("nowrap",))
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [])

    def test_a_long_command_is_not_marked_unless_its_table_opts_in(self):
        t = table([cell(nodes.Text("Command")), cell(nodes.Text("Does"))], [cell(code(COMMAND)), cell(code(MESSAGE))])
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [])

    def test_a_table_without_a_header_is_not_marked(self):
        t = nodes.table("", nodes.tgroup("", nodes.tbody("", nodes.row("", cell(code(MESSAGE))))))
        table_code.mark_message_code(t)
        self.assertEqual(marked(t), [])

    def test_a_spanned_cell_in_a_message_table_is_refused(self):
        spanned = cell(code(MESSAGE))
        spanned["morecols"] = 1
        t = table([cell(nodes.Text("It says")), cell(nodes.Text("Meaning"))], [spanned])
        with self.assertRaises(ValueError):
            table_code.mark_message_code(t)


def long_whole(node: nodes.Node) -> list[str]:
    return [lit.astext() for lit in node.findall(nodes.literal) if "long-whole" in lit["classes"]]


class LongWholeCode(unittest.TestCase):
    """Whole code longer than WHOLE_MIN characters may scroll in a box of its own in a table too wide for the page."""

    def mark(self, t: nodes.table) -> nodes.table:
        table_code.mark_message_code(t)
        table_code.mark_long_whole(t)
        return t

    def test_a_long_command_is_marked_and_a_message_is_not(self):
        t = self.mark(table([cell(nodes.Text("It says")), cell(nodes.Text("Meaning"))],
                            [cell(code(MESSAGE)), cell(code(COMMAND))]))
        self.assertEqual(long_whole(t), [COMMAND])

    def test_the_limit_is_more_than_whole_min_characters(self):
        at, over = "x" * table_code.WHOLE_MIN, "x" * (table_code.WHOLE_MIN + 1)
        t = self.mark(table([cell(nodes.Text("Key"))], [cell(code(at))], [cell(code(over))]))
        self.assertEqual(long_whole(t), [over])

    def test_a_nowrap_table_and_a_header_are_not_marked(self):
        t = self.mark(table([cell(nodes.Text("Command"))], [cell(code(COMMAND))], classes=("nowrap",)))
        self.assertEqual(long_whole(t), [])
        t = self.mark(table([cell(code(COMMAND))], [cell()]))
        self.assertEqual(long_whole(t), [])

    def test_only_a_table_with_a_message_column_stacks_on_a_phone(self):
        message = self.mark(table([cell(nodes.Text("It says"))], [cell(code(MESSAGE))]))
        other = self.mark(table([cell(nodes.Text("Command"))], [cell(code(COMMAND))]))
        self.assertIn("message-table", message["classes"])
        self.assertNotIn("message-table", other["classes"])


class HeadersAreStillOnTheSite(unittest.TestCase):
    """A renamed column would quietly go back to one line: each header must still head a Markdown table."""

    def test_each_message_header_heads_a_table(self):
        headers = set()
        for page in DOCS.rglob("*.md"):
            if "superpowers" in page.parts or "_build" in page.parts:
                continue
            lines = page.read_text(encoding="utf-8").splitlines()
            for line, below in zip(lines, lines[1:]):
                if line.startswith("|") and re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", below.strip()):
                    headers.update(h.strip() for h in line.strip().strip("|").split("|"))
        self.assertEqual(table_code.MESSAGE_HEADERS - headers, set())


class OneNumber(unittest.TestCase):
    def test_the_style_sheet_and_the_marking_use_the_same_shortest_box(self):
        css = (DOCS / "_static" / "custom.css").read_text()
        self.assertIn(f"grid-template-columns: minmax({table_code.WHOLE_MIN}ch, max-content)", css)

    def test_marking_a_table_twice_changes_nothing(self):
        t = table([cell(nodes.Text("It says"))], [cell(code(MESSAGE))])
        table_code.mark_message_code(t)
        table_code.mark_message_code(t)
        self.assertEqual(t["classes"].count("message-table"), 1)


class SwitchedOn(unittest.TestCase):
    """The marks, the style sheet and the script are three files that know each other by name only."""

    def test_the_extension_marks_both_kinds_when_a_page_is_resolved(self):
        t = table([cell(nodes.Text("It says")), cell(nodes.Text("Do"))], [cell(code(MESSAGE)), cell(code(COMMAND))])
        page = nodes.container("", t)
        table_code._mark(None, page, "page")
        self.assertEqual((marked(page), long_whole(page)), ([MESSAGE], [COMMAND]))
        self.assertIn("message-table", t["classes"])

    def test_the_site_loads_the_extension_the_script_and_the_style_sheet(self):
        conf = (DOCS / "conf.py").read_text(encoding="utf-8")
        self.assertRegex(conf, r'(?s)\nextensions = \[[^\]]*"table_code"')
        self.assertRegex(conf, r'\nhtml_js_files = \[[^\]]*"table_fit\.js"')
        self.assertRegex(conf, r'\nhtml_css_files = \[[^\]]*"custom\.css"')

    def test_the_style_sheet_and_the_script_use_the_names_that_the_extension_writes(self):
        css = (DOCS / "_static/custom.css").read_text(encoding="utf-8")
        script = (DOCS / "_static/table_fit.js").read_text(encoding="utf-8")
        for name in ("message-table", "message-code", "long-whole", "squeezed"):
            self.assertRegex(css, rf"\.{name}\b")
        self.assertIn('"code.long-whole"', script)
        self.assertIn('"squeezed"', script)

    def test_a_code_is_boxed_only_when_the_script_squeezes_that_code(self):
        # table_fit.js squeezes a too-wide table's long codes one at a time, so the box needs the code's own mark
        css = (DOCS / "_static/custom.css").read_text(encoding="utf-8")
        script = (DOCS / "_static/table_fit.js").read_text(encoding="utf-8")
        self.assertIn("table.docutils.squeezed td code.long-whole.squeezed {", css)
        self.assertNotRegex(css, r"code\.long-whole(:not\(\.path\))? \{")
        self.assertIn("code.classList.add(SQUEEZED)", script)

    def test_the_script_keeps_a_column_of_words_at_least_20_characters_wide(self):
        # PR 474 review: keeping codes whole narrowed a column of words to 9 characters; the script stops
        # squeezing only when the table fits and every column with no long code is at its floor
        script = (DOCS / "_static/table_fit.js").read_text(encoding="utf-8")
        self.assertRegex(script, r"\n  const PROSE = 20;")
        self.assertIn("function columnsOfWords(table)", script)
        self.assertRegex(script, r"if \(table\.scrollWidth <= table\.clientWidth && words\.every\(")


if __name__ == "__main__":
    unittest.main()
