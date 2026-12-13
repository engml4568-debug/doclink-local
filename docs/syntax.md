# Supported syntax and limitations

This is a scoped file-path checker, not a CommonMark parser. A clean report is
not proof that every link in a document works.

## Supported

- Single-line inline links: `[guide](docs/guide.md)`.
- Images: `![diagram](images/diagram.svg)`; linked images check both paths.
- Balanced parentheses and Markdown backslash escapes in destinations.
- Angle-bracket paths with spaces: `[guide](<docs/getting started.md>)`.
- Optional single-line quoted or parenthesized titles.
- Full, collapsed, and shortcut references with single-line definitions.
  Labels are case-insensitive, with whitespace normalized; the first definition wins.
  Unused definitions are not checked. Undefined references are not treated as links.
- UTF-8 documents, including a UTF-8 BOM; percent-encoded UTF-8 destinations.
- Local paths with query strings or fragments: only the path is checked.
- Existing directories are valid destinations, without requiring an index file.

## Ignored by design

- Any URI scheme (`https:`, `mailto:`, `file:`, etc.), protocol-relative URLs,
  empty destinations, and fragment-only or query-only links.
- Top-level fenced code blocks, lines indented with four spaces or a tab,
  inline code spans, and HTML comments.
- Symlink directories when walking a directory. Symlink Markdown documents
  encountered during a directory scan produce an error rather than being read.
- HTML links, autolinks, wiki links, MDX, and generated/template destinations.

## Known limitations

- Multiline labels, destinations, titles, and reference definitions are unsupported.
- Complex blockquote/list nesting and HTML blocks are not parsed. In particular,
  four-space-indented list content is treated as code, and code fences inside
  blockquotes are not recognized. Reformat or exclude those documents if needed.
- HTML entities in destinations are not decoded.
- Backslashes used as path separators are rejected; use `/` in Markdown paths.
- Filename case follows the host filesystem. A link that works on a
  case-insensitive Mac may still fail on a case-sensitive system.
- The scanner does not read `.gitignore`, check web endpoints or heading IDs,
  suggest renamed destinations, or modify source files.
- There are no document-size limits. Use trusted repositories of reasonable size.

`checked` counts local destinations that reached the path-boundary/existence check;
`skipped` counts recognized links intentionally omitted (for example web URLs).
Unsupported syntax and ignored code are not included in these counts.
