"""Advisory sizing formulas, shared measurements and non-failing length checks."""

import json
import shutil
import subprocess
import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from reference_budget import (  # noqa: E402
    GUIDELINE_AT_SECTIONS,
    MASTER_GUIDELINE,
    TOLERANCE,
    count_core_sections,
    master_budget,
    measure_library,
    reference_budget,
    reference_guideline,
    reference_cap,
)

FIXTURES = Path(__file__).resolve().parent / "fixtures"


class TestReferenceBudget(unittest.TestCase):
    def test_grows_with_sections(self):
        self.assertLess(reference_budget(5), reference_budget(20))
        self.assertLess(reference_budget(20), reference_budget(40))

    def test_growth_is_sub_linear(self):
        """Doubling the chapters must not double the file.

        This is the defect the formula replaces: cost per section falls as
        sections rise, because you merge and compress.
        """
        small, large = reference_budget(10), reference_budget(20)
        self.assertLess(large, 2 * small)
        per_section_small = small / 10
        per_section_large = large / 20
        self.assertLess(per_section_large, per_section_small)

    def test_study_exceeds_reference_depth(self):
        for n in (5, 20, 50):
            self.assertGreater(reference_budget(n, "study"), reference_budget(n, "reference"))

    def test_technical_exceeds_text(self):
        for n in (5, 20, 50):
            self.assertGreater(reference_budget(n, book_type="technical"),
                               reference_budget(n, book_type="text"))

    def test_more_source_sections_can_exceed_the_comparison_guideline(self):
        for depth in ("study", "reference"):
            for book_type in ("text", "technical"):
                self.assertGreater(reference_budget(100, depth, book_type),
                                   reference_guideline(depth, book_type))

    def test_guideline_preserves_the_historical_comparison_point(self):
        for depth in ("study", "reference"):
            for book_type in ("text", "technical"):
                raw = reference_budget(GUIDELINE_AT_SECTIONS, depth, book_type)
                guideline = reference_guideline(depth, book_type)
                self.assertGreaterEqual(guideline, raw)
                self.assertLess(guideline - raw, 500)
                self.assertEqual(guideline % 500, 0)
                self.assertEqual(reference_cap(depth, book_type), guideline)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            reference_budget(0)
        with self.assertRaises(ValueError):
            reference_budget(10, depth="skim")
        with self.assertRaises(ValueError):
            reference_budget(10, book_type="poetry")

    def test_matches_the_calibration_library(self):
        """Retrodiction on the five hand-written files it was fitted against."""
        observed = {11: 8_156, 19: 10_323, 21: 9_358, 22: 11_149, 25: 10_557}
        for sections, actual in observed.items():
            budget = reference_budget(sections, "study", "text")
            err = abs(budget - actual) / actual
            self.assertLessEqual(err, TOLERANCE,
                                 msg=f"{sections} sections: budget {budget} vs actual {actual}")


class TestMasterBudget(unittest.TestCase):
    def test_scales_with_books_and_capabilities(self):
        self.assertLess(master_budget(5), master_budget(20))
        self.assertLess(master_budget(5, 2), master_budget(5, 6))

    def test_capability_term_is_present(self):
        """The old formula had no term for the behaviour blocks, so it read 3.3x under."""
        self.assertGreater(master_budget(5, 4), master_budget(5, 0))

    def test_index_diagnostic_saturates_without_constraining_actual_index(self):
        self.assertEqual(master_budget(5, 4, 40), master_budget(5, 4, 400))

    def test_calibration_library_matches_historical_estimate(self):
        budget = master_budget(n_books=5, n_capabilities=4, index_entries=14)
        actual = 3_158
        self.assertLessEqual(abs(budget - actual) / actual, TOLERANCE)
        self.assertLess(actual, MASTER_GUIDELINE)

    def test_estimate_can_exceed_core_guideline(self):
        self.assertGreater(master_budget(20, 10, 40), MASTER_GUIDELINE)


class TestMeasureLibrary(unittest.TestCase):
    def test_core_count_accepts_natural_headings_and_excludes_host_sections(self):
        doc = ("# Expert\nOpening.\n## 我如何判断\nReasoning.\n"
               "## Evidence\nCriteria.\n## Empty\n<!-- scaffold -->\n---\n"
               "## Loading depth (host-agent note)\nTriggers.\n"
               "## Cross-book Topic Index\nTerms.\n")
        self.assertEqual(count_core_sections(doc), 2)

    def test_legacy_capability_budget_is_preserved(self):
        self.assertEqual(count_core_sections(
            "## Voice\nProse.\n## Capability: Explain\nMethod.\n"
            "## Which book for which job\nLinks.\n"), 1)

    def test_good_fixture_measurements_include_advisory_guidelines(self):
        rows, master = measure_library(FIXTURES / "good-library")
        self.assertTrue(rows)
        self.assertIsNotNone(master)
        for row in rows:
            self.assertEqual(row["budget_kind"], "advisory")
            self.assertEqual(row["guideline"], row["cap"])

    def test_large_fixture_exceeds_historical_guideline(self):
        rows, _ = measure_library(FIXTURES / "over-budget-library")
        self.assertTrue(any(r["tokens"] > r["guideline"] for r in rows),
                        "the fixture must exceed the guideline to exercise size advisories")

    def test_missing_sections_header_yields_no_budget(self):
        rows, _ = measure_library(FIXTURES / "over-budget-library")
        self.assertTrue(all(r["sections"] is None or r["budget"] is not None for r in rows))


class TestAdvisorySizing(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "library"
        shutil.copytree(FIXTURES / "good-library", self.root)
        self.skill = self.root / ".agents/skills/test-persuasion-library"
        self.reference = self.skill / "references/reference-cialdini-influence.md"
        self.master = self.skill / "SKILL.md"

    def cli(self, script, *args):
        return subprocess.run([sys.executable, str(Path(__file__).resolve().parents[1] /
                              "tools" / script), *map(str, args)], capture_output=True, text=True)

    def test_loading_guide_growth_changes_body_but_leaves_core_unchanged(self):
        _, original = measure_library(self.root)
        self.master.write_text(self.master.read_text() + "more" * 100)
        _, current = measure_library(self.root)
        self.assertEqual(current["tokens"], original["tokens"] + 100)
        self.assertEqual(current["file_tokens"], original["file_tokens"] + 100)
        self.assertGreater(current["file_tokens"], current["tokens"])
        self.assertEqual(current["before_loading_tokens"], original["before_loading_tokens"])
        self.assertEqual(current["from_loading_tokens"], original["from_loading_tokens"] + 100)
        result = self.cli("reference_budget.py", self.root)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("SKILL.md body", result.stdout)
        self.assertIn("before Loading depth", result.stdout)
        self.assertNotIn("SKILL.md (core)", result.stdout)

    def test_validator_shares_localized_loading_boundary_and_totals(self):
        _, english = measure_library(self.root)
        self.master.write_text(self.master.read_text().replace(
            "## Loading depth (host-agent note)", "## 查阅指南 <!-- Loading depth -->"))
        _, localized = measure_library(self.root)
        self.assertIsNotNone(localized["from_loading_tokens"])
        self.assertEqual(localized["before_loading_tokens"], english["before_loading_tokens"])
        result = self.cli("validate_library.py", self.root, "--json")
        self.assertEqual(result.returncode, 0, result.stdout)
        facts = json.loads(result.stdout)["facts"]
        self.assertEqual(facts["master_body_tokens"], localized["tokens"])
        for key in ("file_tokens", "before_loading_tokens", "from_loading_tokens"):
            self.assertEqual(facts["master_" + key], localized[key])
        output = self.cli("validate_library.py", self.root).stdout
        self.assertIn("SKILL.md body", output)
        self.assertIn("whole file", output)
        self.assertIn("before Loading depth", output)

    def test_legacy_totals_and_descriptive_shares_need_no_formula(self):
        self.master.write_text("# Advisor\n## Capability: Explain\nExplain the case.\n")
        self.reference.write_text("# Source\n## Frameworks & Structure\nAn argument.\n")
        rows, master = measure_library(self.root)
        self.assertEqual(master["file_tokens"], master["tokens"])
        self.assertIsNone(master["before_loading_tokens"])
        self.assertIsNone(master["from_loading_tokens"])
        row = next(r for r in rows if r["name"] == self.reference.name)
        self.assertIsNone(row["budget"])
        self.assertGreater(row["frameworks_tokens"], 0)
        output = self.cli("reference_budget.py", self.root, "--strict").stdout
        self.assertNotIn("before Loading depth", output)
        self.assertNotIn("outside the historical band", output)
        heading = "share of whole-file tokens (descriptive only)"
        self.assertIn(heading, output)
        self.assertIn(self.reference.name, output.split(heading)[1].split("ADVISORY")[0])

    def test_long_core_and_reference_are_advisory_even_with_strict(self):
        self.reference.write_text(self.reference.read_text() + "\n" + "evidence " * 24000)
        self.master.write_text(self.master.read_text() + "\n" + "reasoning " * 8000)
        for flags in [(), ("--strict",)]:
            with self.subTest(flags=flags):
                result = self.cli("reference_budget.py", self.root, *flags)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("ADVISORY", result.stdout)
                self.assertIn("SKILL.md body", result.stdout)
                self.assertIn(self.reference.name, result.stdout)
        result = self.cli("validate_library.py", self.root, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["errors"], [])
        self.assertTrue(report["warnings"])
        self.assertGreater(report["facts"]["master_body_tokens"], MASTER_GUIDELINE)
        ref = report["facts"]["references"][self.reference.name]
        self.assertGreater(ref["tokens"], ref["guideline"])
        self.assertEqual(ref["budget_kind"], "advisory")

    def test_missing_sections_does_not_hide_large_file_advisory(self):
        import re
        text = re.sub(r"\*\*Sections\*\*:\s*~?[0-9]+", "", self.reference.read_text())
        self.reference.write_text(text + "\n" + "evidence " * 24000)
        result = self.cli("reference_budget.py", self.root, "--strict")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("no '**Sections**: N'", result.stdout)
        self.assertIn("exceeds the historical", result.stdout)
        self.assertIn("ADVISORY", result.stdout)
        result = self.cli("validate_library.py", self.root, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertTrue(any("historical" in w for w in report["warnings"]))

    def test_measurement_tools_agree_for_code_and_table_sources(self):
        from validate_library import validate
        original = self.reference.read_text()
        for extra in ["\n```python\nx = 1\n```\n", "\n" + "| x | y |\n" * 12]:
            with self.subTest(extra=extra):
                self.reference.write_text(original + extra)
                rows, _ = measure_library(self.root)
                row = next(r for r in rows if r["name"] == self.reference.name)
                other = validate(self.root).facts["references"][self.reference.name]
                self.assertEqual(row["type"], "technical")
                self.assertEqual(row["type"], other["type"])
                self.assertEqual(row["guideline"], other["guideline"])

    def test_topic_index_counts_agree_for_legacy_headings(self):
        from validate_library import validate
        text = self.master.read_text()
        for title in ("Topic Index", "索引 <!-- Cross-book Topic Index -->"):
            self.master.write_text(text.replace("Cross-book Topic Index", title))
            _, measurements = measure_library(self.root)
            report = validate(self.root)
            self.assertEqual(report.errors, [])
            self.assertEqual(measurements["index_entries"], 2)
            self.assertEqual(report.facts["master_budget"], measurements["budget"])

    def test_large_topic_index_is_advisory(self):
        text = self.master.read_text().split("## Cross-book Topic Index")[0]
        entries = "\n".join("- **A useful navigation phrase number %d** → cialdini-influence, carnegie-persuasion" % i
                            for i in range(60))
        self.master.write_text(text + "## Cross-book Topic Index\n" + entries + "\n")
        result = self.cli("validate_library.py", self.root, "--json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["facts"]["topic_index_entries"], 60)
        self.assertTrue(any("entry guideline" in w for w in report["warnings"]))
        self.assertTrue(any("token guideline" in w for w in report["warnings"]))

    def test_missing_inputs_and_invalid_structure_still_fail(self):
        self.assertEqual(self.cli("reference_budget.py", self.root / "absent").returncode, 1)
        self.assertEqual(self.cli("reference_budget.py", "--sections", 0).returncode, 2)
        result = self.cli("validate_library.py", FIXTURES / "bad-library", "--json")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(json.loads(result.stdout)["errors"])


if __name__ == "__main__":
    unittest.main()
