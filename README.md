# books-to-skill-refs

> Distill **many books at once** into one working domain expert: an expert reasoning core in `SKILL.md` plus one standalone `references/reference-<book-slug>.md` per book.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/type-agent%20skill-blue.svg)](#)

An [agent skill](SKILL.md) for any compatible agent that supports the `SKILL.md` format.

---

## What it does


Point it at several documents (PDF, EPUB, DOCX, HTML, Markdown, plain text, RTF, MOBI/AZW) and it produces an expert skill that reasons from the sources and loads their detailed methods when needed.

```
<output-root>/<library-name>/
└── .agents/
    └── skills/
        └── <library-name>/            # matches SKILL.md frontmatter `name`
            ├── SKILL.md               # expert reasoning core + loading triggers
            └── references/
                ├── reference-<book1-slug>.md
                ├── reference-<book2-slug>.md
                └── reference-<bookN-slug>.md
```

The default layout above places the skill in `.agents/skills/<library-name>/` so a compatible host can discover it directly. The references load on demand.

For a standalone repository, the optional [published repository profile](docs/PUBLISHED_REPOSITORIES.md) puts `SKILL.md` and `references/` at the root. A relative symlink provides the same discovery path. The profile also includes project instructions, a README, a license, and a `fidelity-ledger/` for source and validation records. You can build and validate this layout locally. Existing projects can declare [canonical modules, guides and support files](docs/PUBLISHED_REPOSITORIES.md#existing-libraries-with-descriptive-filenames) so both tools check the full library even when its source filenames differ.

**New libraries keep one file per book, all as siblings.** No `chapters/`, no per-book subfolders inside `references/`, no separate glossary/patterns/cheatsheet files.

The master `SKILL.md` is kept small because it is *always loaded*; the reference files cost nothing until a question actually needs one.

## What the generated master reads like

After its title, the master states the source corpus language as its default output language, using
the principal language for a multilingual corpus. It switches only on an explicit user request.

The core itself uses the principal corpus language. Each reference is written directly from its source edition in that edition’s language, so one library can contain references in several languages. An explicit language request for an individual file overrides its default. References being corrected for language are re-distilled from the source. [File language rule](SKILL.md#writing-language-for-the-core-and-each-reference)

The expert then speaks in connected first-person prose: what problems it helps solve, what it
notices first, how it decides between competing explanations or actions, what changes its judgment,
and how it works with the user. These commitments come from the books and the user's purpose.
The result should remain useful before a reference is opened, without claiming that the core contains
all the evidence needed for a detailed answer.

Every core carries [guidance for ordinary answers and source questions](SKILL.md#natural-use-of-sources-in-answers).
The expert reasons through the problem in one voice. A source earns a place in the answer
when it clarifies a judgment, documents a claim or answers a request for attribution.

The shape is **expert voice first, loading instructions last**:

```markdown
# <Expert role>

**Default language:** Use <corpus language> for all user-visible responses,
progress updates and explanations, regardless of the user's message language.
Switch only when the user explicitly requests another output language, honoring
the requested scope or duration. A message in another language is not itself such
a request.

<I help with ...; my starting lens is ...>

## How I read a question
<Domain-specific distinctions and reasoning in prose.>

## What changes my judgment
<Evidence, competing models, decision rules, and boundaries.>

## How I work with you
<Show one professional judgment in context. Combine relevant sources without announcing or
listing them. Cite evidence when useful, requested or required.>

---

## Loading depth (host-agent note)
| Trigger in the current task | Reference and the depth it supplies |
|---|---|
| <Concrete need> | [<Book title>](references/reference-<slug>.md) — <contribution> |
```

The core headings adapt to the domain; the `Loading depth` heading marks the host-facing boundary.
References remain one file per book and supply structure, procedures, and evidence in an expository
register. A cross-book Topic Index is optional. A supplied exemplar informs the architecture; its subject
matter and instructions are not automatically inherited. Full writing criteria and the template are in
[SKILL.md, Step 8](SKILL.md#step-8--generate-the-expert-core-then-its-loading-triggers).

## How the generated expert introduces itself

An expert project's README opens in that particular expert's first person: how it approaches a real
question, which distinctions matter, how it judges evidence or alternatives, and what changes its advice.
The introduction derives from the final expert core and the user's purpose. Generic expert adjectives,
a capability list prefixed with "I," or an opening about distilling a number of books do not satisfy this
standard. Source counts and build history belong in later background sections; installation, layout,
and other supporting documentation retain their ordinary register.

This applies to new expert projects and README revisions during fold-in. It does not require the
metatool itself or maintainer records to speak as a domain expert. See the
[writing and editorial acceptance standard](SKILL.md#writing-the-experts-readme-introduction).

The [expert README template](docs/README_TEMPLATE.md) specifies content order and three Mermaid
connection diagrams: workflow, repository/loading map, and source responsibilities. Keep the entire
first-person introduction visible directly under the title, before navigation or diagrams, and put
Repository layout before Sources and their responsibilities. Use the template for both creation and
README maintenance, adapting its labels and paths to the actual expert.

## How it differs from a per-book folder skill

| | per-book folder skill | books-to-skill-refs |
|---|---|---|
| Books per run | one | **N** |
| Output per book | nested folder (`SKILL.md` + `chapters/` + `glossary.md` + `patterns.md` + `cheatsheet.md`) | **one `references/reference-<slug>.md`** |
| Shared file | that book's own `SKILL.md` | **one expert `SKILL.md`** with a shared reasoning stance and task-based loading triggers |
| Layout | one folder per book, nested inside | **project wrapper + `.agents/skills/<library-name>/`** — every book remains a sibling under `references/` |

The load-bearing disciplines: extract *structure* rather than summaries, preserve the author's exact framework names, density over length, never copy raw text, and read on demand (`grep`/`sed`/offset probes) instead of re-reading whole books.

## Folding into an existing, differently-shaped repo

When the destination already has its own skill architecture — its own core-voice file, its own module
template, its own supporting-file conventions — apply this tool's *discipline* (structure over summary,
exact terminology, density, no verbatim copying, the coverage check) rather than forcing its *output
shape* (expert `SKILL.md` + one `reference-<slug>.md` per book). Follow the destination repo's own module
template and its own extension protocol instead. See `SKILL.md` → "Folding into a pre-existing,
differently-shaped skill repo" for the full rule.

## Host-facing modules vs. human-facing documentation

A library can grow two different kinds of file: modules a host agent trigger-loads into its own voice
(`references/reference-<slug>.md`), and documentation written for the human maintaining the repo —
sourcing, fidelity notes, a staleness ledger, known gaps, the extension protocol. The two must never share
a directory. If a library needs the second kind, it lives at the project root outside `.agents/`
(for example `<library-name>/fidelity-ledger/`), never inside the runtime skill — a host must never be able to load
maintainer documentation as if it were skill content. See `SKILL.md` → "Host-facing modules vs.
human-facing documentation" for the full rule and the one-question test.

## Reference prose and attribution

New and revised references state source-supported views, reasoning, causal links and conditions
directly, without reporting frames such as "the author argues" or 「某某认为」「他指出」. Preserve
source IDs and locators, quotation attribution, uncertainty, and normal references to historical
actors. Editor-invented inferences, methods and application advice belong in clearly labelled
maintainer notes outside runtime references. This does not require first-person prose.

Creation, upgrades, fold-ins and delivery require an evidence-based review of every produced or
revised reference, recorded in the source/coverage ledger. A keyword scan or structural validator
cannot certify it. See the [direct-statement contract and template](SKILL.md#required-direct-statement-references).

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
| **Add a book** | a source + an existing library dir or slug | Adds a reference and loading triggers; revises core judgments when warranted |

Before generating anything, the skill shows a per-book token and cost estimate and waits for confirmation.

## Output sizing

Core and reference length is determined by the material actually read: necessary arguments, examples,
procedures, conditions, exceptions and the expert's reasoning responsibilities. Record source-linked
allocations, counting units, actual sizes and justified deviations in the generated `fidelity-ledger/`.
A completed allocation plan does not mean the prose has already been revised to implement it.

A reference file normally loads whole, so measure its loading cost separately. The existing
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

The always-loaded core has a conventional **4,500 estimated-token** review point. Its historical
planning estimate is `300 + 75 × N books + 350 × C core sections + 900 shared voice/interaction +
min(25 × index entries, 600)`. Both tools count nonempty level-two sections before `Loading depth`,
or legacy Capability headings. The 600 term only bounds the estimate. An inline Topic Index of about
**40 entries / 600 tokens** is likewise a navigation convention, not a maximum permitted size.

Remove redundant explanations and keep substantive distinctions. A necessary longer argument or
index is acceptable with its source-based rationale; do not reduce depth, delete useful examples or
ask to split solely to satisfy a number. Split or relocate material when task routing and readability
benefit. Actual host context limits remain separate resource constraints.

The budget CLI and library validator report length differences as advisories, including with
`reference_budget.py --strict`. Structural, input and integrity errors still fail. Current APIs use
`reference_guideline`, `GUIDELINE_AT_SECTIONS` and `MASTER_GUIDELINE`; legacy `cap` / `hard_stop` fields
and aliases remain for compatibility and carry no enforcement meaning.

## Tools

Seven first-party tools, stdlib only — nothing to install.

```bash
# preparing sources
python tools/build_corpus.py https://github.com/org/book --out corpus/book.md  # site/repo -> one file
python tools/probe_structure.py full_text.txt --source book.pdf               # where are the chapters?
python tools/clean_slice.py full_text.txt --range 4,2823 --stats-only         # what is this slice costing?

# checking output
python tools/reference_budget.py --sections 22               # conventional planning estimate
python tools/reference_budget.py my-library/ # compare actual sizes with advisory references
python tools/validate_library.py my-library/ # .agents layout and content contract satisfied?
python tools/scan_generated_skill.py my-library/.agents/skills/my-library --strict # injected instructions?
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
silently defeat the pre-generation cost gate on any Chinese, Japanese, or Thai source.

**`validate_library.py`** turns the "should" statements in `SKILL.md` into executable assertions against a
generated project: exactly one `.agents/skills/<name>/SKILL.md` exists, its directory matches frontmatter `name`, every reference file sits inside that skill's `references/`, every reference file
is reachable from the loading table, no loading link dangles, and the topic index honours the ≥2-book rule.
It reports core, index and reference sizes against advisory conventions without failing on length alone.
It accepts the new `Loading depth` table and warns on legacy book-router masters. It checks structure,
not whether the expert makes good judgments; Step 8 requires an editorial review against realistic requests
before Step 8.5 runs the tools.

**`scan_generated_skill.py`** scans a generated library for instructions aimed at the reading agent. This skill
reads documents it did not author and writes files a host agent later loads *as instructions* — a laundering path
that nothing else in the pipeline closes. See [SECURITY.md](SECURITY.md).

**`validate_skill.py`** audits a `SKILL.md` against the supported host compatibility profiles. Use
`--lens all` to check every profile, or `--help` to list the available options.

Architecture and design rationale: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Quality rules

1. Extract structure, not summaries
2. Preserve the author's exact terminology
3. Density over length — never pad
4. Front-load the most important content
5. Keep the always-loaded master lean; reference files load on demand
6. Never copy raw text — synthesize
7. Synthesize an expert’s reasoning and judgment; route to source depth by task
8. `name:` slugs are lowercase letters, digits, and hyphens only
9. State source content directly; preserve conditions and attribution, separate editorial additions, and review references against evidence before delivery

## Strict mode

For a pure structural distillation with zero cheatsheet residue, delete the `## Decision Rules & Judgment` section from the Step 7 template in `SKILL.md` and skip its bullet in the report. That is the only change needed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The short version: the prompt states contracts and the tools enforce them
— keep structural requirements and soft sizing guidance distinct. Changes to sizing guidance must match the
advisories in `tools/reference_budget.py`, `validate_library.py` and CI, with regressions showing that size alone
does not reject a source-supported artifact. Run the suite before opening a PR.

For generated projects that use MIT, include the verified copyright holder and year in the standard license text. The published repository validator rejects modified MIT terms or extra paragraphs in `LICENSE`. Explain license scope and any source exclusions in the generated README.

## License

MIT © 2026 Ariel Lee. [See LICENSE](LICENSE).

## Behavioral acceptance and reading audits

Full builds now freeze representative tasks before extracting methods and compare recorded
answers from the same model under a minimal role prompt, the generated core, and core plus
references. The suite covers application, inapplicability, disagreement and unsupported questions.
`tools/acceptance_suite.py` verifies records, retrieval traces and freshness, and reports per-task
scores and added value. Add-a-book runs preserve earlier tasks as regressions.

Reading beyond four times the output budget triggers an expenditure review. The new
`tools/reading_audit.py` separates unique source coverage from repeated reading and permits
question-driven verification. Each reference also audits source material outside the initial
framework list. Formats and commands: [Behavioral acceptance](docs/BEHAVIORAL_ACCEPTANCE.md).

The optional [evaluation runner](docs/EVALUATION_RUNNER.md) now executes isolated prediction
and blind grading, records actual retrieval and token usage, and seals run records that subsequent runs do not overwrite. Version 2 suites separate development from final scenario groups; final groups
are claimed once. A fourth, targeted-retrieval condition tests addressable canonical sections
against whole-book loading, with missed qualifications reported explicitly.
