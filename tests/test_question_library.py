"""End-to-end question maps in nested and published libraries."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from reference_budget import measure_library  # noqa: E402
from validate_library import validate  # noqa: E402

LEGACY = Path(__file__).parent / "fixtures" / "good-library"
SCRIPTS = ("validate_library.py", "reference_budget.py")


def cli(script, project, *flags):
    return subprocess.run([sys.executable, str(TOOLS / script), str(project), *flags],
                          capture_output=True, text=True)


class TestQuestionLibraries(unittest.TestCase):
    def library(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "gate-guide"
        self.skill = self.project / ".agents" / "skills" / "gate-guide"
        self.master = self.skill / "SKILL.md"
        self.access = self.skill / "references" / "reference-access.md"
        self.time = self.access.with_name("reference-time.md")
        self.mapping = self.project / "fidelity-ledger" / "question-map.json"
        self.access.parent.mkdir(parents=True)
        self.mapping.parent.mkdir()
        self.master.write_text(
            "---\nname: gate-guide\ndescription: Decide when to visit a gated site and how to enter it.\n"
            "---\n<!-- question-map: 1 -->\n# Guide\n\n## Principles\nCheck the public schedule.\n\n"
            "## Loading depth\n[Who may enter?](references/reference-access.md)\n"
            "[When to visit?](references/reference-time.md)\n")
        for path, title, claim in (
            (self.access, "Access", "Visitors need a key at night. (Gates · ch. 1)\n\n"
             "The guard admits exceptions. (Guard · p. 2 · dissent)"),
            (self.time, "Time", "Night starts at sunset. (Gates · ch. 1)"),
        ):
            path.write_text(
                f"# Guide to {title}\n\n## Mental Model\n[Framing] Start with the schedule.\n\n"
                f"## Frameworks & Structure\n### {title}\n{claim}\n\n"
                "## Decision Rules & Judgment\n[Framing] Compare accounts.\n\n"
                "## Key Takeaways\n[Framing] Ask what changed.\n")
        a = "references/reference-access.md#Access"
        t = "references/reference-time.md#Time"
        self.mapping.write_text(json.dumps({"version": 1, "works": [
            {"title": "Gates", "scope": "partial", "read": ["ch. 1"], "items": [
                {"locator": "ch. 1", "summary": "Key needed from sunset.",
                 "role": "support", "targets": [a, t]}]},
            {"title": "Guard", "scope": "partial", "read": ["p. 2"], "items": [
                {"locator": "p. 2", "summary": "There are exceptions.",
                 "role": "dissent", "cue": "dissent", "targets": [a]}]},
            {"title": "Charter", "scope": "full", "read": ["§2"], "items": [
                {"locator": "§2", "summary": "Public schedule applies.",
                 "role": "support", "targets": ["SKILL.md#Principles"]}]},
            {"title": "Addendum", "scope": "partial", "read": ["§2"], "items": [
                {"locator": "§2", "summary": "Same schedule.",
                 "role": "support", "reason": "Redundant."}]},
        ]}))

    def test_shared_questions_standing_and_omitted_works_have_distinct_counts(self):
        self.library()
        report = validate(self.project, require_question_map=True)
        rows, master = measure_library(self.project, require_question_map=True)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])
        self.assertEqual(report.facts["question_map"], master["question_map"])
        self.assertEqual(master["question_map"], {
            "mode": "questions", "inspected": 4, "full": 1, "partial": 3,
            "contributing": 3, "modules": 2})
        self.assertNotIn("books", report.facts)
        self.assertNotIn("books", master)
        for row in rows + [master]:
            self.assertEqual(row["guideline"], 5000)
            self.assertIsNone(row["budget"])
        for script in SCRIPTS:
            with self.subTest(script=script):
                run = cli(script, self.project, "--require-question-map")
                self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
                self.assertIn("Works inspected 4", run.stdout)
                self.assertIn("contributing 3", run.stdout)
                self.assertIn("question modules 2", run.stdout)
                self.assertNotIn("chapter", run.stdout)

    def test_a_core_target_cannot_borrow_the_body_of_a_subsection(self):
        self.library()
        body = self.master.read_text().replace("## Principles\n", "## Principles\n### Actual rule\n")
        self.master.write_text(body)
        for script in SCRIPTS:
            with self.subTest(script=script):
                result = cli(script, self.project, "--require-question-map")
                self.assertEqual(result.returncode, 1)
                self.assertIn("SKILL.md#Principles", result.stdout + result.stderr)
        self.mapping.write_text(self.mapping.read_text().replace("#Principles", "#Actual rule"))
        self.assertEqual(validate(self.project).errors, [])
        self.assertEqual(measure_library(self.project)[1]["question_map"]["contributing"], 3)

    def test_hidden_or_code_only_loading_section_has_no_routes(self):
        self.library()
        prefix, routes = self.master.read_text().split("## Loading depth\n")
        heading = "## 選讀指引 <!-- Loading depth -->\n"
        example = "## Loading depth\n[Old](references/reference-old.md)\n"
        nested = "- Questions\n\n    - " + routes.strip().replace("\n", "\n    - ")
        self.master.write_text(prefix + "~~~md\n" + example + "~~~\n<!--\n" + example + "-->\n" + heading + nested)
        self.assertEqual(validate(self.project).errors, [])
        self.assertEqual(measure_library(self.project)[1]["question_map"]["mode"], "questions")
        for stub in ("~~~md\n## Loading depth\n" + routes + "~~~",
                     "<!--\n## Loading depth\n" + routes + "-->",
                     heading + "\n    " + routes.strip().replace("\n", "\n    ")):
            self.master.write_text(prefix + stub)
            with self.subTest(stub=stub):
                self.assertTrue(validate(self.project).errors)
                with self.assertRaisesRegex(ValueError, "route"):
                    measure_library(self.project)

    def test_both_commands_ignore_retired_examples_beside_real_routes(self):
        self.library()
        text = self.master.read_text().replace("(references/reference-access.md)",
                                               "(<references/reference-access.md>)")
        old = "[Retired](references/reference-old.md)"
        self.master.write_text(text + f"\n<!-- {old} -->\n\nExample `{old}`\n")
        for script in SCRIPTS:
            with self.subTest(script=script):
                run = cli(script, self.project, "--require-question-map")
                self.assertEqual(run.returncode, 0, run.stderr + run.stdout)

    def test_ignore_example_topics_and_require_a_visible_pointer_to_a_separate_index(self):
        self.library()
        original = self.master.read_text()
        example = "## Topic Index\n- **Visitors** → missing\n"
        self.master.write_text(original + f"\n~~~md\n{example}~~~\n<!--\n{example}-->\n")
        self.assertEqual(validate(self.project).errors, [])
        self.assertEqual(measure_library(self.project)[1]["index_entries"], 0)
        self.time.with_name("topic-index.md").write_text("- **Visitors** → time\n")
        link = "[Index](references/topic-index.md)"
        for hidden in (f"<!-- {link} -->", f"`{link}`", "topic-index.md"):
            with self.subTest(hidden=hidden):
                self.master.write_text(original + hidden)
                self.assertTrue(validate(self.project).errors)
                with self.assertRaisesRegex(ValueError, "topic-index"):
                    measure_library(self.project)

    def test_topic_index_accepts_a_single_question_and_rejects_missing_ones(self):
        self.library()
        master = self.master.read_text()
        for title in ("Topic Index", "Topics Index", "索引 <!-- Cross-book Topic Index -->"):
            base = master + f"\n## {title}\n- **Visitors** → "
            self.master.write_text(base + "access\n")
            report = validate(self.project)
            self.assertEqual(report.errors, [])
            self.assertEqual(report.facts["topic_index_entries"], 1)
            self.assertEqual(measure_library(self.project)[1]["index_entries"], 1)
        for targets in ("time, missing", ""):
            with self.subTest(targets=targets):
                self.master.write_text(base + targets + "\n")
                self.assertIn("question", " ".join(validate(self.project).errors))
                with self.assertRaisesRegex(ValueError, "question"):
                    measure_library(self.project)
        self.master.write_text(master + "[Index](references/topic-index.md)\n")
        self.time.with_name("topic-index.md").write_text("- **Visitors** → time, access\n")
        self.assertEqual(validate(self.project).errors, [])
        self.assertEqual(measure_library(self.project)[1]["index_entries"], 1)
        self.time.with_name("topic-index.md").write_text(
            "- **Visitors** → time\n\n[See records](../../../../fidelity-ledger/question-map.json)\n")
        self.assertIn("private", " ".join(validate(self.project).errors))
        with self.assertRaisesRegex(ValueError, "private"):
            measure_library(self.project)

    def test_published_map_uses_canonical_inventory_excluding_guides_and_aliases(self):
        self.library()
        self.time.rename(self.time.with_name("hours.md"))
        for path in (self.master, self.mapping):
            path.write_text(path.read_text().replace("reference-time.md", "hours.md"))
        self.time.with_name("old.md").symlink_to("hours.md")
        self.time.with_name("guide.md").write_text("# Scope\n\nA guide to the schedule.\n")
        self.master.write_text(self.master.read_text() + "[Scope](references/guide.md)\n")
        self.mapping.with_name("published-layout.json").write_text(json.dumps({
            "version": 1, "sources": ["hours.md", self.access.name],
            "guides": ["guide.md"], "aliases": {"old.md": "hours.md"}}))
        for child in list(self.skill.iterdir()):
            child.rename(self.project / child.name)
        self.skill.rmdir()
        self.skill.symlink_to("../..", target_is_directory=True)
        for name in ("README.md", ".gitignore", "AGENTS.md", "LICENSE"):
            (self.project / name).write_text("Example\n")

        report = validate(self.project, layout="published-repo", require_question_map=True)
        self.assertEqual(report.errors + report.warnings, [])
        rows, master = measure_library(self.project, require_question_map=True)
        self.assertEqual({r["name"] for r in rows}, {"hours.md", self.access.name})
        self.assertEqual(report.facts["question_map"], master["question_map"])
        self.assertEqual(master["question_map"]["modules"], 2)
        run = cli(SCRIPTS[0], self.project, "--layout", "published-repo", "--json",
                  "--require-question-map")
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertEqual(json.loads(run.stdout)["facts"]["question_map"], master["question_map"])
        (self.project / "references" / "guide.md").write_text(
            "# Scope\n\nA guide to the schedule. [Details](../fidelity-ledger/question-map%2Ejson)\n")
        report = validate(self.project, layout="published-repo")
        self.assertIn("private", " ".join(report.errors))
        with self.assertRaisesRegex(ValueError, "private"):
            measure_library(self.project)

    def test_question_budget_ignores_sections_and_never_enforces_length(self):
        self.library()
        self.access.write_text("<!-- review: complex -->\n" + self.access.read_text().replace(
            "Visitors need", "Visitors " * 4000 + "need"))
        self.time.write_text("<!-- review: long -->\n" + self.time.read_text().replace(
            "## Mental", "**Sections**: 1\n\n## Mental"))
        self.master.write_text(self.master.read_text().replace("Check the", "Check " * 3600 + "the"))
        report = validate(self.project)
        self.assertEqual(report.errors, [])
        self.assertEqual(len(report.warnings), 2, report.warnings)
        rows, master = measure_library(self.project)
        self.assertEqual([r["guideline"] for r in rows + [master]], [8000, 10000, 5000])
        for row in rows:
            self.assertIsNone(row["budget"])
            actual = report.facts["references"][row["name"]]
            self.assertEqual({k: row[k] for k in actual}, actual)
        run = cli(SCRIPTS[1], self.project, "--strict", "--require-question-map")
        self.assertEqual(run.returncode, 0, run.stderr + run.stdout)
        self.assertIn("2 size advisories", run.stdout)
        self.assertNotIn("chapter", run.stdout)

    def test_study_examples_are_optional_and_can_repeat_reference_depth_forbids_them(self):
        self.library()
        self.time.write_text(self.time.read_text() +
                             "\n## Worked Example A\n[Framing] Try Friday.\n"
                             "\n## Worked Example B\n[Framing] Try Monday.\n")
        study = validate(self.project)
        self.assertEqual(study.errors + study.warnings, [])
        self.master.write_text(self.master.read_text().replace(
            "# Guide\n", "# Guide\n\n**Depth**: reference\n"))
        self.assertIn("Worked Example", " ".join(validate(self.project).errors))
        plain = self.time.read_text().split("## Worked Example")[0]
        self.time.write_text(plain + "\n```md\n### Worked Example\n```\n")
        self.assertEqual(validate(self.project).errors, [])
        for label in ("Worked Example", "示例 <!-- Worked Example -->"):
            self.time.write_text(plain + f"\n### {label}\n[Framing] Try Friday.\n")
            self.assertIn("Worked Example", " ".join(validate(self.project).errors))

    def test_either_half_missing_and_unrouted_or_untraced_content_are_errors(self):
        self.library()
        for path, old, new in (
            (self.master, "<!-- question-map: 1 -->", ""),
            (self.master, "[When", "## Topic Index\n[When"),
            (self.time, "(Gates · ch. 1)", "(Gates · ch. 8)"),
            (self.mapping, "SKILL.md#Principles", "SKILL.md#Invented"),
        ):
            with self.subTest(old=old):
                original = path.read_text()
                path.write_text(original.replace(old, new))
                self.assertTrue(validate(self.project).errors)
                with self.assertRaises(ValueError):
                    measure_library(self.project)
                path.write_text(original)
        self.mapping.unlink()
        for script in SCRIPTS:
            run = cli(script, self.project)
            self.assertEqual(run.returncode, 1, run.stderr + run.stdout)
            self.assertIn("question-map", run.stdout + run.stderr)
            self.assertNotIn("Traceback", run.stderr)

    def test_legacy_counts_are_proxies_and_cannot_pass_new_delivery_check(self):
        report = validate(LEGACY)
        _, measured = measure_library(LEGACY)
        self.assertEqual(report.errors, [])
        self.assertEqual(report.facts["books"], 2)
        self.assertEqual(report.facts["question_map"], measured["question_map"])
        self.assertEqual(measured["question_map"]["mode"], "legacy")
        self.assertIsNone(measured["question_map"]["inspected"])
        for script in SCRIPTS:
            with self.subTest(script=script):
                old = cli(script, LEGACY)
                self.assertEqual(old.returncode, 0, old.stderr)
                self.assertIn("unknown", old.stdout.lower())
                fresh = cli(script, LEGACY, "--require-question-map")
                self.assertEqual(fresh.returncode, 1, fresh.stdout + fresh.stderr)
                self.assertNotIn("Traceback", fresh.stderr)
