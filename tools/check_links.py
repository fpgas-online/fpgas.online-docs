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
check marked broken with a 5xx or a 429 is asked again through GitHub's REST
API, with GITHUB_TOKEN. It fails only when the API says 404 or 410, or gives no
answer after spaced retries. After one link without an answer the API counts as down: the links after it are
not asked, and fail too. Any other answer, or a link the API cannot be
asked about, stops the run as a fault in this tool: it never counts as working.
"""

import json
import os
import re
import sys
import time
import urllib.error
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


def broken(lines):
    """The link check's broken links, from the lines of its output.json: (must be fixed, only warned about, to ask GitHub).

    A timeout counts as broken for a link of ours. A link of ours on github.com that the check could not judge
    (a 5xx or a 429) goes to the third list as (where, uri). Stops the run if the lines hold no entry at all.
    """
    ours, others, ask, entries = [], [], [], 0
    for line in lines:
        if not line.strip():
            continue
        entry = json.loads(line)
        entries += 1
        if entry["status"] not in ("broken", "timeout"):
            continue
        where = f"{entry['filename']}:{entry['lineno']}: {entry['uri']} ({entry['info']})"
        uri = entry["uri"]
        page = github_page(uri)
        if entry["status"] == "broken" and OUR_GITHUB.match(page) and NOT_JUDGED.search(entry["info"]):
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


def main(argv, get=None, sleep=time.sleep):
    if len(argv) != 2:
        raise SystemExit("usage: check_links.py docs/_build/linkcheck/output.json")
    ours, others, ask = broken(Path(argv[1]).read_text(encoding="utf-8").splitlines())
    if ask and get is None:
        token = os.environ.get("GITHUB_TOKEN")
        if not token:
            raise SystemExit(f"check_links: {len(ask)} GitHub link(s) of ours to ask the API about, and no GITHUB_TOKEN")
        get = lambda path: fetch(path, token)  # noqa: E731
    silent = False
    for where, uri in ask:
        result = "broken (not asked: the GitHub API gave no answer before)" if silent else verdict(uri, get, sleep)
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
    return 1 if ours else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
