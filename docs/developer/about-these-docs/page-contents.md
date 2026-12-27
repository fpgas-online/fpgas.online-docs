---
type: reference
owner: documentation maintainers
reader: someone writing or checking a docs.fpgas.online page
review: 2027-06-20
---

# What a page contains

This page lists what a docs.fpgas.online page must contain, by page type, with the limits and the diagram set.
It is for someone writing a page or checking one against the rules. It does not explain the reasons or the
review. Those are on [References on writing documentation](references.md) and
[Review and verification of a page](review.md). In each table, the first column names the part and the last
column gives what it must be.

Every rule carries a number in bold, such as 5.2: the section, then the rule within it. A review finding cites a
rule by that number. Later rules take the next free number in their section, so a cited number keeps its meaning.

## 1. Every page

| Part | Value |
|---|---|
| **1.1** Type | one of tutorial, how-to, reference, explanation; `landing` for an index page |
| **1.2** Opening | one to three sentences: what the page covers, for whom, what it leaves out |
| **1.3** Front matter | type, owner, reader, review date |
| **1.5** After a move or rename | a redirect from the old address |
| **1.6** Smallest size | more than links alone; more than two sentences |

## 2. Content with another home

| Content | Home |
|---|---|
| **2.1** A plan | the site's "what this site provides and plans" page, or the roadmap page |
| **2.2** A planned item's anchor | its issue or its milestone |
| **2.3** A dated record of work | no page |
| **2.4** A broken thing | an issue |
| **2.5** Questions and answers | no page: there is no FAQ |

## 3. A how-to

| Part | Value |
|---|---|
| **3.1** Title | "How to" and exactly what the page shows; unique; 65 characters at most |
| **3.2** Headings | What you need · Steps · Check · If it fails · Next; this order; no others |
| **3.3** What you need, bench page | every part with quantity and picture; every tool |
| **3.4** What you need, software page | the non-obvious prerequisites only, as plain text |
| **3.5** Steps | numbered; one bullet to a step; one imperative sentence: the place, the action, then the result in the same paragraph |
| **3.6** Check | what success looks like, pictured or quoted |
| **3.7** If it fails | at the step where it happens: what you see, the likely cause, the fix |
| **3.8** Next | five links at most |

## 4. Other pages

| Page | Type | Title | Body |
|---|---|---|---|
| **4.1** Tutorial | tutorial | the first success it reaches | one path from nothing; each step with a visible result; the success state pictured first |
| **4.2** Explanation | explanation | a noun phrase | prose; one idea to a paragraph; no numbered steps |
| **4.3** Explanation of a board's programming | explanation | the board and "programming" | one page for each board, in three layers: protocol, connection, tool |
| **4.4** Reference | reference | the thing looked up | a table or list, generated from source data where a data file exists; no steps; no prose beyond the scope sentences and the column definitions |
| **4.5** Orientation | explanation | the object | the whole object, then a master picture whose numbered callouts are the sections, each with its own crop |
| **4.6** Identification | reference | the variants | the variants side by side at one orientation and scale; the difference marked; a table of the tells |
| **4.7** Landing | landing | the section | one line for each destination and nothing else |

## 5. Limits

| Item | Limit |
|---|---|
| **5.1** Title | 65 characters |
| **5.2** Sentence | 25 words |
| **5.3** Paragraph | 3 to 5 sentences |
| **5.4** List | 2 to 7 items |
| **5.5** Callouts on a page | 2 |
| **5.6** Steps or prerequisites inside a callout | 0 |
| **5.7** Links on a page | 15 |
| **5.8** Heading levels | 5 |
| **5.9** Entries under one sidebar heading | 7 |
| **5.10** Alt text | 150 characters |

In 5.2 a code span counts as one word, however many words are inside it. "A good load ended
`ir: 1 isc_done 1 isc_ena 0 init 1 done 1`." is four words.

## 6. Words

| Class | Words |
|---|---|
| **6.1** Banned | `just`, `simply`, `easy`, `easily`, `straightforward`, `please note`, `click here`, `currently`, `soon`, `e.g.`, `i.e.`, `etc.`, `in order to`, `as of this writing`; "as soon as" is allowed |
| **6.2** Watched: allowed when not about time | `new`, `now`, `latest` |
| **6.3** Forbidden phrases | `Future:`, `Sources:`, `unverified`, `TODO`, `not yet`, `as read on` |

## 7. Text

- **7.1** Detail: full where the reader acts; a summary only where the reader orients.
- **7.2** The future, the unproven and the unused: none on a reader page. An unknown becomes an issue.
- **7.3** Names: one name for each thing, as printed on the part, with board markings in bold. "GPIO 4", never "pin 4".
- **7.4** Pin 1 and directions: by a visible marker or feature, never by colour, "left" or "above".
- **7.5** Numbers and dates: no number that drifts, and no date except on a fact that is itself dated.
- **7.6** What changes: anchored by a version or an issue number.
- **7.7** A source: one descriptive link in the sentence that needs it. No sources line, section or footnote.

## 8. Pictures

| Aspect | Value |
|---|---|
| **8.1** First mention | every physical thing named is pictured: the board, then each variant, connector and part |
| **8.2** Text beside a picture | the action and the check; never a description of the picture |
| **8.3** Alt text | what the picture shows for this step |
| **8.4** Render | matched to a photo of the same state before it ships |
| **8.5** No photo of that state | an existing photo, one from the web, or a line drawing; the wanted photo goes on the list |
| **8.6** State shown | the object as it sits in that step |
| **8.7** Viewpoint | one change at most in a sequence, then held |
| **8.8** In frame | pin 1 and the "this way up" cue |
| **8.9** Colour | one for each item across the page set |
| **8.10** Callout numbers | equal to the section numbers |
| **8.11** Wire colours | the real cable's |
| **8.12** Labels | on the pin, not in a numbered key |
| **8.13** Light and dark | one figure that follows the viewer's theme; print gets the light one |
| **8.14** Terminal output | text, never an image |
| **8.15** Information in one diagram | one paragraph's worth |

## 9. Diagrams

| Aspect | Value |
|---|---|
| **9.1** For each step | one action diagram at a fixed viewpoint; never one diagram reused across steps |
| **9.2** Figure that opens a page | its callouts are the page's sections |
| **9.3** Model | one: the board geometry, pin 1, the Pi header, `wiring.toml`, the cable |
| **9.4** A view's id sets | crop, highlight, state, orientation, theme |
| **9.5** A crop | carries a whole-object inset |
| **9.6** Part added in the step | at least half visible |
| **9.7** Earlier parts | at least a tenth visible |
| **9.8** Attachment point | unoccluded |
| **9.9** Motion | arrowed |
| **9.10** Small fasteners | an inset |
| **9.11** Repeated identical attachments | shown twice, then collapsed |
| **9.12** Wires, everything connected | crossing, as they do |
| **9.13** Building diagram | drawn for clarity and for ease of making the cable |
| **9.14** Debugging diagram | drawn as the real layout |
| **9.15** Which of the two | stated on the page |

### The build-guide diagram set

Its rows are rules of section 9 too, and each names its slot.

| Rule and slot | Shows |
|---|---|
| **9.16** slot 1 | the finished cable in place |
| **9.17** slot 2 | the cable and its internals |
| **9.18** slot 3 | the connectors and the function of every pin |
| **9.19** slot 4 | the assembly steps |
| **9.20** slot 5 | the verification steps |
| **9.21** slot 6 | the plugging-in steps |
| **9.22** slot 7 | the result after each major group of steps |
| **9.23** slot 8 | the wrong configurations: what you see, the cause, the fix |

### The figures every board gets

Its rows are rules of section 9 too.

| Figure | Shows |
|---|---|
| **9.24** Whole board | the top and the bottom |
| **9.25** Connectors | each one, with pin 1 |
| **9.26** Wiring | the cable as the ribbon lies |
| **9.27** Programming | the three layers: protocol, connection, tool |
| **9.28** Variants | the comparison, side by side |

## 10. What the build checks

These run on every pull request, in [`docs.yml`](https://github.com/fpgas-online/fpgas.online-docs/blob/main/.github/workflows/docs.yml).
A reviewer checks every other rule on this page. Check says what fails the pull request, and By names the file that looks for it.

| Check | By |
|---|---|
| **10.2** A title over 65 characters, on a wrapper page (a `WRAPPERS` row of `tools/sync_repos.py`) | `tools/test_sync_repos.py` |
| **10.3** A title that is not unique, among the wrapper pages | `tools/test_sync_repos.py` |
| **10.9** A drawing without its dark twin, or a pair that the theme does not switch | `tools/test_dark_twins.py` |
| **10.16** A link to a page or a heading of these docs that does not exist | the build, which makes every warning an error |
| **10.22** A broken link into our own repositories and sites. A broken link to another site is listed in the run and fails nothing | `tools/check_links.py` |
| **10.23** A page in no `toctree` | the build |
| **10.24** A link to a target that two pages define | `tools/test_labels.py` |
| **10.25** A drawing made by a script in `tools/` that is not what the script writes | the `tools/test_*_figure*.py` of that drawing |
| **10.26** A renamed page whose entry in `tools/moved_pages.json` names a page that is not there | `tools/test_moved_pages.py` |
| **10.27** A page written here without its type, owner, reader or review date, or with a type or a date in another form | `tools/test_page_rules.py` |
| **10.28** A picture without alternative text, or with more than 150 characters of it | `tools/test_page_rules.py` |
| **10.29** A placeholder such as `<serial>` outside code, which a browser does not show | `tools/test_swallowed_words.py` |
| **10.30** A change made here to a page or a picture that the sync copies: the next sync would undo it | `tools/test_copied_files.py` |
| **10.31** A banned word or a forbidden phrase (6.1, 6.3) on a page written here, outside code, link targets and quotations | `tools/test_words.py` |

**10.32** A page written here whose review date has passed: nothing fails, but the run warns, and the summary of its job lists the pages. Review the page, then set a new date. The warning counts apart the copies past their own date, which an edit here cannot renew: a copy's date is its owning repository's. A wrapper carries no date of its own: it is as reviewed as its least reviewed include. The warning counts, in a sentence of its own, the wrappers that are not fully reviewed. In each, an include is past its date, has no date, is missing or lies outside `docs/`, or there is no include. The job's summary names each one with that include. Where they add something, it adds the repository and the kind: copied from a page, generated from data, or written here. A section copied from a page carries that page's review date, when it has one. (`tools/review_dates.py`)
