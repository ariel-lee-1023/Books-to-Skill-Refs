# Books-to-Skill-Refs

[Build a domain expert](SKILL.md) who can show a reader what to notice, how to judge a difficult case and when to change course.

| Choose | When you have | What you get | Source records |
| --- | --- | --- | --- |
| [Books-to-Skill-Refs](https://github.com/ariel-lee-1023/Books-to-Skill-Refs) | Books and documents about a practice | A domain expert who can weigh competing approaches | `fidelity-ledger/` |
| [Persona-Distiller](https://github.com/ariel-lee-1023/Persona-Distiller) | One person’s documented public record | A perspective grounded in that person’s judgments and voice | `transworld-identity/` |

Both tools produce an agent skill with a core, two standing indexes and optional depth. Ordinary builds include source review and offline checks. Research requires a separate request.

[Quick start](#quick-start) · [Output](#output) · [Updates](#updating-an-existing-skill) · [Verification](#verification) · [Maintenance](#maintenance)

## What it does

A critic and a conductor might learn from the same orchestration books. The critic wants a listener to hear how a change of colour carries a scene. The conductor needs to know whether that colour will reach the back of the hall. Give the skill the work you want the expert to do, along with the books.

The [professional voice guide](docs/PROFESSIONAL_VOICE.md) asks three questions.

- What would qualified peers expect each other to notice? Look for real objections and corrections.
- What did one writer discover that even a dissenter could use? Keep the discovery precise and the disagreement visible.
- When several judgments are defensible, which possibility will this expert explore first? Give a reason and show what would change it.

Those choices shape both **framework** and **voice**. If a critic admires a climax because the strings are still muted, the critic can help a listener follow the sound straining against that restraint. “A distinctive effect” loses the reason for the praise. The critic can have a taste of their own without borrowing a writer’s memories of attending the concert.

## Quick start

### Requirements

Use a host that supports `SKILL.md` and Python 3.10 or later. The included extractor reads text, Markdown, reStructuredText, AsciiDoc, HTML, DOCX, EPUB and RTF with the standard library. Install additional software only for the formats you use.

| Format | Requirement |
| --- | --- |
| PDF | `python3 -m pip install pypdf` or a layout-aware backend such as `pymupdf` or `pdfplumber` |
| MOBI, AZW, AZW3 | [Calibre](https://calibre-ebook.com/download) with `ebook-convert` on your path |

### Installation

For a host that discovers skills under `~/.agents/skills/`, clone the complete repository into an unused directory. Substitute your host’s skill directory if needed.

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/ariel-lee-1023/Books-to-Skill-Refs.git ~/.agents/skills/books-to-skill-refs
cd ~/.agents/skills/books-to-skill-refs
python3 scripts/extract.py --check
```

Keep `docs/`, `bookrefs/`, `scripts/` and `tools/` alongside [SKILL.md](SKILL.md). The last command surveys support for all formats. Extraction checks the dependencies needed by the selected inputs.

### Usage

Give one of these requests to your agent. Replace the example paths with your own. The skill accepts files, folders and globs.

| Task | Example request |
| --- | --- |
| Build a library | Use `books-to-skill-refs` on `~/books/orchestration/` to build `score-critic`. Help a listener trace a change of colour through a scene. |
| Inspect first | Analyze `~/books/strings.pdf` and `~/books/winds.epub` with `books-to-skill-refs`. Report what each can contribute and any gaps. Stop before writing the library. |
| Add a book | Use `books-to-skill-refs` to add `~/books/rehearsal.epub` to the existing `score-critic` library. Keep its layout. |

A full build follows Steps 0–9. Analysis stops after Step 3 and may create temporary extraction files. The agent estimates work by source before generation and flags material changes in cost or scope. For a structural analysis alone, keep the supported distinctions and omit advice about how to act.

## Output

### Generated library

A new [version 2 library](docs/EXPERT_LIBRARY.md) starts with the following layout. The examples of deeper files are optional.

```text
<library-name>/
├── .agents/skills/<library-name>/
│   ├── SKILL.md
│   └── references/
│       ├── framework/
│       │   ├── index.md
│       │   └── mechanisms.md
│       └── voice/
│           ├── index.md
│           └── texture.md
└── fidelity-ledger/
    ├── question-map.json
    └── reading-ledger.json
```

A [published repository](docs/PUBLISHED_REPOSITORIES.md) keeps the canonical `SKILL.md` and `references/` at its root. The discovery link `.agents/skills/<library-name>` points to `../..` and matches the declared skill name. Include the project instructions, README and license.

In both layouts, place `<!-- question-map: 2 -->` on its own line outside the generated core’s frontmatter. Record each work’s reading scope, contributions or reason for omission in `fidelity-ledger/question-map.json`. Several works may inform one heading. A single passage can support distinct judgments and choices of expression. Keep the records outside the expert’s loading instructions.

### How the expert speaks

The [core](SKILL.md#step-8--write-the-expert-core-and-loading-instructions) gives a connected first-person account of the expert’s choices, taste, evidence and willingness to revise. State the [default language](SKILL.md#writing-language-for-the-core-and-each-reference) immediately below the title. Follow the principal language of the substantive material used unless the user specifies otherwise. Check each file against the edition actually read.

In [ordinary answers](SKILL.md#natural-use-of-sources-in-answers), combine the evidence in one voice. Cite a source to clarify a judgment, document a claim or answer a request for attribution. Preserve disagreements and identify the speakers when that affects the answer.

The generated expert’s README opens directly beneath its title with a fully visible [first-person judgment](SKILL.md#writing-the-experts-readme-introduction) in a concrete situation. Put installation details and book counts later. The [project template](docs/README_TEMPLATE.md) uses three Mermaid diagrams for the workflow, repository layout and source responsibilities, in that order.

## Optional depth

Before the first substantive reply, even a short one, read the full core and **both** `index.md` files. Reload lost context. The core ends with `## Loading depth (host-agent note)`, which links to both indexes and explains when to open more.

| Family | Standing question | Available depth files |
| --- | --- | --- |
| `framework/` | What matters here and how should we decide? | `lenses.md`, `inquiry.md`, `mechanisms.md`, `decisions.md` |
| `voice/` | How can I help this person hear or see it? | `stance.md`, `architecture.md`, `texture.md` |

Create only the files the sources warrant. A new question can be a heading in an existing file. A small library may need only the indexes.

## Updating an existing skill

Open the core, loading instructions and source records first. Follow the [fold-in workflow](SKILL.md#fold-in-workflow). A correction to a precondition may change only framework. A better way to direct a listener’s attention may change only voice. A local illustration may leave both indexes intact. Record the reading in every case.

Keep the flat files and map of a [version 1 library](docs/QUESTION_REFERENCES.md). Record additions separately for older libraries without maps. Preserve declared [descriptive filenames, guides and aliases](docs/PUBLISHED_REPOSITORIES.md#existing-libraries-with-descriptive-filenames). Migrate only on request and with evidence that accounts for the existing material.

## Verification

### Source review

State supported reasoning directly. Keep the actors, speakers, technical terms, conditions, chronology and uncertainty. Give each substantive depth block a short attribution such as `(Field Notes · p. 42)`. An index can synthesize without parentheses. Keep the citation and speaker’s role next to a dissent or revision. Identify quotations precisely and document editorial priorities in the ledger. See the [reference contract](SKILL.md#required-direct-statement-references) and [biographical arguments](docs/BIOGRAPHICAL_ARGUMENTS.md).

For full reads, [work in bounded windows](docs/READING_WINDOWS.md). The agent checks what was displayed and records a finding. The tool compares the returned text with the source. Reconcile the reading records with the initial plan, actual files and contributions. Both version 2 checks require complete receipts for works marked `full` and flag reviewed works missing from the map.

Follow the [coverage audit](docs/SOURCE_PREPARATION.md#allocate-reading-to-unresolved-evidence) for unresolved questions. Check each changed passage in context. Two accurate citations to different recordings can still make a reader think they describe a single performance.

### Structural checks

Run these commands from the tool directory for a nested version 2 project. Replace the path and skill name with the actual values.

```sh
PROJECT=/path/to/score-critic
SKILL_ROOT="$PROJECT/.agents/skills/score-critic"
python3 tools/validate_library.py "$PROJECT" --require-fixed-labels
python3 tools/reference_budget.py "$PROJECT" --require-fixed-labels
python3 tools/scan_generated_skill.py "$SKILL_ROOT/SKILL.md" --strict
python3 tools/scan_generated_skill.py "$SKILL_ROOT/references" --strict
```

For a published repository, set `SKILL_ROOT="$PROJECT"` and add `--layout published-repo` only to `validate_library.py`. On both the validator and budget commands, use `--require-question-map` for mapped version 1 projects or omit both version flags for unmapped legacy work. Review scanner findings with the [security guide](SECURITY.md).

### Research

Ordinary builds finish with source review, package checks and runtime scans. Only a separately requested study uses the [behavioral comparison protocol](docs/BEHAVIORAL_ACCEPTANCE.md) or [evaluation runner](docs/EVALUATION_RUNNER.md). Keep previous results with the edition they describe.

## Maintenance

### Preparing sources

Follow the [source preparation guide](docs/SOURCE_PREPARATION.md) for extraction, chapter checks and reading costs. Run the commands from this repository, substituting the source and working paths.

```sh
python3 tools/build_corpus.py /path/to/book-repo --dry-run
python3 tools/build_corpus.py /path/to/book-repo --out corpus/book.md
python3 tools/probe_structure.py full_text.txt --source book.pdf
python3 tools/clean_slice.py full_text.txt --range 4,2823 --stats-only
```

- **Consolidate one work.** The extractor starts a new source for each file. For a book split across a site or repository, compare the dry run with the contents page before combining it. Follow nested tables of contents. A top-level list can miss most chapters.
- **Check chapter boundaries.** `probe_structure.py` compares six approaches, including DOI and numbered headings. A run of cross-references can look like a chapter list. Verify the proposed divisions against the book.
- **Clean a copy.** Remove navigation, repeated quiz options and page furniture on a working slice. Keep the original `full_text.txt`, headings and table rows intact.
- **Estimate by script.** `count_tokens.py` accounts for languages where a whitespace count misses much of the text. See the [architecture guide](docs/ARCHITECTURE.md).

### Output sizing

Use the same counting method for planned and actual sizes. Record the source evidence, units and reasons for differences in the ledger. The version 2 report’s `standing_tokens` includes the core and both indexes. `depth_tokens` sums all optional files. For a particular question, add only the extra files actually read, once each.

Review ordinary files around 5,000 estimated tokens and sustained arguments at their declared review points. Size notices remain advisory even with `reference_budget.py --strict`. Preserve the examples and qualifications the evidence requires. The host’s actual context limit still matters.

<details>
<summary>Legacy estimates and compatibility fields</summary>

Use `python3 tools/reference_budget.py --sections 22` for a historical comparison. The old formula used the source’s own section count.

```text
scaffold = 2,250 study | 1,700 reference
body     = (1,050 + 1,500 × √n_sections) × depth_factor × type_factor
            depth: study 1.00 · reference 0.55    type: text 1.00 · technical 1.45
estimate = scaffold + body                      # ±10% advisory comparison band
reference guideline = estimate at 50 sections, rounded up to the next 500
```

| Book type | Reference | Study |
| --- | ---: | ---: |
| Text-heavy | 8,500 | 14,000 |
| Technical | 11,000 | 19,500 |

The fit covered five English narrative nonfiction files at study depth, with a mean error of 4.9%. The other multipliers were extrapolations. Treat the older density of 50–70 tokens per retained item as a historical observation.

The core’s legacy review point was 4,500 estimated tokens. Its planning formula was `300 + 75 × N reference files + 350 × C core sections + 900 + min(25 × index entries, 600)`. Count nonempty level-two sections before `Loading depth` or legacy Capability headings. The old inline index convention was roughly 40 entries or 600 tokens.

Reports separate the body from frontmatter and show loading instructions separately when identified. Rounding can introduce a one-token difference. The budget command also reports the Frameworks share. The active guidance uses `reference_guideline`, `GUIDELINE_AT_SECTIONS` and `MASTER_GUIDELINE`. The old `cap` and `hard_stop` fields remain as compatibility aliases.

</details>

## Scope and limitations

A successful check establishes the tested file structure, links and records. Whether the evidence supports a judgment and whether the expert addresses someone well still require a reader. Disclose partial reading and gaps. Keep raw sources and temporary files outside the published project.

## Contributing

Follow [CONTRIBUTING.md](CONTRIBUTING.md). Keep instructions, validators and CI consistent. Changes to size guidance need a regression showing that size alone cannot reject supported work. Run the software checks from the tool directory.

```sh
python3 -m unittest discover -s tests -v
python3 tools/validate_skill.py SKILL.md --lens all
python3 tools/validate_library.py tests/fixtures/good-library
```

## License

[MIT](LICENSE) © 2026 Ariel Lee. The license covers this tool’s original material. Source works retain their own rights. For a generated MIT project, verify the holder and year, keep the standard terms intact and describe source exclusions in its README.
