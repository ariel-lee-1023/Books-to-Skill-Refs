# books-to-skill-refs

> Build one domain expert from a collection of books. Teach it what to notice, how to judge and how to bring someone else into the work.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/type-agent%20skill-blue.svg)](#)

An [agent skill](SKILL.md) for any compatible agent that supports the `SKILL.md` format.

---

## What it does

Start with the work you want to entrust to someone. A score critic might teach a listener to hear how a change of colour carries a scene. A conductor reading the same books might have to decide whether that colour will reach the back of the hall. Their evidence overlaps. Their priorities and the way they address you can differ.

The [professional voice guide](docs/PROFESSIONAL_VOICE.md) shows how to read for three things together.

- What could qualified peers reasonably expect each other to notice or do in this situation? Look for actual examples, objections and corrections.
- What did even one writer discover that a dissenter could learn from? Keep the discovery precise and the disagreement visible.
- Where several judgments are defensible, which possibility does this expert explore first? Give the preference a reason and show what could change it.

These choices shape both **framework** and **voice**. A critic who finds the climax beautiful because the strings are still muted should help the listener follow the sound as it strains against that restraint. Replacing the praise with “a distinctive effect” loses part of the judgment. Borrowing a writer's anecdotes about childhood or concert attendance would give the expert a fictitious life.

## Generated library

Point the skill at a collection of PDFs, EPUBs, DOCX, HTML, Markdown, plain text, RTF or MOBI/AZW files. A new [version 2 library](docs/EXPERT_LIBRARY.md) has two standing indexes. A small library may need nothing deeper.

```text
<output-root>/<library-name>/
├── fidelity-ledger/
│   ├── question-map.json             # reading and contributions by work
│   └── reading-ledger.json           # source boundaries and confirmed windows
└── .agents/skills/<library-name>/    # matches SKILL.md frontmatter name
    ├── SKILL.md                      # first-person expert and loading instructions
    └── references/
        ├── framework/
        │   ├── index.md              # standing judgment
        │   └── mechanisms.md         # example of optional depth
        └── voice/
            ├── index.md              # standing conduct and expression
            └── texture.md            # example of optional depth
```

Read the core and **both indexes** before the first substantive reply, even to a short question. Restore them if context is lost. Open further material when the task calls for it. The available depth files are `lenses.md`, `inquiry.md`, `mechanisms.md` and `decisions.md` under `framework/`, and `stance.md`, `architecture.md` and `texture.md` under `voice/`. Create only the files the evidence warrants. A new question can be a heading in an existing file.

The [published repository profile](docs/PUBLISHED_REPOSITORIES.md) keeps the same runtime files at the root and a relative discovery link under `.agents/skills/`. It includes project instructions, a README and a license. Either layout can be built and checked locally.

For both layouts, put `<!-- question-map: 2 -->` on its own line outside the generated core's frontmatter. Record each inspected work, the actual reading scope and every contribution or reason for omission in `fidelity-ledger/question-map.json`. A single passage can inform several headings in either family. Several authors can inform a single heading. A source can also change a case without changing the indexes. Keep maintenance records outside the expert's loading instructions.

## What the generated master reads like

The expert speaks in connected first-person prose. Its first choices, standards of evidence, taste and willingness to revise a judgment should become apparent in a concrete situation. The [core and loading instructions](SKILL.md#step-8--write-the-expert-core-and-loading-instructions) end with `## Loading depth (host-agent note)`. This section links directly to the two standing indexes and gives concrete reasons to open each available depth file.

The default output language follows the principal language of the substantive material used, subject to explicit user choices. The generated core states it immediately below the title. Individual files can teach material in different languages. For [file language corrections](SKILL.md#writing-language-for-the-core-and-each-reference), return to the editions actually read.

In [ordinary answers](SKILL.md#natural-use-of-sources-in-answers), combine relevant evidence in a single voice. Cite sources when they clarify a judgment, document a claim or answer a request for attribution. Preserve real differences between schools and identify who said what when this affects the answer.

## How the generated expert introduces itself

Open the expert project's README with the expert's first-person account of a concrete judgment. Derive it from the core, the standing indexes and the entrusted work. Show how the expert weighs an alternative and what would change its mind. Put book counts, build history and installation details later. Use ordinary documentation prose for supporting material.

Keep the entire introduction visible directly beneath the title. The [writing standard](SKILL.md#writing-the-experts-readme-introduction) applies to project creation and README updates. The [expert README template](docs/README_TEMPLATE.md) covers the workflow, repository layout and source responsibilities in three Mermaid diagrams. Present the repository layout before the sources.

## Extending existing libraries

Open the destination's core, loading instructions and source records first. Follow its established architecture and extension protocol. For [version 1 libraries](docs/QUESTION_REFERENCES.md) maintain the flat question files and map. Older libraries without a map can record additions separately. Keep declared [descriptive filenames, guides and aliases](docs/PUBLISHED_REPOSITORIES.md#existing-libraries-with-descriptive-filenames) in compatible published layouts. Migrate only on request and with the evidence needed to account for the existing material.

Ask what the new source actually changes. A correction to a precondition may affect only the framework. A better way of directing the listener's attention may affect only voice. A changed understanding of whom the expert is addressing may affect both. A local illustration may leave both indexes intact. Keep the reading record in every case.

## Reference prose and attribution

State source-supported views and reasoning directly. Preserve the actors, speakers, exact technical terms, conditions, chronology and uncertainty that determine what a passage means. Each substantive depth block carries its own short attribution, such as `(Field Notes · p. 42)`. An index can state a supported synthesis without parentheses. When mapping a dissent, revision or other speaker to an index, keep the citation and its role cue with that passage. Identify any quotation precisely. Distinguish professional synthesis from a historical claim. Document the reasons for adopting a priority in the ledger and leave unsupported additions out of the expert.

Review every new or changed passage against its grounds and record unresolved gaps. The [direct-statement contract](SKILL.md#required-direct-statement-references) and [library guide](docs/EXPERT_LIBRARY.md) explain the checks. For [biographies and portraits](docs/BIOGRAPHICAL_ARGUMENTS.md), look for arguments embedded in the narrative. Someone asking about an institution or a civilization should be able to find the explanation without knowing whose life prompted it.

## Requirements

- A compatible agent that supports the `SKILL.md` format
- **Python 3.10+** on `PATH`

That is the whole list. **No third-party packages are required and no companion skill needs installing** — the extraction runtime ships with this repository, and text, HTML, DOCX, EPUB and RTF are handled with the Python standard library alone.

Two format families need something extra, and only if you use them:

| Format | Needs | Install |
|---|---|---|
| `.pdf` | a PDF backend | `pip install pypdf` (or `pymupdf` / `pdfplumber` for layout-aware extraction) |
| `.mobi` `.azw` `.azw3` | calibre's `ebook-convert` | `brew install --cask calibre`, or [calibre-ebook.com](https://calibre-ebook.com/download) |

Check what your machine can handle:

```bash
python scripts/extract.py --check
```

The skill runs this as a preflight and fails early with a remedy rather than dying mid-run — and it only complains about formats your batch actually contains.

## Install

Clone into the skill directory supported by your agent. For agents that use `~/.agents/skills/`:

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/ariel-lee-1023/books-to-skill-refs ~/.agents/skills/books-to-skill-refs
```

The [source preparation guide](docs/SOURCE_PREPARATION.md) includes extraction commands, cost estimates, sliced reading and chapter checks. Keep `docs/` with the skill when installing it. The repository discovery link uses the declared name `books-to-skill-refs`.

For project-local installation, use `.agents/skills/` if your agent supports it. Otherwise, substitute your agent's documented skill directory. The installed entrypoint should be `<skills-directory>/books-to-skill-refs/SKILL.md`.

Nothing else to install.

## Usage

```
books-to-skill-refs <path-to-document-folder-or-glob>... [library-name-slug]
```

```bash
# Full build from a folder
books-to-skill-refs ~/books/legal-ai/ legal-ai-foundations

# Several explicit files
books-to-skill-refs ~/books/influence.pdf ~/books/thinking-fast.epub persuasion-lib

# Inspect first, write nothing
books-to-skill-refs ~/books/*.pdf   # then: "analyze only"

# Fold a new book into an existing library
books-to-skill-refs ~/books/new-title.epub legal-ai-foundations
```

### Modes

| Mode | Trigger | Behavior |
|---|---|---|
| **Full build** (default) | several source paths | Runs Steps 0–9, writes the whole library |
| **Analyze only** | "analyze" / "just extract" / "review first" | Emits a per-book extraction report, writes nothing |
| **Add a book** | a source + an existing library dir or slug | Updates the affected judgment, expression or detail and records contributions or exclusions in the existing layout |

Before generation the skill estimates the work by source and checks for costs or scope changes that still need approval. If the request calls for structural analysis alone, preserve the supported distinctions and omit added advice about how to act.

## Output sizing

Budget the core and two standing indexes together. Count optional files separately to see the extra cost of a specific lookup. Record source-linked allocations, counting units, actual sizes and justified deviations in the fidelity ledger. Budget a shared explanation once, preserving what each qualification and competing view adds.

In the version 2 validator report, `standing_tokens` counts the whole core and both indexes. The separate `depth_tokens` total counts all optional files together. Review each ordinary file at about 5,000 estimated tokens and complex or sustained depth at its declared review point. These figures are advisory. Use the [version 2 guide](docs/EXPERT_LIBRARY.md) for new builds or the [version 1 guidance](docs/QUESTION_REFERENCES.md#allocation-and-loading) for older question libraries. A size estimate alone never requires cutting an argument, padding a file or limiting the length of an answer.

### Legacy size comparisons

A reference file normally loads whole, so measure its loading cost separately. The historical
`tools/reference_budget.py` formula is a conventional planning reference shared with the library
validator, not an acceptance threshold:

```
scaffold = 2,250 study | 1,700 reference
body     = (1,050 + 1,500 × √n_sections) × depth_factor × type_factor
             depth: study 1.00 · reference 0.55    type: text 1.00 · technical 1.45
estimate = scaffold + body                      # ±10% advisory comparison band
reference guideline = estimate at 50 sections, rounded up to the next 500
```

| Conventional reference (estimated tokens) | `DEPTH=reference` | `DEPTH=study` |
|---|---|---|
| Text-heavy book | **8,500** | **14,000** |
| Technical book | **11,000** | **19,500** |

These are **soft references**. Books with more than 50 sections can have larger estimates and
source-supported allocations. `n_sections` is the source's own table-of-contents structure, not the
number of blocks subsequently written. The formula was fitted to five hand-written `study`/`text`
files from one English narrative-nonfiction library (mean error 4.9%, max 8.7%); the other multipliers
were not fitted. Neither that sample nor the historical density band of 50–70 tokens per retained
item establishes the right compression for another corpus.

The `SKILL.md` body, including the loading guide, has a conventional **4,500 estimated-token** review point. Its historical
planning estimate is `300 + 75 × N reference files + 350 × C core sections + 900 shared voice/interaction +
min(25 × index entries, 600)`. Both tools count nonempty level-two sections before `Loading depth`,
or legacy Capability headings. The 600 term only bounds the estimate. An inline Topic Index of about
**40 entries / 600 tokens** is likewise a navigation convention, not a maximum permitted size.

Both reports separate the whole file from the body without frontmatter. Where a `Loading depth`
heading or localized structural key exists, they also show estimates before that heading and
from there to the end. Independent rounding can leave a one-token difference. The budget CLI
shows the Frameworks share of each reference as a descriptive percentage. For a realistic
loading estimate, count the master and the distinct files a question requires with one counter.

Remove redundant explanations and keep substantive distinctions. A necessary longer argument or
index is acceptable with its source-based rationale; do not reduce depth, delete useful examples or
ask to split solely to satisfy a number. Split or relocate material when task routing and readability
benefit. Actual host context limits remain separate resource constraints.

The budget CLI and library validator report length differences as advisories, including with
`reference_budget.py --strict`. Structural, input and integrity errors still fail. Current APIs use
`reference_guideline`, `GUIDELINE_AT_SECTIONS` and `MASTER_GUIDELINE`; legacy `cap` / `hard_stop` fields
and aliases remain for compatibility and carry no enforcement meaning.

## Tools

The extraction and validation commands use the Python standard library. See the format-specific requirements above.

```bash
# preparing sources
python tools/build_corpus.py https://github.com/org/book --out corpus/book.md  # site/repo -> one file
python tools/probe_structure.py full_text.txt --source book.pdf               # where are the chapters?
python tools/clean_slice.py full_text.txt --range 4,2823 --stats-only         # what is this slice costing?

# checking output
python tools/reference_budget.py --sections 22               # legacy comparison only
python tools/reference_budget.py my-library/ --require-fixed-labels  # new version 2 builds
python tools/validate_library.py my-library/ --require-fixed-labels  # nested layout
python tools/scan_generated_skill.py my-library/.agents/skills/my-library/SKILL.md --strict
python tools/scan_generated_skill.py my-library/.agents/skills/my-library/references --strict
python tools/validate_skill.py SKILL.md --lens all            # valid on every host?
python -m unittest discover -s tests -v                       # no network
```

**`build_corpus.py`** exists because `extract.py` emits one `SOURCE:` fence per *file*, so a book that arrives as
a 51-page documentation site would otherwise become 51 "books". It consolidates one source into one file in the
order the project declares — `_toc.yml`, or `index.rst` toctrees **followed recursively**, since they nest and a
flat read of the root reached 19% of a real 287-page source against the recursive walk's 92%. Always `--dry-run`
first and check the part list against the book's table of contents.

**`probe_structure.py`** finds chapters that heading-dialect detection cannot see. Converted academic PDFs mark
chapters with a publisher DOI suffix, an `Abstract` block, or `11.2 SECTION TITLE` rather than "Chapter 7";
across ten mixed sources the canonical count was right once. Six strategies run and are scored — but it is a
probe, not a detector: a run of prose cross-references scores well too, so verify before slicing.

**`clean_slice.py`** removes what a slice costs without teaching anything — page markers, `Link:` runs, rST
directives, site navigation, quiz blocks that repeat every option once per answer (~250 of 460 lines on one
measured chapter). Run it on a copy of a span, never on `full_text.txt`: parsers preserve `#` headings and pipe
rows because `structure.py` and the Step 3 tripwire read them.

**`count_tokens.py`** estimates tokens by script density rather than by whitespace. This matters more than it
sounds: the conventional word-split estimate (`len(text.split()) / 0.75`) undercounts space-free scripts by orders
of magnitude — a 1,080-character Chinese passage estimates as **1** token against a realistic ~720 — which would
silently defeat the pre-generation estimate on any Chinese, Japanese, or Thai source.

**`validate_library.py`** checks the layout, names, loading links and source-map structure. Use `--layout published-repo` for a published repository. Both it and `reference_budget.py` accept `--require-fixed-labels` for version 2 or `--require-question-map` for either mapped version. Omit both flags for an unmapped legacy project. Structural validation cannot decide whether the evidence supports a judgment or whether the expert speaks appropriately.

**`scan_generated_skill.py`** looks for instructions aimed at the reading agent that may have survived extraction. Scan the core, indexes and all depth files. Inspect findings using the [security guide](SECURITY.md).

**`validate_skill.py`** audits a `SKILL.md` against the supported host compatibility profiles. Use
`--lens all` to check every profile, or `--help` to list the available options.

See the [architecture guide](docs/ARCHITECTURE.md) for the design rationale.

## Reading and verification

For full reads, [read and resume in bounded windows](docs/READING_WINDOWS.md). The reading agent checks the display and records a finding. The tool compares the actual return with the source. A missing middle leaves an explicit gap, even inside one long line. Both version 2 library checks require complete receipts for each title marked `full`. They also flag a reviewed work that disappeared from the map. Reconcile with the separate initial plan and the current source files before claiming complete coverage.

The [coverage audit](docs/SOURCE_PREPARATION.md#allocate-reading-to-unresolved-evidence) tracks additional verification and unresolved questions. Look beyond the initial list of ideas for exceptions, objections and changes of speaker. Read adjacent claims back against the actual events they describe. A correct citation to each of two performances can still leave a reader thinking they heard the same one. Check the structure and scan the runtime files after the source review.

Routine builds, updates and migrations end there. Only a separately requested research study uses the [behavioral comparison protocol](docs/BEHAVIORAL_ACCEPTANCE.md) or [evaluation runner](docs/EVALUATION_RUNNER.md). Keep old results with the version they describe.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The short version: the prompt states contracts and the tools enforce them
— keep structural requirements and soft sizing guidance distinct. Changes to sizing guidance must match the
advisories in `tools/reference_budget.py`, `validate_library.py` and CI, with regressions showing that size alone
does not reject a source-supported artifact. Run the suite before opening a PR.

For generated projects that use MIT, include the verified copyright holder and year in the standard license text. The published repository validator rejects modified MIT terms or extra paragraphs in `LICENSE`. Explain license scope and any source exclusions in the generated README.

## License

MIT © 2026 Ariel Lee. [See LICENSE](LICENSE).
