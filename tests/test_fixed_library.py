"""Exercise both offline CLIs against nested and published fixed-label libraries."""

import json
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))

from count_tokens import estimate_tokens, strip_frontmatter  # noqa: E402
from reference_budget import measure_library  # noqa: E402
from question_map import has_prose  # noqa: E402
from validate_library import validate  # noqa: E402

LEGACY = Path(__file__).parent / "fixtures/good-library"
FRAMEWORK = "references/framework/index.md"
VOICE = "references/voice/index.md"
INQUIRY = "references/framework/inquiry.md"
STANCE = "references/voice/stance.md"


class TestFixedLibrary(unittest.TestCase):
    def library(self, *, published=False, depth=False):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name)
        self.layout = "published-repo" if published else "nested"
        self.alias = self.project / ".agents/skills/intake-advisor"
        self.alias.parent.mkdir(parents=True)
        self.root = self.project if published else self.alias
        if published:
            self.alias.symlink_to("../..", target_is_directory=True)
            for name in ("AGENTS.md", "LICENSE", "README.md", ".gitignore"):
                (self.root / name).write_text("Project packaging\n")
        self.master = self.root / "SKILL.md"
        self.map = self.project / "fidelity-ledger/question-map.json"
        self.map.parent.mkdir()
        texts = {
            FRAMEWORK: "# Intake evidence\n\n## Data quality\nI distinguish a valid key from a true one.\n",
            VOICE: "# Explaining a defect\n\n## Responsibility\nI name who controls the form.\n",
        }
        targets = [FRAMEWORK + "#Data quality"]
        if depth:
            texts[INQUIRY] = ("<!-- review: complex -->\n# Check the form\n\n## Missing codes\n"
                              "A valid number can be a placeholder. (Intake · p. 3)\n")
            texts[STANCE] = ("# Name the constraint\n\n## Agency\n"
                             "The form demands a code before the clerk has one. (Intake · p. 3)\n")
            targets.extend([INQUIRY + "#Missing codes", VOICE + "#Responsibility", STANCE + "#Agency"])
        for name, content in texts.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        self.master.write_text(
            "---\nname: intake-advisor\ndescription: Investigate inaccurate entries in public intake forms.\n"
            "---\n<!-- question-map: 2 -->\n# Intake advisor\n\n## Judgment\n"
            "I ask what a clerk has to do to submit an incomplete case.\n\n"
            "## Loading depth (host-agent note)\n"
            f"Always read [Framework]({FRAMEWORK}) and [Voice]({VOICE}).\n"
            + (f"For missing codes see [Inquiry]({INQUIRY}) and [Stance]({STANCE}).\n" if depth else ""))
        self.map.write_text(json.dumps({"version": 2, "works": [
            {"title": "Intake", "scope": "partial", "read": ["p. 3"], "items": [
                {"locator": "p. 3", "summary": "The form forces placeholders for missing data.",
                 "role": "support", "targets": targets}]}]}))

    def both(self, *flags, status=0):
        for script in ("validate_library.py", "reference_budget.py"):
            extra = ["--layout", self.layout] if script == "validate_library.py" else ["--strict"]
            run = subprocess.run([sys.executable, str(TOOLS / script), str(self.project), *extra, *flags],
                                 capture_output=True, text=True)
            self.assertEqual(run.returncode, status, run.stdout + run.stderr)
            self.assertNotIn("Traceback", run.stderr)
            if status == 0:
                for label in ("Standing", "Optional depth", "fixed depth files", FRAMEWORK, VOICE):
                    self.assertIn(label, run.stdout)
                self.assertNotIn("chapter", run.stdout)


    def test_full_scope_is_bound_to_the_reading_record_in_both_clis(self):
        from read_window import plan, render, confirm, witness
        for published in (False, True):
            with self.subTest(published=published):
                self.library(published=published)
                metadata = json.loads(self.map.read_text())
                metadata["works"][0]["scope"] = "full"
                self.map.write_text(json.dumps(metadata))
                path = self.map.with_name("reading-ledger.json")
                self.both("--require-fixed-labels", status=1)
                raw = b"Paragraph in the work. " * 240
                planned = plan("Intake", raw, 200)
                path.write_text(json.dumps(planned))
                self.both(status=1)
                source = planned["sources"]["Intake"]
                partial = confirm(planned, raw, render("Intake", source, raw, 1, 1), "Opening distinction",
                               witness("Intake", source, 1, 1))
                path.write_text(json.dumps(partial))
                self.both(status=1)
                data = confirm(partial, raw, render("Intake", source, raw, 2, 2), "Consequences",
                               witness("Intake", source, 2, 2))
                path.write_text(json.dumps(data))
                self.both("--require-fixed-labels")
                evidence = self.project / "elsewhere"
                path.rename(evidence)
                path.symlink_to(evidence)
                self.both(status=1)
                path.unlink()
                path.write_text(json.dumps({"sources": {"Intake": {"lines": 1, "output_budget": 10}},
                                            "reads": [{"source": "Intake", "start": 1, "end": 1,
                                                       "tokens": 10, "reason": "initial"}]}))
                self.both(status=1)

    def test_a_read_work_cannot_disappear_from_a_map_of_partial_or_full_works(self):
        from read_window import plan, render, confirm, witness
        self.library(published=True)
        ledger = self.map.with_name("reading-ledger.json")
        text = b"The rule changed. " * 300
        data = plan("Correction", text, 100)
        source = data["sources"]["Correction"]
        ledger.write_text(json.dumps(data))
        # A planned work with no evidence yet stays in the gap list.
        self.both("--require-fixed-labels")
        for block in (1, 2):
            frame = render("Correction", source, text, block, block)
            data = confirm(data, text, frame, f"Timing changed in section {block}",
                           witness("Correction", source, block, block))
            ledger.write_text(json.dumps(data))
            self.both("--require-fixed-labels", status=1)
        # A complete text record need not cover missing illustrations.
        # The editor can legitimately choose the narrower scope.
        metadata = json.loads(self.map.read_text())
        metadata["works"].append({
            "title": "Correction", "scope": "partial", "read": ["section 1"],
            "items": [{"locator": "section 1", "role": "support",
                       "summary": "The schedule changed.",
                       "reason": "The new deadline is outside the period covered here."}]})
        self.map.write_text(json.dumps(metadata))
        self.both("--require-fixed-labels")
        metadata["works"][1]["scope"] = "full"
        self.map.write_text(json.dumps(metadata))
        self.both("--require-fixed-labels")
        # Keep a real framework contribution but drop a second reviewed title.
        extra = plan("Intake", b"Earlier timetable.", 100)
        source = extra["sources"]["Intake"]
        extra = confirm(extra, b"Earlier timetable.", render("Intake", source, b"Earlier timetable.", 1, 1),
                        "Earlier schedule", witness("Intake", source, 1, 1))
        data["sources"].update(extra["sources"])
        data["reads"].extend(extra["reads"])
        ledger.write_text(json.dumps(data))
        metadata["works"] = metadata["works"][:1]
        metadata["works"][0]["scope"] = "full"
        self.map.write_text(json.dumps(metadata))
        self.both("--require-fixed-labels", status=1)

    def test_worked_library_and_a_voice_only_addition(self):
        """Exercise the actual guide, including a second source and an exclusion."""
        guide = (TOOLS.parent / "docs/EXPERT_LIBRARY.md").read_text(encoding="utf-8")
        sample = guide.split("## Worked example", 1)[1].split("## Loading cost", 1)[0]
        files = dict(re.findall(r"### `([^`\n]+)`\n\n```(?:markdown|json)\n(.+?)\n```",
                                sample, re.S))
        ledger = "fidelity-ledger/question-map.json"
        self.assertEqual(set(files), {"SKILL.md", FRAMEWORK, VOICE, INQUIRY, STANCE, ledger})
        for published in (False, True):
            with self.subTest(published=published):
                self.library(published=published)
                for name, text in files.items():
                    path = self.map if name == ledger else self.root / name
                    path.write_text(text + "\n", encoding="utf-8")
                report = validate(self.project, layout=self.layout, require_fixed_labels=True)
                self.assertEqual(report.errors, [])
                before = report.facts["question_map"]
                self.assertEqual((before["inspected"], before["contributing"]), (3, 2))
                original = (self.root / FRAMEWORK).read_bytes()
                record = json.loads(self.map.read_text(encoding="utf-8"))
                record["works"].append({
                    "title": "Hearing", "scope": "partial", "read": ["p. 9"],
                    "items": [{"locator": "p. 9", "role": "other speaker", "cue": "clerk",
                               "summary": "A question about choices let the clerk explain.",
                               "targets": [STANCE + "#At a hearing"]}]})
                self.map.write_text(json.dumps(record), encoding="utf-8")
                self.assertTrue(validate(self.project, layout=self.layout).errors)
                with (self.root / STANCE).open("a", encoding="utf-8") as f:
                    f.write("\n## At a hearing\nAsking about choices let the clerk explain. "
                            "(Hearing · p. 9 · clerk)\n")
                after = validate(self.project, layout=self.layout)
                self.assertEqual(after.errors, [])
                self.assertEqual((self.root / FRAMEWORK).read_bytes(), original)
                self.assertEqual(after.facts["question_map"]["contributing"], 3)
                self.assertEqual(after.facts["standing_tokens"], report.facts["standing_tokens"])
                self.assertGreater(after.facts["depth_tokens"], report.facts["depth_tokens"])

    def test_minimal_and_expanded_both_layouts(self):
        for published in (False, True):
            for depth in (False, True):
                with self.subTest(published=published, depth=depth):
                    self.library(published=published, depth=depth)
                    report = validate(self.project, layout=self.layout)
                    self.assertEqual(report.errors + report.warnings, [])
                    rows, master = measure_library(self.project)
                    facts = report.facts
                    self.assertEqual(facts["question_map"]["mode"], "fixed")
                    self.assertEqual(facts["question_map"]["modules"], 2 if depth else 0)
                    self.assertNotIn("books", facts)
                    for key in ("question_map", "standing_tokens", "depth_tokens"):
                        self.assertEqual(facts[key], master[key])
                    names = {FRAMEWORK, VOICE}
                    cost = sum(estimate_tokens((self.root / name).read_text())
                               for name in names | {"SKILL.md"})
                    self.assertEqual(master["standing_tokens"], cost)
                    optional = {INQUIRY, STANCE} if depth else set()
                    self.assertEqual(master["depth_tokens"], sum(
                        estimate_tokens((self.root / name).read_text()) for name in optional))
                    self.assertEqual(set(facts["references"]), names | optional)
                    for row in rows:
                        metrics = facts["references"][row["name"]]
                        self.assertEqual(metrics, {k: row[k] for k in metrics})
                        self.assertEqual(metrics["guideline"], 8000 if row["name"] == INQUIRY else 5000)
                    self.both("--require-fixed-labels" if depth else "--require-question-map")

    def test_advisories_keep_their_exit_status(self):
        self.library(published=True, depth=True)
        for path, phrase in ((self.master, "I ask"), (self.root / VOICE, "I name"),
                             (self.root / INQUIRY, "A valid")):
            path.write_text(path.read_text().replace(phrase, phrase + " detail" * 9000))
        report = validate(self.project, layout=self.layout)
        self.assertEqual(report.errors, [])
        self.assertEqual(len(report.warnings), 3, report.warnings)
        self.both("--require-fixed-labels")

    def test_routes_are_real_links_even_in_headings_and_block_quotes(self):
        self.library(published=True)
        text = self.master.read_text()
        link = f"[Voice]({VOICE})"
        prefix = text.replace(link, "Voice")
        for example in (f"### Example `{link}`", f"> ```md\n> {link}\n> ```",
                        f"    {link}", f"\\{link}", f"<> ``{link} `example` ``"):
            with self.subTest(example=example):
                self.master.write_text(prefix + "\n" + example + "\n")
                self.both("--require-fixed-labels", status=1)
        self.master.write_text(prefix + f"\n### [`Voice`]({VOICE})\n")
        self.both("--require-fixed-labels")
        self.master.write_text(text.replace(link, f"[How to\naddress someone]({VOICE})"))
        self.both("--require-fixed-labels")
        voice = self.root / VOICE
        voice.write_text(voice.read_text().replace("## Responsibility", "## [Responsibility](retired.md)"))
        self.both("--require-fixed-labels", status=1)

    def test_wrapping_a_link_label_does_not_turn_a_directory_into_prose(self):
        link = "[Decision\nrecord](../framework/index.md)"
        self.assertFalse(has_prose(link))
        self.assertFalse(has_prose("!" + link))
        self.assertTrue(has_prose("Preserve the original entry. " + link))

    def test_measurement_uses_the_visible_loading_heading_and_original_bytes(self):
        self.library()
        heading = "## Loading depth (host-agent note)"
        prefix, routes = self.master.read_text().split(heading)
        prefix += f"~~~md\n{heading}\n~~~\n<!--\n{heading}\n-->\n\n"
        for real in (heading, "## 深入閱讀 <!-- Loading depth -->"):
            with self.subTest(heading=real):
                self.master.write_text(prefix + real + routes)
                report = validate(self.project, layout=self.layout)
                self.assertEqual(report.errors, [])
                _, costs = measure_library(self.project)
                for key, span in (("before_loading_tokens", strip_frontmatter(prefix)),
                                  ("from_loading_tokens", real + routes)):
                    self.assertEqual(costs[key], estimate_tokens(span))
                    self.assertEqual(report.facts["master_" + key], estimate_tokens(span))

    def test_adjacent_blocks_do_not_share_citations(self):
        self.library(depth=True)
        depth = self.root / INQUIRY
        header, claim = depth.read_text().split("A valid")
        for start in ("- ", "1. ", "> ", "| Field |\n|---|\n| "):
            with self.subTest(start=start):
                depth.write_text(header + "Unattributed claim.\n" + start + "A valid" + claim)
                self.both("--require-fixed-labels", status=1)
        depth.write_text(header + "- First point.\n- A valid" + claim)
        self.both("--require-fixed-labels")

    def test_profile_cannot_fall_back_on_missing_routes_or_map(self):
        for published in (False, True):
            with self.subTest(published=published):
                self.library(published=published, depth=True)
                initial = self.master.read_text()
                self.master.write_text(initial.replace(f"[Voice]({VOICE})", "Voice"))
                self.both(status=1)
                self.master.write_text(initial.replace("<!-- question-map: 2 -->", ""))
                self.map.unlink()
                self.both(status=1)

    def test_discovery_redirects_are_rejected(self):
        for published in (False, True):
            with self.subTest(published=published):
                self.library(published=published)
                original = self.project / ".agents"
                moved = self.project / "elsewhere"
                original.rename(moved)
                original.symlink_to("elsewhere", target_is_directory=True)
                self.both(status=1)

    def test_unreadable_skill_fails_without_a_traceback(self):
        self.library()
        self.master.write_bytes(b"\xff")
        self.both(status=1)

    def test_published_json_has_costs_and_both_distinct_index_paths(self):
        self.library(published=True)
        result = subprocess.run(
            [sys.executable, str(TOOLS / "validate_library.py"), str(self.project),
             "--layout", self.layout, "--require-fixed-labels", "--json"],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        facts = json.loads(result.stdout)["facts"]
        self.assertGreater(facts["standing_tokens"], facts["master_file_tokens"])
        self.assertEqual(facts["depth_tokens"], 0)
        self.assertEqual(set(facts["references"]), {FRAMEWORK, VOICE})

    def test_legacy_and_version_one_cannot_pass_version_two_gate(self):
        self.project, self.layout = LEGACY, "nested"
        self.both("--require-fixed-labels", status=1)
        self.library()
        for name in (FRAMEWORK, VOICE):
            (self.root / name).unlink()
            (self.root / name).parent.rmdir()
        ref = "references/reference-intake.md"
        (self.root / ref).write_text(
            "# Intake\n\n## Mental Model\n[Framing] Data quality.\n\n"
            "## Frameworks & Structure\nA valid key may be invented. (Intake · p. 3)\n\n"
            "## Decision Rules & Judgment\n[Framing] Check the form.\n\n"
            "## Key Takeaways\n[Framing] Check the input.\n")
        self.master.write_text(self.master.read_text().replace("question-map: 2", "question-map: 1")
                               .replace(FRAMEWORK, ref).replace(f" and [Voice]({VOICE})", ""))
        obj = json.loads(self.map.read_text())
        obj["version"] = 1
        obj["works"][0]["items"][0]["targets"] = [ref + "#Frameworks & Structure"]
        self.map.write_text(json.dumps(obj))
        self.assertEqual(validate(self.project, require_question_map=True).errors, [])
        self.assertEqual(measure_library(self.project)[1]["question_map"]["mode"], "questions")
        self.both("--require-fixed-labels", status=1)

    def test_published_packaging_remains_mandatory(self):
        self.library(published=True)
        self.assertTrue(validate(self.project).errors)
        (self.project / "LICENSE").unlink()
        self.assertIn("nonempty LICENSE", " ".join(validate(self.project, layout=self.layout).errors))
