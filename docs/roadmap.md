# Roadmap

This is a new project. There are no verified adoption or community-maintenance
claims yet. Priorities should change in response to actual user reports.

## Initial scope (0.1.0)

- Local Markdown file-link checking with no runtime dependencies.
- English/Korean findings and JSON output.
- Local automated tests, a reproducible demo, and documented parser limits.

## Candidate next steps

- Test on maintained Python versions and additional operating systems.
- Gather reproducible examples from users, then improve parser coverage.
- Add filename case checking for repositories moved between operating systems.
- Evaluate a real CommonMark parser if users need richer Markdown support.
- Add heading-fragment validation only after its GitHub-specific rules are defined.

No dates or unsupported compatibility guarantees are promised. Before a release,
run the test suite and self-check, review changes, update the changelog, and tag
the reviewed commit. Never publish credentials or private documents as fixtures.
