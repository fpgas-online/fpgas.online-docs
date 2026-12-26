#!/usr/bin/env python3
"""Fail when the link check found a broken link that is ours to keep working.

    sphinx-build -b linkcheck docs docs/_build/linkcheck
    GITHUB_TOKEN=... python tools/check_links.py docs/_build/linkcheck/output.json

The link check itself may not fail the build: other people's sites go down, or
refuse a robot, for reasons that have nothing to do with a change here. A link
into one of our own repositories or sites is different: when it breaks, a file
was renamed or a page removed, and the documentation is wrong until it follows.
Those fail; the rest are listed as warnings.

A link of ours that timed out fails too: the check could not show that it
works. So does a link check that judged nothing (an empty output.json is what
a check that died leaves behind).

A board's live page (`https://welland.fpgas.online/fpgas/pi-sw2-p34.html`)
answers 404 whenever that board is not up, so a page must not link one: link
the list of boards, or the Pi's own page under `/fleet/`. It fails as any other
link of ours does.

Not ours to fail on, although on our sites: any link the check could not judge
because the server limited the rate of requests (429).

One host of ours only warns when it cannot be reached: ps1.fpgas.online, the
site at ps1. It is run at that site, which this project does not touch, so a
refused connection or a timeout there says nothing about this repository and
cannot be fixed from it. Any other answer from it (a 404: a page renamed or
removed) still fails, as for any link of ours. UNREACHABLE_ONLY_WARNS below.

The link check does not ask github.com for a file's page (`/blob/`): it asks
raw.githubusercontent.com for the file itself (raw_file() below, called from
docs/conf.py). github.com limits the rate of page requests, and told the check to
wait for most of its run. So a broken link to a file is reported by its raw
address, and once only: at the first page and line that link the file. Search
docs/ for its name to find the others.

github.com answers the Actions runner's page requests with 500s and 429s that
say nothing about the link (docs #216 lost 22 links of ours to 500s in one
run). So a link into github.com/fpgas-online or github.com/mithro that the
check marked broken with a 5xx or a 429 is judged again through GitHub's REST
API, with GITHUB_TOKEN: a file or folder link from its repository's tree (below),
any other link asked one by one. It fails only when the API says 404 or 410 (or
the tree lacks the path), or gives no answer after spaced retries. After one
request without an answer the API counts as down: the links after it are not
asked, and fail too; the trees are listed first, so that holds for both. Any
other answer, or a link the API cannot be asked about, stops the run as a fault
in this tool: it never counts as working.

A link the check did not judge never counts as working either. Sphinx writes a 503 as "ignored" ("service
unavailable"); the raw files of our repositories came back so 96 times in one run (docs issue 445). Any status
other than working, redirected, local, unchecked, broken and timeout, and "ignored" with a reason (the configuration's
own ignores have none), is not judged:

* a file or folder link into a repository of ours is judged from the repository's tree: one listing per repository and
  ref covers every link into it (tree_verdicts()), so a run costs one API call per repository linked, not one per link.
  A link into these docs at main is judged from this checkout's tracked files (`git ls-files`), with no call at all,
  and a path with a `.` or `..` segment in it is broken;
* any other github.com link of ours is asked of the API as above;
* any other link of ours fails, by name;
* somebody else's is listed as not judged and fails nothing: a later run judges it.

The last line counts the links by how each was judged, and the API calls made. Every number in it is counted where
the thing it counts happens, never worked out from the others.
"""

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

OURS = re.compile(
    r"^https?://("
    r"((www\.)?github\.com|raw\.githubusercontent\.com|ghcr\.io)/(fpgas-online|mithro)(/|$)"
    r"|(fpgas-online|mithro)\.github\.io([:/?#]|$)"
    r"|([a-z0-9-]+\.)*fpgas\.online([:/?#]|$))",
    re.I,
)
RATE_LIMITED = re.compile(r"^429\b")  # the info starts with the status: "429 Client Error: ..."
NOT_JUDGED = re.compile(r"^(429|5\d\d)\b")  # "500 Server Error: ...": the server did not say whether the link works
OUR_GITHUB = re.compile(r"^https?://github\.com/(fpgas-online|mithro)(/|$)", re.I)
# The one host of ours that only warns when it cannot be reached (see the module's docstring): the site at ps1.
UNREACHABLE_ONLY_WARNS = re.compile(r"^https?://ps1\.fpgas\.online([:/?#]|$)", re.I)
# How the link check words a server that could not be reached: no connection, or no answer in time.
UNREACHABLE = re.compile(r"NewConnectionError|ConnectTimeout|ReadTimeout|Connection refused|timed out", re.I)

GITHUB_FILE = re.compile(r"^https://github\.com/([^/?#]+)/([^/?#]+)/blob/([^?#]+)")
RAW_FILE = re.compile(r"^https://raw\.githubusercontent\.com/([^/?#]+)/([^/?#]+)/([^?#]+)")

API = "https://api.github.com/"
# The statuses that judge a link (sphinx.builders.linkcheck, Sphinx 8.1): any other is not a judgement.
JUDGED = ("working", "redirected", "local", "unchecked", "broken", "timeout")
OUR_GITHUB_PATH = re.compile(r"^https?://github\.com/(fpgas-online|mithro)/([^/?#]+)/(blob|tree)/([^?#]*)", re.I)
# The repository this tool lives in: a link into it at main is judged from its own checkout.
DOCS_REPO = ("fpgas-online", "fpgas.online-docs")
DOCS_ROOT = Path(__file__).resolve().parents[1]
WAITS = (10, 30, 90)  # seconds before each retry of a GitHub API request that got no answer
NO_ANSWER = re.compile(r"^(429|5\d\d)$")
SILENT = "broken (GitHub API gave no answer"


def raw_file(uri):
    """The address of the file that a github.com/.../blob/... link shows, or None for any other link."""
    m = GITHUB_FILE.match(uri)
    return f"https://raw.githubusercontent.com/{m[1]}/{m[2]}/{m[3]}" if m else None


def github_page(uri):
    """raw_file() turned round: the github.com page of a raw address. Any other link stays as it is."""
    m = RAW_FILE.match(uri)
    return f"https://github.com/{m[1]}/{m[2]}/blob/{m[3]}" if m else uri


def api_path(uri):
    """The REST API path that tells whether a github.com link of ours works.

    Raises ValueError for a link of a form the API cannot be asked about.
    """
    m = re.match(r"^https?://github\.com/([^?#]*)", uri, re.I)
    if not m:
        raise ValueError(f"not a github.com link: {uri}")
    parts = [p for p in m.group(1).split("/") if p]
    if len(parts) == 1:
        return f"users/{parts[0]}"  # an organisation or a user
    repo = f"repos/{parts[0]}/{parts[1]}"
    rest = parts[2:]
    if not rest:
        return repo
    if rest in (["issues"], ["pulls"]):
        return f"{repo}/{rest[0]}?per_page=1"
    if len(rest) == 3 and rest[:2] == ["releases", "tag"]:
        return f"{repo}/releases/tags/{rest[2]}"
    if len(rest) == 2 and rest[0] == "issues" and rest[1].isdigit():
        return f"{repo}/issues/{rest[1]}"
    if len(rest) == 2 and rest[0] == "pull" and rest[1].isdigit():
        return f"{repo}/pulls/{rest[1]}"
    if len(rest) == 2 and rest[0] == "commit" and re.fullmatch(r"[0-9a-f]{7,40}", rest[1]):
        return f"{repo}/commits/{rest[1]}"
    if len(rest) >= 2 and rest[0] in ("blob", "tree"):
        # The ref is taken as one path segment: main, or a commit. longer_refs() has the branches with a / in their name.
        return f"{repo}/contents/{'/'.join(rest[2:])}?ref={rest[1]}"
    raise ValueError(f"no GitHub API check for this form of link: {uri}")


def longer_refs(uri):
    """The API paths to ask when api_path's answer is 404 and the link names a file or a folder.

    github.com/o/r/blob/fix/a/x.md is the file a/x.md of the branch "fix", or x.md of the branch "fix/a".
    """
    owner, name, kind, *rest = [p for p in re.sub(r"[?#].*", "", uri).split("/")[3:] if p] + [""] * 3
    rest = [p for p in rest if p]
    if kind not in ("blob", "tree"):
        return []
    last = len(rest) if kind == "tree" else len(rest) - 1  # a blob link names at least a file
    return [
        f"repos/{owner}/{name}/contents/{'/'.join(rest[n:])}?ref={'/'.join(rest[:n])}" for n in range(2, last + 1)
    ]


def fetch(path, token):
    """GET path from the GitHub API: its HTTP status, or "no answer" for a network failure."""
    request = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return str(response.status)
    except urllib.error.HTTPError as e:
        return str(e.code)
    except (urllib.error.URLError, TimeoutError) as e:
        return f"no answer ({e})"


def verdict(uri, get, sleep=time.sleep):
    """Whether a github.com link of ours works, asked through the API: "ok" or "broken (...)".

    get(path) returns the HTTP status as a string, or "no answer (...)". A 5xx, a 429 or no answer is
    asked again after each of WAITS. Raises SystemExit on any other status: a fault in this tool.
    """
    try:
        path = api_path(uri)
    except ValueError as e:
        raise SystemExit(f"check_links: {e}: add its form to api_path") from e
    answers = []
    for wait in (0, *WAITS):
        if wait:
            sleep(wait)
        status = get(path)
        answers.append(status)
        if status == "200":
            return "ok"
        if status in ("404", "410"):
            if any(get(longer) == "200" for longer in longer_refs(uri)):
                return "ok"
            return f"broken (GitHub API {status} for {path})"
        if not (NO_ANSWER.match(status) or status.startswith("no answer")):
            raise SystemExit(f"check_links: GitHub API answered {status} for {path} ({uri}): neither working nor broken")
    return f"{SILENT} for {path}: {', '.join(answers)})"


def judged(entry):
    """Whether the link check judged this entry: a status that judges, or one of the configuration's own ignores."""
    return entry["status"] in JUDGED or (entry["status"] == "ignored" and not entry.get("info"))


def broken(lines, counts=None):
    """The link check's broken links, from the lines of its output.json: (must be fixed, only warned about, to ask GitHub).

    A timeout counts as broken for a link of ours. A link of ours on github.com that the check could not judge
    (a 5xx or a 429) goes to the third list as (where, uri). Stops the run if the lines hold no entry at all.
    """
    ours, others, ask, entries = [], [], [], 0
    tally = counts if counts is not None else {}
    for key in ("judged", "not judged", "judged again", "ours failing by name", "others not judged"):
        tally.setdefault(key, 0)
    for line in lines:
        if not line.strip():
            continue
        entry = json.loads(line)
        entries += 1
        uri = entry["uri"]
        page = github_page(uri)
        if not judged(entry):
            tally["not judged"] += 1
            where = f"{entry['filename']}:{entry['lineno']}: {uri} (not judged: {entry['status']}"
            where += f", {entry['info']})" if entry.get("info") else ")"
            if OUR_GITHUB.match(page):
                ask.append((where, page))
            elif OURS.match(uri):
                tally["ours failing by name"] += 1
                ours.append(where)  # ours, and no way to judge it here: it fails by name
            else:
                tally["others not judged"] += 1
                others.append(where)
            continue
        tally["judged"] += 1
        if entry["status"] not in ("broken", "timeout"):
            continue
        where = f"{entry['filename']}:{entry['lineno']}: {entry['uri']} ({entry['info']})"
        if entry["status"] == "broken" and OUR_GITHUB.match(page) and NOT_JUDGED.search(entry["info"]):
            tally["judged again"] += 1
            ask.append((where, page))
            continue
        fails = OURS.match(uri) and not RATE_LIMITED.search(entry["info"])
        if fails and UNREACHABLE_ONLY_WARNS.match(uri) and (entry["status"] == "timeout" or UNREACHABLE.search(entry["info"])):
            others.append(where)  # the site at ps1 could not be reached: a warning, never a failure
            continue
        if entry["status"] == "timeout" and not fails:
            continue  # somebody else's slow site: not even a warning
        (ours if fails else others).append(where)
    if not entries:
        raise SystemExit("check_links: the link check judged no link at all: it did not run to its end")
    return ours, others, ask


def fetch_json(path, token):
    """GET path from the GitHub API: (HTTP status, the parsed body or None); "no answer (...)" for a network failure."""
    request = urllib.request.Request(API + path, headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return str(response.status), json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        return str(e.code), None
    except (urllib.error.URLError, TimeoutError) as e:
        return f"no answer ({e})", None


def is_file_link(page):
    """Whether a github.com link of ours names a file or a folder of a repository (a blob or a tree)."""
    return bool(OUR_GITHUB_PATH.match(page))


def in_docs_checkout(page):
    """Whether a file or folder link names these docs at main, which this checkout judges with no API call."""
    m = OUR_GITHUB_PATH.match(page)
    return bool(m) and (m[1].lower(), m[2].lower()) == DOCS_REPO and m[4].split("/")[0] == "main"


def tracked(root, parts):
    """"ok" when parts name a file or folder git tracks in the checkout at root (none: its top), else "broken (...)"."""
    path = "/".join(parts)
    if any(p in (".", "..") for p in parts):
        return f"broken (a path with a . or .. in it: {path})"
    if not parts:
        return "ok"
    # --literal-pathspecs: a * ? or [ in a link is a character of its path, never a wildcard
    listed = subprocess.run(["git", "-C", str(root), "--literal-pathspecs", "ls-files", "-z", "--", path],
                            capture_output=True, text=True, check=True).stdout
    return "ok" if listed else f"broken (not a tracked file or folder of this checkout: {path})"


def tree_verdicts(pages, get_json, sleep=time.sleep, docs_root=DOCS_ROOT):
    """Judge file and folder links of ours from their repositories' trees: ({page: verdict}, API calls, API silent).

    A verdict is "ok" or "broken (...)". "API silent" says a listing got no answer, so that main() asks nothing after it.

    get_json(path) returns (status, body). One listing (git/trees/<ref>?recursive=1) is fetched per repository and
    ref, and every link into it is judged from it. A ref with a / in it is tried a segment at a time, as longer_refs()
    does. A link into these docs at main is judged from docs_root's tracked files (tracked()). A 5xx, a 429 or no answer is asked again after
    each of WAITS; after a listing without an answer the links after it are not asked and are broken. A truncated
    listing, or any other status, stops the run: it never counts as working.
    """
    listings, results, calls, silent = {}, {}, 0, False
    for page in pages:
        if page in results:
            continue
        m = OUR_GITHUB_PATH.match(page)
        owner, repo, kind = m[1], m[2], m[3].lower()
        rest = [urllib.parse.unquote(p) for p in m[4].split("/") if p]
        if not rest:
            raise SystemExit(f"check_links: no ref in {page}")
        if in_docs_checkout(page):
            results[page] = tracked(docs_root, rest[1:])
            continue
        if silent:
            results[page] = "broken (not asked: the GitHub API gave no answer before)"
            continue
        result = None
        last = len(rest) if kind == "tree" else len(rest) - 1  # a blob link names at least a file
        if re.fullmatch(r"[0-9a-f]{40}", rest[0]):
            last = 1  # a whole commit hash is the ref itself: no longer reading of it to try
        for n in range(1, max(last, 1) + 1):
            ref, path = "/".join(rest[:n]), "/".join(rest[n:])
            key = (owner.lower(), repo.lower(), ref)
            if key not in listings:
                api = f"repos/{owner}/{repo}/git/trees/{urllib.parse.quote(ref, safe='')}?recursive=1"
                answers = []
                for wait in (0, *WAITS):
                    if wait:
                        sleep(wait)
                    status, body = get_json(api)
                    calls += 1
                    answers.append(status)
                    if not (NO_ANSWER.match(status) or status.startswith("no answer")):
                        break
                if status == "200":
                    if body.get("truncated"):
                        raise SystemExit(f"check_links: the tree of {owner}/{repo} at {ref} is truncated:"
                                         " its links cannot be judged from it")
                    listings[key] = {item["path"] for item in body["tree"]}
                elif status in ("404", "409", "422"):
                    listings[key] = None  # no such ref under this reading (409: an empty repository)
                elif NO_ANSWER.match(status) or status.startswith("no answer"):
                    silent = True
                    result = f"{SILENT} for {api}: {', '.join(answers)})"
                    break
                else:
                    raise SystemExit(f"check_links: GitHub API answered {status} for {api} ({page}):"
                                     " neither working nor broken")
            listing = listings[key]
            if listing is not None and (not path or path in listing):
                result = "ok"
                break
        results[page] = result or f"broken (not in the tree of {owner}/{repo} under any reading of its ref)"
    return results, calls, silent


# The self-test's links, with the verdict each must get: one tree listing (one API call) and git ls-files.
SELF_TEST_REF = "https://github.com/fpgas-online/fpgas.online-site/blob/b2d07083d16fed4ce446c9ac8446778fc28fecf3/"
SELF_TEST = {
    SELF_TEST_REF + "fleet/src/fleet/services.py": "ok",
    SELF_TEST_REF + "fleet/src/fleet/no-such-file.py": "broken",
    "https://github.com/fpgas-online/fpgas.online-docs/blob/main/tools/check_links.py": "ok",
    "https://github.com/fpgas-online/fpgas.online-docs/blob/main/tools/no-such-file.py": "broken",
}


def self_test(get_json, sleep=time.sleep):
    """Judge SELF_TEST's links the way an unjudged link is judged: 0 when every verdict is the one expected, else 1.

    Run on every CI run, so that the token, the tree endpoint and git ls-files are seen working there, not only on
    a day when links come back 503 (docs issue 445).
    """
    verdicts, calls, _ = tree_verdicts(list(SELF_TEST), get_json, sleep)
    wrong = 0
    for page, want in SELF_TEST.items():
        right = verdicts[page] == "ok" if want == "ok" else verdicts[page].startswith("broken")
        wrong += not right
        print(f"self-test: {page}: {verdicts[page]} ({'as expected' if right else 'WRONG: expected ' + want})")
    print(f"self-test: {len(SELF_TEST) - wrong} of {len(SELF_TEST)} as expected; {calls} GitHub API call(s)")
    return 1 if wrong else 0


def main(argv, get=None, sleep=time.sleep, get_json=None):
    if argv[1:] == ["--self-test"]:
        if get_json is None:
            token = os.environ.get("GITHUB_TOKEN") or sys.exit("check_links: --self-test needs GITHUB_TOKEN")
            get_json = lambda path: fetch_json(path, token)  # noqa: E731
        return self_test(get_json, sleep)
    if len(argv) != 2:
        raise SystemExit("usage: check_links.py docs/_build/linkcheck/output.json | --self-test")
    counts = {}
    ours, others, ask = broken(Path(argv[1]).read_text(encoding="utf-8").splitlines(), counts)
    files = [(where, uri) for where, uri in ask if is_file_link(uri)]
    ask = [(where, uri) for where, uri in ask if not is_file_link(uri)]
    tree_links = sum(not in_docs_checkout(uri) for _, uri in files)
    if (ask and get is None) or (tree_links and get_json is None):
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit(f"check_links: {len(ask) + tree_links} GitHub link(s) of ours to judge through the API,"
                             " and no GITHUB_TOKEN")
        get = get or (lambda path: fetch(path, token))  # noqa: E731
        get_json = get_json or (lambda path: fetch_json(path, token))  # noqa: E731
    verdicts, calls, silent = tree_verdicts([uri for _, uri in files], get_json, sleep) if files else ({}, 0, False)
    for where, uri in files:
        print(f"judged from its repository's tree: {uri}: {verdicts[uri]}")
        if verdicts[uri] != "ok":
            ours.append(f"{where}; {verdicts[uri]}")
    for where, uri in ask:  # after the trees: an API that was silent for them is not asked again
        if silent:
            result = "broken (not asked: the GitHub API gave no answer before)"
        else:
            asked = []
            result = verdict(uri, lambda path: asked.append(path) or get(path), sleep)
            calls += len(asked)
        silent = silent or result.startswith(SILENT)
        print(f"asked GitHub: {uri}: {result}")
        if result != "ok":
            ours.append(f"{where}; {result}")
    for where in others:
        print(f"warning: {where}")
    for where in ours:
        print(f"BROKEN, ours: {where}")
    print(f"{len(ours)} broken link(s) into our own repositories and sites; {len(others)} other(s), not failing;"
          f" {len(ask)} asked of the GitHub API")
    print(f"link check: {counts['judged']} judged by it, {counts['judged again']} of them ours and judged again after a"
          f" 5xx or a 429; {counts['not judged']} not judged by it; {len(files)} judged from repository trees,"
          f" {len(ask)} asked of the GitHub API one by one; {counts['ours failing by name']} of ours failing by name,"
          f" {counts['others not judged']} of other people's not judged, listed, not failing; {calls} GitHub API call(s)")
    return 1 if ours else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
