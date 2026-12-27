"""An inventory gives each published file an enforceable role."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from reference_budget import detect_type, measure_library  # noqa: E402
from validate_library import validate  # noqa: E402

FIXTURE = (Path(__file__).parent / "fixtures/good-library/.agents/skills"
           / "test-persuasion-library")


class TestInventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "example"
        shutil.copytree(FIXTURE, self.root)
        self.discovery = self.root / ".agents/skills" / FIXTURE.name
        self.discovery.parent.mkdir(parents=True)
        self.discovery.symlink_to("../..", target_is_directory=True)
        for name in ("AGENTS.md", ".gitignore", "LICENSE", "README.md"):
            (self.root / name).write_text("Example\n")
        self.path = self.root / "fidelity-ledger/published-layout.json"
        self.path.parent.mkdir()
        (self.path.parent / "coverage.md").write_text("Scope and evidence\n")
        self.refs = self.root / "references"
        self.core = self.root / "SKILL.md"
        old = "reference-cialdini-influence.md"
        self.source = self.refs / "cialdini-influence.md"
        (self.refs / old).rename(self.source)
        self.guide = self.refs / "synthesis.md"
        self.guide.write_text("# Synthesis\n\nCompare two readings.\n")
        updated = self.core.read_text().replace(old, self.source.name)
        self.core.write_text(updated.replace("**Books**", "[Compare](references/synthesis.md)\n\n**Books**"))
        self.alias = self.refs / "old.md"
        self.alias.symlink_to(self.source.name)
        self.sample = self.root / "evals/results/exercise/chapters"
        self.sample.mkdir(parents=True)
        (self.sample / "one.md").write_text("A sample chapter\n")
        self.doc = {"version": 1, "sources": [self.source.name, "reference-carnegie-persuasion.md"],
                    "aliases": {self.alias.name: self.source.name},
                    "guides": [self.guide.name], "support": ["evals"]}
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.doc))

    def check(self):
        return validate(self.root, layout="published-repo")

    def reject(self, msg=None):
        rep = self.check()
        self.assertTrue(rep.errors, rep)
        if msg:
            self.assertIn(msg, " ".join(rep.errors))

    def test_measurement_and_reachability(self):
        rep = self.check()
        self.assertEqual(rep.errors + rep.warnings, [])
        rows, master = measure_library(self.root)
        self.assertEqual(master["books"], 2)
        self.assertSetEqual({r["name"] for r in rows}, set(self.doc["sources"]))
        self.assertEqual(rep.facts["aliases"], self.doc["aliases"])
        self.assertGreater(rep.facts["guides"]["synthesis.md"], 0)
        for row in rows:
            actual = rep.facts["references"][row["name"]]
            self.assertEqual({k: row[k] for k in actual}, actual)
        self.assertTrue(validate(self.root).errors)

    def test_nonstandard_source_gets_full_checks(self):
        self.source.write_text("# Title only\n")
        self.reject("Mental Model")

    def test_guide_must_be_substantive_and_reachable(self):
        original = self.guide.read_text()
        for text in ("#    \nBody\n", "# Empty\n\n", self.source.read_text()):
            with self.subTest(text=text[:15]):
                self.guide.write_text(text)
                self.reject("guide")
        self.guide.write_text(original)
        self.core.write_text(self.core.read_text().replace("[Compare](references/synthesis.md)", ""))
        self.reject("unreachable")

    def test_inventory_not_a_ledger(self):
        (self.path.parent / "coverage.md").unlink()
        self.reject("records in fidelity-ledger")

    def test_source_membership(self):
        stray = self.refs / "unlisted.md"
        stray.write_text("Extra\n")
        self.reject("undeclared")
        with self.assertRaises(ValueError):
            measure_library(self.root)
        stray.unlink()
        self.source.unlink()
        self.reject("missing")

    def test_bad_declarations(self):
        for change in ({"sources": []}, {"sources": [1]}, {"sources": ["../a.md"]},
                       {"sources": ["a.md", "a.md"]}, {"sources": ["a.md", "reference-a.md"]},
                       {"guides": ["reference-b.md"]}, {"aliases": [1]},
                       {"guides": [self.source.name]}, {"aliases": {"a.md": "../secret.md"}},
                       {"support": ["chapters"]}, {"support": ["../tools"]},
                       {"support": ["missing"]}, {"surprise": []}, {"version": True}):
            with self.subTest(change=change):
                self.path.write_text(json.dumps({**self.doc, **change}))
                self.reject("published-layout.json")
        self.path.write_text('{"version":1,"version":1,"sources":["a.md"]}')
        self.reject("duplicate inventory key")


    def test_samples_cannot_hide_runtime_or_links(self):
        for name in ("SKILL.md", "references", "reference-book.md"):
            with self.subTest(name=name):
                file = self.sample / name
                file.write_text("Stray material")
                self.reject("unexpected runtime")
                file.unlink()
        (self.root / "evals/chapters").mkdir()
        self.reject("unexpected runtime")

    def test_flat_material_and_support(self):
        (self.root / "chapters").mkdir()
        self.reject("chapters/")
        (self.root / "chapters").rmdir()
        (self.refs / "chapters").mkdir()
        self.reject("undeclared")
        (self.refs / "chapters").rmdir()
        shutil.rmtree(self.root / "evals")
        self.reject("missing or empty")

    def test_exact_relative_alias(self):
        self.alias.unlink()
        self.alias.symlink_to(self.source.resolve())
        self.reject("expected old.md")
        self.alias.unlink()
        self.alias.write_text(self.source.read_text())
        self.reject("expected old.md")
        self.discovery.unlink()
        self.discovery.symlink_to(self.root)
        self.reject("via ../..")
        with self.assertRaises(ValueError):
            measure_library(self.root)

    def test_external_or_infrastructure_route(self):
        old = self.core.read_text()
        (self.root.parent / "private.md").write_text("External\n")
        for target in ("../private.md", "references/old.md", "evals/results/exercise/chapters/one.md",
                       "fidelity-ledger/coverage.md"):
            with self.subTest(target=target):
                self.core.write_text(old.replace("**Books**", f"[More]({target})\n\n**Books**"))
                self.reject("router")

    def test_reference_redirects(self):
        for file in (self.refs / "topic-index.md", self.sample / "link.txt", self.refs / ".DS_Store"):
            with self.subTest(file=file):
                file.symlink_to(self.source)
                self.reject()
                file.unlink()
        self.source.unlink()
        self.source.symlink_to(self.guide)
        self.reject("regular file")

    def test_type_and_depth_fallback(self):
        self.assertEqual(detect_type("**Type**: technical\n\n## Example\nText"), "technical")
        self.assertEqual(detect_type("**Type**: text\n\n## Table\n" + "| c | d |\n" * 20), "text")
        self.assertEqual(detect_type("# Work\n\n## Example\n**Type**: technical"), "text")
        self.core.write_text(self.core.read_text().replace("**Depth**: study", "**Depth**: reference"))
        self.source.write_text(self.source.read_text().replace("**Depth**: study", "**Type**: technical"))
        result = self.check().facts["references"][self.source.name]
        rows, _ = measure_library(self.root)
        row = next(r for r in rows if r["name"] == self.source.name)
        self.assertEqual(result["type"], "technical")
        self.assertEqual(result["depth"], "reference")
        self.assertEqual(result["budget"], row["budget"])

    def test_static_docs(self):
        docs = self.root / "docs"
        docs.mkdir()
        (docs / "notes.md").write_text("# Maintenance")
        self.assertEqual(self.check().errors, [])
        (docs / "SKILL.md").write_text("Second skill")
        self.reject("static docs")

    @unittest.skipUnless(shutil.which("git"), "requires a local Git worktree")
    def test_only_ignored_scratch(self):
        import subprocess
        ignore = self.root / ".gitignore"
        ignore.write_text("outputs/\ncache.json\nchapters/\n")
        scratch = self.root / "outputs"
        scratch.mkdir()
        (scratch / "demo.txt").write_text("Generated output")
        (self.root / "cache.json").write_text("{}")
        self.reject("outputs/")
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        report = self.check()
        self.assertEqual(report.errors, [])
        self.assertEqual(report.facts["ignored_worktree_artifacts"], ["cache.json", "outputs"])
        (self.root / "chapters").mkdir()
        self.reject("chapters/")
        (self.root / "chapters").rmdir()
        subprocess.run(["git", "add", "-f", "outputs/demo.txt"], cwd=self.root, check=True)
        self.reject("outputs/")


    def evidence(self):
        name = "observations/variants.md"
        table = self.refs / name
        table.parent.mkdir()
        table.write_text("# Variants\n\n| Form | Date |\n| --- | --- |\n| One | May |\n")
        self.doc["tables"] = [name]
        self.save()
        return table

    def test_table_is_routed_and_measured_separately(self):
        self.evidence()
        self.reject("unreachable")
        name = self.doc["tables"][0]
        self.core.write_text(self.core.read_text().replace(
            "[Compare]", f"[Variants](references/{name})\n[Compare]"))
        rep = self.check()
        self.assertEqual(rep.errors + rep.warnings, [])
        self.assertGreater(rep.facts["tables"][name], 0)
        self.assertEqual(measure_library(self.root)[1]["books"], 2)

    def test_table_requires_data_and_no_source_metadata(self):
        table = self.evidence()
        data = table.read_text()
        for body in ("# Incomplete\n", data.split("| One")[0], data + self.source.read_text()):
            with self.subTest(body=body[:15]):
                table.write_text(body)
                self.reject("titled evidence table")

    def test_table_directory_is_closed(self):
        table = self.evidence()
        for path in ("chapters/table.md", "a/b/table.md", "../variants.md",
                     "a/reference-extra.md", "a/b/../c.md", "/other.md"):
            with self.subTest(path=path):
                self.path.write_text(json.dumps({**self.doc, "tables": [path]}))
                self.reject("invalid table path")
        self.save()
        extra = table.parent / "extra.md"
        extra.write_text("Other")
        self.reject("table inventory mismatch")
        extra.unlink()
        table.unlink()
        table.symlink_to(self.source)
        self.reject("regular file")
        table.unlink()
        table.parent.rmdir()
        table.parent.symlink_to(self.root)
        self.reject("local directory")

    def test_inventory_cannot_measure_a_second_copy(self):
        self.discovery.unlink()
        shutil.copytree(FIXTURE, self.discovery)
        self.reject("via ../..")
        with self.assertRaisesRegex(ValueError, "alias"):
            measure_library(self.root)
