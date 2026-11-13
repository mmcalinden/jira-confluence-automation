import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from tools import Documentation


class DocumentationTests(unittest.TestCase):
    def setUp(self):
        self.backlog = (Documentation.ROOT / "backlog.md").read_text(encoding="utf-8")
        self.spec = (Documentation.ROOT / "project_spec.md").read_text(encoding="utf-8")

    def test_draft_includes_all_backlog_items_and_spec_sections(self):
        draft = Documentation.generate(self.backlog, self.spec)
        checklist = Documentation.section(self.backlog, "## Documentation")
        for line in checklist.splitlines():
            if line.startswith("- ["):
                self.assertIn(line, draft)
        for heading in Documentation.SPEC_HEADINGS:
            self.assertIn(heading.removeprefix("## "), draft)
        for title, _ in Documentation.TOPICS:
            self.assertIn(f"### {title}", draft)
        self.assertIn("not verified operational documentation", draft)
        self.assertIn("must not be treated as verified", draft)

    def test_missing_duplicate_or_empty_section_fails(self):
        for backlog in (
            self.backlog.replace("## Documentation", "## Other"),
            self.backlog + "\n## Documentation\n- [ ] Duplicate",
            self.backlog.replace("## Documentation", "## Documentation\n## Other", 1),
        ):
            with self.subTest(backlog=backlog[-100:]), self.assertRaises(ValueError):
                Documentation.generate(backlog, self.spec)
        with self.assertRaisesRegex(ValueError, "expected exactly one section"):
            Documentation.generate(self.backlog, self.spec.replace(Documentation.SPEC_HEADINGS[0], "## Other"))

    def test_cli_writes_and_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "draft.md"
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(Documentation.main(["Create Documentation", "--output", str(output)]), 0)
                original = output.read_text(encoding="utf-8")
                self.assertEqual(Documentation.main(["Create", "Documentation", "--output", str(output)]), 1)
            self.assertEqual(output.read_text(encoding="utf-8"), original)
            self.assertIn("Error creating documentation:", errors.getvalue())

    def test_cli_supports_custom_sources_and_reports_read_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            backlog = root / "backlog.md"
            spec = root / "spec.md"
            output = root / "draft.md"
            backlog.write_text(self.backlog, encoding="utf-8")
            spec.write_text(self.spec, encoding="utf-8")
            options = ["--output", str(output), "--backlog", str(backlog), "--spec", str(spec)]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(Documentation.main(["Create", "Documentation", *options]), 0)
            self.assertTrue(output.exists())
            output.unlink()
            spec.unlink()
            with contextlib.redirect_stderr(io.StringIO()) as errors:
                self.assertEqual(Documentation.main(["Create Documentation", *options]), 1)
            self.assertFalse(output.exists())
            self.assertIn("Error creating documentation:", errors.getvalue())

    def test_cli_rejects_bad_command(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            Documentation.main(["Create", "Jira", "--output", "unused.md"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()