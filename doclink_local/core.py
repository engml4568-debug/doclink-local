"""Small, deliberately scoped Markdown parser and local path checker.

This is not a full CommonMark implementation. See docs/syntax.md for the
supported syntax. Reading documents and checking path existence never uses
the network, modifies files, or executes document contents.
"""

from dataclasses import asdict, dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path
import os
import re
import string
from typing import Dict, Iterator, List, Optional, Sequence, Tuple
from urllib.parse import unquote, urlsplit


DEFAULT_EXCLUDES = (".git", ".venv", "venv", "node_modules", "__pycache__")
MARKDOWN_SUFFIXES = {".md", ".markdown"}


@dataclass
class Link:
    line: int
    target: str


@dataclass
class Finding:
    file: str
    line: int
    target: str
    code: str


@dataclass
class Report:
    files: int = 0
    checked: int = 0
    skipped: int = 0
    findings: List[Finding] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        if any(item.code != "missing" for item in self.findings):
            return 2
        return 1 if self.findings else 0

    def to_dict(self) -> dict:
        return {**asdict(self), "exit_code": self.exit_code}


def _blank(text: str) -> str:
    return "".join("\n" if char == "\n" else " " for char in text)


def _visible_markdown(text: str) -> str:
    """Hide code and comments while preserving character and line positions."""
    # Scan in source order: comment markers inside code are literal, and code
    # markers inside comments must not affect the rest of the document.
    chars = list(text)
    fence = ""
    fence_size = 0
    pos = 0
    while pos < len(text):
        if pos == 0 or text[pos - 1] == "\n":
            newline = text.find("\n", pos)
            line_end = len(text) if newline == -1 else newline + 1
            line = text[pos:line_end]
            marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
            if fence or marker or line.startswith(("    ", "\t")):
                chars[pos:line_end] = _blank(line)
                if fence:
                    if (marker and marker[1][0] == fence
                            and len(marker[1]) >= fence_size
                            and not line[marker.end():].strip()):
                        fence = ""
                elif marker:
                    fence, fence_size = marker[1][0], len(marker[1])
                pos = line_end
                continue
        if text.startswith("<!--", pos) and not _escaped(text, pos):
            closing = text.find("-->", pos + 4)
            stop = len(text) if closing == -1 else closing + 3
            chars[pos:stop] = _blank(text[pos:stop])
            pos = stop
            continue
        if text[pos] != "`" or _escaped(text, pos):
            pos += 1
            continue
        end = pos
        while end < len(text) and text[end] == "`":
            end += 1
        # Match closing backtick runs of exactly the same length.
        closing = re.search(r"(?<!`)" + "`" * (end - pos) + r"(?!`)", text[end:])
        if closing:
            stop = end + closing.end()
            chars[pos:stop] = _blank(text[pos:stop])
            pos = stop
        else:
            pos = end
    return "".join(chars)


def _escaped(text: str, pos: int) -> bool:
    count = 0
    pos -= 1
    while pos >= 0 and text[pos] == "\\":
        count += 1
        pos -= 1
    return count % 2 == 1


def _destination(text: str, pos: int) -> Optional[Tuple[str, int]]:
    if pos < len(text) and text[pos] == "<":
        end = pos + 1
        while end < len(text) and text[end] != "\n":
            if text[end] == ">" and not _escaped(text, end):
                return text[pos + 1:end], end + 1
            end += 1
        return None
    start, depth = pos, 0
    while pos < len(text):
        char = text[pos]
        if char == "\\" and pos + 1 < len(text):
            pos += 2
            continue
        if char.isspace():
            break
        if char == "(":
            depth += 1
        elif char == ")":
            if depth == 0:
                break
            depth -= 1
        pos += 1
    if depth:
        return None
    return text[start:pos], pos


def _label_end(text: str, start: int) -> Optional[int]:
    depth = 1
    for pos in range(start + 1, len(text)):
        if text[pos] == "\n":
            return None
        if _escaped(text, pos):
            continue
        if text[pos] == "[":
            depth += 1
        elif text[pos] == "]":
            depth -= 1
            if depth == 0:
                return pos
    return None


def _label(text: str) -> str:
    return " ".join(text.split()).casefold()


def extract_links(text: str) -> Iterator[Link]:
    visible = _visible_markdown(text)
    references: Dict[str, str] = {}
    lines = visible.splitlines(keepends=True)
    for index, line in enumerate(lines):
        match = re.match(r"^ {0,3}\[([^\]\n]+)\]:[ \t]*", line)
        if match:
            result = _destination(line, match.end())
            if result and result[0]:
                references.setdefault(_label(match[1]), result[0])
                lines[index] = _blank(line)
    visible = "".join(lines)
    pos = 0
    while pos < len(visible):
        if visible[pos] != "[" or _escaped(visible, pos):
            pos += 1
            continue
        end = _label_end(visible, pos)
        if end is None:
            pos += 1
            continue
        label = visible[pos + 1:end]
        after = end + 1
        target = None
        stop = after
        if after < len(visible) and visible[after] == "(":
            start = after + 1
            while start < len(visible) and visible[start] in " \t":
                start += 1
            result = _destination(visible, start)
            if result:
                destination, tail_start = result
                tail = re.match(r'''[ \t]*(?:(?:"[^"\n]*"|'[^'\n]*'|\([^\)\n]*\))[ \t]*)?\)''', visible[tail_start:])
                if tail:
                    target = destination
                    stop = tail_start + tail.end()
        elif after < len(visible) and visible[after] == "[":
            ref_end = _label_end(visible, after)
            if ref_end is not None:
                target = references.get(_label(visible[after + 1:ref_end] or label))
                stop = ref_end + 1
        else:
            target = references.get(_label(label))
        if target is not None:
            yield Link(visible.count("\n", 0, pos) + 1, target)
            # A linked image has both an image destination and a link destination.
            if "![" in label:
                base_line = visible.count("\n", 0, pos)
                for nested in extract_links(label):
                    yield Link(base_line + nested.line, nested.target)
            pos = stop
        else:
            pos = end + 1


def _inside(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def _excluded(path: Path, root: Path, patterns: Sequence[str]) -> bool:
    relative = path.relative_to(root)
    return any(part in DEFAULT_EXCLUDES for part in relative.parts) or any(
        fnmatchcase(relative.as_posix(), pattern)
        or any(fnmatchcase(part, pattern) for part in relative.parts)
        for pattern in patterns
    )


def check(target: Path, root: Optional[Path] = None,
          excludes: Sequence[str] = ()) -> Report:
    target = target.expanduser().resolve()
    if not target.exists():
        raise ValueError("Target does not exist: {}".format(target))
    if not (target.is_file() or target.is_dir()):
        raise ValueError("Target must be a file or directory")
    root = root.expanduser().resolve() if root else (target if target.is_dir() else target.parent)
    if not root.is_dir() or not _inside(target, root):
        raise ValueError("Root must be a directory containing the target")
    report = Report()

    def display(path: Path) -> str:
        return path.relative_to(root).as_posix()

    def walk_error(error: OSError) -> None:
        path = Path(error.filename) if error.filename else target
        report.findings.append(Finding(display(path), 0, "", "read_error"))

    files = []
    if target.is_file():
        if target.suffix.lower() not in MARKDOWN_SUFFIXES:
            raise ValueError("Target file must end in .md or .markdown")
        files = [target]
    else:
        for directory, dirs, names in os.walk(target, onerror=walk_error, followlinks=False):
            parent = Path(directory)
            dirs[:] = sorted(name for name in dirs if not (parent / name).is_symlink()
                             and not _excluded(parent / name, root, excludes))
            for name in sorted(names):
                path = parent / name
                if path.suffix.lower() in MARKDOWN_SUFFIXES and not _excluded(path, root, excludes):
                    files.append(path)
    for path in sorted(files):
        if path.is_symlink():
            report.findings.append(Finding(display(path), 0, "", "symlink_document"))
            continue
        try:
            content = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            report.findings.append(Finding(display(path), 0, "", "read_error"))
            continue
        report.files += 1
        for link in extract_links(content):
            raw = re.sub(r"\\([" + re.escape(string.punctuation) + r"])", r"\1", link.target)
            # All URI schemes, including file:, are skipped; this tool checks repo paths.
            if not raw or raw.startswith(("#", "?", "//")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", raw):
                report.skipped += 1
                continue
            try:
                parsed = urlsplit(raw)
                decoded = unquote(parsed.path, errors="strict")
                if "\x00" in decoded or "\\" in decoded:
                    raise ValueError("Invalid path")
                candidate = ((root / decoded.lstrip("/")) if decoded.startswith("/")
                             else (path.parent / decoded)).resolve()
                report.checked += 1
                if not _inside(candidate, root):
                    code = "outside_root"
                elif not candidate.exists():
                    code = "missing"
                else:
                    continue
            except (OSError, RuntimeError, ValueError, UnicodeError):
                code = "invalid_path"
            report.findings.append(Finding(display(path), link.line, link.target, code))
    if not report.files and not report.findings:
        raise ValueError("No Markdown files found; check the target and exclusions")
    return report
