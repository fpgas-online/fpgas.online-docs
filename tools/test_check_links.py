import io
import json
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import check_links as c  # noqa: E402


def line(uri, status="broken", info="404 Client Error: Not Found"):
    return json.dumps({"filename": "setup/pi.md", "lineno": 7, "status": status, "code": 0, "uri": uri, "info": info})


class Broken(unittest.TestCase):
    def test_a_broken_link_into_our_repositories_or_sites_must_be_fixed(self):
        for uri in (
            "https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/cam/pi/tasks/main.yml",
            "https://github.com/mithro/apt-repo-action",
            "https://docs.fpgas.online/en/latest/nowhere.html",
            "https://apt.fpgas.online/trixie/",
            "https://fpgas.online/fpgas.online-fpga-tools/",
            "https://www.github.com/fpgas-online/fpgas.online-infra",
            "https://raw.githubusercontent.com/mithro/apt-repo-action/main/action.yml",
            "https://fpgas-online.github.io/apt/",
            "https://ghcr.io/fpgas-online/rpi-qemu",
        ):
            ours, others, _ = c.broken([line(uri)])
            self.assertEqual((len(ours), others), (1, []), uri)
            self.assertIn("setup/pi.md:7: " + uri, ours[0])

    def test_other_peoples_links_only_warn(self):
        for uri in (
            "https://digilent.com/reference/pmod/start",
            "https://github.com/enjoy-digital/litex",
            "https://notfpgas.online/x",
            "https://raw.githubusercontent.com/enjoy-digital/litex/master/README.md",
            "https://notmithro.github.io/x",
            "https://ghcr.io/somebody/mithro/x",
            "https://example.org/github.com/fpgas-online/x",
        ):
            self.assertEqual(c.broken([line(uri)])[0], [], uri)
            self.assertEqual(len(c.broken([line(uri)])[1]), 1, uri)

    def test_a_board_page_that_is_gone_fails_like_any_other_page_of_ours(self):
        # a page named for a port or a host is gone whenever no board passes its check there (docs issues 105
        # and 108), and the documentation is wrong until it links a page that stays
        for uri in (
            "https://welland.fpgas.online/fpgas/pi-sw2-p48.html",
            "https://ps1.fpgas.online/fpgas/pi3.html",
            "https://tinytapeout.fpgas.online/board/fpga-2/",
            "https://welland.fpgas.online/fleet/0cd35697db04a4ab/",
            "https://welland.fpgas.online/fpgas/",
        ):
            ours, others, _ = c.broken([line(uri)])
            self.assertEqual((len(ours), others), (1, []), uri)

    def test_a_rate_limited_request_proves_nothing(self):
        info = "429 Client Error: Too Many Requests for url: https://github.com/fpgas-online/x"
        self.assertEqual(c.broken([line("https://github.com/fpgas-online/x", info=info)])[0], [])
        # a 404 on an address that happens to hold the digits is not a rate limit
        info = "404 Client Error: Not Found for url: https://github.com/fpgas-online/x/issues/429"
        self.assertEqual(len(c.broken([line("https://github.com/fpgas-online/x/issues/429", info=info)])[0]), 1)

    def test_a_timeout_of_ours_fails_and_somebody_elses_is_not_reported(self):
        ours, others, _ = c.broken([line("https://docs.fpgas.online/en/latest/", status="timeout", info="timed out")])
        self.assertEqual((len(ours), others), (1, []))
        self.assertEqual(c.broken([line("https://digilent.com/x", status="timeout", info="timed out")]), ([], [], []))

    def test_the_site_at_ps1_only_warns_when_it_cannot_be_reached(self):
        refused = ("HTTPSConnectionPool(host='ps1.fpgas.online', port=443): Max retries exceeded with url: /fpgas/ "
                   "(Caused by NewConnectionError(\"HTTPSConnection(host='ps1.fpgas.online', port=443): Failed to "
                   "establish a new connection: [Errno 111] Connection refused\"))")
        lines = [
            line("https://ps1.fpgas.online/fpgas/", info=refused),
            line("https://ps1.fpgas.online/fleet/", status="timeout", info="timed out"),
            line("HTTPS://PS1.FPGAS.ONLINE:8443/x", info=refused),
            line("https://ps1.fpgas.online/gone", info="404 Client Error: Not Found"),
            line("https://welland.fpgas.online/fpgas/", info=refused),
            line("https://ps10.fpgas.online/x", info=refused),
            line("https://xps1.fpgas.online/x", info=refused),
            line("https://sub.ps1.fpgas.online/x", info=refused),
            line("https://ps1.docs.fpgas.online/x", info=refused),
        ]
        ours, others, _ = c.broken(lines)
        self.assertEqual([w.split(" ")[1] for w in others],
                         ["https://ps1.fpgas.online/fpgas/", "https://ps1.fpgas.online/fleet/",
                          "HTTPS://PS1.FPGAS.ONLINE:8443/x"])
        self.assertEqual([w.split(" ")[1] for w in ours],
                         ["https://ps1.fpgas.online/gone", "https://welland.fpgas.online/fpgas/", "https://ps10.fpgas.online/x",
                          "https://xps1.fpgas.online/x", "https://sub.ps1.fpgas.online/x",
                          "https://ps1.docs.fpgas.online/x"])

    def test_a_check_that_judged_nothing_stops_the_run(self):
        for lines in ([], ["", "  "]):
            with self.assertRaises(SystemExit):
                c.broken(lines)

    def test_ours_is_told_by_the_host_whatever_its_case_port_or_query(self):
        for uri in (
            "https://GitHub.com/Mithro/apt-repo-action",
            "https://welland.fpgas.online:8443/x",
            "https://fpgas.online?x=1",
        ):
            self.assertEqual(len(c.broken([line(uri)])[0]), 1, uri)
        for uri in (
            "https://fpgas.online.example.com/x",
            "https://github.com/fpgas-online-x/y",
            "https://github.com/mithrox/y",
        ):
            self.assertEqual(c.broken([line(uri)])[0], [], uri)

    def test_working_redirected_and_ignored_links_are_not_reported(self):
        lines = [line("https://github.com/fpgas-online/x", status=s, info="") for s in
                 ("working", "redirected", "ignored", "unchecked", "local")]
        self.assertEqual(c.broken([*lines, "", "  "]), ([], [], []))

    def test_main_exits_1_only_when_one_of_ours_is_broken(self):
        import contextlib
        import io
        import tempfile

        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d, contextlib.redirect_stdout(io.StringIO()):
            path = Path(d) / "output.json"
            path.write_text(line("https://digilent.com/x") + "\n")
            self.assertEqual(c.main(["check_links.py", str(path)]), 0)
            path.write_text(line("https://digilent.com/x") + "\n" + line("https://github.com/fpgas-online/x") + "\n")
            self.assertEqual(c.main(["check_links.py", str(path)]), 1)


class RawFiles(unittest.TestCase):
    PAGE = "https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/ssh.cfg"
    RAW = "https://raw.githubusercontent.com/fpgas-online/fpgas.online-infra/main/ansible/ssh.cfg"

    def test_a_files_page_is_checked_as_the_file(self):
        for uri in (self.PAGE, self.PAGE + "#L3", self.PAGE + "?plain=1#L3"):
            self.assertEqual(c.raw_file(uri), self.RAW, uri)

    def test_every_other_link_is_checked_as_it_is(self):
        for uri in (
            "https://github.com/fpgas-online/fpgas.online-infra",
            "https://github.com/fpgas-online/fpgas.online-infra/tree/main/ansible",
            "https://github.com/fpgas-online/fpgas.online-infra/issues/1",
            "https://github.com/fpgas-online/fpgas.online-infra/blob/",
            "https://example.org/https://github.com/a/b/blob/main/c",
            self.RAW,
        ):
            self.assertIsNone(c.raw_file(uri), uri)

    def test_a_raw_address_is_turned_back_into_the_page(self):
        self.assertEqual(c.github_page(self.RAW), self.PAGE)
        self.assertEqual(c.github_page("https://digilent.com/x"), "https://digilent.com/x")

    def test_a_missing_file_of_ours_fails_and_so_does_one_that_timed_out(self):
        raw = c.raw_file(self.PAGE)
        for entry in (line(raw), line(raw, status="timeout", info="timed out")):
            ours, others, ask = c.broken([entry])
            self.assertEqual((len(ours), others, ask), (1, [], []), entry)

    def test_a_file_on_a_branch_with_a_slash_in_its_name_is_found_again(self):
        raw = c.raw_file("https://github.com/mithro/openFPGALoader/blob/fpgas-online/master/README.md")
        a = Answers("404", "200")
        self.assertEqual(c.verdict(c.github_page(raw), a.get, a.sleep), "ok")
        self.assertEqual(a.paths[1], "repos/mithro/openFPGALoader/contents/README.md?ref=fpgas-online/master")

    def test_a_file_of_ours_that_was_not_judged_is_asked_of_the_api_by_its_page(self):
        for info in ("500 Server Error: x", "429 Client Error: Too Many Requests"):
            ours, others, ask = c.broken([line(self.RAW, info=info)])
            self.assertEqual((ours, others), ([], []), info)
            self.assertEqual([uri for _, uri in ask], [self.PAGE], info)

    def test_the_link_check_uses_it(self):
        conf = (Path(__file__).parents[1] / "docs" / "conf.py").read_text(encoding="utf-8")
        self.assertIn('app.connect("linkcheck-process-uri", lambda app, uri: raw_file(uri))', conf)


class Answers:
    """A recorded run of GitHub API answers: get(path) returns the next one; the paths and waits are kept."""

    def __init__(self, *answers):
        self.answers, self.paths, self.waits = list(answers), [], []

    def get(self, path):
        self.paths.append(path)
        return self.answers.pop(0)

    def sleep(self, seconds):
        self.waits.append(seconds)


class AskGitHub(unittest.TestCase):
    def test_each_form_of_link_maps_to_its_api_path(self):
        for uri, path in (
            ("https://github.com/fpgas-online", "users/fpgas-online"),
            ("https://github.com/mithro/", "users/mithro"),
            ("https://github.com/fpgas-online/fpgas.online-setup-pi", "repos/fpgas-online/fpgas.online-setup-pi"),
            ("https://github.com/fpgas-online/fpgas.online-fpga-tools#debian-packages-bookworm-trixie-sid-arm64-armhf",
             "repos/fpgas-online/fpgas.online-fpga-tools"),
            ("https://github.com/fpgas-online/fpgas.online-tt/issues/19", "repos/fpgas-online/fpgas.online-tt/issues/19"),
            ("https://github.com/fpgas-online/fpgas.online-docs/pull/216", "repos/fpgas-online/fpgas.online-docs/pulls/216"),
            ("https://github.com/fpgas-online/fpgas.online-cam/blob/main/README.md",
             "repos/fpgas-online/fpgas.online-cam/contents/README.md?ref=main"),
            ("https://github.com/fpgas-online/fpgas.online-infra/blob/main/ansible/roles/site/tasks/pistat.yml#L3",
             "repos/fpgas-online/fpgas.online-infra/contents/ansible/roles/site/tasks/pistat.yml?ref=main"),
            ("https://github.com/fpgas-online/fpgas.online-infra/tree/main/ansible/roles/ssh_key_fetch",
             "repos/fpgas-online/fpgas.online-infra/contents/ansible/roles/ssh_key_fetch?ref=main"),
            ("https://github.com/fpgas-online/tinytapeout-fpga-demos/tree/da7d10db1ff62b0a346381530c7c59505ea6b2ad/demos/tt_um_uart_hello",
             "repos/fpgas-online/tinytapeout-fpga-demos/contents/demos/tt_um_uart_hello?ref=da7d10db1ff62b0a346381530c7c59505ea6b2ad"),
            ("https://github.com/fpgas-online/fpgas.online-docs/tree/main", "repos/fpgas-online/fpgas.online-docs/contents/?ref=main"),
            ("https://github.com/fpgas-online/fpgas.online-tt/commit/1cf6b40", "repos/fpgas-online/fpgas.online-tt/commits/1cf6b40"),
            ("https://github.com/fpgas-online/fpgas.online-docs/issues", "repos/fpgas-online/fpgas.online-docs/issues?per_page=1"),
            ("https://github.com/fpgas-online/fpgas.online-test-designs/releases/tag/vivado-bitstreams-v0.0-496-gf162f60",
             "repos/fpgas-online/fpgas.online-test-designs/releases/tags/vivado-bitstreams-v0.0-496-gf162f60"),
        ):
            self.assertEqual(c.api_path(uri), path, uri)

    def test_a_form_the_api_cannot_be_asked_about_is_a_fault(self):
        for uri in (
            "https://github.com/fpgas-online/fpgas.online-docs/actions/runs/1",
            "https://github.com/fpgas-online/x/issues/not-a-number",
            "https://github.com/fpgas-online/x/releases",
            "https://example.org/fpgas-online/x",
        ):
            with self.assertRaises(ValueError, msg=uri):
                c.api_path(uri)

    def test_verdict_on_an_unmappable_link_stops_the_run(self):
        with self.assertRaises(SystemExit) as e:
            c.verdict("https://github.com/fpgas-online/x/actions", Answers("200").get)
        self.assertIn("add its form to api_path", str(e.exception))

    def test_a_200_works_and_a_404_or_410_is_broken(self):
        uri = "https://github.com/fpgas-online/fpgas.online-tt/issues/19"
        self.assertEqual(c.verdict(uri, Answers("200").get), "ok")
        for status in ("404", "410"):
            self.assertIn(f"broken (GitHub API {status}", c.verdict(uri, Answers(status).get))

    def test_no_answer_is_asked_again_after_growing_waits(self):
        uri = "https://github.com/fpgas-online/fpgas.online-setup-pi"
        a = Answers("500", "429", "no answer (timed out)", "200")
        self.assertEqual(c.verdict(uri, a.get, a.sleep), "ok")
        self.assertEqual(a.waits, list(c.WAITS))
        self.assertEqual(a.paths, ["repos/fpgas-online/fpgas.online-setup-pi"] * 4)
        self.assertEqual(sorted(c.WAITS), list(c.WAITS))

    def test_no_answer_after_every_retry_is_broken(self):
        a = Answers("502", "500", "503", "500")
        result = c.verdict("https://github.com/fpgas-online/x", a.get, a.sleep)
        self.assertTrue(result.startswith("broken (GitHub API gave no answer"), result)
        self.assertIn("502, 500, 503, 500", result)

    def test_a_branch_with_a_slash_in_its_name_works(self):
        a = Answers("404", "404", "200")
        self.assertEqual(c.verdict("https://github.com/fpgas-online/x/blob/fix/a/docs/y.md#L3", a.get, a.sleep), "ok")
        self.assertEqual(a.paths, [
            "repos/fpgas-online/x/contents/a/docs/y.md?ref=fix",
            "repos/fpgas-online/x/contents/docs/y.md?ref=fix/a",
            "repos/fpgas-online/x/contents/y.md?ref=fix/a/docs",
        ])
        a = Answers("404", "200")
        self.assertEqual(c.verdict("https://github.com/fpgas-online/x/tree/fix/a", a.get, a.sleep), "ok")
        self.assertEqual(a.paths[1], "repos/fpgas-online/x/contents/?ref=fix/a")

    def test_a_removed_file_is_broken_under_every_reading_of_its_branch(self):
        a = Answers("404", "404")
        result = c.verdict("https://github.com/fpgas-online/x/blob/main/docs/y.md", a.get, a.sleep)
        self.assertEqual(result, "broken (GitHub API 404 for repos/fpgas-online/x/contents/docs/y.md?ref=main)")
        self.assertEqual(len(a.paths), 2)
        self.assertEqual(c.longer_refs("https://github.com/fpgas-online/x/blob/main/y.md"), [])
        self.assertEqual(c.longer_refs("https://github.com/fpgas-online/x/issues/4"), [])
        self.assertEqual(c.longer_refs("https://github.com/fpgas-online"), [])

    def test_the_run_stops_asking_once_the_api_is_silent(self):
        lines = "\n".join(line(f"https://github.com/fpgas-online/x/issues/{n}", info="500 Server Error") for n in (1, 2, 3))
        a = Answers("200", "500", "500", "500", "500")
        with mock.patch.object(c.Path, "read_text", return_value=lines), mock.patch("sys.stdout", io.StringIO()) as out:
            self.assertEqual(c.main(["check_links.py", "output.json"], a.get, a.sleep), 1)
        self.assertEqual(len(a.paths), 5)  # the third link is not asked
        self.assertIn("issues/3 (500 Server Error); broken (not asked", out.getvalue())
        self.assertIn("2 broken link(s)", out.getvalue())

    def test_fetch_gives_the_status_or_no_answer_and_sends_the_token(self):
        error = lambda code: urllib.error.HTTPError("u", code, "", {}, None)  # noqa: E731
        answer = mock.MagicMock()
        answer.__enter__.return_value.status = 200
        for given, wanted in (
            (answer, "200"), (error(404), "404"), (error(500), "500"),
            (urllib.error.URLError("no route"), "no answer (<urlopen error no route>)"),
            (TimeoutError("timed out"), "no answer (timed out)"),
        ):
            with mock.patch.object(c.urllib.request, "urlopen", side_effect=[given]) as urlopen:
                self.assertEqual(c.fetch("repos/fpgas-online/x", "a-token"), wanted)
            request = urlopen.call_args.args[0]
            self.assertEqual(request.full_url, "https://api.github.com/repos/fpgas-online/x")
            self.assertEqual(request.get_header("Authorization"), "Bearer a-token")
            self.assertEqual(urlopen.call_args.kwargs, {"timeout": 30})

    def test_any_other_answer_stops_the_run_and_never_counts_as_working(self):
        for status in ("401", "403", "301", "422"):
            with self.assertRaises(SystemExit) as e:
                c.verdict("https://github.com/fpgas-online/x", Answers(status).get, Answers().sleep)
            self.assertIn(f"answered {status}", str(e.exception))

    def test_only_our_github_links_the_check_could_not_judge_are_asked(self):
        asked = "https://github.com/fpgas-online/fpgas.online-infra/issues/240"
        lines = [
            line(asked, info="500 Server Error: Internal Server Error for url: " + asked),
            line("https://github.com/mithro/x", info="429 Client Error: Too Many Requests"),
            line("https://github.com/fpgas-online/gone", info="404 Client Error: Not Found"),
            line("https://github.com/enjoy-digital/litex", info="500 Server Error: Internal Server Error"),
            line("https://docs.fpgas.online/x", info="502 Server Error: Bad Gateway"),
            line("https://github.com/fpgas-online/slow", status="timeout", info="timed out"),
        ]
        ours, others, ask = c.broken(lines)
        self.assertEqual([uri for _, uri in ask], [asked, "https://github.com/mithro/x"])
        self.assertEqual(len(ours), 3)  # the 404, our own site's 502 and our timeout still fail as before
        self.assertEqual(len(others), 1)

    def test_main_fails_only_on_what_the_api_says_is_broken(self):
        import contextlib
        import io
        import tempfile

        def run(*answers):
            a = Answers(*answers)
            out = io.StringIO()
            with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d, contextlib.redirect_stdout(out):
                path = Path(d) / "output.json"
                path.write_text(line("https://github.com/fpgas-online/x", info="500 Server Error: Internal Server Error") + "\n")
                return c.main(["check_links.py", str(path)], get=a.get, sleep=a.sleep), out.getvalue()

        self.assertEqual(run("500", "200")[0], 0)
        rc, out = run("404")
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN, ours: setup/pi.md:7: https://github.com/fpgas-online/x", out)

    def test_main_without_a_token_stops_when_there_is_something_to_ask(self):
        import contextlib
        import io
        import os
        import tempfile
        from unittest import mock

        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d, contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.dict(os.environ, {}, clear=True):
            path = Path(d) / "output.json"
            path.write_text(line("https://github.com/fpgas-online/x", info="500 Server Error") + "\n")
            with self.assertRaises(SystemExit):
                c.main(["check_links.py", str(path)])
            path.write_text(line("https://digilent.com/x") + "\n")
            self.assertEqual(c.main(["check_links.py", str(path)]), 0)  # nothing to ask: no token needed


UNAVAILABLE = "service unavailable"  # how Sphinx 8.1 words the 503 it writes as "ignored"


class Trees:
    """A recorded run of GitHub API tree listings: get_json(path) returns the next (status, body); paths are kept."""

    def __init__(self, *answers):
        self.answers, self.paths, self.waits = list(answers), [], []

    def get_json(self, path):
        self.paths.append(path)
        return self.answers.pop(0)

    def sleep(self, seconds):
        self.waits.append(seconds)


def tree(*paths, truncated=False):
    return "200", {"tree": [{"path": p} for p in paths], "truncated": truncated}


class NotJudged(unittest.TestCase):
    RAW = "https://raw.githubusercontent.com/fpgas-online/fpgas.online-site/b2d0708/fleet/src/fleet/services.py"
    PAGE = "https://github.com/fpgas-online/fpgas.online-site/blob/b2d0708/fleet/src/fleet/services.py"

    def test_a_503_of_ours_written_as_ignored_is_not_counted_as_working(self):
        counts = {}
        ours, others, ask = c.broken([line(self.RAW, status="ignored", info=UNAVAILABLE)], counts)
        self.assertEqual((ours, others, [uri for _, uri in ask]), ([], [], [self.PAGE]))
        self.assertIn("not judged: ignored, service unavailable", ask[0][0])
        self.assertEqual(counts, {"judged": 0, "not judged": 1, "judged again": 0, "ours failing by name": 0, "others not judged": 0})

    def test_any_status_the_tool_does_not_know_is_not_judged(self):
        for status in ("rate-limited", "unknown", "", "Working"):
            ours, others, ask = c.broken([line("https://github.com/fpgas-online/x/issues/1", status=status, info="")])
            self.assertEqual((ours, others, len(ask)), ([], [], 1), status)

    def test_an_unjudged_link_of_ours_off_github_fails_by_name(self):
        for uri in ("https://docs.fpgas.online/en/latest/x.html", "https://ps1.fpgas.online/fpgas/"):
            ours, others, ask = c.broken([line(uri, status="ignored", info=UNAVAILABLE)])
            self.assertEqual((len(ours), others, ask), (1, [], []), uri)
            self.assertIn(f"{uri} (not judged: ignored, service unavailable)", ours[0])

    def test_somebody_elses_unjudged_link_is_listed_and_fails_nothing(self):
        counts = {}
        uri = "https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE"
        ours, others, ask = c.broken([line(uri, status="ignored", info=UNAVAILABLE)], counts)
        self.assertEqual((ours, ask, len(others)), ([], [], 1))
        self.assertIn("not judged", others[0])
        self.assertEqual(counts["others not judged"], 1)

    def test_the_configurations_own_ignores_are_judged(self):
        counts = {}
        self.assertEqual(c.broken([line(self.RAW, status="ignored", info="")], counts), ([], [], []))
        self.assertEqual(counts, {"judged": 1, "not judged": 0, "judged again": 0, "ours failing by name": 0, "others not judged": 0})


class TreeVerdicts(unittest.TestCase):
    SITE = "https://github.com/fpgas-online/fpgas.online-site/blob/b2d0708/"

    def test_one_listing_judges_every_link_into_a_repository_at_a_ref(self):
        pages = [self.SITE + "a.py", self.SITE + "b/c.py", self.SITE + "gone.py", self.SITE + "a.py",
                 "https://github.com/fpgas-online/fpgas.online-site/tree/b2d0708/b"]
        t = Trees(tree("a.py", "b", "b/c.py"))
        results, calls, _ = c.tree_verdicts(pages, t.get_json, t.sleep)
        self.assertEqual(calls, 1)
        self.assertEqual(t.paths, ["repos/fpgas-online/fpgas.online-site/git/trees/b2d0708?recursive=1"])
        self.assertEqual([results[p] == "ok" for p in pages], [True, True, False, True, True])
        self.assertIn("not in the tree of fpgas-online/fpgas.online-site", results[self.SITE + "gone.py"])

    def test_each_repository_and_ref_is_listed_once(self):
        pages = ["https://github.com/fpgas-online/a/blob/main/x", "https://github.com/mithro/b/blob/main/y",
                 "https://github.com/fpgas-online/a/blob/v1/x", "https://github.com/fpgas-online/a/blob/main/z"]
        t = Trees(tree("x", "z"), tree("y"), tree("x"))
        results, calls, _ = c.tree_verdicts(pages, t.get_json, t.sleep)
        self.assertEqual((calls, set(results.values())), (3, {"ok"}))

    def test_a_repositorys_root_and_an_escaped_path_are_found(self):
        pages = ["https://github.com/fpgas-online/a/tree/main", "https://github.com/fpgas-online/a/blob/main/a%20b.md"]
        t = Trees(tree("a b.md"))
        self.assertEqual(set(c.tree_verdicts(pages, t.get_json, t.sleep)[0].values()), {"ok"})

    def test_a_branch_with_a_slash_in_its_name_is_found(self):
        page = "https://github.com/mithro/openFPGALoader/blob/fpgas-online/master/README.md"
        t = Trees(("404", None), tree("README.md"))
        results, calls, _ = c.tree_verdicts([page], t.get_json, t.sleep)
        self.assertEqual((results[page], calls), ("ok", 2))
        self.assertEqual(t.paths[1], "repos/mithro/openFPGALoader/git/trees/fpgas-online%2Fmaster?recursive=1")

    def test_a_missing_file_at_a_whole_commit_hash_costs_one_call(self):
        page = "https://github.com/fpgas-online/a/blob/" + "0" * 40 + "/dir/gone.md"
        t = Trees(tree("dir/here.md"))
        results, calls, _ = c.tree_verdicts([page], t.get_json, t.sleep)
        self.assertEqual(calls, 1)
        self.assertTrue(results[page].startswith("broken"))

    def test_a_ref_that_does_not_exist_is_broken(self):
        page = "https://github.com/fpgas-online/a/blob/nobranch/x.md"
        t = Trees(("404", None))
        self.assertTrue(c.tree_verdicts([page], t.get_json, t.sleep)[0][page].startswith("broken"))

    def test_a_link_into_these_docs_at_main_is_judged_from_the_checkout_with_no_call(self):
        import tempfile

        import subprocess

        base = "https://github.com/fpgas-online/fpgas.online-docs/"
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d:
            (Path(d) / "docs").mkdir()
            (Path(d) / "docs" / "index.md").write_text("x")
            (Path(d) / "docs" / "untracked.md").write_text("x")
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(["git", "-C", d, "add", "docs/index.md"], check=True)
            pages = {
                base + "blob/main/docs/index.md": "ok",
                base + "tree/main/docs": "ok",
                base + "tree/main": "ok",
                base + "blob/main/docs/gone.md": "broken (not a tracked file or folder of this checkout: docs/gone.md)",
                base + "blob/main/docs/untracked.md": "broken (not a tracked file or folder of this checkout:"
                                                      " docs/untracked.md)",
                base + "blob/main/docs/../docs/index.md": "broken (a path with a . or .. in it: docs/../docs/index.md)",
                base + "blob/main/./docs/index.md": "broken (a path with a . or .. in it: ./docs/index.md)",
                base + "blob/main/docs/*.md": "broken (not a tracked file or folder of this checkout: docs/*.md)",
                base + "blob/main/docs/ind%3Fx.md": "broken (not a tracked file or folder of this checkout:"
                                                  " docs/ind?x.md)",
                base + "blob/main/docs/[i]ndex.md": "broken (not a tracked file or folder of this checkout:"
                                                    " docs/[i]ndex.md)",
            }
            t = Trees()
            results, calls, silent = c.tree_verdicts(list(pages), t.get_json, t.sleep, docs_root=Path(d))
        self.assertEqual((calls, t.paths, silent), (0, [], False))
        self.assertEqual(results, pages)

    def test_no_answer_is_asked_again_after_growing_waits(self):
        t = Trees(("502", None), ("no answer (timed out)", None), tree("x"))
        page = "https://github.com/fpgas-online/a/blob/main/x"
        results, calls, _ = c.tree_verdicts([page], t.get_json, t.sleep)
        self.assertEqual((results[page], calls, t.waits), ("ok", 3, [10, 30]))

    def test_once_a_listing_gets_no_answer_the_links_after_it_are_broken_unasked(self):
        t = Trees(*[("503", None)] * 4)
        pages = ["https://github.com/fpgas-online/a/blob/main/x", "https://github.com/fpgas-online/b/blob/main/y"]
        results, calls, silent = c.tree_verdicts(pages, t.get_json, t.sleep)
        self.assertEqual((calls, silent), (4, True))
        self.assertTrue(results[pages[0]].startswith(c.SILENT))
        self.assertEqual(results[pages[1]], "broken (not asked: the GitHub API gave no answer before)")

    def test_a_truncated_listing_or_another_answer_stops_the_run(self):
        page = "https://github.com/fpgas-online/a/blob/main/x"
        for answer in (tree("x", truncated=True), ("403", None), ("301", None)):
            with self.assertRaises(SystemExit):
                c.tree_verdicts([page], Trees(answer).get_json, Trees().sleep)


class MainNotJudged(unittest.TestCase):
    def run_main(self, lines, trees=(), answers=(), env=None):
        import contextlib
        import os
        import tempfile

        t, a, out = Trees(*trees), Answers(*answers), io.StringIO()
        with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as d, contextlib.redirect_stdout(out), \
                mock.patch.dict(os.environ, env or {}, clear=True):
            path = Path(d) / "output.json"
            path.write_text("\n".join(lines) + "\n")
            rc = c.main(["check_links.py", str(path)], get=a.get if answers else None, sleep=t.sleep,
                        get_json=t.get_json if trees else None)
        return rc, out.getvalue()

    def test_unjudged_files_of_ours_pass_when_their_tree_has_them_and_fail_when_not(self):
        raw = "https://raw.githubusercontent.com/fpgas-online/a/main/"
        lines = [line(raw + "x.py", status="ignored", info=UNAVAILABLE),
                 line(raw + "y.py", status="ignored", info=UNAVAILABLE),
                 line("https://example.org/", status="working", info="")]
        rc, out = self.run_main(lines, trees=[tree("x.py", "y.py")])
        self.assertEqual(rc, 0)
        self.assertIn("link check: 1 judged by it, 0 of them ours and judged again after a 5xx or a 429; 2 not judged"
                      " by it; 2 judged from repository trees, 0 asked of the GitHub API one by one; 0 of ours failing"
                      " by name, 0 of other people's not judged, listed, not failing; 1 GitHub API call(s)", out)
        rc, out = self.run_main(lines, trees=[tree("x.py")])
        self.assertEqual(rc, 1)
        self.assertIn("BROKEN, ours: setup/pi.md:7: https://raw.githubusercontent.com/fpgas-online/a/main/y.py"
                      " (not judged: ignored, service unavailable)", out)

    def test_somebody_elses_unjudged_link_is_printed_and_the_run_passes(self):
        rc, out = self.run_main([line("https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE",
                                      status="ignored", info=UNAVAILABLE)])
        self.assertEqual(rc, 0)
        self.assertIn("warning: setup/pi.md:7: https://github.com/im-tomu/fomu-hardware/blob/evt2/LICENSE (not judged", out)
        self.assertIn("1 of other people's not judged, listed, not failing; 0 GitHub API call(s)", out)

    def test_an_unjudged_site_page_of_ours_fails_the_run(self):
        rc, out = self.run_main([line("https://docs.fpgas.online/en/latest/", status="ignored", info=UNAVAILABLE)])
        self.assertEqual(rc, 1)
        self.assertIn("1 of ours failing by name", out)

    def test_issues_and_other_github_links_are_still_asked_one_by_one_and_counted(self):
        rc, out = self.run_main([line("https://github.com/fpgas-online/a/issues/3", status="ignored", info=UNAVAILABLE)],
                                answers=["200"])
        self.assertEqual(rc, 0)
        self.assertIn("1 asked of the GitHub API one by one", out)
        self.assertIn("1 GitHub API call(s)", out)

    def test_tree_judging_needs_a_token_unless_every_link_is_into_this_checkout(self):
        lines = [line("https://raw.githubusercontent.com/fpgas-online/a/main/x", status="ignored", info=UNAVAILABLE)]
        with self.assertRaises(SystemExit) as e:
            self.run_main(lines)
        self.assertIn("no GITHUB_TOKEN", str(e.exception))
        here = "https://raw.githubusercontent.com/fpgas-online/fpgas.online-docs/main/tools/check_links.py"
        rc, out = self.run_main([line(here, status="ignored", info=UNAVAILABLE)])
        self.assertEqual(rc, 0)
        self.assertIn("0 GitHub API call(s)", out)

    def test_the_count_line_adds_up_when_a_5xx_retry_and_an_unjudged_link_meet(self):
        # the review of f759ad4 printed "-1 of ours failing by name" for exactly this pair
        lines = [line("https://github.com/fpgas-online/a/blob/main/x.py", info="500 Server Error: Internal Server Error"),
                 line("https://raw.githubusercontent.com/fpgas-online/a/main/y.py", status="ignored", info=UNAVAILABLE),
                 line("https://docs.fpgas.online/en/latest/", status="ignored", info=UNAVAILABLE),
                 line("https://github.com/fpgas-online/a/issues/9", info="502 Server Error: Bad Gateway"),
                 line("https://digilent.com/x", status="ignored", info=UNAVAILABLE)]
        rc, out = self.run_main(lines, trees=[tree("x.py", "y.py")], answers=["200"])
        self.assertEqual(rc, 1)  # the docs.fpgas.online page, and only it
        self.assertIn("link check: 2 judged by it, 2 of them ours and judged again after a 5xx or a 429; 3 not judged"
                      " by it; 2 judged from repository trees, 1 asked of the GitHub API one by one; 1 of ours failing"
                      " by name, 1 of other people's not judged, listed, not failing; 2 GitHub API call(s)", out)
        self.assertEqual(out.count("BROKEN, ours:"), 1)

    def test_an_api_silent_for_the_trees_is_not_asked_one_by_one(self):
        lines = [line("https://raw.githubusercontent.com/fpgas-online/a/main/x", status="ignored", info=UNAVAILABLE),
                 line("https://github.com/fpgas-online/a/issues/3", status="ignored", info=UNAVAILABLE)]
        rc, out = self.run_main(lines, trees=[("503", None)] * 4, answers=["200"])
        self.assertEqual(rc, 1)
        self.assertIn("asked GitHub: https://github.com/fpgas-online/a/issues/3: broken (not asked: the GitHub API gave"
                      " no answer before)", out)
        self.assertIn("4 GitHub API call(s)", out)


class SelfTest(unittest.TestCase):
    def run_it(self, *answers):
        import contextlib

        t, out = Trees(*answers), io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = c.main(["check_links.py", "--self-test"], sleep=t.sleep, get_json=t.get_json)
        return rc, out.getvalue(), t

    def test_it_passes_when_the_file_is_there_and_the_other_is_not(self):
        rc, out, t = self.run_it(tree("fleet/src/fleet/services.py"))
        self.assertEqual((rc, len(t.paths)), (0, 1))
        self.assertIn("self-test: 4 of 4 as expected; 1 GitHub API call(s)", out)

    def test_it_fails_when_a_verdict_is_not_the_one_expected(self):
        rc, out, _ = self.run_it(tree("fleet/src/fleet/services.py", "fleet/src/fleet/no-such-file.py"))
        self.assertEqual(rc, 1)
        self.assertIn("WRONG: expected broken", out)
        self.assertEqual(self.run_it(tree())[0], 1)  # the file that is there, judged broken


if __name__ == "__main__":
    unittest.main()
