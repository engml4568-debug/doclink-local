from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from doclink_local.cli import main
from doclink_local.core import check, extract_links


class ParserTests(unittest.TestCase):
    def targets(self, text):
        return [link.target for link in extract_links(text)]

    def test_inline_images_titles_and_nested_parentheses(self):
        text = '[guide](docs/guide.md "Title") ![pic](img/logo.svg) [x](a(b).md)'
        self.assertEqual(self.targets(text), ["docs/guide.md", "img/logo.svg", "a(b).md"])

    def test_space_and_unicode_paths(self):
        self.assertEqual(self.targets('[안내](<문서/시작 안내.md>) [x](a%20b.md)'),
                         ["문서/시작 안내.md", "a%20b.md"])

    def test_references_and_first_definition_wins(self):
        text = '[one][My ID] [two][] [SHORT]\n\n[my id]: one.md\n[two]: two.md\n[short]: three.md\n[MY ID]: other.md\n'
        self.assertEqual(self.targets(text), ["one.md", "two.md", "three.md"])

    def test_unused_definitions_are_not_links(self):
        self.assertEqual(self.targets('[unused]: missing.md\n[undefined]'), [])

    def test_comment_marker_inside_inline_code_does_not_hide_real_links(self):
        self.assertEqual(self.targets('`<!--` [real](missing.md) `-->`'), ["missing.md"])

    def test_backtick_inside_comment_does_not_open_code_span(self):
        self.assertEqual(self.targets('<!-- ` --> [real](missing.md) `'), ["missing.md"])

    def test_fence_inside_comment_does_not_hide_following_document(self):
        self.assertEqual(self.targets('<!--\n```\n-->\n[real](missing.md)'), ["missing.md"])

    def test_ignore_code_and_comments_with_correct_line_numbers(self):
        text = ('`[inline](bad.md)`\n``[backtick](bad.md) ` x``\n'
                '```md\n[fenced](bad.md)\n```\n'
                '~~~\n[tilde](bad.md)\n~~~\n'
                '    [indented](bad.md)\n'
                '<!--\n[comment](bad.md)\n-->\n[real](yes.md)\n')
        links = list(extract_links(text))
        self.assertEqual([(link.line, link.target) for link in links], [(13, "yes.md")])

    def test_short_fence_does_not_close_long_fence(self):
        self.assertEqual(self.targets('````\n```\n[x](bad)\n````\n[x](ok)'), ["ok"])

    def test_escaped_markup_and_path(self):
        self.assertEqual(self.targets(r'\[literal](bad) [file](a\(b\).md)'), [r'a\(b\).md'])

    def test_linked_image_checks_both_targets(self):
        self.assertEqual(self.targets('[![logo](logo.svg)](guide.md)'), ["guide.md", "logo.svg"])

    def test_malformed_link_does_not_crash(self):
        self.assertEqual(self.targets('[a](b(c) [unfinished [b](<bad\n)'), [])


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()

    def write(self, name, content=""):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_missing_paths_have_source_line(self):
        source = self.write("README.md", '# Test\n\n[bad](missing.md)\n[ok](docs/good.md)')
        self.write("docs/good.md", "Hello")
        report = check(source)
        self.assertEqual((report.files, report.checked, report.exit_code), (1, 2, 1))
        self.assertEqual((report.findings[0].file, report.findings[0].line, report.findings[0].target),
                         ("README.md", 3, "missing.md"))

    def test_root_relative_parent_and_fragment_paths(self):
        self.write("README.md")
        source = self.write("docs/guide.md", '[a](../README.md#top) [b](/README.md?q=1#x) [c](.)')
        report = check(source, root=self.root)
        self.assertEqual((report.checked, report.exit_code), (3, 0))

    def test_encoded_paths_unicode_and_literal_parentheses(self):
        self.write("시작 안내.md")
        self.write("a(b).txt")
        source = self.write("README.md", '[a](%EC%8B%9C%EC%9E%91%20%EC%95%88%EB%82%B4.md) [b](<시작 안내.md>) [c](a\\(b\\).txt)')
        self.assertEqual(check(source).exit_code, 0)

    def test_external_and_fragment_links_never_use_network(self):
        source = self.write("README.md", '[a](https://example.invalid) [b](mailto:a@example.invalid) [c](#missing) [d](//host/path) [e](file:///tmp/x) [f]()')
        with patch("socket.socket", side_effect=AssertionError("Unexpected network access")):
            report = check(source)
        self.assertEqual((report.checked, report.skipped, report.exit_code), (0, 6, 0))

    def test_outside_root_is_incomplete_not_success(self):
        source = self.write("README.md", '[a](../outside.md)')
        report = check(source)
        self.assertEqual((report.findings[0].code, report.exit_code), ("outside_root", 2))

    def test_symlink_target_cannot_leave_root(self):
        (self.root / "external").symlink_to(self.root.parent, target_is_directory=True)
        source = self.write("README.md", '[a](external/)')
        self.assertEqual(check(source).findings[0].code, "outside_root")

    def test_symlink_document_and_directory_are_not_followed(self):
        self.write("README.md", "Hello")
        (self.root / "loop").symlink_to(self.root, target_is_directory=True)
        (self.root / "alias.md").symlink_to(self.root / "README.md")
        report = check(self.root)
        self.assertEqual(report.files, 1)
        self.assertEqual((report.findings[0].code, report.exit_code), ("symlink_document", 2))

    def test_default_and_user_exclusions(self):
        self.write("README.md", "Hello")
        self.write(".git/hidden.md", '[a](bad)')
        self.write("node_modules/pkg/README.md", '[a](bad)')
        self.write("drafts/broken.md", '[a](bad)')
        self.write("docs/skip.md", '[a](bad)')
        report = check(self.root, excludes=["drafts", "docs/*.md"])
        self.assertEqual((report.files, report.exit_code), (1, 0))

    def test_non_utf8_is_error_and_utf8_bom_is_supported(self):
        source = self.root / "bad.md"
        source.write_bytes(b"\xff\xfe")
        self.assertEqual(check(source).exit_code, 2)
        source.write_bytes(b"\xef\xbb\xbf[x](missing.md)")
        self.assertEqual(check(source).exit_code, 1)

    def test_invalid_encoding_and_null_path(self):
        source = self.write("README.md", '[a](%00.md) [b](%FF.md)')
        report = check(source)
        self.assertEqual([item.code for item in report.findings], ["invalid_path", "invalid_path"])
        self.assertEqual(report.exit_code, 2)

    def test_empty_directory_and_missing_input_are_errors(self):
        with self.assertRaises(ValueError):
            check(self.root)
        with self.assertRaises(ValueError):
            check(self.root / "absent")

    def test_root_must_contain_target(self):
        self.write("other/file.md")
        source = self.write("README.md")
        with self.assertRaises(ValueError):
            check(source, self.root / "other")

    def test_json_cli_exit_status_and_korean_output(self):
        source = self.write("README.md", '[안내](없는파일.md)')
        output = io.StringIO()
        with redirect_stdout(output):
            result = main([str(source), "--json"])
        report = json.loads(output.getvalue())
        self.assertEqual((result, report["exit_code"], report["findings"][0]["line"]), (1, 1, 1))
        output = io.StringIO()
        with redirect_stdout(output):
            result = main([str(source), "--lang", "ko"])
        self.assertIn("파일이나 폴더가 없습니다", output.getvalue())
        self.assertEqual(result, 1)

    def test_json_cli_input_error(self):
        output = io.StringIO()
        with redirect_stdout(output):
            result = main([str(self.root / "missing"), "--json"])
        self.assertEqual(result, 2)
        self.assertEqual(json.loads(output.getvalue())["exit_code"], 2)


if __name__ == "__main__":
    unittest.main()
