"""Read an explicit inventory for an existing published expert.

Nothing is inferred from the checkout's name. Only the published profile may
opt in. A declaration adds obligations to check every file and link listed.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import subprocess

INVENTORY = "fidelity-ledger/published-layout.json"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.md")
# Support is project infrastructure. It may never substitute for a source.
PROJECT_DIRS = {"demos", "evals", "examples", "maintenance", "schemas",
                "scripts", "tests", "tools"}
PROJECT_FILES = {"BUILD.md", "WORKFLOW.md", "intent.md", "plan.md", "spec.md",
                 "requirements-demo.txt"}


@dataclass(frozen=True)
class Inventory:
    sources: tuple[str, ...]
    guides: tuple[str, ...]
    aliases: dict[str, str]
    support: tuple[str, ...]
    tables: tuple[str, ...] = ()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate inventory key {key!r}")
        result[key] = value
    return result


def read_inventory(root: Path) -> Inventory | None:
    """Validate names before joining untrusted declarations to any path."""
    path = root / INVENTORY
    if path.is_symlink() or path.parent.is_symlink():
        raise ValueError("inventory and ledger must be local, regular paths")
    if path.exists() and not path.is_file():
        raise ValueError("expected an inventory file")
    if not path.exists():
        return None
    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    keys = {"version", "sources", "guides", "support", "aliases", "tables"}
    if (not isinstance(doc, dict) or set(doc) - keys or
            type(doc.get("version")) is not int or doc["version"] != 1):
        raise ValueError("expected version 1 with sources and optional guides, tables, aliases and support")
    for role in ("sources", "guides", "support", "tables"):
        names = doc.get(role, [])
        if (not isinstance(names, list) or any(not isinstance(n, str) for n in names)
                or len(names) != len(set(names))):
            raise ValueError(f"{role} must be an array of unique strings")
    sources = tuple(doc.get("sources", []))
    guides = tuple(doc.get("guides", []))
    aliases = doc.get("aliases", {})
    support = tuple(doc.get("support", []))
    if not sources or not isinstance(aliases, dict):
        raise ValueError("expected at least one source and an alias mapping")
    if set(support) - PROJECT_DIRS - PROJECT_FILES:
        raise ValueError("unsupported infrastructure name in support")
    names = sources + guides + tuple(aliases)
    if len(names) != len(set(names)):
        raise ValueError("use exactly one role per reference")
    for name in names:
        if not NAME.fullmatch(name) or name == "topic-index.md":
            raise ValueError(f"expected flat Markdown names, got {name!r}")
        if name.startswith("reference-") and name not in sources:
            raise ValueError(f"{name} must be a source")
    if len({n.removeprefix("reference-") for n in sources}) != len(sources):
        raise ValueError("source names must have distinct topic slugs")
    targets = set(sources + guides)
    if "WORKFLOW.md" in support:
        targets.add("../WORKFLOW.md")
    for name, target in aliases.items():
        if not isinstance(target, str) or target not in targets:
            raise ValueError(f"invalid canonical target for {name}")
    tables = tuple(doc.get("tables", []))
    for table in tables:
        folder, _, name = table.partition("/")
        if (not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", folder)
                or not NAME.fullmatch(name) or folder in {"chapters", "references"}
                or folder.startswith("reference-") or name.startswith("reference-")
                or name == "topic-index.md"):
            raise ValueError(f"invalid table path {table!r}")
    return Inventory(sources, guides, aliases, support, tables)


def check_tables(refs: Path, tables: tuple[str, ...]) -> set[str]:
    """Require a single declared collection level and real tabular data."""
    folders = {name.split("/")[0] for name in tables}
    for folder in sorted(folders):
        sub = refs / folder
        if sub.is_symlink() or not sub.is_dir():
            raise ValueError(f"{folder} must be a local directory")
        expected = {key for key in tables if key.startswith(folder + "/")}
        if {p.relative_to(refs).as_posix() for p in sub.iterdir()} != expected:
            raise ValueError(f"table inventory mismatch in {folder}")
    for name in tables:
        path = refs / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"{name} must be a regular file")
        text = path.read_text(encoding="utf-8")
        if (not re.search(r"^# [^\S\n]*\S", text, re.M)
                or not re.search(r"^\|.+\|.+\|[ \t]*\n\|(?:[ \t]*:?-{3,}:?[ \t]*\|){2,}"
                                 r"[ \t]*\n\|.+\|.+\|", text, re.M)
                or re.search(r"\*\*Sections\*\*:|^## .*Frameworks & Structure", text, re.M | re.I)):
            raise ValueError(f"{name} needs a titled evidence table without book metadata")
    return folders


def inspect_inventory(root: Path, inv: Inventory) -> None:
    """Reject missing, misclassified, duplicate or redirected runtime files."""
    refs = root / "references"
    if refs.is_symlink() or not refs.is_dir():
        raise ValueError("expected a local references/ directory")
    for extra in ("topic-index.md", ".DS_Store"):
        path = refs / extra
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"{extra} must be a regular file")
    expected = set(inv.sources + inv.guides) | set(inv.aliases)
    expected.update(check_tables(refs, inv.tables))
    actual = {p.name for p in refs.iterdir()
              if p.name not in (".DS_Store", "topic-index.md")}
    if actual != expected:
        raise ValueError(f"reference inventory mismatch, missing {sorted(expected - actual)}, "
                         f"undeclared {sorted(actual - expected)}")
    for name in inv.sources + inv.guides:
        path = refs / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"{name} must be a regular file")
        if name in inv.guides:
            body = path.read_text(encoding="utf-8")
            if not re.search(r"\A# [^\S\n]*\S[^\n]*\n\s*\S", body):
                raise ValueError(f"{name} needs a guide title and content")
            if re.search(r"\*\*Sections\*\*:|^## .*Frameworks & Structure", body, re.M | re.I):
                raise ValueError(f"{name} has source metadata or structure in a guide")
    for name in inv.support:
        path = root / name
        if path.is_symlink():
            raise ValueError(f"{name} must not redirect outside the package")
        if name in PROJECT_DIRS:
            if not path.is_dir() or not any(
                    p.is_file() and p.name != ".DS_Store" for p in path.rglob("*")):
                raise ValueError(f"missing or empty project directory {name}")
            for child in path.rglob("*"):
                # A reconstruction test can produce a chaptered manuscript.
                # An embedded library remains invalid even inside a test result.
                sample = child.relative_to(root).parts[:2] == ("evals", "results")
                if (child.is_symlink() or child.name in {"SKILL.md", "references"}
                        or (child.name == "chapters" and not sample)
                        or (child.name.startswith("reference-") and child.suffix == ".md")):
                    raise ValueError(f"unexpected runtime file or link in {name}: {child.name}")
        elif not path.is_file() or not path.read_text(encoding="utf-8").strip():
            raise ValueError(f"missing or empty project file {name}")
    for name, target in inv.aliases.items():
        path = refs / name
        if not path.is_symlink() or path.readlink().as_posix() != target or not path.is_file():
            raise ValueError(f"expected {name} -> {target}")


def load_inventory(root: Path) -> Inventory | None:
    inventory = read_inventory(root)
    if inventory:
        inspect_inventory(root, inventory)
    return inventory


def check_docs(path: Path) -> None:
    """Allow static documentation only, with no parallel copy of the skill."""
    if path.is_symlink() or not path.is_dir():
        raise ValueError("docs must be a local directory")
    for child in path.rglob("*"):
        if (child.is_symlink() or child.name in {"SKILL.md", "chapters", "references"}
                or child.name.startswith("reference-") or (child.is_file()
                and child.suffix.lower() not in {".md", ".png", ".jpg", ".webp", ".svg"}
                and child.name != ".DS_Store")):
            raise ValueError(f"unexpected entry in static docs: {child.name}")


def local_artifacts(root: Path) -> set[str]:
    """Distinguish ignored scratch from deliverables in a working checkout.

    Only inspect literal ignores of conventional scratch paths or local JSON.
    A tracked descendant keeps the whole directory in scope. Never ignore
    any canonical or declared path, even if a project uses broad ignore rules.
    """
    ignore = root / ".gitignore"
    if (not (root / ".git").exists() or (root / ".git").is_symlink()
            or not ignore.is_file() or ignore.is_symlink()):
        return set()
    rules = set(ignore.read_text(encoding="utf-8").splitlines())
    candidates = []
    for child in root.iterdir():
        if child.is_symlink():
            continue
        if ((child.name in {".work", "outputs"} and child.is_dir()
             and child.name + "/" in rules)
                or (child.is_file() and child.suffix == ".json" and child.name in rules)):
            candidates.append(child.name)
    if not candidates:
        return set()
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "--literal-pathspecs", "-c", "core.fsmonitor=false",
             "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--", *candidates],
            cwd=root, capture_output=True, timeout=5, check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return set()
    visible = {p.split(b"/", 1)[0] for p in result.stdout.split(b"\0")}
    return {name for name in candidates if os.fsencode(name) not in visible}
