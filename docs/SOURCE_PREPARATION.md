# Source preparation

Follow these steps with [the main skill](../SKILL.md). Run relative commands from the tool root. For builds, freeze the behavioral tasks before semantic extraction.

## Step 1 — Validate input

Verify at least one supported file among `INPUT_PATHS`. Expand directories/globs to supported files
(`.pdf .epub .docx .txt .md .markdown .rst .adoc .html .htm .rtf .mobi .azw .azw3`). If none found, stop with a clear error.

Expect and keep **multiple** sources — each becomes its own reference file.

### 1a — When a source is a site or a repo, not a file

A source may arrive as a GitHub repository, a documentation site, or a list of chapter URLs. Downloading it is
the easy half. The half that matters: **`extract.py` emits one `SOURCE:` fence per file**, so handing it a
directory of 51 chapter pages produces 51 "books" and the one-reference-file-per-book contract collapses.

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
287-page book: flat 56 files (19%), recursive 265 (92%). Chapter order is the spine Step 3 plans against and
Step 7 front-loads from, so getting it wrong is not cosmetic — and it is silent.

**Always `--dry-run` first** and check the part list against the book's own table of contents. Then run once per
source and pass the resulting files to `extract.py` together, so each becomes exactly one fence.

**Preflight the runtime NOW, before asking the user anything else** — fail here with a fix rather than after the
user has answered content-type and purpose questions:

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

Ask once (applies to the whole batch):
> "What kind of content is in these sources?
> 1. **Technical** — code, tables, formulas, diagrams
> 2. **Text-heavy** — mostly prose
> 3. **Not sure** — I'll use the fast method and warn if quality seems limited"

Store `BOOK_TYPE`: option 1 → `technical`; options 2/3 → `text`.
If sources are genuinely mixed, you may set `BOOK_TYPE` per source in Step 3; default to the batch answer.

- `technical` → "📐 Technical mode — Docling, structure-aware (tables/code/formulas preserved). ~1.5s/page."
- `text` → "📄 Text mode — fastest suitable extractor per file type."

---

## Step 2 — Extract text (first-party runtime)

`scripts/extract.py` accepts multiple inputs, combines them into one `full_text.txt` with a per-source fence, and
writes `metadata.json`. It ships in this skill — there is nothing to install alongside.

```bash
SKILL_DIR=""
for candidate in \
  "$HOME/.copilot/skills/books-to-skill-refs" \
  "$HOME/.claude/skills/books-to-skill-refs" \
  "$HOME/.agents/skills/books-to-skill-refs" \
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
"$PYTHON_BIN" "$SKILL_DIR/scripts/extract.py" $INPUT_PATHS --mode <BOOK_TYPE> --install-missing ask
```

This writes:
- `<tempdir>/book_skill_work/full_text.txt` — all sources concatenated, each preceded by a fence:
  ```
  ================================================================================
  SOURCE: <filename> (Path: <path>)
  ================================================================================
  ```
- `<tempdir>/book_skill_work/metadata.json` — `total_sources`, `mode`, `token_method`, a `sources[]` list, and a
  `failures[]` list. Each source entry has `filename, path, format, pages, words, chars, estimated_tokens,
  chapters_detected, has_toc, start_line, end_line`.

**This fence is how you slice per book.** `grep -n "^SOURCE: " full_text.txt` gives each book's start line; the
next fence (or EOF) is its end. That is the entire mechanism behind "one reference file per book."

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

Present a per-book table so the user sees where the cost is:

```
📚 Library: <total_sources> book(s)
  <filename> — <format>, ~<pages>p, ~<estimated_tokens/1000>K tok
  ...
📄 Combined tokens: ~<sum>K

💰 Estimated cost (Full build):
   Input  (reading + prompts): ~<sum(estimated_tokens)*1.3>K
   Output (1 reference/book + 1 master): ~<Σ per-book budget + master (300 + 75×N + 350×C + 900 + index)>K
   Total: ~<N>K   (Sonnet ~$X · Haiku ~$X)
   ⏱ ~<N> min

📁 To be generated: <total_sources> reference file(s) + 1 master SKILL.md
➡ Proceed? (or "analyze only")
```

The preliminary per-book output estimate uses the Step 7 formula for each book's detected section count,
depth and type: `python3 tools/reference_budget.py --sections <n> --depth <d> --type <t>`. Treat it as a
planning reference; revise the estimate when source-supported content requires a different allocation. Prices (2025 ref): Sonnet in $3 / out $15 per MTok; Haiku in $0.80 /
out $4. Wait for confirmation. "analyze only" → Mode 2.

---

## Step 2.6 — Sliced reading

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
grep -c -i "westrum\|dora" "$FULL_TEXT_PATH"               # verify a framework exists before claiming it
```

**Compute the `SOURCE:` fence boundaries once, in Step 2, and reuse them** in Steps 3 and 7. Do not re-grep the
whole file per section.

**Reading expenditure alert:** cumulative cleaned input near **4× the book's reference output
budget** (Step 7) triggers an expenditure review, not a hard stop. New material can cross that
threshold without any rereading. Track unique source-line coverage, repeated source lines and
actual cleaned input tokens separately in `fidelity-ledger/reading-ledger.json`; summarize with
`tools/reading_audit.py`. Plan bounded slices and reuse notes. Permit targeted rereading when a
claim, exception or disagreement remains unresolved, recording the question and resolution.
Stop when evidence resolves the question, or record the remaining limitation. Do not load the
whole corpus or reread a book merely to write another section. See
[docs/BEHAVIORAL_ACCEPTANCE.md](BEHAVIORAL_ACCEPTANCE.md) for the ledger format.

**Clean the slice before reading it.** Slicing controls *how much* you read; it says nothing about *what is in*
the slice. Converted sources carry a lot that costs tokens and teaches nothing — PDF page markers and `Link:`
runs, rST directives, per-page site navigation, and end-of-chapter quiz blocks that repeat every option once per
answer. On one measured chapter the quiz block was **~250 of 460 lines**: more than half the read spent on
permutations of four multiple-choice options. Count those tokens toward the expenditure alert above.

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

For a full build, resolve Step 4's purpose and freeze the representative task suite before
extracting frameworks, principles or techniques. Structural probing can precede the suite.
The same ordering applies when adding a book.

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

**Misclassification tripwire (when `BOOK_TYPE=text`, including the "not sure" path):** a book routed through the
fast extractor that is actually technical will silently lose code/tables/formulas — the exact thing Quality Rule #2
says to preserve. So before generating, probe each book's slice for technical signals:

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

If a "text"-mode book shows a **clear presence** of these structural lines (prose scores ~0; a technical chapter
scores many), **warn and offer to re-extract just that book in technical mode** rather than proceeding silently:
> "⚠️ '<title>' was extracted in text mode but looks technical (~<INDENT> indented code blocks, ~<TABLES> tables).
> The fast extractor may have dropped structure. Re-extract this one with `--mode technical`, or proceed as-is?"
**Honest note on the cutoff:** a good starting trigger is "structural lines are a nonzero, non-trivial fraction of
the slice" — e.g. `STRUCT` more than a handful, or `STRUCT/TOTAL` above ~10%. These signals separate prose from
technical cleanly in testing, but the exact cutoff should be tuned on your own corpus; don't treat a fixed number
as calibrated when it isn't. One indented quote in a prose book is not "technical" — it's the *density* that matters.

**Mode 2 (Analyze only):** emit this per book, then stop (write nothing):
```
## Extraction Report — <Title> (<filename>)
### Core Frameworks — **<Name>**: <what it is / when to apply>
### Key Principles — <principle>: <actionable rule>
### Techniques — <technique>: <how-to>
### Anti-patterns — <what to avoid>: <why>
### Suggested reference slug — reference-<author-lastname>-<concept>.md
### Sections detected — | # | Title | Main frameworks |
```
