# Local validation and first maintenance fix

Date: 2026-12-13 (Asia/Seoul). Environment: macOS, Python 3.9.6.
Tool version after the fix: 0.1.1.

## Real-document compatibility check

The developer ran doclink-local against a local checkout of
[lycheeverse/lychee](https://github.com/lycheeverse/lychee) at revision
[`44cac3edd825bac0503f336efb54c4512a540097`](https://github.com/lycheeverse/lychee/tree/44cac3edd825bac0503f336efb54c4512a540097).
Fixtures and tests were excluded because that link-checker project intentionally
contains invalid-link examples. No code from that project was executed.

From a doclink-local checkout, with the sample checkout at `../lychee-sample`:

```sh
python3 -m doclink_local ../lychee-sample --exclude fixtures --exclude tests --json
```

Observed results before and after the fix:

| Measure | Result |
| --- | --- |
| Markdown documents read | 9 |
| Local destinations checked | 302 |
| Recognized links skipped | 490 |
| Findings | 0 |
| Exit code | 0 |

This is a developer-run compatibility check, not adoption, endorsement, or a
bug report from the lychee maintainers. It covers only the syntax and path
checks documented in [syntax.md](syntax.md); web URLs and heading fragments
were not validated.

## Bug found during local review

A literal comment opener in inline code incorrectly hid the real link after it:

```markdown
`<!--` [real](missing.md) `-->`
```

A code fence written inside an HTML comment could also hide links later in
the document. The original implementation removed code and comments in separate
passes, allowing one context's markers to affect the other context.

Three regression cases were added. Two failed before the change. The scanner
now handles code and comments in source order, preserving source line numbers.
All 26 tests passed after the change, including the three regression cases.

```sh
python3 -m unittest discover -s tests -v
python3 examples/demo.py
python3 -m doclink_local . --lang ko
```

The demo detected the intentionally misspelled destination with exit code 1,
then returned 0 after fixing its temporary fixture. The checker itself never
edits documents. These are initial development and maintenance records; the
project has no verified external user adoption or long-term maintenance history yet.
