#!/usr/bin/env python3
"""Report advisory Step 7 reference and Step 8 core size estimates.

The historical chapter/depth/type formula and 50-section comparison values are
planning conventions, not content limits. Final allocation depends on the read
source's arguments, necessary cases and conditions. Formula saturation, a long
core or an index exceeding its usual allowance cannot reject a library.

    scaffold = 2250 (study) | 1700 (reference)
    body     = (1050 + 1500*sqrt(n_sections)) * depth_factor * type_factor
    estimate = scaffold + body
    guideline = estimate(n_sections=50), rounded up to 500

`n_sections` is the source's own top-level structure, not the generated blocks.
The calibration used five study/text references from one library; the other
multipliers remain provisional. Record explicit units and actual sizes, and
review source coverage separately from these arithmetic comparisons.

Usage:
    python3 tools/reference_budget.py --sections 22 --depth study --type text
    python3 tools/reference_budget.py --master --books 5 --capabilities 4
    python3 tools/reference_budget.py path/to/<library-project>/

Exit codes: 0 for measurements, including size advisories; 1 for missing library
inputs; argparse uses 2 for invalid CLI arguments. --strict is retained for CLI
compatibility and does not promote size advisories to errors.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from count_tokens import estimate_tokens, strip_frontmatter  # noqa: E402
from published_layout import INVENTORY, load_inventory  # noqa: E402

# --- Step 7: per-reference-file -------------------------------------------

SCAFFOLD = {"study": 2_250, "reference": 1_700}   # reference drops the Worked Example (~510)
BODY_BASE = 1_050
BODY_PER_SQRT_SECTION = 1_500
DEPTH_FACTOR = {"study": 1.00, "reference": 0.55}
TYPE_FACTOR = {"text": 1.00, "technical": 1.45}
GUIDELINE_AT_SECTIONS = 50   # historical comparison point, not a source-size limit
CAP_AT_SECTIONS = GUIDELINE_AT_SECTIONS  # legacy alias; no hard cap
TOLERANCE = 0.10              # advisory comparison band around the estimate

# --- Step 8: master --------------------------------------------------------

MASTER_BASE = 300             # frontmatter + Scope & limits
MASTER_PER_BOOK = 75          # one router row per book (measured 76)
MASTER_PER_CAPABILITY = 350   # one Capability block each (measured 347)
MASTER_PROTOCOL = 900         # Voice + opening protocol + Standing rules (measured 912)
MASTER_PER_INDEX_ENTRY = 25   # cross-book topic index (measured 23)
MASTER_INDEX_ALLOWANCE = 600
MASTER_GUIDELINE = 4_500
MASTER_HARD_STOP = MASTER_GUIDELINE  # legacy alias; never an exit-status threshold

DEPTHS = tuple(SCAFFOLD)
TYPES = tuple(TYPE_FACTOR)


def reference_budget(n_sections: int, depth: str = "study", book_type: str = "text") -> int:
    """Historical planning estimate for one reference file, in estimated tokens."""
    if depth not in DEPTH_FACTOR:
        raise ValueError("depth must be one of %s" % (DEPTHS,))
    if book_type not in TYPE_FACTOR:
        raise ValueError("type must be one of %s" % (TYPES,))
    if n_sections < 1:
        raise ValueError("n_sections must be >= 1")
    body = (BODY_BASE + BODY_PER_SQRT_SECTION * math.sqrt(n_sections))
    body *= DEPTH_FACTOR[depth] * TYPE_FACTOR[book_type]
    return round(SCAFFOLD[depth] + body)


def reference_guideline(depth: str = "study", book_type: str = "text") -> int:
    """Historical 50-section comparison value, not a maximum file size."""
    raw = reference_budget(GUIDELINE_AT_SECTIONS, depth, book_type)
    return int(math.ceil(raw / 500.0) * 500)


def reference_cap(depth: str = "study", book_type: str = "text") -> int:
    """Compatibility alias for reference_guideline; it does not impose a cap."""
    return reference_guideline(depth, book_type)


def master_budget(n_books: int, n_capabilities: int = 0, index_entries: int = 0) -> int:
    """Historical planning estimate for the core body, not an allowed maximum.

    The index term saturates only inside this diagnostic formula; it does not
    limit the actual index.
    """
    index = min(MASTER_PER_INDEX_ENTRY * max(index_entries, 0), MASTER_INDEX_ALLOWANCE)
    return (MASTER_BASE
            + MASTER_PER_BOOK * max(n_books, 0)
            + MASTER_PER_CAPABILITY * max(n_capabilities, 0)
            + MASTER_PROTOCOL
            + index)


# --- library measurement ---------------------------------------------------

SECTIONS_RE = re.compile(r"\*\*Sections\*\*:\s*~?([0-9]+)")
DEPTH_RE = re.compile(r"\*\*Depth\*\*:\s*(study|reference)", re.I)
CAPABILITY_RE = re.compile(r"^##\s+Capability\b", re.M)


def keyed_heading(legacy_prefix: str, key: str) -> str:
    """Match an English heading or its localized label with a trailing structural key."""
    return (rf"^##[ \t]+(?:{re.escape(legacy_prefix)}\b[^\n]*|"
            rf"[^\n]*<!--[ \t]*{re.escape(key)}[ \t]*-->[ \t]*)$")


LOADING_DEPTH_RE = re.compile(keyed_heading("Loading depth", "Loading depth"), re.M | re.I)
TOPIC_INDEX_RE = re.compile(keyed_heading("Cross-book", "Cross-book Topic Index"), re.M | re.I)
CORE_SECTION_RE = re.compile(r"^##[ \t]+[^\n]+\n(.*?)(?=^##[ \t]+|\Z)", re.M | re.S)
INDEX_ENTRY_RE = re.compile(r"^\s*[-|]\s*\*\*(.+?)\*\*", re.M)
FRAMEWORKS_RE = re.compile(keyed_heading("Frameworks", "Frameworks & Structure")
                          + r".*?(?=^##[ \t]|\Z)", re.M | re.S | re.I)
# Shared with validate_library.py so both tools select the same comparison row.
FENCED_CODE = re.compile(r"^```", re.M)
PIPE_TABLE_ROW = re.compile(r"^\s*\|.*\|.*\|", re.M)


def count_core_sections(body: str) -> int:
    """Budget prose core sections, retaining the legacy Capability convention.

    The loading boundary makes natural or localized core headings possible;
    host notes and optional indexes must not inflate the core allowance.
    """
    loading = LOADING_DEPTH_RE.search(body)
    if loading is None:
        return len(CAPABILITY_RE.findall(body))
    core = body[:loading.start()]
    return sum(bool(re.sub(r"<!--.*?-->|^\s*---\s*$", "", section,
                           flags=re.S | re.M).strip())
               for section in CORE_SECTION_RE.findall(core))


def detect_type(text: str) -> str:
    """Honor the header type, falling back to structural signals.

    A small decision table alone does not change a prose source's classification.
    This heuristic chooses a comparison estimate, not a content limit.
    """
    header = text.partition("\n## ")[0]
    declared = re.search(r"\*\*Type\*\*:\s*(technical|text)\b", header, re.I)
    if declared:
        return declared.group(1).lower()
    if len(FENCED_CODE.findall(text)) >= 2 or len(PIPE_TABLE_ROW.findall(text)) >= 12:
        return "technical"
    return "text"


def find_skill_root(project: Path) -> Path | None:
    """Resolve the one skill under a generated project's .agents/skills/."""
    skills_home = project / ".agents" / "skills"
    if not skills_home.is_dir():
        return None
    candidates = sorted(
        child for child in skills_home.iterdir()
        if child.is_dir() and (child / "SKILL.md").is_file()
    )
    return candidates[0] if len(candidates) == 1 else None


def measure_library(project: Path):
    """Return (rows, master_row). Rows are dicts; nothing is printed here."""
    root = find_skill_root(project)
    if root is None:
        return [], None
    if (project / INVENTORY).exists() and not root.is_symlink():
        raise ValueError("published inventory needs a root discovery alias")
    if root.is_symlink() and (root.readlink() != Path("../..")
                              or root.resolve() != project.resolve()):
        raise ValueError("invalid published discovery alias")
    inventory = load_inventory(project) if root.is_symlink() else None
    if inventory:
        refs = [root / "references" / name for name in sorted(inventory.sources)]
    else:
        refs = sorted((root / "references").glob("reference-*.md"))
    master_path = root / "SKILL.md"
    master_text = master_path.read_text(encoding="utf-8") if master_path.is_file() else ""
    master_depth = DEPTH_RE.search(master_text)
    fallback = master_depth.group(1).lower() if master_depth else "study"
    rows = []
    for path in refs:
        text = path.read_text(encoding="utf-8")
        m = SECTIONS_RE.search(text)
        d = DEPTH_RE.search(text)
        depth = d.group(1).lower() if d else fallback
        btype = detect_type(text)
        tokens = estimate_tokens(text)
        sections = int(m.group(1)) if m else None
        budget = reference_budget(sections, depth, btype) if sections else None
        guideline = reference_guideline(depth, btype)
        fw = FRAMEWORKS_RE.search(text)
        rows.append({
            "name": path.name, "sections": sections, "depth": depth, "type": btype,
            "tokens": tokens, "budget": budget, "guideline": guideline,
            "budget_kind": "advisory", "cap": guideline,  # legacy measurement key
            "frameworks_tokens": estimate_tokens(fw.group(0)) if fw else 0,
        })

    master = None
    if master_path.is_file():
        body = strip_frontmatter(master_text)
        n_cap = count_core_sections(body)
        idx_part = TOPIC_INDEX_RE.split(body, maxsplit=1)
        entries = len(INDEX_ENTRY_RE.findall(idx_part[1])) if len(idx_part) > 1 else 0
        master = {
            "tokens": estimate_tokens(body), "books": len(refs),
            "capabilities": n_cap, "index_entries": entries,
            "budget": master_budget(len(refs), n_cap, entries),
            "guideline": MASTER_GUIDELINE, "budget_kind": "advisory",
            "hard_stop": MASTER_GUIDELINE,  # legacy measurement key, not enforced
        }
    return rows, master


def _report(project: Path, strict: bool) -> int:
    try:
        rows, master = measure_library(project)
    except (ValueError, OSError) as exc:
        print(f"cannot measure library, check input files and {INVENTORY}: {exc}", file=sys.stderr)
        return 1
    if not rows:
        print("no .agents/skills/<name>/references/reference-*.md found under %s" % project,
              file=sys.stderr)
        return 1

    advisories = []
    width = max(len(r["name"]) for r in rows)
    print("Size estimates and guidelines are advisory; verify source-based allocation separately.")
    if strict:
        print("--strict is a compatibility flag; size advisories do not change the exit status.")
    print("%-*s %5s %-9s %-9s %8s %8s %9s %7s"
          % (width, "reference file", "sec", "depth", "type", "tokens", "estimate", "guideline", "delta"))
    for r in rows:
        delta = None if r["budget"] is None else (r["tokens"] - r["budget"]) / r["budget"]
        print("%-*s %5s %-9s %-9s %8d %8s %9d %7s"
              % (width, r["name"], r["sections"] or "?", r["depth"], r["type"],
                 r["tokens"], r["budget"] if r["budget"] is not None else "n/a",
                 r["guideline"], "n/a" if delta is None else "%+6.1f%%" % (delta * 100)))
        if r["tokens"] > r["guideline"]:
            advisories.append("%s: ~%d tok exceeds the historical %d-token guideline for %s/%s. "
                              "Review source-supported scope, repetition and loading cost; no automatic cut is required."
                              % (r["name"], r["tokens"], r["guideline"], r["type"], r["depth"]))
        if delta is None:
            advisories.append("%s: no '**Sections**: N' header, so no chapter-based estimate could be computed"
                              % r["name"])
        elif delta > TOLERANCE:
            advisories.append("%s: ~%d tok is %.0f%% above its %d-token planning estimate. "
                              "Retain necessary arguments, cases and conditions in the source-based allocation."
                              % (r["name"], r["tokens"], delta * 100, r["budget"]))
        elif delta < -TOLERANCE:
            advisories.append("%s: ~%d tok is %.0f%% below its %d-token planning estimate. "
                              "Do not pad; check that retained source content is represented."
                              % (r["name"], r["tokens"], -delta * 100, r["budget"]))

    if master:
        delta = (master["tokens"] - master["budget"]) / master["budget"]
        print("\n%-*s %5s %-9s %-9s %8d %8d %9d %+6.1f%%"
              % (width, "SKILL.md (core)", "", "N=%d" % master["books"],
                 "C=%d" % master["capabilities"], master["tokens"], master["budget"],
                 master["guideline"], delta * 100))
        if master["tokens"] > master["guideline"]:
            advisories.append("SKILL.md body ~%d tok exceeds the historical %d-token guideline. "
                              "Review overlap and routing while preserving supported judgments and reference links."
                              % (master["tokens"], master["guideline"]))
        if delta > TOLERANCE:
            advisories.append("SKILL.md body ~%d tok is %.0f%% above its %d-token planning estimate."
                              % (master["tokens"], delta * 100, master["budget"]))

    dense = [r for r in rows if r["frameworks_tokens"] and r["budget"]]
    if dense:
        print("\nDensity comparison — Frameworks & Structure share (historical band 72–77%):")
        for r in dense:
            share = r["frameworks_tokens"] / r["tokens"] * 100
            flag = "" if 65 <= share <= 85 else "   <- outside the historical band"
            print("  %-*s %5.1f%%%s" % (width, r["name"], share, flag))

    for note in advisories:
        print("\nADVISORY  %s" % note)
    print("\n%d file(s) measured — %d size advisories (no length-based failure)"
          % (len(rows) + (1 if master else 0), len(advisories)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Advisory Step 7 / Step 8 size estimates. Source-based allocation: SKILL.md.")
    ap.add_argument("library", nargs="?", help="path to a generated <library-name>/ to measure")
    ap.add_argument("--sections", type=int, help="compute one reference-file budget")
    ap.add_argument("--depth", choices=DEPTHS, default="study")
    ap.add_argument("--type", dest="book_type", choices=TYPES, default="text")
    ap.add_argument("--master", action="store_true", help="compute the master budget")
    ap.add_argument("--books", type=int, default=0)
    ap.add_argument("--capabilities", type=int, default=0)
    ap.add_argument("--index-entries", type=int, default=0)
    ap.add_argument("--strict", action="store_true",
                    help="compatibility flag; length advisories remain non-failing")
    ap.add_argument("--table", action="store_true", help="print historical guideline values and exit")
    args = ap.parse_args()

    if args.table:
        print("Historical guidelines in estimated tokens; not maximum lengths.")
        print("%-12s %10s %10s" % ("depth", "text", "technical"))
        for d in DEPTHS:
            print("%-12s %10d %10d" % (d, reference_guideline(d, "text"), reference_guideline(d, "technical")))
        return 0

    if args.sections is not None:
        if args.sections < 1:
            ap.error("--sections must be >= 1")
        b = reference_budget(args.sections, args.depth, args.book_type)
        c = reference_guideline(args.depth, args.book_type)
        print("%d sections · %s · %s" % (args.sections, args.depth, args.book_type))
        print("  estimate %d tok  (comparison band %d–%d)  ·  guideline %d (advisory)"
              % (b, round(b * (1 - TOLERANCE)), round(b * (1 + TOLERANCE)), c))
        return 0

    if args.master:
        b = master_budget(args.books, args.capabilities, args.index_entries)
        print("N=%d books · C=%d capabilities · %d index entries"
              % (args.books, args.capabilities, args.index_entries))
        print("  estimate %d tok  ·  guideline %d (advisory)" % (b, MASTER_GUIDELINE))
        return 0

    if args.library:
        return _report(Path(args.library), args.strict)

    ap.error("give a library path, or --sections N, or --master, or --table")
    return 2


if __name__ == "__main__":
    sys.exit(main())
