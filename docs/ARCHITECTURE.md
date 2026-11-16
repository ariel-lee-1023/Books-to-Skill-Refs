# Architecture

Three layers, deliberately separable: a **prompt** that an agent follows, a
**runtime** that turns documents into a queryable corpus, and **tools** that
check what the prompt produced.

```
SKILL.md ............ the prompt. Steps 0-9, budgets, output contract.
scripts/extract.py .. entry point (runs without installation)
bookrefs/ ........... the extraction runtime
tools/ .............. acquisition, measurement, validation, security scanning
tests/ .............. stdlib unittest cases + fixtures
```

## Why the layers are split this way

The prompt distinguishes structural contracts from sizing conventions. The tools enforce
structure, source integrity and valid inputs, while reporting prose sizes as advisories.
When sizing guidance changes in `SKILL.md`, update the shared measurements in
`tools/reference_budget.py`, the messages in `tools/validate_library.py` and the tests.
No formula deviation, conventional reference or index count rejects an artifact by length alone.

## Generated skill: expert core and source depth

The agent synthesizes an always-loaded expert core after writing the per-book references. Its role,
reasoning stance, judgment, and interaction style precede a `Loading depth (host-agent note)` section.
That final section maps concrete task triggers to direct reference links; it can route one task to
multiple books. Source-specific methods remain in `references/reference-<slug>.md`.

The validator accepts this loading section and the older `Which book for which job` router, warning on
the latter so existing libraries remain checkable. Both budget tools use the same core-section counter:
nonempty level-two sections before the loading boundary, or legacy Capability sections for older files.
The formulas are advisory comparisons, not length ceilings. This structural check cannot judge the quality of
an expert stance; the prompt separately requires review against realistic questions, uncertainty, and
out-of-corpus requests.

## The runtime

```
bookrefs/
├── config.py ........ the output contract: fence format, supported extensions,
│                      token constants. One file, because Steps 2.5-7 all read it.
├── tokens.py ........ token estimation by script density (canonical)
├── structure.py ..... chapter + ToC detection across scripts
├── probe.py ......... candidate boundaries when structure.py finds too few
├── corpus.py ........ multi-file source -> one file, in declared order
├── denoise.py ....... boilerplate removal for a reading slice
├── sanitize.py ...... normalisation and the untrusted-input boundary
├── dependencies.py .. what is installed, what is missing, what to do
├── extract.py ....... orchestrator: N documents -> full_text.txt + metadata.json
├── cli.py ........... argument parsing and reporting
└── parsers/
    ├── base.py ...... ParsedDoc, encoding detection
    ├── text.py ...... .txt .md .markdown .rst .adoc     stdlib
    ├── html.py ...... .html .htm                        stdlib
    ├── docx.py ...... .docx (zip + XML)                 stdlib
    ├── epub.py ...... .epub (zip + OPF spine)           stdlib
    ├── rtf.py ....... .rtf (control-word stripping)     stdlib
    ├── pdf.py ....... .pdf                              pymupdf / pdfplumber / pypdf
    └── calibre.py ... .mobi .azw .azw3                  calibre's ebook-convert
```

Five of eight format families need nothing beyond the standard library. That is
not an accident of scope — it is what makes the project installable, testable in
CI without network access, and honest about its one real dependency (PDF).

## Before extraction, and beside it

Three modules sit outside the `documents -> parsers -> ... -> full_text.txt` flow, because the
work they do is not extraction. Each exists because a real run failed without it.

`corpus.py` runs **before** the flow. A source that arrives as a documentation site must become
one file first, since the fence is per-file and 51 chapter pages would otherwise become 51
"books". Ordering is read from the project's own declaration (`_toc.yml`, `index.rst`
toctrees), and Sphinx toctrees are followed **recursively** — they nest, and a flat read of the
root reached 56 of 287 files (19%) on a real source against the recursive walk's 265 (92%).

`probe.py` runs **beside** `structure.py`, not instead of it. `structure.py` recognises heading
dialects, which is right for trade books and wrong for converted academic PDFs that mark
chapters with a DOI suffix, an `Abstract` block, or a dotted-decimal section number. Across ten
mixed sources the canonical detector matched the true chapter count once. `probe.py` runs
several candidate strategies and scores them; the output is meant to be checked against a real
table of contents, which is why it reports every strategy rather than returning one answer.

`denoise.py` runs **after** the flow, on a copy of a reading slice — never on `full_text.txt`.
Parsers deliberately preserve `#` headings and pipe rows because `structure.py` reads the first
and Step 3's tripwire counts the second; denoising the corpus would erase that evidence. Its
table filter is correspondingly conservative, dropping only rows that are mostly empty or bare
separators, and `filter_repeats` exempts pipe rows so the two do not compose into something
that deletes real tables.

## Three decisions worth knowing

### Token estimation segments by script, not by whitespace

The conventional estimate is `len(text.split()) / 0.75`. Chinese, Japanese and
Thai prose has no spaces, so a whole paragraph counts as one word: a measured
1,080-character Chinese passage estimates as **1** token against a realistic
~720. Every budget in `SKILL.md` and the pre-generation cost gate read this
number, so a ~700x undercount would not be a cosmetic error — it would collect
the user's approval for a run costing orders of magnitude more.

`bookrefs/tokens.py` therefore counts dense scripts at ~1 token per 1.5
characters and everything else at ~1 per 4. It is an estimate (±15% against a
real BPE tokenizer). Record that approximation when comparing actual loading costs or editorial allocations.

### The fence is a contract, and it is defended

`full_text.txt` concatenates every source behind a separator:

```
================================================================================
SOURCE: <filename> (Path: <path>)
================================================================================
```

This is the entire mechanism behind "one reference file per book": grep the
fences, slice between them, and each book is addressable without reading the
others. `metadata.json` also carries `start_line` / `end_line` per source, so a
caller never re-derives what it can be told.

Because a source document could contain that pattern itself — deliberately or
by accident — `sanitize.py` neutralises any `SOURCE:` line found *inside* a
document. The marker is broken, not deleted, so tampering stays visible to a
reader.

### Size follows source content; formulas are conventional references

A reference normally loads **whole** on consultation, so loading cost matters. Its
appropriate length follows the necessary arguments, cases, procedures, qualifications
and distinctions in the material actually read. Core length follows the expert's
supported reasoning, judgment, interaction and loading responsibilities.

The historical chapter-count formula remains a planning comparison. Its value at
50 sections yields conventional reference points of 8,500 / 11,000 / 14,000 / 19,500
estimated tokens by depth and book type. The core's 4,500 and an inline index's
roughly 40 entries / 600 tokens are likewise soft references. Crossing them prompts
review and a source-based explanation, not a mandatory cut, reduced depth or approval
request. The budget CLI's `--strict` flag does not turn those advisories into errors.

`reference_guideline()`, `GUIDELINE_AT_SECTIONS` and `MASTER_GUIDELINE` name the
current guidance. Legacy `reference_cap`, `CAP_AT_SECTIONS`, `MASTER_HARD_STOP`
and JSON `cap` / `hard_stop` fields remain compatibility aliases without enforcement.
A larger source can legitimately exceed the 50-section reference; bounded formula
terms do not bound actual permitted content. Record allocations and measured prose
separately, preserving historical measurements and their units.

Remove repeated explanations and choose routing or index placement for readability.
Actual host context limits are separate resource constraints and require an appropriate
loading design; they do not make the historical constants universal prose limits.

## Data flow

```
documents ──► parsers ──► sanitize ──► structure detection ──► tokens
                                              │                  │
                                              ▼                  ▼
                                        full_text.txt      metadata.json
                                              │                  │
                                              └────── agent ─────┘
                                                        │
                                  SKILL.md + references/reference-*.md
                                                        │
                                     validate_library.py + scan_generated_skill.py
```

## Testing

`python -m unittest discover -s tests` — no third-party packages, no network.

DOCX and EPUB fixtures are **built at test time** (`tests/builders.py`) rather
than committed as binaries: the fixtures stay reviewable in a diff, and a test
can vary them — a shuffled EPUB spine, a `Heading 2` style — without anyone
regenerating a blob.

The suite covers the things that would fail silently: CJK token counts, chapter
detection across five heading dialects, fence-forgery isolation, spine ordering,
legacy Chinese encodings, shared sizing calculations, advisory behavior for large outputs,
and structural failures that remain errors.
