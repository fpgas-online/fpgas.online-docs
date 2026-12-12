# fpgas.online-docs

Documentation for [fpgas.online](https://fpgas.online), published at
<https://docs.fpgas.online>.

Sphinx, configured for Markdown via [MyST](https://myst-parser.readthedocs.io/).
Pages are `.md`; reStructuredText still works if a page ever needs it.

## Change a page

Start with [How to change these docs](docs/contributing.md): which file to change, how to build and test on your
computer, and what happens to your pull request. Many pages under `docs/` are copies from another repository, and a change
to the copy here is lost.

## Read the Docs

The project builds from `.readthedocs.yaml`. `docs.fpgas.online` is a CNAME to
`readthedocs.io`; Read the Docs routes on the `Host` header, so the domain also
has to be registered as a custom domain on the project itself.

## Licence

Apache 2.0. See [LICENSE](LICENSE).
