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

## Generated expert

Start from the [practice and audience](../SKILL.md#step-4--define-the-practice). An observation can set a minimum expectation for peers, preserve a single writer's exceptional insight, or inform a particular preference among defensible approaches. The same passage can do more than one of these jobs. The [professional voice guide](PROFESSIONAL_VOICE.md) explains how to distinguish them and keep disputed choices visible.

A [version 2 library](EXPERT_LIBRARY.md) gives a host three standing reads before the first substantive reply, even to a brief question. Restore lost context before relying on them.

| Runtime path | Responsibility |
| --- | --- |
| `SKILL.md` | The expert speaks in one first-person voice and gives the host direct loading instructions. |
| `references/framework/index.md` | What matters, what counts as evidence, which alternatives are live and when the expert should reconsider. |
| `references/voice/index.md` | How to direct attention, convey a judgment and address the people involved, including when restraint matters. |

`## Loading depth (host-agent note)` links to the two indexes and each available depth file. Optional framework files cover lenses, inquiry, mechanisms and decisions. Optional voice files cover stance, architecture and texture. A source that changes the expert's understanding of who is responsible can also change the grammatical subject of the warning. A local detail can enrich a case without altering either index. Check each implication independently.

The project ledger records actual reading by work, with retained contributions targeting exact headings. A short attribution stays with each substantive depth block. Keep maintainer records outside runtime loading. Editorial review has to establish whether the interpretation, the addressee and the chosen emphasis are supported.

Version 1 question libraries and unmapped legacy projects retain their established loading rules. Only an explicit migration with adequate source records changes their structure. Existing published projects with descriptive filenames can use [their inventory](PUBLISHED_REPOSITORIES.md#existing-libraries-with-descriptive-filenames).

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

Each book is independently addressable between fences, regardless of where it contributes to the expert. `metadata.json` also carries `start_line` / `end_line` per source, so a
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

Both reporting tools check the pairing of the marker and `fidelity-ledger/question-map.json`, reading scopes, retained contributions, omission reasons, exact targets and attribution. `tools/fixed_profile.py` handles the fixed version 2 tree and `tools/question_map.py` provides the mapping checks for the flat version 1 format. Use `--require-fixed-labels` to insist on version 2, `--require-question-map` to require either mapped format, or neither flag to also accept unmapped legacy projects.

For version 2, separate the cost of the core and both indexes from the cost of optional depth. Budget a specific task by counting each additional file read once. Measure individual passages only if the host can actually retrieve them separately. Moving a necessary distinction into depth to lower the standing total can make it unavailable during the very exchange that needs it.

For legacy outputs only, the historical chapter-count formula remains a planning comparison. Its value at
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
                            SKILL.md + framework/ and voice/ + reading records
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
and structural failures that remain errors. These are tests of the metatool. Routine expert
delivery uses source review, structural checks and runtime scans. A [behavioral study](BEHAVIORAL_ACCEPTANCE.md)
requires an explicit separate request.
