---
type: explanation
owner: documentation maintainers
reader: someone whose docs.fpgas.online page is about to be reviewed, or who reviews one
review: 2027-06-20
---

# Review and verification of a page

This page explains what happens to a docs.fpgas.online page between "written" and "merged". It is for an author who
wants to know what will be asked, and for a reviewer. It does not list the rules a page is checked against. Those are
on [What a page contains](page-contents.md).

## A small fix

A wrong word, number, command or link needs a pull request that says what was wrong and how you know. The checks must be
green, and a maintainer reviews it. [How to change these docs](../../contributing.md) has the steps. The rest of this
page is for a new page, or a page whose steps change.

## What the reviewer is given

The reviewer is never the author. The author hands over four things, so that the review judges the page a
reader will see. Markup alone is not enough, because a wrong highlight cannot be seen in markup.

- The pull request. Its body names the reader and type of each page, the views used and missing, and the photos wanted.
- Every fact left out of the page, each with its issue, also in that body.
- The rendered page as screenshots of each step, at desktop and phone width, in light and dark, with the image files.
- For a page about a board, a few lines that say what the board is and which hosts it can physically work with.

## A review in two passes

The first pass uses the page. The reviewer follows it as the reader named in its front matter and returns one
row for each step. Each row answers three questions. Could I do it from the picture and one line? What did I
guess? What did I look for and not find?

The second pass audits the page. Before judging a figure, the reviewer says what it shows. The reviewer then
marks each hardware statement as measured, as taken from the vendor's document, or as without a source.

The review covers the change, as rendered. A problem outside the change is filed as an issue, not fixed in the
same pull request. Every finding ends in one of two places: fixed in the pull request, or filed as an issue
that the pull request names. A finding that a page breaks a rule cites the rule's number from
[What a page contains](page-contents.md).

The review record holds the table of steps, the audit, and every stop of the bench run. None of it goes onto
the page. Generator or tooling code in the same change gets a code review as well.

## The bench run

A procedure is executed before it merges, by someone other than the author. A bench page is run on the real
hardware, and a software page in a clean environment. Every stop and every question is written down.

A stop means the step is unfinished. The page does not merge until the stop is answered on the page. This is the
difference between a page that is true and a page that can be followed.

## The build checks

The checks fail a pull request on broken links, on warnings of the build, and on drawings without a dark version, among
others. They do not read the text. The reviewer checks the words, the lengths and the headings against
[What a page contains](page-contents.md). Each check is listed under
[what the build checks](page-contents.md#10-what-the-build-checks).

## The merge gate

Four things must hold before a page merges. The independent review is clean. The build is green on the head
that will merge. That head contains the main branch, checked in the merge command itself. And a documentation
maintainer has followed one procedure on the page from start to finish.

A pull request holds one page, or one coherent set of pages such as a board's tree. A change that makes a page
wrong carries the page's fix in the same pull request. Unrelated pages never share one.

## Staying true after the merge

A copied page follows its repository: a workflow compares every copy with its source each day, and opens a pull request when
one changed. A page written here has no such check, so the pull request that makes it wrong has to correct it. Each
page written here also carries a review date: once the date has passed, the build warns and lists the page, and a review
of the page sets a new date ([rule 10.32](page-contents.md#10-what-the-build-checks)).

What is no longer true is removed, not marked. Deprecated content is deleted. A procedure that nobody has
executed is removed. Content that appears twice becomes one source and a link to it.
