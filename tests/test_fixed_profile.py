"""Exercise fixed-label source records independently of the two CLI layouts."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from fixed_profile import DEPTHS, INDEXES, MARKER, inspect_fixed, uses_fixed  # noqa: E402
from question_map import format_counts  # noqa: E402


class FixedProfileTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.root = self.project / ".agents/skills/guide"
        self.map = self.project / "fidelity-ledger/question-map.json"
        self.map.parent.mkdir()
        self.framework, self.voice = (self.root / n for n in INDEXES)
        for path in (self.framework, self.voice):
            path.parent.mkdir(parents=True)
        self.framework.write_text("# Framework\n## Hours\nI distinguish advertised and actual hours.\n")
        self.voice.write_text("# Voice\n## The visitor\nI say who can open the gate.\n")
        self.core = self.root / "SKILL.md"
        self.loading = "## Loading depth (host-agent note)"
        self.routes = "[Judgment](references/framework/index.md)\n[Voice](references/voice/index.md)\n"
        self.text = f"# Guide\n{MARKER}\nI check both schedules.\n{self.loading}\n{self.routes}"
        self.core.write_text(self.text)
        self.item = {"locator": "p. 7", "summary": "Actual hours can vary.", "role": "support",
                     "targets": [INDEXES[0] + "#Hours"]}
        self.works = [{"title": "Gates", "scope": "partial", "read": ["p. 7"], "items": [self.item]}]

    def check(self, version=2):
        self.map.write_text(json.dumps({"version": version, "works": self.works}))
        return self.inspect()

    def inspect(self):
        return inspect_fixed(self.project, self.root, self.core.read_text())

    def test_index_only_and_an_omitted_work(self):
        from read_window import plan, render, confirm, witness
        text = b"Public hours are unchanged."
        data = plan("Guidebook", text, 100)
        wire = render("Guidebook", data["sources"]["Guidebook"], text, 1, 1)
        record = confirm(data, text, wire, "No change in public hours.",
                         witness("Guidebook", data["sources"]["Guidebook"], 1, 1))
        self.map.with_name("reading-ledger.json").write_text(json.dumps(record))
        self.works.append({"title": "Guidebook", "scope": "full", "read": ["ch. 2"], "items": [
            {"locator": "ch. 2", "summary": "Same public hours.", "role": "support",
             "reason": "Repeats the posted schedule."}]})
        self.assertEqual(self.check(), {"mode": "fixed", "inspected": 2, "full": 1,
                                        "partial": 1, "contributing": 1, "modules": 0})
        self.assertIn("fixed depth files 0", format_counts(self.check()))

    def test_one_item_can_inform_both_indexes_and_multiple_depth_files(self):
        self.item["targets"].append(INDEXES[1] + "#The visitor")
        self.core.write_text(self.text + "".join(f"[Detail]({name})\n" for name in DEPTHS))
        for name in DEPTHS:
            (self.root / name).write_text("# Detail\n## 值班時間 <!-- Hours -->\n詢問當值人。（Gates · p. 7）\n")
            self.item["targets"].append(name + "#值班時間")
        self.assertEqual(self.check()["modules"], 7)
        self.assertEqual(self.check()["contributing"], 1)

    def test_standing_synthesis_may_omit_plain_support_but_never_misattribute_it(self):
        text = self.framework.read_text()
        self.framework.write_text(text + "(Gates · p. 7)")
        self.check()
        for bad in ("(Gates · p. 5)", "(Wrong · p. 7)", "## Posted hours\nHours vary. (Gates · p. 7)"):
            self.framework.write_text(text + bad)
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "no retained record"):
                self.check()

    def test_standing_other_speakers_revisions_and_dissent_need_a_visible_cue(self):
        text = self.framework.read_text()
        self.item["cue"] = "night guard"
        for role in ("dissent", "other speaker", "revision"):
            self.item["role"] = role
            for bad in ("", "(Gates · p. 7)", "(Gates · p. 7 · cashier)", "<!-- (Gates · p. 7 · night guard) -->"):
                self.framework.write_text(text + bad)
                with self.subTest(role=role, bad=bad), self.assertRaisesRegex(ValueError, "night guard"):
                    self.check()
            self.framework.write_text(text + "(Gates · p. 7 · night guard)")
            self.check()

    def test_framework_needs_a_source_even_when_voice_has_one(self):
        self.item["targets"] = [INDEXES[1] + "#The visitor"]
        with self.assertRaisesRegex(ValueError, "framework"):
            self.check()
        del self.item["targets"]
        self.item["reason"] = "No support."
        with self.assertRaisesRegex(ValueError, "framework"):
            self.check()

    def test_empty_link_only_ambiguous_and_out_of_tree_targets_fail(self):
        for target in ("SKILL.md#Guide", "index.md#Hours", "references/framework/index.md#hours",
                       "references/../index.md#Hours", "fidelity-ledger/question-map.json#Hours"):
            self.item["targets"] = [target]
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "exact file"):
                self.check()
        self.item["targets"] = [INDEXES[0] + "#Hours"]
        for text in ("", "## Hours\nLater.", "~~~\nIgnore.\n~~~", "<!-- Text -->",
                     "[See voice](../voice/index.md)", "(Gates · p. 7)", "### More\nOther details."):
            self.framework.write_text("# Fieldwork\nLook up access.\n## Hours\n" + text)
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.check()

    def test_unmapped_voice_also_needs_an_actual_standing_text(self):
        self.voice.write_text("# Voice\n## Visitor\n- [See hours](../framework/index.md)")
        with self.assertRaisesRegex(ValueError, "voice/index.md"):
            self.check()

    def test_an_index_cannot_link_to_a_retired_depth_or_heading(self):
        original = self.voice.read_text()
        self.voice.write_text(original + "[Hours](../framework/index.md#hours)\n"
                              "[Guide](../../SKILL.md#guide)\n[Example](https://example.org/example.md)")
        self.check()
        for bad in ("texture.md", "../framework/index.md#days", "../retired/index.md", "#absent"):
            self.voice.write_text(original + f"[Read more]({bad})")
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "unknown"):
                self.check()

    def test_stale_reference_in_core_prose_cannot_hide_behind_a_current_router(self):
        for path in ("references/reference-old.md", "references/voice/index.md#retired"):
            self.core.write_text(self.text.replace("I check", f"[Background]({path}) I check"))
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "unknown"):
                self.check()

    def test_depth_traces_work_in_both_directions_under_the_exact_heading(self):
        depth = self.root / DEPTHS[-1]
        self.core.write_text(self.text + f"[Detail]({DEPTHS[-1]}#time)")
        self.item["targets"].append(DEPTHS[-1] + "#Time")
        original = "# Speaking\n## Time\nName the season. (Gates · p. 7)"
        depth.write_text(original)
        self.check()
        for bad in (original + "\n\nAlways make promises.", original + "\n\nOther time. (Gates · p. 3)",
                    original.replace("Name the season.", "## Day\nOther time."),
                    original.replace("(Gates · p. 7)", "<!-- (Gates · p. 7) -->")):
            depth.write_text(bad)
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "texture"):
                self.check()
        depth.write_text(original)
        self.item["targets"].pop()
        with self.assertRaisesRegex(ValueError, "no retained record"):
            self.check()

    def test_only_visible_direct_routes_in_the_host_section_count(self):
        self.core.write_text(self.text.replace(self.loading, "## 選讀指引 <!-- Loading depth -->"))
        self.check()
        for bad in ("", "<!--\n" + self.routes + "-->", "~~~\n" + self.routes + "~~~",
                    self.routes.replace("voice/index.md", "voice/index.md#missing"),
                    self.routes + "[Stale](references/voice/texture.md)",
                    self.routes + "[Outside](https://example.com)", "## Later\n" + self.routes):
            self.core.write_text(self.text.replace(self.routes, bad))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "route"):
                self.check()

    def test_examples_cannot_supply_routes_or_hide_the_next_paragraph(self):
        for example in ("Example `across\n" + self.routes + "lines`",
                        ">     " + self.routes.replace("\n", "\n>     "),
                        "> Note\n>\n>     " + self.routes.replace("\n", "\n>     ")):
            self.core.write_text(self.text.replace(self.routes, example))
            with self.subTest(example=example), self.assertRaisesRegex(ValueError, "route"):
                self.check()
        for prefix in ("<!--\n```md\n-->\n", "```md\n<!--\n```\n", "Unmatched `\n\n"):
            self.core.write_text(self.text.replace(self.routes, prefix + self.routes))
            with self.subTest(prefix=prefix):
                self.check()
        self.assertFalse(uses_fixed(self.project, "    " + MARKER + "\n"))

    def test_last_section_may_have_nested_routes_but_no_later_peer(self):
        links = self.routes.splitlines()
        nested = "- Standing\n\n    - " + "\n    - ".join(links)
        self.core.write_text(self.text.replace(self.routes, "### Daily use\n" + nested))
        self.check()
        for tail in ("## Later\nExtra.", "  # Later\nExtra."):
            self.core.write_text(self.text + tail)
            with self.subTest(tail=tail), self.assertRaisesRegex(ValueError, "final"):
                self.check()
        for indent in ("    ", "\t"):
            self.core.write_text(self.text.replace(self.routes, "\n" + indent + ("\n" + indent).join(links)))
            with self.subTest(indent=indent), self.assertRaisesRegex(ValueError, "route"):
                self.check()

    def test_visible_markdown_label_is_used_for_both_target_and_anchor(self):
        self.core.write_text(self.text.replace(INDEXES[0], INDEXES[0] + "#hours"))
        original = self.framework.read_text()
        for title in ("**Hours**", "_Hours_", "`Hours`", "**Hours** ### <!-- Hours -->"):
            self.framework.write_text(original.replace("## Hours", "## " + title))
            with self.subTest(title=title):
                self.check()

    def test_framing_cannot_make_an_isolated_citation_into_depth(self):
        name = DEPTHS[-1]
        self.core.write_text(self.text + f"[Detail]({name})")
        self.item["targets"].append(name + "#Time")
        (self.root / name).write_text("## Time\n[Framing] Check the schedule.\n\n(Gates · p. 7)")
        with self.assertRaisesRegex(ValueError, "prose"):
            self.check()

    def test_hidden_duplicate_or_missing_loading_section_and_absent_core_fail(self):
        for bad in ("", self.loading + "\n" + self.loading, "~~~\n" + self.loading + "\n~~~",
                    "<!--\n" + self.loading + "\n-->"):
            self.core.write_text(self.text.replace(self.loading, bad))
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "Loading depth"):
                self.check()
        self.core.write_text(self.text.replace("I check both schedules.", ""))
        with self.assertRaisesRegex(ValueError, "core"):
            self.check()

    def test_no_fallback_for_bad_or_absent_v2_markers_and_maps(self):
        for marker in ("", "<!-- question-map: 1 -->", MARKER + "\n" + MARKER,
                       "~~~\n" + MARKER + "\n~~~", "<!--\n" + MARKER + "\n-->"):
            core = self.text.replace(MARKER, marker)
            self.core.write_text(core)
            self.assertTrue(uses_fixed(self.root, core))
            with self.subTest(marker=marker), self.assertRaisesRegex(ValueError, "question-map"):
                self.check()
        self.core.write_text(self.text)
        with self.assertRaisesRegex(ValueError, "version 2"):
            self.check(version=1)
        self.map.unlink()
        with self.assertRaisesRegex(ValueError, "question-map"):
            self.inspect()

    def test_only_canonical_reference_paths_and_ordinary_local_files(self):
        for name in ("topic-index.md", "reference-gates.md", "voice/timbre.md",
                     "framework/question-map.json", "voice/extra.json"):
            path = self.root / "references" / name
            path.write_text("Unregistered")
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "path"):
                self.check()
            path.unlink()
        self.voice.unlink()
        with self.assertRaisesRegex(ValueError, "missing standing"):
            self.check()
        self.voice.symlink_to(self.framework)
        with self.assertRaisesRegex(ValueError, "path"):
            self.check()

    def test_redirected_ledger_and_map_are_rejected(self):
        self.check()
        other = self.map.with_name("elsewhere.json")
        self.map.rename(other)
        self.map.symlink_to(other)
        with self.assertRaisesRegex(ValueError, "regular file"):
            self.inspect()
        self.map.unlink()
        other.rename(self.map)
        elsewhere = self.project / "elsewhere"
        self.map.parent.rename(elsewhere)
        self.map.parent.symlink_to(elsewhere, target_is_directory=True)
        with self.assertRaisesRegex(ValueError, "ledger"):
            self.inspect()

    def test_legacy_table_inventory_does_not_enable_fixed_validation(self):
        (self.project / "references/voice").mkdir(parents=True)
        self.map.with_name("published-layout.json").write_text("{}")
        self.assertFalse(uses_fixed(self.project, "<!-- question-map: 1 -->"))
        self.assertTrue(uses_fixed(self.project, self.text))
        with self.assertRaisesRegex(ValueError, "published-layout.json"):
            self.check()

    def test_unmapped_headings_are_unique_and_the_core_has_no_map_parentheses(self):
        self.voice.write_text(self.voice.read_text() + "\n## The visitor\nUnexpected duplicate.")
        with self.assertRaisesRegex(ValueError, "heading"):
            self.check()
        self.voice.write_text("# Voice\n## Visitor\nName the gatekeeper.")
        self.core.write_text(self.text.replace("I check", "Unmapped. (Missing · p. 7) I check"))
        with self.assertRaisesRegex(ValueError, "SKILL.md"):
            self.check()

    def test_ledger_links_must_stay_out_of_all_runtime_files(self):
        for path in (self.core, self.voice, self.framework):
            original = path.read_text()
            for target in ("../fidelity-ledger", "../fidelity-ledger%2Freading.md", "question-map.json"):
                path.write_text(original.replace("# ", f"[Evidence]({target})\n# ", 1))
                with self.subTest(path=path, target=target), self.assertRaisesRegex(ValueError, "private ledger"):
                    self.check()
            path.write_text(original)
