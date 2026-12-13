# doclink-local

Find broken **local file links** in Markdown, with actionable English or Korean messages.
Run it on your computer using Python's standard library: no API key, network requests,
or third-party runtime packages.

[한국어 설명](README.ko.md) · [Supported syntax](docs/syntax.md) · [Contributing](CONTRIBUTING.md)

## Why this exists

Renaming a guide or moving an image can quietly break a README. This small tool
shows the source file, line number, and missing destination before you publish.
Its first audience is Korean-speaking developers making their first open-source
repository. The implementation is intentionally small enough to study.

This is an early project, not a complete Markdown validator. If you need broad
Markdown support, web URL checking, or a mature tool, consider
[lychee](https://github.com/lycheeverse/lychee).

## Quick start

Download or clone this repository, open a terminal in its folder, and run:

```sh
python3 -m doclink_local examples/valid --lang ko
python3 examples/demo.py
python3 -m doclink_local .
```

Python 3.9 or newer is required; this initial version was tested locally on
macOS with Python 3.9.6. Use a currently maintained Python version for a new
installation. Other Python versions and operating systems are not yet verified.
There is no PyPI release at this stage.

The demo creates a temporary document, detects a misspelled link, fixes its own
temporary fixture, and runs again. It does not change your documents.

```text
'README.md':4 [missing] 'guied.md'
  파일이나 폴더가 없습니다. 철자와 문서 기준 상대 경로를 확인하세요.
문서 2개 · 로컬 링크 2개 · 건너뜀 0개 · 문제 1개
```

## Check another repository

Run these commands from this tool's folder. Replace the example path:

```sh
python3 -m doclink_local /path/to/your/repository --lang ko
python3 -m doclink_local /path/to/your/repository/docs --root /path/to/your/repository
python3 -m doclink_local . --exclude drafts --exclude 'vendor/*' --json
python3 -m doclink_local --help
```

- Relative destinations are resolved from the Markdown document's folder.
- Destinations starting with `/` are resolved from `--root`.
- The default root is the input directory, or the input file's parent.
- A path leaving the root is reported. Symlink directories are not traversed;
  symlink Markdown files found during a directory scan are reported as unread.
- Directory scans include `.md` and `.markdown` files. `.git`, `.venv`, `venv`,
  `node_modules`, and `__pycache__` are excluded.
- An exclusion matches a path component or a glob against a root-relative path.
  Quote globs so your shell does not expand them. Python `fnmatch` is used;
  this is not `.gitignore` syntax. Explicitly named files are still checked.

## Scope and exit codes

The tool checks that a local file or directory exists. It does **not** check
websites, heading anchors, full Markdown validity, HTML links, MDX, or every
CommonMark edge case. A `guide.md#missing-heading` link passes if `guide.md`
exists. Paths are checked using the local filesystem's case sensitivity.
Read [the syntax and limitations](docs/syntax.md) before relying on a clean report.

| Exit code | Meaning |
| --- | --- |
| `0` | No findings in the supported checks |
| `1` | One or more local destinations do not exist |
| `2` | Input/read/path errors, an out-of-root destination, or an incomplete scan |

`--json` writes a structured report to standard output. Findings use stable codes:
`missing`, `outside_root`, `invalid_path`, `read_error`, `symlink_document`.
An invalid input produces an `error` string and `exit_code: 2`.

## Development

```sh
python3 -m unittest discover -s tests -v
python3 -m doclink_local . --lang ko
```

All development and validation for this initial version took place on a local
computer. No cloud execution or GitHub Actions workflow is required.
See the [learning guide](docs/learning.ko.md), [roadmap](docs/roadmap.md),
[local validation and maintenance record](docs/validation.md), and [changelog](CHANGELOG.md).

## License

[MIT](LICENSE). Initial code and documentation were developed with Codex assistance.
Contributors should review generated changes and add a reproducing test for fixes.
