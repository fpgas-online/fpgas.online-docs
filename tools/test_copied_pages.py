#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""A page whose text comes from another repository says so and is edited there (docs/_ext/copied_pages.py). Its
comments are made here by the sync's own functions, so a change of their wording fails these tests.

Run: python -m unittest discover -s tools -p 'test_*.py'
"""

import io
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import sync_repos as sync

try:
    import sphinx  # noqa: F401
except ImportError:  # the extension runs inside Sphinx (pip install -r docs/requirements.txt)
    raise unittest.SkipTest("needs Sphinx, from docs/requirements.txt")

DOCS = Path(__file__).resolve().parent.parent / "docs"
sys.path.insert(0, str(DOCS / "_ext"))
import copied_pages as c  # noqa: E402

INFRA = sync.REPOS["infra"]
NETBOOT = c.Origin(INFRA.full, "docs/netboot.md", "main")


class Comments(unittest.TestCase):
    def test_a_copied_page(self):
        text = sync.marker(INFRA, "docs/netboot.md", "This page", "main") + "# Netboot\n"
        self.assertEqual(c.origin(text, "x"), NETBOOT)

    def test_a_copied_section(self):
        text = sync.marker(INFRA, "docs/a.md", 'This section ("Installing (all)")', "main") + "Text\n"
        self.assertEqual(c.origin(text, "x"), c.Origin(INFRA.full, "docs/a.md", "main"))

    def test_a_generated_page_after_its_front_matter(self):
        w = sync.Wrapper("docs/w/a.md", "How to a", sync.Interim("Lead."), kind="how-to", reader="someone")
        self.assertEqual(c.origin(sync.wrapper_text(INFRA, w, "Lead."), "x"), c.Origin(INFRA.full))

    def test_a_generated_table(self):
        self.assertEqual(c.origin(sync.table_marker(INFRA, ["a.yaml", "b.yaml"]), "x"), c.Origin(INFRA.full))

    def test_a_page_written_here_has_no_origin_even_when_it_shows_the_comment(self):
        marker = sync.marker(INFRA, "docs/netboot.md", "This page", "main")
        self.assertIsNone(c.origin(f"---\ntype: how-to\n---\n\n# Title\n\n```\n{marker}```\n", "x"))

    def test_an_unknown_form_of_the_comment_stops_the_build(self):
        with self.assertRaisesRegex(c.ExtensionError, "x.md"):
            c.origin("% This page was taken from somewhere\n% by tools/sync_repos.py. Change it there.\n", "x.md")

    def test_every_file_with_the_sync_s_comment_has_an_origin(self):
        found = 0
        for path in sorted(DOCS.rglob("*.md")):
            if {"superpowers", "_build"} & set(path.relative_to(DOCS).parts):
                continue
            text = path.read_text(encoding="utf-8")
            if sync.OUR_COMMENT.search(text[:600]):
                found += 1
                self.assertIsNotNone(c.origin(text, path.name), path)
        self.assertTrue(found)


class Pages(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.src = Path(tmp.name)

    def write(self, name, text):
        path = self.src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def context(self, dependencies=(), images=None):
        env = SimpleNamespace(all_docs={"p"}, dependencies={"p": set(dependencies)}, images=images or {},
                              doc2path=lambda _: str(self.src / "p.md"))
        context = {}
        c._context(SimpleNamespace(env=env, srcdir=str(self.src)), "p", "page.html", context, object())
        return context

    def test_the_buttons_of_a_copied_page_open_its_source(self):
        self.write("p.md", sync.marker(INFRA, "docs/netboot.md", "This page", "main") + "# Netboot\n")
        context = self.context()
        self.assertEqual(context["theme_source_edit_link"], f"https://github.com/{INFRA.full}/edit/main/docs/netboot.md")
        self.assertEqual(context["theme_source_view_link"],
                         f"https://github.com/{INFRA.full}/blob/main/docs/netboot.md?plain=1")
        self.assertIn("This page is copied from", context["copied_notice"])
        self.assertIn(f'<a href="https://github.com/{INFRA.full}">fpgas.online-infra</a>', context["copied_notice"])

    def test_a_generated_page_has_no_edit_button(self):
        self.write("p.md", sync.wrapper_marker(INFRA) + "# T\n")
        context = self.context()
        self.assertEqual(context["theme_top_of_page_buttons"], ["view"])
        self.assertIn("generated from files in", context["copied_notice"])

    def test_a_page_written_here_is_left_alone(self):
        self.write("p.md", "# T\n")
        self.write("note.inc", "Ours.\n")
        self.assertEqual(self.context(["note.inc", "picture.png"]), {"copied_notice": ""})

    def test_a_page_written_here_names_where_its_included_text_is_from_and_keeps_its_buttons(self):
        self.write("p.md", "# T\n")
        self.write("gen/section.md", sync.marker(INFRA, "docs/a.md", 'This section ("A")', "main"))
        self.write("files/table.md", "| a |\n")
        self.write("files/SOURCE", sync.source_text(INFRA, "main", "c0ffee"))
        context = self.context(["gen/section.md", "files/table.md"])
        self.assertEqual(list(context), ["copied_notice"])
        self.assertRegex(context["copied_notice"], "Part of this page .* files in .* and .*docs/a.md")

    def test_a_page_written_here_names_where_its_copied_picture_is_from(self):
        self.write("p.md", "# T\n")
        self.write("drawings/SOURCE", sync.source_text(INFRA, "main", "c0ffee"))
        images = {"drawings/a.svg": ({"p", "q"}, "a.svg"), "ours/b.svg": ({"p"}, "b.svg")}
        self.assertRegex(self.context(images=images)["copied_notice"], "Part of this page .* files in .*fpgas.online-infra")

    def test_a_copied_picture_of_another_page_is_left_alone(self):
        self.write("p.md", "# T\n")
        self.write("drawings/SOURCE", sync.source_text(INFRA, "main", "c0ffee"))
        self.assertEqual(self.context(images={"drawings/a.svg": ({"q"}, "a.svg")}), {"copied_notice": ""})

    def test_braces_in_a_path_survive_the_theme(self):
        """The theme runs str.format() on the two addresses."""
        self.write("p.md", sync.marker(INFRA, "docs/{a}.md", "This page", "main") + "# T\n")
        context = self.context()
        for link in ("theme_source_view_link", "theme_source_edit_link"):
            self.assertIn("/docs/{a}.md", context[link].format(filename="p.md"))

    def test_an_unknown_form_of_a_source_file_stops_the_build(self):
        self.write("p.md", "# T\n")
        self.write("files/table.md", "| a |\n")
        self.write("files/SOURCE", "Taken from somewhere\n")
        with self.assertRaisesRegex(c.ExtensionError, "SOURCE"):
            self.context(["files/table.md"])


class Build(unittest.TestCase):
    """Three pages built with the real docs/conf.py, template and theme. A theme that renames the block our template
    fills would drop the line without a warning, and a reader would change the copy."""

    @classmethod
    def setUpClass(cls):
        from sphinx.application import Sphinx
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        src, out = Path(tmp.name, "src"), Path(tmp.name, "out")
        pages = {
            "index.md": "# Home\n\n```{toctree}\ncopied\nshows\ncontributing\n```\n\n```{include} part.inc\n```\n",
            "part.inc": sync.marker(INFRA, "docs/a.md", 'This section ("A")', "main") + "\nText.\n",
            "shows.md": "# Shows\n\n```{figure} drawings/a.svg\n:alt: A drawing\n```\n",
            "drawings/SOURCE": sync.source_text(INFRA, "main", "c0ffee"),
            "drawings/a.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"/>',
            "copied.md": sync.marker(INFRA, "docs/a&b.md", "This page", "main") + "\n# Copied\n",
            "contributing.md": "# How to change these docs\n",
        }
        src.mkdir()
        for name, text in pages.items():
            (src / name).parent.mkdir(exist_ok=True)
            (src / name).write_text(text, encoding="utf-8")
        Sphinx(src, DOCS, out, Path(tmp.name, "trees"), "html", status=io.StringIO(), warning=io.StringIO(),
               confoverrides={"intersphinx_mapping": {}}).build()
        cls.html = {name: (out / f"{name}.html").read_text(encoding="utf-8") for name in
                    ("index", "copied", "shows", "contributing")}

    def test_a_copied_page_says_so_below_the_article(self):
        article, foot = self.html["copied"].split("</article>")
        self.assertNotIn("copied-notice", article)
        self.assertIn('<p class="copied-notice">This page is copied from <a href=', foot)
        self.assertIn('href="contributing.html#find-the-file"', foot)
        self.assertIn("<code>docs/a&amp;b.md</code>", foot)

    def test_the_pencil_of_a_copied_page_opens_the_source(self):
        self.assertIn(f"https://github.com/{INFRA.full}/edit/main/docs/a&b.md", self.html["copied"])

    def test_a_page_that_includes_a_copied_file_says_so(self):
        self.assertIn("Part of this page is copied from", self.html["index"])

    def test_a_page_that_shows_a_copied_picture_says_so(self):
        self.assertIn("Part of this page is copied from", self.html["shows"])

    def test_a_page_written_here_has_no_line(self):
        self.assertNotIn("copied-notice", self.html["contributing"])

    def test_the_heading_that_the_line_links_to_exists(self):
        self.assertIn("(find-the-file)=", (DOCS / "contributing.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
