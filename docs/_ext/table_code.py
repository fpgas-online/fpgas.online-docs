# SPDX-License-Identifier: Apache-2.0
"""Lets the code in a table's message column wrap at its spaces: a column whose header is one of
MESSAGE_HEADERS holds what a check prints or what the reader sees (a failure message, a log line), and every
code span in its cells with a space in it gets the class `message-code` (docs/_static/custom.css, "Tables").

Every other code span in a table (a command, an address, a DNA, a pin list, a label) is kept on one line, so
wrapping is opt-in by column, never guessed from the code. A failing line on "verifying 2" is a whole message
in code, up to a hundred characters and more, and kept on one line it took the whole width of the page and
crushed the column beside it to a word per line.

The headers are matched exactly. tools/test_table_code.py checks that each is still a header on the site, so
a renamed column fails the tests instead of quietly going back to one line."""

from docutils import nodes

# A column with one of these headers holds messages that a check prints, and nothing else in code that must
# stay whole. "The failing line": verifying 2 (generated in fpgas.online-test-designs). "It says": verifying 2b
# and the common failures page. "What you see": the "If it fails" tables, whose first column quotes what the
# reader sees (fo-visitor's third read, 27 Dec 2026: at 390 px the reset page's table hid its Fix column).
# A cell there may name the short command that showed it (`pinctrl get 17` on the Fomu's put-on-pi page),
# which can then break at its space in a narrow column. "The reason says": the Arty's wiring page, the reason
# line of its PMOD wiring test. "Problem": the symptom column of four troubleshooting tables (Acorn on a Pi 5
# and on a compute blade, the Fomu's programming and test faults); its one spaced code is a message,
# `JTAG init failed with: …` on the Pi 5 page. An action column ("What the check does") is not one: a
# command could be put in it, and a command must not wrap.
MESSAGE_HEADERS = frozenset({"The failing line", "It says", "What you see", "The reason says", "Problem"})


def message_columns(table: nodes.table) -> set[int]:
    """The indexes of the table's columns whose header is one of MESSAGE_HEADERS."""
    head = next(table.findall(nodes.thead), None)
    if head is None:
        return set()
    columns = set()
    for row in head.findall(nodes.row):
        for index, entry in enumerate(c for c in row.children if isinstance(c, nodes.entry)):
            if entry.astext().strip() in MESSAGE_HEADERS:
                columns.add(index)
    return columns


def mark_message_code(table: nodes.table) -> None:
    """Mark each code span with a space in it in the table's message columns as message-code."""
    if "nowrap" in table["classes"]:
        return
    columns = message_columns(table)
    if not columns:
        return
    for entry in table.findall(nodes.entry):
        if entry.get("morecols") or entry.get("morerows"):
            # a spanned cell shifts every column after it: the index would name the wrong column
            raise ValueError(f"a table with a message column has a spanned cell: {entry.astext()[:60]!r}")
    for body in table.findall(nodes.tbody):
        for row in body.findall(nodes.row):
            cells = [c for c in row.children if isinstance(c, nodes.entry)]
            for index in columns:
                for literal in cells[index].findall(nodes.literal):
                    if any(c.isspace() for c in literal.astext()):
                        literal["classes"].append("message-code")
    if "message-table" not in table["classes"]:
        table["classes"].append("message-table")


# A whole code span (any code in a table's body that is not message-code) longer than this many characters is
# marked long-whole. Only in a table too wide for the page (docs/_static/table_fit.js) does it scroll in a box
# of its own, never narrower than WHOLE_MIN characters (docs/_static/custom.css, "Tables"). A shorter span is
# never put in such a box: the box's minimum would make it wider than it is.
WHOLE_MIN = 20


def mark_long_whole(table: nodes.table) -> None:
    """Mark each whole code span in the table's body longer than WHOLE_MIN characters as long-whole."""
    if "nowrap" in table["classes"]:
        return
    for body in table.findall(nodes.tbody):
        for literal in body.findall(nodes.literal):
            if "message-code" not in literal["classes"] and len(literal.astext()) > WHOLE_MIN:
                literal["classes"].append("long-whole")


def _mark(app, doctree, docname):
    for table in doctree.findall(nodes.table):
        mark_message_code(table)
        mark_long_whole(table)


def setup(app):
    app.connect("doctree-resolved", _mark)
    return {"parallel_read_safe": True, "parallel_write_safe": True}
