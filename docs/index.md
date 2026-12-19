---
type: landing
owner: documentation maintainers
reader: anyone arriving at docs.fpgas.online
review: 2027-06-20
---

# fpgas.online

fpgas.online is FPGA boards you can reach over the internet. Each board sits on a Raspberry Pi at a site, wired so
that a design can be loaded, driven and watched from anywhere.

## The four sections

- [User documentation](user/index.md): for someone using a board through a site.
- [Admin documentation](admin/index.md): for someone running a site.
- [Developer documentation](developer/index.md): for someone changing the software or these pages.
- [Resources](resources/index.md): pinouts, standards and outside documents.

## I want to

- Use a board from a website, with nothing but a browser: [Using a board](user/boards/index.md) says where to start. [Sites](sites/index.md) says what each site offers.
- Know what is coming: [Roadmap](roadmap.md).
- Set up a board on a Raspberry Pi at my bench: [Boards](boards/index.md), then the board's own pages.
- Check that a board on a Raspberry Pi works: [Checking a board: fpgas-verify](verify/fpgas-verify.md).
- Know what a repository is for: [Repositories](repositories.md).
- Find out why a board or the site does not work: [When something does not work](admin/when-it-does-not-work.md).
- Keep a site running: [How to maintain it](admin/maintain.md).

```{toctree}
:hidden:

user/index
admin/index
developer/index
resources/index
```
