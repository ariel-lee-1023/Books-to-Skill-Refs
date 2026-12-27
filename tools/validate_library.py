#!/usr/bin/env python3
"""Validate a generated library against the contracts in this skill's SKILL.md.

Why this exists
---------------
The repository's CI validates *its own* SKILL.md. Nothing validated the thing
the skill actually promises to produce: an expert core with loading triggers plus one
reference file per book, laid out as a directly discoverable Agent Skills
project (`.agents/skills/<name>/SKILL.md`, with supporting files under that
skill's `references/`), with advisory size measurements.
This turns the "should" statements in SKILL.md into executable assertions.

Usage
-----
    python tools/validate_library.py path/to/<library-name>/

Severity
--------
    ERROR  breaks the contract SKILL.md states; exits 1
    WARN   a soft guideline or an allowed variant; does not exit 1
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from count_tokens import estimate_tokens, strip_frontmatter  # noqa: E402
from published_layout import (  # noqa: E402
    INVENTORY, Inventory, check_docs, load_inventory, local_artifacts,
)
from reference_budget import (  # noqa: E402
    MASTER_GUIDELINE,
    MASTER_INDEX_ALLOWANCE,
    TOLERANCE,
    count_core_sections,
    detect_type,
    master_budget,
    reference_budget,
    reference_guideline,
)

# --- contract constants, mirroring SKILL.md -------------------------------
#
# The budgets themselves live in reference_budget.py so that this validator, the
# CI step and the skill's own Step 7/8 prose cannot drift apart. Only the
# contract constants that are unique to this file stay here.

TOPIC_INDEX_GUIDELINE_ENTRIES = 40  # Step 8, advisory
TOPIC_INDEX_MAX_ENTRIES = TOPIC_INDEX_GUIDELINE_ENTRIES  # legacy alias
TOPIC_INDEX_MIN_BOOKS = 2          # the >=2-book inclusion rule

SECTIONS_DECLARED = re.compile(r"\*\*Sections\*\*:\s*~?([0-9]+)")

REFERENCES_DIR = "references"      # Agent Skills convention: supporting files live here
REFERENCE_NAME = re.compile(r"\Areference-[a-z0-9]+(-[a-z0-9]+)*\.md\Z")
ALLOWED_SKILL_FILES = re.compile(r"\ASKILL\.md\Z")
ALLOWED_REFERENCE_FILES = re.compile(r"\A(topic-index\.md|reference-[a-z0-9]+(-[a-z0-9]+)*\.md)\Z")
SLUG = re.compile(r"\A[a-z0-9]+(-[a-z0-9]+)*\Z")
RESERVED_SLUG_WORDS = ("claude", "anthropic")

REQUIRED_REFERENCE_SECTIONS = ("Mental Model", "Frameworks & Structure", "Key Takeaways")

MD_LINK = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
SECTION = re.compile(r"^##\s+(.*)$", re.MULTILINE)
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
DEPTH_DECL = re.compile(r"\*\*Depth\*\*:\s*(reference|study)", re.IGNORECASE)
INDEX_ENTRY = re.compile(r"^[-*]\s+(.*?)(?:→|->)(.*)$", re.MULTILINE)

MIT_BODY = """Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE."""


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    facts: dict = field(default_factory=dict)

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def check_published_license(path: Path, rep: Report) -> None:
    """Check declared MIT packaging without choosing or changing other licenses."""
    if not path.is_file():
        return  # The packaging check reports missing/empty files.
    text = path.read_text(encoding="utf-8").strip()
    if not re.search(r"^MIT License\s*$", text, re.MULTILINE | re.IGNORECASE):
        return
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    notices = []
    index = 1
    while index < len(lines) and re.fullmatch(
        r"Copyright (?:\(c\)|©) \d{4}(?:\s*[-–,]\s*\d{4})* .+", lines[index]
    ):
        notices.append(lines[index])
        index += 1
    if (lines[0] != "MIT License" or not notices
            or " ".join(" ".join(lines[index:]).split()) != " ".join(MIT_BODY.split())):
        rep.error("MIT LICENSE must contain only the standard MIT title, copyright "
                  "notice(s) and unmodified permission/warranty text; put scope and "
                  "third-party exclusions in the README License section")
        return
    rep.facts["license"] = {"spdx_id": "MIT", "standard_text": True,
                            "copyright_notices": notices}


def sections_of(text: str) -> dict[str, str]:
    """Split a markdown document into {section title: body} by `## ` headings."""
    out: dict[str, str] = {}
    matches = list(SECTION.finditer(text))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out[m.group(1).strip()] = text[m.end():end]
    return out


def find_section(sections: dict[str, str], needle: str) -> tuple[str, str] | None:
    for title, body in sections.items():
        if needle.lower() in title.lower():
            return title, body
    return None


def detect_book_type(text: str) -> str:
    """Use the same advisory book-type classification as the budget tool."""
    return detect_type(text)


def declared_depth(text: str, fallback: str) -> str:
    m = DEPTH_DECL.search(text)
    return m.group(1).lower() if m else fallback


# --- checks ---------------------------------------------------------------

def find_skill_root(project: Path, rep: Report) -> Path | None:
    """Find the one generated skill at .agents/skills/<name>/ inside project."""
    skills_home = project / ".agents" / "skills"
    if not skills_home.is_dir():
        if (project / "SKILL.md").is_file():
            rep.error("legacy root-level SKILL.md found — generated output must place the skill "
                      "under .agents/skills/<name>/")
        else:
            rep.error(".agents/skills/ is missing — the project is not directly discoverable "
                      "as an Agent Skills project")
        return None

    candidates = sorted(
        child for child in skills_home.iterdir()
        if child.is_dir() and (child / "SKILL.md").is_file()
    )
    if len(candidates) != 1:
        rep.error(".agents/skills/ must contain exactly one generated skill directory with "
                  f"SKILL.md; found {len(candidates)}")
        return None

    skill_root = candidates[0]
    rep.facts["skill_root"] = skill_root.relative_to(project).as_posix()
    return skill_root


def check_layout(skill_root: Path, rep: Report, *, published_repo: bool = False,
                 inventory: Inventory | None = None) -> list[Path]:
    """Skill contract: SKILL.md at skill root, reference-*.md under references/.

    One reference file per book, all of them siblings inside `references/` — no
    per-book folders and no `chapters/`. The nesting the design rejects is
    nesting *within* a book's material, not the single conventional directory
    that hosts expect supporting files to live in.
    """
    refs_dir = skill_root / REFERENCES_DIR
    project_dirs = {".agents", ".git", ".github", "fidelity-ledger"} if published_repo else set()
    project_files = {"AGENTS.md", "README.md", "LICENSE", ".gitignore",
                     "CHANGELOG.md", "NOTICE.md"} if published_repo else set()

    if inventory:
        project_dirs.update(name for name in inventory.support if (skill_root / name).is_dir())
        project_files.update(name for name in inventory.support if (skill_root / name).is_file())
    if published_repo:
        project_files.add(".DS_Store")
        docs = skill_root / "docs"
        if docs.exists():
            try:
                check_docs(docs)
                project_dirs.add("docs")
            except (ValueError, OSError) as exc:
                rep.error(str(exc))
        local = local_artifacts(skill_root)
        if local:
            rep.facts["ignored_worktree_artifacts"] = sorted(local)
            project_dirs.update(name for name in local if (skill_root / name).is_dir())
            project_files.update(name for name in local if (skill_root / name).is_file())

    for child in sorted(skill_root.iterdir()):
        if published_repo and child.is_symlink():
            rep.error(f"unexpected top-level symlink {child.name}")
            continue
        if child.name in project_dirs:
            continue
        if child.is_dir() and child.name != REFERENCES_DIR:
            rep.error(f"{child.name}/ — the only subdirectory the generated skill may have is "
                      f"{REFERENCES_DIR}/ (no chapters/, no per-book folders)")

    root_files = sorted(p for p in skill_root.iterdir() if p.is_file())
    for f in root_files:
        if ALLOWED_SKILL_FILES.match(f.name) or f.name in project_files:
            continue
        if REFERENCE_NAME.match(f.name):
            rep.error(f"{f.name} sits at the skill root — reference files belong in "
                      f"{REFERENCES_DIR}/ (`mkdir -p {REFERENCES_DIR} && "
                      f"git mv {f.name} {REFERENCES_DIR}/`), and the router link "
                      f"needs the same prefix")
        else:
            rep.warn(f"{f.name} — unexpected file at the skill root; the contract is "
                     f"SKILL.md plus a {REFERENCES_DIR}/ directory")

    if not (skill_root / "SKILL.md").is_file():
        rep.error("SKILL.md is missing — the library has no master router")

    if not refs_dir.is_dir():
        rep.error(f"{REFERENCES_DIR}/ is missing — reference files live there, "
                  f"beside SKILL.md inside the nested skill root")
        return []

    collections = {name.split("/")[0] for name in inventory.tables} if inventory else set()
    for child in sorted(refs_dir.iterdir()):
        if child.is_dir() and child.name not in collections:
            rep.error(f"{REFERENCES_DIR}/{child.name}/ — {REFERENCES_DIR}/ holds one flat "
                      f"reference file per book; no per-book folders")

    if inventory:
        return [refs_dir / name for name in sorted(inventory.sources)]
    ref_files = sorted(p for p in refs_dir.iterdir() if p.is_file()
                       and not (published_repo and p.name == ".DS_Store"))
    for f in ref_files:
        if published_repo and f.is_symlink():
            rep.error(f"{f.name} needs an explicit compatibility alias in {INVENTORY}")
            continue
        if not ALLOWED_REFERENCE_FILES.match(f.name):
            rep.warn(f"{REFERENCES_DIR}/{f.name} — unexpected file; the contract is "
                     f"reference-<slug>.md, and optionally topic-index.md")

    refs = sorted(p for p in ref_files if REFERENCE_NAME.match(p.name)
                  and not (published_repo and p.is_symlink()))
    if not refs:
        rep.error(f"no {REFERENCES_DIR}/reference-*.md files — a library needs at least one book")

    for r in refs:
        slug = r.stem[len("reference-"):]
        if not SLUG.match(slug):
            rep.error(f"{r.name} — slug '{slug}' must be lowercase letters, digits and hyphens")

    return refs


def check_master_frontmatter(master_text: str, rep: Report, expected_name: str) -> None:
    m = FRONTMATTER.match(master_text)
    if not m:
        rep.error("SKILL.md must open with a YAML frontmatter block delimited by ---")
        return
    fm = m.group(1)

    name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    if not name:
        rep.error("SKILL.md frontmatter is missing `name:`")
    else:
        slug = name.group(1).strip().strip("\"'")
        if not SLUG.match(slug):
            rep.error(f"`name: {slug}` must be lowercase letters, digits and hyphens only")
        if any(w in slug for w in RESERVED_SLUG_WORDS):
            rep.error(f"`name: {slug}` must not contain {' or '.join(RESERVED_SLUG_WORDS)}")
        if slug != expected_name:
            rep.error(f"`name: {slug}` must match its skill directory name `{expected_name}`")

    desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE | re.DOTALL)
    if not desc:
        rep.error("SKILL.md frontmatter is missing `description:`")
    elif len(desc.group(1).strip()) < 40:
        rep.error("`description:` is too short to trigger reliably")


def check_master_budget(master_text: str, n_books: int, index_entries: int, rep: Report) -> None:
    body_text = strip_frontmatter(master_text)
    body = estimate_tokens(body_text)
    n_caps = count_core_sections(body_text)
    budget = master_budget(n_books, n_caps, index_entries)
    rep.facts["master_body_tokens"] = body
    rep.facts["master_budget"] = budget
    rep.facts["master_capabilities"] = n_caps

    rep.facts["master_guideline"] = MASTER_GUIDELINE
    rep.facts["budget_kind"] = "advisory"
    if body > MASTER_GUIDELINE:
        rep.warn(f"SKILL.md body is ~{body:,} tokens, above the historical {MASTER_GUIDELINE:,} "
                 "guideline. Review source-based allocation, overlap and loading cost; "
                 "this is not a length failure.")
    if body > round(budget * (1 + TOLERANCE)):
        rep.warn(f"SKILL.md body is ~{body:,} tokens, above its ~{budget:,} planning estimate "
                 f"(300 + 75x{n_books} + 350x{n_caps} + 900 + index) by more than the "
                 f"{TOLERANCE:.0%} comparison band. Necessary supported content may exceed it.")


def check_router(master_text: str, lib: Path, refs: list[Path], rep: Report,
                 inventory: Inventory | None = None) -> None:
    sections = sections_of(master_text)
    found = find_section(sections, "loading depth")
    if found:
        # Check the architectural minimum, not heading wording or prose quality.
        body = strip_frontmatter(master_text)
        boundary = next(m for m in SECTION.finditer(body)
                        if "loading depth" in m.group(1).lower())
        core = re.sub(r"<!--.*?-->|^#+[^\n]*$|^\s*---\s*$", "",
                      body[:boundary.start()], flags=re.S | re.M).strip()
        if not core:
            rep.error("SKILL.md has no expert core before Loading depth — "
                      "the loading table must follow the expert's reasoning stance")
    else:
        found = find_section(sections, "which book")
        if found:
            rep.warn("SKILL.md uses the legacy book-router format; new builds should put "
                     "the expert core first and task triggers in Loading depth")
    if not found:
        rep.error("SKILL.md has no Loading depth section (or legacy 'Which book for which job') "
                  "— reference files need an explicit loading entry point")
        return
    _, router = found

    linked: set[str] = set()
    routes = {r.relative_to(lib).as_posix() for r in refs}
    routes.add("references/topic-index.md")
    if inventory and "WORKFLOW.md" in inventory.support:
        routes.add("WORKFLOW.md")
    for _label, target in MD_LINK.findall(router):
        if target.startswith(("http://", "https://", "#", "mailto:")):
            continue
        if any(c in target for c in "<>{}"):  # unfilled template placeholder
            rep.error(f"router table contains an unfilled placeholder link: ({target})")
            continue
        clean = target.split("#")[0]
        linked.add(clean)
        try:
            destination = (lib / clean).resolve()
        except (OSError, RuntimeError):
            rep.error(f"router links to an invalid path: {clean}")
            continue
        if Path(clean).is_absolute() or not destination.is_relative_to(lib.resolve()):
            rep.error(f"router link must stay inside the skill: {clean}")
        elif not destination.is_file():
            hint = ""
            if (lib / REFERENCES_DIR / clean).exists():
                hint = f" — did you mean {REFERENCES_DIR}/{clean}?"
            rep.error(f"router links to {clean}, which does not exist{hint}")
        elif Path(clean).parts[:1] in {("docs",), (".work",), ("outputs",), ("fidelity-ledger",)}:
            rep.error(f"router must keep maintenance material out of runtime: {clean}")
        elif inventory and clean not in routes:
            parts = Path(clean).parts
            if not (parts[:1] == ("examples",) and "examples" in inventory.support
                    and ".." not in parts and destination.suffix == ".md"):
                rep.error(f"router must use a canonical source, guide or table: {clean}")

    for r in refs:
        rel = r.relative_to(lib).as_posix()
        if rel not in linked:
            rep.error(f"{rel} is not linked from the router table — it is unreachable")


def check_topic_index(master_text: str, lib: Path, refs: list[Path], rep: Report) -> int:
    """Returns the topic index's token count (0 if absent)."""
    spilled = lib / REFERENCES_DIR / "topic-index.md"
    sections = sections_of(master_text)
    found = find_section(sections, "topic index")

    if spilled.is_symlink() or (spilled.exists() and not spilled.is_file()):
        rep.error("topic-index.md must be a regular file")
        return 0
    if spilled.exists():
        index_text = spilled.read_text(encoding="utf-8")
        if found and len(INDEX_ENTRY.findall(found[1])) > 1:
            rep.error("topic-index.md exists, but SKILL.md still carries a populated "
                      "Topic Index. The spill valve replaces it with a one-line pointer.")
        if "topic-index.md" not in master_text:
            rep.error("topic-index.md exists but SKILL.md never points at it — it is unreachable")
        tokens = 0  # spilled: loaded on demand, so it no longer taxes the master
    elif found:
        index_text = found[1]
        tokens = estimate_tokens(index_text)
    else:
        return 0

    entries = INDEX_ENTRY.findall(index_text)
    rep.facts["topic_index_entries"] = len(entries)

    known = {r.stem.removeprefix("reference-") for r in refs}
    for term, targets in entries:
        slugs = [s.strip().strip("`*_[]()") for s in targets.split(",") if s.strip()]
        slugs = [s.split("/")[-1] for s in slugs]  # tolerate a references/ prefix
        slugs = [s[len("reference-"):] if s.startswith("reference-") else s for s in slugs]
        slugs = [s[:-3] if s.endswith(".md") else s for s in slugs]
        label = term.strip().strip("*` ")
        if len(slugs) < TOPIC_INDEX_MIN_BOOKS:
            rep.error(f"topic index entry '{label}' lists {len(slugs)} book(s); the index is "
                      f"for cross-book routing, so entries must span >={TOPIC_INDEX_MIN_BOOKS} books")
        for s in slugs:
            if s and s not in known:
                rep.warn(f"topic index entry '{label}' points at unknown book '{s}'")

    if len(entries) > TOPIC_INDEX_GUIDELINE_ENTRIES:
        rep.warn(f"topic index has {len(entries)} entries, above the ~{TOPIC_INDEX_GUIDELINE_ENTRIES} "
                 "entry guideline; review navigation usefulness")
    if tokens > MASTER_INDEX_ALLOWANCE:
        rep.warn(f"topic index is ~{tokens:,} tokens, above the ~{MASTER_INDEX_ALLOWANCE} "
                 "token guideline; consider a separate index if it improves loading")

    return tokens


def check_reference(path: Path, master_depth: str, rep: Report) -> None:
    text = path.read_text(encoding="utf-8")
    depth = declared_depth(text, master_depth)
    book_type = detect_book_type(text)
    guideline = reference_guideline(depth, book_type)
    tokens = estimate_tokens(text)
    declared = SECTIONS_DECLARED.search(text)
    sections = int(declared.group(1)) if declared else None
    budget = reference_budget(sections, depth, book_type) if sections else None
    rep.facts.setdefault("references", {})[path.name] = {
        "tokens": tokens, "guideline": guideline, "cap": guideline,  # legacy key, advisory
        "budget_kind": "advisory", "depth": depth, "type": book_type,
        "sections": sections, "budget": budget,
    }

    if tokens > guideline:
        rep.warn(f"{path.name} is ~{tokens:,} tokens, above the historical {guideline:,} "
                 f"guideline for {book_type}/{depth}. Review source-supported scope, repetition "
                 "and loading cost; necessary content is not rejected for length.")
    if budget is None:
        rep.warn(f"{path.name} has no `**Sections**: N` in its header line, so its chapter-based "
                 f"estimate cannot be computed; the {guideline:,} guideline remains advisory")
    elif tokens > round(budget * (1 + TOLERANCE)):
        rep.warn(f"{path.name} is ~{tokens:,} tokens against a planning estimate of {budget:,} "
                 f"for {sections} sections ({book_type}/{depth}), above the {TOLERANCE:.0%} "
                 "comparison band. Review the source-based allocation without trimming necessary evidence.")

    if not re.match(r"^#\s+\S", text, re.MULTILINE):
        rep.error(f"{path.name} has no `# <Title>` heading")

    titles = list(sections_of(text))
    for required in REQUIRED_REFERENCE_SECTIONS:
        if not any(required.lower() in t.lower() for t in titles):
            rep.error(f"{path.name} is missing the `## {required}` section")

    if not any("decision rules" in t.lower() for t in titles):
        rep.warn(f"{path.name} has no `## Decision Rules & Judgment` — expected unless "
                 f"the library was built in strict mode")

    worked = [t for t in titles if "worked example" in t.lower()]
    if depth == "reference" and worked:
        rep.error(f"{path.name} declares DEPTH=reference but contains a Worked Example")
    if len(worked) > 1:
        rep.error(f"{path.name} has {len(worked)} Worked Example sections; the budget allows "
                  f"one for the whole book, not one per chapter")
    if depth == "study" and not worked:
        rep.warn(f"{path.name} declares DEPTH=study but has no Worked Example — the single "
                 f"biggest reason a study-depth file earns its budget")


def validate(project: Path, *, layout: str = "nested") -> Report:
    rep = Report()
    if layout not in {"nested", "published-repo"}:
        rep.error(f"unknown layout: {layout}")
        return rep
    if not project.is_dir():
        rep.error(f"{project} is not a directory")
        return rep

    skill_root = find_skill_root(project, rep)
    if skill_root is None:
        return rep

    expected_name = skill_root.name
    published_repo = layout == "published-repo"
    inventory = None
    if published_repo:
        if (not skill_root.is_symlink() or skill_root.resolve() != project.resolve()
                or skill_root.readlink() != Path("../..")):
            rep.error("published-repo requires .agents/skills/<name> to be a symlink "
                      "resolving to the project root via ../..")
            return rep
        required = ("SKILL.md", "references", "README.md", "AGENTS.md", "LICENSE",
                    ".gitignore", ".agents", ".agents/skills", "fidelity-ledger")
        if any((project / entry).is_symlink() for entry in required):
            rep.error("published canonical files and directories must not be symlinks")
            return rep
        rep.facts["discovery_entry"] = skill_root.relative_to(project).as_posix()
        rep.facts["skill_root"] = "."
        rep.facts["layout"] = layout
        skill_root = project
        for filename in ("AGENTS.md", "README.md", "LICENSE", ".gitignore"):
            path = project / filename
            if not path.is_file() or not path.read_text(encoding="utf-8").strip():
                rep.error(f"published-repo requires a nonempty {filename}")
        check_published_license(project / "LICENSE", rep)
        ledger = project / "fidelity-ledger"
        if (ledger.is_symlink() or not ledger.is_dir()
                or not any(p.is_file() and not p.is_symlink()
                           and p.name not in {".DS_Store", "published-layout.json"}
                           and p.stat().st_size for p in ledger.iterdir())):
            rep.error("published-repo requires source and validation records in fidelity-ledger/")
        try:
            inventory = load_inventory(project)
        except (ValueError, OSError) as exc:
            rep.error(f"{INVENTORY}: {exc}")
            return rep

    refs = check_layout(skill_root, rep, published_repo=published_repo, inventory=inventory)
    master = skill_root / "SKILL.md"
    if not master.is_file():
        return rep

    master_text = master.read_text(encoding="utf-8")
    check_master_frontmatter(master_text, rep, expected_name)
    guides = []
    tables = []
    if inventory:
        guides = [project / REFERENCES_DIR / name for name in inventory.guides]
        rep.facts["guides"] = {p.name: estimate_tokens(p.read_text(encoding="utf-8"))
                               for p in guides}
        tables = [project / REFERENCES_DIR / name for name in inventory.tables]
        rep.facts["tables"] = {name: estimate_tokens(path.read_text(encoding="utf-8"))
                               for name, path in zip(inventory.tables, tables)}
        rep.facts["aliases"] = inventory.aliases
        rep.facts["support"] = list(inventory.support)
    check_router(master_text, skill_root, refs + guides + tables, rep, inventory)
    check_topic_index(master_text, skill_root, refs, rep)
    check_master_budget(master_text, len(refs), rep.facts.get("topic_index_entries", 0), rep)

    master_depth = declared_depth(master_text, "study")
    for r in refs:
        check_reference(r, master_depth, rep)

    rep.facts["books"] = len(refs)
    return rep


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validate a generated books-to-skill-refs library.")
    ap.add_argument("library", type=Path, help="path to the generated project directory "
                                               "containing .agents/skills/<name>/")
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--layout", choices=("nested", "published-repo"), default="nested",
                    help="published-repo validates canonical root content and a discovery symlink")
    args = ap.parse_args(argv)

    rep = validate(args.library, layout=args.layout)

    if args.as_json:
        print(json.dumps({"errors": rep.errors, "warnings": rep.warnings, "facts": rep.facts},
                         indent=2, ensure_ascii=False))
    else:
        refs = rep.facts.get("references", {})
        if refs:
            width = max(len(n) for n in refs)
            print(f"Library project: {args.library}  ({rep.facts.get('books', 0)} book(s))")
            print(f"Skill root: {rep.facts.get('skill_root', 'not found')}")
            for name, f in sorted(refs.items()):
                mark = "!" if f["tokens"] > f["guideline"] else " "
                print(f"  {mark} {name:<{width}}  {f['tokens']:>7,} tok; guideline {f['guideline']:>6,} (advisory)"
                      f"  [{f['type']}/{f['depth']}]")
            if "master_body_tokens" in rep.facts:
                print(f"    {'SKILL.md (always loaded)':<{width}}  "
                      f"{rep.facts['master_body_tokens']:>7,} / {rep.facts['master_budget']:>6,} tok")
            print()
        for w in rep.warnings:
            print(f"! {w}")
        for e in rep.errors:
            print(f"x {e}")
        if not rep.errors and not rep.warnings:
            print("ok — library satisfies the SKILL.md contract")
        elif not rep.errors:
            print(f"\nok with {len(rep.warnings)} warning(s)")
        else:
            print(f"\nfailed: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s)")

    return 1 if rep.errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
