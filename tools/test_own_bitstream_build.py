# SPDX-License-Identifier: Apache-2.0
"""tools/own_bitstream_build.py reads the own-design page's build from the page itself: these tests hold the
reading to the page as it is, so a reworded page fails here, on every pull request, and not only in the weekly
run."""

import unittest

import own_bitstream_build as ob


class ReadsThePage(unittest.TestCase):
    def setUp(self):
        self.install, self.steps, self.rename = ob.commands(ob.PAGE.read_text())

    def test_install_line(self):
        self.assertEqual(self.install, "sudo apt install yosys nextpnr-ice40 fpga-icestorm curl")

    def test_the_counter_is_renamed(self):
        self.assertEqual(self.rename, ("tt_um_counter_7seg", "tt_um_my_design"))

    def test_steps_in_order(self):
        tools = [step.split()[0] for step in self.steps]
        self.assertEqual(tools, ["curl", "curl", "curl", "sed", "yosys", "nextpnr-ice40", "icepack"])
        self.assertTrue(self.steps[0].endswith("/demos/tt_um_counter_7seg/src/project.v"))
        self.assertIn("tt_um_my_design", self.steps[3])
        self.assertTrue(self.steps[-1].endswith("design.bin"))

    def test_nothing_after_load_it(self):
        self.assertFalse(any("Load it" in step for step in self.steps))


class FailsLoud(unittest.TestCase):
    PAGE = ("`sudo apt install yosys`\n\nIn step 2 below, write `a` in place of `b`.\n\n"
            "```console\n$ yosys x\n```\n\n## Load it\n")

    def test_a_good_page(self):
        self.assertEqual(ob.commands(self.PAGE), ("sudo apt install yosys", ["yosys x"], ("a", "b")))

    def test_missing_parts(self):
        for broken in (self.PAGE.replace("`sudo apt install yosys`", ""),
                       self.PAGE.replace("In step 2 below", "In step 3 below"),
                       self.PAGE.replace("## Load it", "## Load"),
                       self.PAGE.replace("$ yosys x", "yosys x")):
            with self.subTest(broken=broken), self.assertRaises(SystemExit):
                ob.commands(broken)


if __name__ == "__main__":
    unittest.main()
