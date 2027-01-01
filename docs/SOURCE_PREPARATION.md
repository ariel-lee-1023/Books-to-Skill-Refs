# Source preparation

Follow these steps with [the main skill](../SKILL.md). Run relative commands from the tool root. For builds and additions, establish whose work the expert will do and for whom before interpreting the material.

## Step 1 — Validate input

Verify at least one supported file among `INPUT_PATHS`. Expand directories/globs to supported files
(`.pdf .epub .docx .txt .md .markdown .rst .adoc .html .htm .rtf .mobi .azw .azw3`). If none found, stop with a clear error.

Keep each work separately identifiable throughout extraction. A single judgment can draw on several works or on just one illuminating passage.

### 1a — When a source is a site or a repo, not a file

A source may arrive as a GitHub repository, a documentation site, or a list of chapter URLs. Downloading it is
the easy half. The half that matters: **`extract.py` emits one `SOURCE:` fence per file**, so handing it a
directory of 51 chapter pages produces 51 apparent works and breaks the reading record.

Consolidate each such source into **one file** first, in the order the project itself declares:

```bash
"$PYTHON_BIN" "$SKILL_DIR/tools/build_corpus.py" <source> --out corpus/<book-slug>.md --title "<Book Title>"
#   <source> = a local directory, or a git URL (cloned shallowly)
#   --urls-from FILE   instead: download the URLs listed in FILE, one per line
#   --dry-run          print the part order and write nothing — do this first
#   --show-unreached   list files on disk the declared order never mentions
```

Ordering is read from `_toc.yml` (Jupyter Book) or `index.rst` toctrees (Sphinx), and **Sphinx toctrees are
followed recursively** — they nest, and a flat read of the root reaches only the first level. Measured on a real
287-page book: flat 56 files (19%), recursive 265 (92%). Chapter order preserves the context of an argument, its objections and later replies.

**Always `--dry-run` first** and check the part list against the book's own table of contents. Then run once per
source and pass the resulting files to `extract.py` together, so each becomes exactly one fence.

Check the available extractors before estimating work or asking about missing inputs.

```bash
# Set SKILL_DIR to this skill's own folder (see the Step 2 discovery block).
PYTHON_BIN="${PYTHON_BIN:-python3}"; command -v "$PYTHON_BIN" >/dev/null 2>&1 || PYTHON_BIN="python"
"$PYTHON_BIN" "$SKILL_DIR/scripts/extract.py" --check
```

`--check` prints which format families this machine can handle. Text, HTML, DOCX, EPUB and RTF are always
available — they need only the standard library. PDF needs one of pymupdf / pdfplumber / pypdf, and MOBI/AZW need
calibre's `ebook-convert`; `--check` names the remedy for whichever is missing.

**Only the formats you are about to process matter.** If the batch has no PDFs, a missing PDF backend is
irrelevant — don't make the user install it. If a format you *do* need is unavailable, say so now, not
mid-generation.

---

## Step 1.5 — Identify content type

Identify the content of each source from its format, structure and the user's instructions.
Use `text` for ordinary prose. Use `technical` where layout, code, tables, diagrams, notation
or formulas carry meaning. The technical setting prefers a layout-aware PDF backend. It cannot
guarantee that diagrams, scores, tables or speaker labels survived. Check the original page
when the reasoning or manner of address depends on them. Record missing material.
Use separate work directories for batches requiring different modes.

---

## Step 2 — Extract text (first-party runtime)

`scripts/extract.py` accepts multiple inputs, combines them into one `full_text.txt` with a per-source fence, and
writes `metadata.json`. It ships in this skill — there is nothing to install alongside.

```bash
SKILL_DIR=""
for candidate in \
  "$HOME/.copilot/skills/books-to-skill-refs" \
  "$HOME/.agents/skills/books-to-skill-refs" \
  "$HOME/.claude/skills/books-to-skill-refs" \
  ".github/skills/books-to-skill-refs" \
  ".claude/skills/books-to-skill-refs" \
  ".agents/skills/books-to-skill-refs" \
  "$HOME/.config/agents/skills/books-to-skill-refs" \
  "$HOME/.config/amp/skills/books-to-skill-refs"
do
  [ -f "$candidate/scripts/extract.py" ] && { SKILL_DIR="$candidate"; break; }
done
[ -z "$SKILL_DIR" ] && { echo "Could not locate this skill's own scripts/extract.py" >&2; exit 1; }
TOOLS="$SKILL_DIR/tools"

PYTHON_BIN="${PYTHON_BIN:-python3}"; command -v "$PYTHON_BIN" >/dev/null 2>&1 || PYTHON_BIN="python"
# Set INPUT_PATHS as a shell array and BOOK_TYPE as text or technical.
WORK_DIR="$(mktemp -d)"
"$PYTHON_BIN" "$SKILL_DIR/scripts/extract.py" "${INPUT_PATHS[@]}" --mode "$BOOK_TYPE" --workdir "$WORK_DIR" --install-missing ask
FULL_TEXT_PATH="$WORK_DIR/full_text.txt"
```

This writes:
- `$WORK_DIR/full_text.txt` — all sources concatenated, each preceded by a fence:
  ```
  ================================================================================
  SOURCE: <filename> (Path: <path>)
  ================================================================================
  ```
- `$WORK_DIR/metadata.json` — `total_sources`, `mode`, `token_method`, a `sources[]` list, and a
  `failures[]` list. Each source entry has `filename, path, format, pages, words, chars, estimated_tokens,
  chapters_detected, has_toc, start_line, end_line`.

**This fence is how you slice per book.** `grep -n "^SOURCE: " full_text.txt` gives each book's start line; the
next fence (or EOF) is its end. This boundary isolates the work’s evidence regardless of where it will be used.

**`start_line` / `end_line` are already in the metadata** — they bound each book's body exactly, so use them
instead of re-deriving boundaries. A source document cannot forge a fence to escape its own span: the extractor
neutralises any `SOURCE:` line found *inside* a document (it becomes `[quoted] SOURCE: …`, so the tampering stays
visible), and tests assert that slicing still isolates the book.

**One bad file does not sink the run.** A corrupt or DRM-protected source lands in `failures[]` with a reason;
everything else still extracts. Report skipped files to the user rather than silently dropping them.

---

## Step 2.5 — Per-book cost estimate (before generating anything)

`metadata.json`'s `estimated_tokens` is usable directly. The runtime segments by **script density**, not by
whitespace, so it does not collapse on space-free scripts — `metadata.json` records this as
`"token_method": "script-density (bookrefs.tokens); not word-split"`.

**Why that field exists, and what to check if you ever swap the runtime:** a word-split estimate
(`len(text.split()) / 0.75`) counts space-delimited words, and Chinese, Japanese and Thai prose has none. A
1,080-character Chinese passage estimates as **1** token that way, against a realistic ~720 — the gate would show
`~0K` and collect the user's approval for a run costing orders of magnitude more. If `token_method` ever says
anything else, recount before quoting a number:

```bash
"$PYTHON_BIN" "$TOOLS/count_tokens.py" "$FULL_TEXT_PATH"                              # combined total
sed -n "${start},${end}p" "$FULL_TEXT_PATH" | "$PYTHON_BIN" "$TOOLS/count_tokens.py"  # one book, by its span
```

For a build show a provisional input and output range with the estimate for each work,
the counter and any material uncertainty. Budget each shared explanation once, plus the
core, indexes, additional depth and records. Reserve a positive reading allowance per work
for expenditure review, including works later excluded. Revise it after inspecting overlap.
Use verified rates only where they actually apply. Confirm unapproved costs or material
changes to scope before incurring them. Honor authorization already given. An analysis-only
request ends with the source report.

---

## Step 2.6 — Sliced reading

For full reads, start with [Reading windows](READING_WINDOWS.md). Freeze an unfiltered
file per work and a separate inventory before workers begin. The search and preview
commands below locate evidence. They never confirm a complete read.

Treat `full_text.txt` as a queryable corpus, never one big `Read`. **No size threshold applies here.** The
original's ">50k tokens" rule assumed one book per file; ours is N books concatenated, so a full read always
pulls in the N−1 books you are not currently writing about. A full `Read` of `full_text.txt` is wrong at every
size. This is the token-cost logic that justifies the whole approach — do not skip it.

```bash
grep -n "^SOURCE: " "$FULL_TEXT_PATH"                      # per-book boundaries — RUN ONCE, in Step 2
# Chapter offsets. The CJK alternative is not optional: extract.py detects 第N章/第N节/
# 第N讲 (and reports them in chapters_detected), so an ASCII-only probe here finds ZERO
# offsets on a Chinese book the extractor parsed correctly — Steps 3 and 7 then have no
# section boundaries to work with. Deliberately permissive: it also matches prose like
# "第一章的内容…", which is cheap to eyeball in a 60-line list, whereas a missed chapter
# is not. Sanity-check the offsets before slicing.
grep -n -E "^\s*(Chapter|CHAPTER)\s+[0-9]+|^\s*第\s*[0-9０-９〇零一二两三四五六七八九十百千]+\s*[章回卷节篇讲]" \
  "$FULL_TEXT_PATH" | head -60
sed -n '<start>,<end>p' "$FULL_TEXT_PATH"                  # pull only the slice you need
# Search within one selected work. A hit only locates the passage for reading.
sed -n "${start},${end}p" "$FULL_TEXT_PATH" | grep -ni -F "$term"
```

**Compute the `SOURCE:` fence boundaries once, in Step 2, and reuse them** in Steps 3 and 7. Do not re-grep the
whole file per section.

Review expenditure near **4× that work’s provisional contribution budget** (`output_budget`
in the reading ledger). The version 2 audit counts each confirmed block of the unfiltered
work once. The alert leaves the reading scope intact. New material can cross that
threshold without any rereading. Track confirmed bytes and complete lines in
`fidelity-ledger/reading-ledger.json`. Record repeated checks and their costs separately
in the coverage note. Plan bounded slices and reuse notes. Permit targeted rereading when a
claim, exception or disagreement remains unresolved, recording the question and resolution.
Stop when evidence resolves the question, or record the remaining limitation. Do not load the
whole corpus or reread a book merely to write another section. See
[the reading ledger and coverage audit](#allocate-reading-to-unresolved-evidence) for the record format.

**Clean a copy for navigation or selective inspection only.** Use a separate output path.
The preview tool refuses to write over the input or its sibling `metadata.json`.
Filters can remove evidence. Converted sources carry a lot that costs tokens and teaches nothing — PDF page markers and `Link:`
runs, rST directives, per-page site navigation, and end-of-chapter quiz blocks that repeat every option once per
answer. On one measured chapter the quiz block was **~250 of 460 lines**: more than half the read spent on
permutations of four multiple-choice options. Record any extra preview costs separately.

```bash
"$PYTHON_BIN" "$SKILL_DIR/tools/clean_slice.py" "$FULL_TEXT_PATH" --range <start>,<end> --out "$(dirname "$FULL_TEXT_PATH")/slice.txt"
#   --source NAME   resolve the span from metadata.json instead of --range
#   --stats-only    report the saving without emitting the text
#   --filters ...   pdf,rst,nav,quiz,repeats,blanks (default: auto-detect)
```

Then `Read` the cleaned file. **Never clean `full_text.txt` in place**: parsers deliberately preserve `#`
headings and pipe-table rows because `structure.py` reads the first and Step 3's tripwire counts the second, so
denoising the corpus would erase the evidence those run on. Clean a copy of a span on its way to being read.

---

## Step 3 — Analyze structure, per book (the loop begins)

Check the [practice and audience](../SKILL.md#step-4--define-the-practice) against the commission or existing expert. While identifying structure, note who is speaking, who is being addressed and what occasion or dispute gives the passage its force. Distinguish a worked demonstration, a criticism, a reported view and the author's own proposal.

For **each** source (bounded by its `SOURCE:` fence), read the first ~8,000 chars of its slice to identify:
title, author(s), chapter/section structure, core themes, approximate chapter count. Read its TOC if present.

**When `chapters_detected` looks too low, probe before planning.** `metadata.json`'s count comes from
`bookrefs.structure`, which recognises heading *dialects* — "Chapter 7", "第三章", "บทที่ ๓". Converted academic
PDFs usually contain none of those: an edited volume marks chapters with a publisher DOI suffix and an `Abstract`
block, a monograph uses `11.2 MATRIX THRESHOLDING`, lecture notes use markdown levels with no chapter word at
all. Measured across ten mixed sources, the canonical count matched the true chapter count in **one**. A source
whose structure reads as zero is a source that gets distilled blind.

```bash
"$PYTHON_BIN" "$SKILL_DIR/tools/probe_structure.py" "$FULL_TEXT_PATH" --source <filename>
#   --range START,END   instead of --source
#   --strategy ...      canonical,markdown,numbered,doi,abstract,allcaps (default: all)
#   --max-level N       deepest markdown heading counted as a boundary (default 2)
```

It runs each strategy, scores them for chapter-plausibility, and marks a best guess. **It is a probe, not a
detector**: a run of prose cross-references ("as we saw in Chapter 7…") is evenly spaced too and can score well.
Check the top candidates against the book's own table of contents before slicing anything.

Note also that the Step 2.6 grep in this file is the *fallback*, not the primary: on a converted monograph its
hits can be entirely cross-references, which looks like success and is not.

**Check the extraction mode.** Probe each text-mode work for signs of important technical structure.

```bash
# Probe this book's fence range [start,end]. Two CLEAN signals only — indented code
# and pipe-tables. (Keyword matching like "def/class/return" was tested and dropped:
# it false-fires on prose — "a class of problems", "a return to" — and under-fires on
# real code.) -E + POSIX classes so it works on BSD grep (macOS default), not just GNU.
SLICE=$(sed -n "${start},${end}p" "$FULL_TEXT_PATH")
TOTAL=$(printf '%s\n' "$SLICE"  | grep -c '')
INDENT=$(printf '%s\n' "$SLICE" | grep -cE '^[[:space:]]{4,}[^[:space:]]')   # code blocks
TABLES=$(printf '%s\n' "$SLICE" | grep -cE '\|[^|]+\|[^|]+\|')               # pipe-tables
# STRUCT = INDENT + TABLES ; on a tested prose slice STRUCT=0, on a technical slice it was ~half the lines
```

When the probe suggests technical material, check the original. A single indented quote
is weak evidence. For a material loss, re-extract the affected work in technical mode
where appropriate. Preserve source identity, check the result and report remaining gaps.

When analyzing a biography, use the [biographical reading guide](BIOGRAPHICAL_ARGUMENTS.md)
on the passages inspected. Include the broader arguments and methods where they fit in
the existing report. Identify questions the available pages leave unresolved.

**Mode 2 (Analyze only).** Report each source using the applicable fields below. Include exact
locations, limits and unread portions. Omit empty headings. Stop before project generation.
```
## Extraction Report — <Title> (<filename>)
### Core Frameworks — **<Name>**: <what it is / when to apply>
### Key Principles — <principle>: <actionable rule>
### Techniques — <technique>: <how-to>
### Anti-patterns — <what to avoid>: <why>
### Voice and occasion — <who addresses whom, how it changes the judgment or experience>
### Candidate contributions — <what the reader could notice or do, who shows it and where>
### Sections detected — | # | Title | Main frameworks |
```

## Allocate reading to unresolved evidence

Use the [window protocol](READING_WINDOWS.md) for new full reads. Record what each
passage changes or why it is omitted. Keep the question, locator and outcome for
additional verification in the coverage note. For selective inspection record only the
actual passages read and any gaps in the work map.

The following **legacy** log illustrates the historical statistics retained on import.

```json
{
  "sources": {"book-a": {"lines": 10000, "output_budget": 6000}},
  "reads": [
    {"source": "book-a", "start": 100, "end": 180, "tokens": 900,
     "reason": "initial"},
    {"source": "book-a", "start": 160, "end": 200, "tokens": 400,
     "reason": "verification", "question": "Does the exception cover case X?",
     "resolution": "Only when prerequisite Y holds. Retained with the method."}
  ]
}
```

Set `PROJECT` to the destination and run the reading audit from the tool root.

```bash
python3 tools/reading_audit.py "$PROJECT/fidelity-ledger/reading-ledger.json" --out "$PROJECT/fidelity-ledger/reading-report.json"
```

The legacy example declares 101 unique lines, 21 repeated lines and 1,300 input tokens.
Its verified coverage is unknown. Neither the declarations nor a cleaned span show that
all lines reached the reader. Version 2 counts confirmed source bytes once and estimates
their tokens separately from repeats, retries and display overhead.
Review expenditure above four times the work's provisional contribution budget.
This may reflect new reading alone. Continue verifying disputed evidence until resolved
or record the remaining gap and how it limits the claim.

For each inspected work, audit a small sample outside the initial
framework list. Choose at least two source spans from different sections, including
an exception, limitation or counterexample when available. Log source locations,
selection reasons, newly found qualifications and whether each was retained or
excluded with a reason in `coverage-audit.md`. If there is only one eligible span,
state that limitation. Expand the sample if it reveals an answer-changing omission.
A sample can reveal omissions. It cannot establish complete reading.

In `coverage-audit.md` record what supports the inferred professional expectations, what remains contested and why the expert adopts a particular priority. Preserve contrary examples. Follow the [library guide](EXPERT_LIBRARY.md) to keep the reading record consistent with the passages that survived in the expert. Keep these records out of runtime loading.
