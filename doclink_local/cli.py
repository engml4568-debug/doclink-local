"""Command-line interface. Exit 0: no findings, 1: missing paths, 2: incomplete/error."""

import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .core import check


MESSAGES = {
    "en": {
        "missing": "Path not found. Check the spelling and the document's folder.",
        "outside_root": "Path leaves the root. Fix the link or set --root to the repository.",
        "invalid_path": "Path cannot be resolved. Check URL encoding and path characters.",
        "read_error": "Document or directory could not be read. Check UTF-8 encoding and permissions.",
        "symlink_document": "Symlink document was not read. Check its real file explicitly.",
        "summary": "{files} document(s), {checked} local link(s), {skipped} skipped, {findings} finding(s).",
        "scope": "File paths only; web URLs and heading fragments are not validated.",
    },
    "ko": {
        "missing": "파일이나 폴더가 없습니다. 철자와 문서 기준 상대 경로를 확인하세요.",
        "outside_root": "검사 범위를 벗어납니다. 링크를 수정하거나 --root로 저장소 루트를 지정하세요.",
        "invalid_path": "해석할 수 없는 경로입니다. URL 인코딩과 경로 문자를 확인하세요.",
        "read_error": "문서나 폴더를 읽지 못했습니다. UTF-8 인코딩과 읽기 권한을 확인하세요.",
        "symlink_document": "심볼릭 링크 문서는 읽지 않았습니다. 실제 파일을 직접 지정하세요.",
        "summary": "문서 {files}개 · 로컬 링크 {checked}개 · 건너뜀 {skipped}개 · 문제 {findings}개",
        "scope": "파일 경로만 검사합니다. 웹 주소와 제목 앵커(#...)의 유효성은 검사하지 않습니다.",
    },
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Check local Markdown file links without network access.")
    parser.add_argument("path", nargs="?", default=".", help="Markdown file or directory (default: .)")
    parser.add_argument("--root", type=Path, help="Repository root for /paths and boundary checks")
    parser.add_argument("--exclude", action="append", default=[], metavar="PATTERN", help="Skip a name or root-relative glob; repeatable")
    parser.add_argument("--lang", choices=("en", "ko"), default="en", help="Language for findings and summary")
    parser.add_argument("--json", action="store_true", help="Print a machine-readable report")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    try:
        report = check(Path(args.path), args.root, args.exclude)
    except (OSError, RuntimeError, ValueError) as error:
        if args.json:
            print(json.dumps({"error": str(error), "exit_code": 2}, ensure_ascii=False))
        else:
            print("doclink-local: {}".format(error), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        messages = MESSAGES[args.lang]
        for item in report.findings:
            # repr prevents control characters in a filename/link from affecting the terminal.
            print("{!r}:{} [{}] {!r}".format(item.file, item.line, item.code, item.target))
            print("  " + messages[item.code])
        print(messages["summary"].format(files=report.files, checked=report.checked,
                                         skipped=report.skipped, findings=len(report.findings)))
        print(messages["scope"])
    return report.exit_code
