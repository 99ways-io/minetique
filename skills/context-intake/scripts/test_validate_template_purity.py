"""Behavior checks for entity context validation; fictional fixtures only, no network needed."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import validate_template_purity as validator


OPTIONAL_ANALYTICS_HEADING = "## Analytics source profile"


class EntityContextValidationTests(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.entity = Path(self.scratch.name) / "acme"
        self.entity.mkdir()
        self.profile = self.entity / "acme.md"
        self.profile.write_text("# Acme\n", encoding="utf-8")

    def run_validator(self, *args):
        return subprocess.run(
            [sys.executable, str(Path(validator.__file__)), str(self.entity), *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def profile_template_without_optional_sections(self):
        template = (validator.TEMPLATE_ROOT / "entity-profile.template.md").read_text(
            encoding="utf-8"
        )
        self.assertIn(OPTIONAL_ANALYTICS_HEADING, template)
        return template.split(OPTIONAL_ANALYTICS_HEADING)[0]

    def test_every_mapped_template_exists(self):
        expected = [validator.TEMPLATE_ROOT / "entity-profile.template.md"]
        expected += [validator.TEMPLATE_ROOT / relative for relative in validator.FIXED_TEMPLATE_MAP.values()]
        expected += [
            validator.TEMPLATE_ROOT / "3-funnel" / "pages" / "page.template.md",
            validator.TEMPLATE_ROOT / "4-experiments" / "experiment.template.md",
        ]
        for template in expected:
            self.assertTrue(template.is_file(), template)

    def test_packaged_templates_are_available_for_selected_records(self):
        business = self.entity / "1-business" / "business.md"
        business.parent.mkdir()
        business.write_text("# Business\n", encoding="utf-8")
        pairs = validator.template_pairs(self.entity)
        self.assertEqual(len(pairs), 2)
        for _, template in pairs:
            self.assertTrue(template.is_file(), template)

    def test_new_topic_does_not_require_a_template(self):
        topic = self.entity / "billing-audit"
        topic.mkdir()
        (topic / "findings.md").write_text("# Provisional findings\n", encoding="utf-8")
        self.assertEqual(validator.validate_required_entity_files(self.entity), [])
        self.assertEqual(validator.validate_archive_layout(self.entity), [])
        pairs = validator.template_pairs(self.entity)
        self.assertEqual([template.name for _, template in pairs], ["entity-profile.template.md"])

    def test_missing_profile_is_rejected(self):
        self.profile.unlink()
        self.assertTrue(validator.validate_required_entity_files(self.entity))
        result = self.run_validator()
        self.assertEqual(result.returncode, 1, result.stderr)

    def test_default_accepts_small_profile_and_subject_artifacts(self):
        topic = self.entity / "billing-audit"
        topic.mkdir(parents=True)
        (topic / "notes.md").write_text("# Draft\nUnverified working notes.\n", encoding="utf-8")
        self.profile.write_text(
            "# Acme\nPartial context for a billing investigation.\n"
            "[Investigation notes](billing-audit/notes.md)\n",
            encoding="utf-8",
        )
        result = self.run_validator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_strict_mode_rejects_incomplete_template(self):
        result = self.run_validator("--strict-templates")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_strict_mode_accepts_profile_without_optional_analytics_section(self):
        self.profile.write_text(self.profile_template_without_optional_sections(), encoding="utf-8")
        result = self.run_validator("--strict-templates")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_strict_mode_accepts_personal_area_with_own_subjects(self):
        self.profile.write_text(self.profile_template_without_optional_sections(), encoding="utf-8")
        for subject in ("budget", "tax-2026"):
            folder = self.entity / subject
            folder.mkdir()
            (folder / f"{subject}.md").write_text(f"# {subject}\nOwn subject notes.\n", encoding="utf-8")
        result = self.run_validator("--strict-templates")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_default_still_checks_requested_archive_parity(self):
        source = Path(self.scratch.name) / "source"
        source.mkdir()
        (source / "evidence.txt").write_text("original", encoding="utf-8")
        shutil.copytree(source, self.entity / "__legacy")
        (self.entity / "__legacy" / "evidence.txt").write_text("modified", encoding="utf-8")
        result = self.run_validator("--legacy-root", str(source))
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)

    def test_archive_changes_remain_detectable(self):
        source = Path(self.scratch.name) / "source"
        source.mkdir()
        (source / "evidence.txt").write_text("original", encoding="utf-8")
        archive = self.entity / "__legacy"
        shutil.copytree(source, archive)
        self.assertEqual(validator.validate_exact_archive(self.entity, source), [])
        (archive / "evidence.txt").write_text("modified", encoding="utf-8")
        self.assertTrue(validator.validate_exact_archive(self.entity, source))


if __name__ == "__main__":
    unittest.main()
