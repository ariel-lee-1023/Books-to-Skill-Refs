# Changelog

## Unreleased

- Revisit confirmed neighbors of a gap with `read_window.py context` without changing
  the ledger. Exclude failed and clipped events from historical line counts. Protect
  the input text and source inventory from accidental replacement during a preview.
- Check visible headings, wrapped links and adjacent blocks consistently. Review the
  evidence left under a heading after replacing an example. Keep the language of the
  field in framework depth when adapting the format to a different practice.

- Compare the active reading ledger with the work map in both directions. A reviewed
  work needs a disposition even if all its findings were omitted. Reject empty, NUL or
  ambiguous inputs and flag identical text filed under different titles. Preserve ordinary
  version 2 receipts and allow documented editions sharing the same extracted text.
- Ignore hidden and example-only routes, check the final loading section and recognize
  simple Markdown formatting in visible headings. Require prose with a cited contribution.
- Check the turn between sources for a change of object or version. Compare compressed
  descriptions with the closest rival case, and make cross-file comparisons findable
  from the standing texts alone.

- Revisit reader notes and gaps in source order with `reading_audit.py --notes TITLE`.
  Trace changes of judgment to their original objects and check the names in exhibits
  against the prose before shortening an account. Follow quotations into other supplied
  works and distinguish a reported objection from a comparison the editor makes.
  Check endnote attributions before counting an unnamed speaker as another witness.

- Verify returned reading windows against the frozen text, resume from missing bytes and compare the final inventory with the planned works and current files. Keep historical line counts separate from confirmed coverage. Both library checks now reject unsupported full reads in version 2 maps.

- Build one new practitioner from a collection. Distinguish professional expectations, insights even a dissenter could learn from, and the expert's chosen priorities. Preserve the expression that lets another person discover what matters.
- Introduce the [version 2 library](docs/EXPERT_LIBRARY.md) with two standing indexes and optional depth by function. Both CLIs check fixed paths, routes and source contributions. They report standing and optional costs separately. Retain version 1 question maps, legacy layouts and historical evidence on ordinary updates.
- Keep reading, coverage and source review in ordinary delivery. Reserve scenario generation, recognition and grading for commissioned research.

- Moved the detailed extraction commands into [Source preparation](docs/SOURCE_PREPARATION.md), kept the reading and review requirements in the core, and aligned the discovery link with the declared name.

- Added inventories for existing root libraries with descriptive filenames, synthesis guides, evidence tables, aliases and supporting tools. The published validator checks membership, routes and relative links. Both measurement commands use the same sources and honor declared source type and inherited depth.

- Make all output-length conventions advisory: retain the reference-file, core and Topic Index
  numbers as planning references, with source-based allocations and documented deviations.
  Remove mandatory cutting, depth reduction and approval requests triggered solely by those
  numbers; preserve structural, source-integrity and actual resource constraints.
- Align sizing tools, validation and CI so a length advisory never fails, including the budget
  CLI's compatibility `--strict` mode. Share reference type detection, report oversized files
  even when section metadata is absent, and retain legacy cap names only as compatibility aliases.

- Align source-reference prose with persona-distiller's direct-statement contract: preserve reasoning, causal conditions and attribution without author-reporting frames, keep editor-invented extensions outside runtime references, and require recorded evidence review during creation, upgrades/fold-ins and before delivery. Update the reference template, project instructions and published-repository checks.
- Added a reusable expert README template with ordered sections and Mermaid workflow, repository/loading and source-responsibility diagrams. Keep first-person introductions expanded directly below the title and repository layout before sources; route new builds, fold-ins and README maintenance to the template.
- Keep MIT license files limited to standard license text and copyright notices; put scope and third-party exclusions in the README. Record Ariel Lee as the local author and validate declared MIT text in published repositories, including regression coverage for appended scope notes.
- Require generated skills to state a corpus-derived default output language immediately after the title, with explicit user overrides. Align the writing scaffold, fold-in review and published host instructions; translated editions use the translation language and multilingual corpora use their principal language.
- Added a README self-introduction standard for constructed experts: first-person, domain-specific reasoning grounded in the final core, with source counts and build provenance moved to supporting sections. Applied it to new builds and fold-ins through the skill, project instructions, and published-repository editorial review.
- Added an optional HTTP evaluation runner with isolated prediction contexts, controlled retrieval, separate blinded grading, human dispute review and sealed run records. Final scenario groups cannot be reused in the run registry.
- Added section-addressed retrieval experiments that compare whole-book and targeted loading by criterion score, missed qualifications, retrieved text and provider token usage. Development tasks now guide compression; final acceptance requires verified run records.
- Recorded three-condition behavioral acceptance suites, add-a-book regression guidance, evidence-directed reading alerts with unique/repeated coverage accounting, and audits outside the initial extraction list.


All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added — project-specific published repository profile

- Recorded the user's standing build-and-publish preference in `AGENTS.md` and `docs/PUBLISHED_REPOSITORIES.md`, using Cognitive Neuroscience Expert as the layout exemplar.
- Published builds use canonical root `SKILL.md` and `references/`, project guidance, README, license, a relative discovery symlink, and maintainer records named `fidelity-ledger/`.
- Added explicit `--layout published-repo` validation while retaining the existing nested-library default and checks. Generated repositories under `outputs/` are ignored by the metatool's Git repository.

### Changed — generated masters now lead with an expert reasoning core

- Step 8 now synthesizes a domain-specific working voice and judgment from the sources, followed by a task-triggered `Loading depth` table. The bibliography-style opening and mandatory Topic Index are removed from the default template.
- Per-book references retain their layout and extraction discipline. Fold-in updates loading triggers and revises the core only when the new source changes its judgment or boundaries.
- The validator accepts expert masters, retains legacy-router validation with a migration warning, and preserves missing-link and orphan checks. Both budget tools count naturally titled core sections through one shared helper; numerical limits are unchanged.
- Added a representative expert-format fixture and regression coverage for routing, legacy compatibility, empty cores, and budget agreement.

### Changed — generated libraries now include their Agent Skills project wrapper

- Full builds now emit `<library-name>/.agents/skills/<library-name>/SKILL.md` plus `references/`, so the outer project can be opened directly by a compatible agent host without copying or symlinking the skill.
- The validator and budget tool now accept the outer generated project, discover exactly one nested skill, and require the inner directory name to match the `name` in `SKILL.md`.
- Human-facing provenance or fidelity documentation, when present, belongs at the project root outside `.agents/`; only runtime material is placed in the nested skill.

### Added — folding into existing repos, and a host-facing/human-facing directory-split rule

Both gaps surfaced from the same real case: distilling books into a *pre-existing* skill repository that
had its own architecture (a core-voice file, its own trigger-loaded module convention, and its own
maintainer-facing sourcing/fidelity file) rather than a fresh `books-to-skill-refs`-shaped library.

- **New "Folding into a pre-existing, differently-shaped skill repo" section (`SKILL.md`).** Modes 1–3
  all assume the library either doesn't exist yet or was built by this tool. There was no guidance for
  the common case where the user names an existing, differently-shaped repo and wants book-derived
  content folded in by *that* repo's own template and extension protocol. The new section says explicitly
  to carry over the extraction discipline (structure over summary, exact terminology, density, no verbatim
  copying, the coverage check) while dropping this tool's own output contract, file-naming pattern, and
  Fold-in Workflow mechanics — and to say so plainly in the summary given to the user, rather than let it
  read as an incomplete or malfunctioning run.
- **New "Host-facing modules vs. human-facing documentation" directory-split rule (`SKILL.md`, `README.md`).**
  A library can accumulate two different kinds of file: modules a host trigger-loads into its own voice,
  and documentation written for a human maintainer (sourcing, fidelity notes, a staleness ledger, known
  gaps, the extension protocol) that no host should ever load automatically. These must never share a
  directory — the maintainer-facing kind belongs at the generated project root outside `.agents/` (e.g.
  `<library-name>/fidelity-ledger/`), never inside the runtime skill. The one-question test: would a host ever load
  this file automatically because a trigger fired? This tool's own default one-file-per-book output
  contract does not itself need a maintainer-facing file, so this rule is stated as guidance for libraries
  that grow one (including fold-ins) rather than as a change to Step 6/8's directory creation.

### Changed — the reference-file and master budgets are computed, not looked up

Step 7 was a 2x2 lookup table and Step 8 a formula missing a term. Measured against a five-book
library, both were wrong in ways that a real run would not surface.

- **`tools/reference_budget.py` (new)** — the single definition of both budgets; `validate_library.py`
  and CI import it, so the prose and the enforcement cannot drift apart. CLI computes a single book's
  budget, the master budget, the per-cell cap table, or measures a whole generated library.
- **Step 7 is now `scaffold + (1050 + 1500*sqrt(n_sections)) * depth * type`.** Three defects fixed:
  the old per-section allowance priced the blocks you *write* (which the cut order tells you to merge
  to hit the budget, so it could never bind); per-section cost is not constant but falls as sections
  rise, so a linear allowance over-budgeted thick books by ~60%; and the table contradicted itself —
  a 26-section technical book at study depth had an unsatisfiable spec, with no rule saying which
  constraint won.
- **Caps are derived, not asserted** — each is the budget at 50 sections rounded up to the next 500,
  so a budget can never exceed its own cap. Text/study is unchanged at 14,000; the other three cells
  move by 5-11%.
- **Step 8 gains a capability term.** The old `400 + 50xN + index` had no term for the Voice, opening
  protocol, Capability and Standing-rules blocks — 2,299 of 3,158 measured tokens — so it read 3.3x
  under and a correct master looked wildly over budget. Now `300 + 75xN + 350xC + 900 + index`, hard
  stop raised 3,500 -> 4,500, with an ordered valve list ending in "ask about splitting the library".
- **CI enforces it** — a conforming fixture must pass `--strict`, a new over-budget fixture must fail,
  and a property check asserts no cell's budget can exceed its own cap.

Calibrated on five files from one library, all `study`/`text`: mean 4.9% / max 8.7%. The `reference`
and `technical` multipliers are back-solved from the replaced table's midpoints, not fitted — there is
no data for those cells, and `SKILL.md` says so.

### Added — tooling for sources that are not already single files

Three gaps that a real ten-source run hit, each now a module with a CLI and tests.

- **`bookrefs/corpus.py` + `tools/build_corpus.py`** — consolidate a multi-file source into one
  file, in the order the project declares. Step 1 assumed documents on disk; sources
  increasingly arrive as a repository, a documentation site, or a list of chapter URLs, and
  because `extract.py` fences per *file*, a directory of 51 chapter pages became 51 "books".
  Ordering reads `_toc.yml` (Jupyter Book) or `index.rst` toctrees (Sphinx), and **Sphinx
  toctrees are followed recursively** — measured on a 287-page source, a flat read of the root
  reached 56 files (19%) against the recursive walk's 265 (92%). Files on disk that the declared
  order never mentions are reported, not silently swept in. Fetching (shallow `git clone`,
  `--urls-from`) uses `subprocess` and `urllib`; no new dependency.

- **`bookrefs/probe.py` + `tools/probe_structure.py`** — candidate chapter boundaries for
  sources whose headings `structure.py` cannot see. It recognises dialects ("Chapter 7",
  "第三章"), which converted academic PDFs do not use: they mark chapters with a publisher DOI
  suffix, an `Abstract` block, `11.2 SECTION TITLE`, or a markdown level. Across ten mixed
  sources the canonical count matched the true chapter count in one. Six strategies run and are
  scored for chapter-plausibility. Deliberately a probe, not a detector — a run of prose
  cross-references is evenly spaced too — so it prints every strategy for checking against a
  real table of contents.

- **`bookrefs/denoise.py` + `tools/clean_slice.py`** — strip boilerplate from a reading slice
  and report the saving. Step 2.6 bounds *how much* is read but not what is in it: PDF page
  markers and `Link:` runs, rST directives, site navigation, and quiz blocks that repeat every
  option once per answer. On one measured chapter the quiz block was ~250 of 460 lines. Those
  tokens come out of the 4x input budget. Runs on a copy of a span, **never** on
  `full_text.txt`, since parsers preserve `#` headings and pipe rows for `structure.py` and the
  Step 3 tripwire; the table filter drops only mostly-empty or separator rows, and
  `filter_repeats` exempts pipe rows so the two cannot compose into a table deleter.

- **`SKILL.md`** — new Step 1a for site/repo sources; Step 2.6 gains slice cleaning with the
  in-place prohibition stated; Step 3 gains the probe, and now says plainly that its own grep is
  a fallback whose hits can be entirely prose cross-references.

- **Tests** — 133 to 205 cases, covering recursive toctrees, cycles, caption inheritance,
  natural sort, HTML parts converted rather than embedded raw, the canonical detector's blind
  spot, scoring behaviour, and the table-conservatism promise end to end.

### Changed — the output layout is now the Agent Skills convention

Generated libraries were flat: `SKILL.md` and every `reference-*.md` as siblings in one
directory. They now follow the layout hosts actually expect — **`SKILL.md` at the root and
every reference file under `references/`**.

The flat shape was solving the wrong problem. What this design rejects is nesting *within* a
book's material — a folder per book, a `chapters/` split, separate glossary/patterns/cheatsheet
files — and none of that requires putting reference files beside `SKILL.md`. It only cost
compatibility: `references/` is where Claude Code, Copilot CLI and Amp look for supporting
files, and a library that invents its own shape is harder to install, harder to read, and fails
anyone's expectations about what a skill directory looks like.

- **`SKILL.md`** — output contract, Step 5 slugs, Step 6 `mkdir`, Step 7 write paths, the Step 8
  router template and its overflow valve (`references/topic-index.md`), Step 9's report, and the
  fold-in workflow all target `references/`.
- **`tools/validate_library.py`** — the layout check inverts: `references/` is now the one
  permitted subdirectory, and a `reference-*.md` left at the library root is an **error** with
  the `git mv` that fixes it. Router links are matched on the path relative to the library, so
  a link missing the `references/` prefix is reported with a "did you mean" hint rather than as
  two unrelated failures. The topic-index spill valve moves to `references/topic-index.md`.
- **Fixtures and tests** — `good-library` and `bad-library` restructured; `bad-library` gains a
  stray root-level reference file so the migration error stays covered.

**Migrating an existing library**: `mkdir -p references && git mv reference-*.md references/`,
then prefix every router link and topic-index target with `references/`. `validate_library.py`
names both steps if you miss one.

### Added — first-party extraction runtime (Tier 1)

The project no longer depends on another skill to run. `scripts/extract.py` and the
`bookrefs` package replace the external engine entirely.

- **`bookrefs/parsers/`** — text/markdown, HTML, DOCX, EPUB and RTF are parsed with the
  **Python standard library alone** (`zipfile`, `xml.etree`, `html.parser`); PDF uses
  whichever of pymupdf / pdfplumber / pypdf is installed; MOBI/AZW shell out to calibre.
  Five of eight format families therefore need nothing installed, which is also what makes
  the suite runnable in CI without network access.
- **`bookrefs/structure.py`** — chapter and ToC detection across five heading dialects:
  English and European chapter words, standalone Roman numerals, CJK `第N章/回/卷/节/篇/讲`
  with Chinese numerals and full-width digits, CJK markdown headings, and Thai. Prose
  cross-references ("Chapter 6 explores…") are rejected by a heading-plausibility gate.
- **`bookrefs/tokens.py`** — the canonical token estimator; `tools/count_tokens.py` is now
  a CLI over it, so the extractor's metadata, the cost gate, the caps and the validator
  cannot drift apart.
- **`bookrefs/sanitize.py`** — normalisation plus an untrusted-input boundary: invisible and
  bidi-override characters are stripped, and a `SOURCE:` fence forged *inside* a document is
  neutralised so one source cannot impersonate another. The marker is broken rather than
  deleted, keeping the tampering visible.
- **`bookrefs/dependencies.py`** — `--check` reports each format family with a remedy, and
  the preflight only complains about formats the current batch actually contains.
- **Richer `metadata.json`** — now carries `mode`, `token_method`, `path`, per-source
  `start_line` / `end_line` (so callers stop re-deriving fence boundaries), and a
  `failures[]` list. One corrupt or DRM-protected source no longer sinks the run.
- Parsers preserve structure rather than flattening it: DOCX `Heading N` styles and HTML
  `<h1..h6>` become markdown headings, tables become pipe rows, `<pre>` becomes a fenced
  block — the exact signals `structure.py` and the technical/text tripwire read.
- Legacy Chinese encodings (gb18030, Big5-HKSCS) and RTF `\uN?` escapes are decoded, so a
  Chinese document does not silently extract as mojibake or as nothing.

### Added — verification and engineering (Tier 2)

- **`tools/scan_generated_skill.py`** — advisory scan of a generated library for
  instructions aimed at the reading agent: instruction and identity overrides, system-prompt
  references, concealment, credential solicitation, shell/network egress, claimed authority.
  This closes a laundering path — text that is untrusted data inside a PDF becomes trusted
  instruction text once distilled into a file an agent loads. New Step 8.5 runs it.
- **`tools/validate_skill.py`** — audits a `SKILL.md` under a `claude`, `copilot` or `amp`
  lens. The project claimed cross-agent compatibility and never checked it.
- **`SECURITY.md`** — the threat model, the three places the boundary is enforced, and an
  explicit list of what the project does *not* do (no sandboxing, no network, no DRM
  circumvention, no OCR).
- **`docs/ARCHITECTURE.md`**, **`CONTRIBUTING.md`**, **`pyproject.toml`** (no required
  dependencies; `pdf` / `pdf-layout` / `all` extras; `bookrefs-extract` entry point).
- **CI** — a 3-version Python matrix, both validators, both scanner fixtures, and an
  end-to-end extraction smoke test asserting that CJK chapter detection, ToC detection and
  token counting have not regressed.
- Test suite grown to **131 cases**. DOCX and EPUB fixtures are built at test time
  (`tests/builders.py`) rather than committed as binaries, so they stay reviewable in a diff
  and a test can vary them — a shuffled EPUB spine, a `Heading 2` style.

### Changed — Tier 1/2 follow-through

- **`SKILL.md` Steps 1 and 2 now invoke the first-party runtime.** The bootstrap block that
  told users to `git clone` another repository is gone; there is nothing to install.
- **Step 2.5 no longer distrusts `estimated_tokens`.** The runtime's own estimate is
  script-density based, and `metadata.json` records `token_method` so the check is
  falsifiable rather than assumed.
- **Step 2 documents the fence-forgery defence** and the `failures[]` behaviour.
- **NOTICE.md rewritten.** The runtime dependency is gone and no code from the earlier
  upstream is present or called. The one debt removing the dependency does *not* settle is
  now stated plainly rather than left implicit: the numbered Step 0–9 skeleton, the three
  modes, the cost gate, the `BOOK_TYPE`/`DEPTH` questions and the Quality Rules' ordering
  and phrasing are derived from that project's `SKILL.md` prose, and stand until rewritten.
- README requirements, install steps and tool documentation updated to match.

### Added

- **`tools/count_tokens.py`** — token estimation that segments by script density instead
  of by whitespace. The extractor's `estimate_tokens` is `len(text.split()) / 0.75`, which
  counts space-delimited words; Chinese, Japanese and Thai prose has none, so a measured
  1,080-character Chinese passage estimated as **1** token against a realistic ~720. Step
  2.5's cost gate would have shown `~0K` and collected approval for a run costing orders of
  magnitude more. Stdlib only.
- **`tools/validate_library.py`** — validates a *generated* library against the contracts
  in `SKILL.md`: flat directory, every reference file reachable from the router, no dangling
  router links, the topic index's ≥2-book rule, the master's scaling budget and 3,500 hard
  stop, and each reference file against its Step 7 cap for its detected type and declared
  depth. `ERROR` exits non-zero; `WARN` does not.
- **`tests/`** — 38 stdlib `unittest` cases plus conforming and deliberately broken library
  fixtures. Includes a regression test asserting the CJK undercount cannot return.
- **Step 8.5 — Verify the library against the contract.** Runs the validator before
  reporting success; a library that has not been verified must not be reported as done.
- CI now runs the unit tests, requires the good fixture to pass and the bad fixture to
  fail, and prints this skill's own always-loaded token cost.
- README documents both tools and how to run the tests.

### Fixed

- **Step 2.6's chapter probe now matches CJK headings.** It was ASCII-only
  (`Chapter|CHAPTER \d+`) while the extractor detects `第N章 / 第N节 / 第N讲` and reports
  them in `chapters_detected` — so on a Chinese book the extractor parsed correctly, the
  probe found zero offsets and Steps 3 and 7 had no section boundaries to work with.
- **`.gitignore` no longer blanket-ignores `/scripts/`.** It was added to keep a vendored
  copy of the upstream engine out of the repository, but it would also have silently
  swallowed a first-party extractor written here. Only `/book_to_skill/` — a name that can
  only be upstream's — stays ignored.
- CI's relative-link sweep skips `tests/fixtures`, whose broken links are the fixtures.

### Changed

- **Per-reference-file budget now scales with book size** (Step 7). The flat per-book
  constants (2,000–7,000 tok) were unsatisfiable for long books: the section template
  grows with chapter count while the budget did not, so a 30-section book spent its
  entire budget on a skeleton. Replaced with a per-section allowance, a book-level target
  range, and a hard cap per `DEPTH` × `BOOK_TYPE` cell.
- **Master `SKILL.md` budget is now a formula, not a constant** (Step 8):
  `400 + 50 × N + index (≤600)`, hard stop 3,500. The old flat ~2,500 held to roughly 30
  books, then bound; the router table is inherently O(N) and needed to scale with it.
- **Sliced reading is unconditional** (Step 2.6). The inherited ">50k tokens" threshold
  assumed one book per file; with N books concatenated into `full_text.txt`, a full read
  always pulls in the N−1 books not currently being written, at any size.
- Quality Rule #5 now states that reference files load *whole*, which is why Step 7's cap
  is hard while its range is only a target.
- Step 2.5 cost estimate updated to the new master formula and to per-book budgets scaled
  by section count.

### Added

- **Cut order for over-cap books** (Step 7): drop to reference depth → merge thin sections
  → trim minor sections → never cut exact framework formulations or `Decision Rules &
  Judgment` → ask the user before splitting a book across sibling files.
- **Coverage check as the acceptance criterion** (Step 7): every framework/principle/
  technique found in Step 3 must appear in the reference file or be explicitly recorded as
  dropped with a reason. Coverage is satisfied before compressing toward the range.
- **Input budget per book** (Step 2.6): cumulative reading stays ≲ 4× that book's output
  budget, with `SOURCE:` fence boundaries computed once and each slice read exactly once.
- **Topic Index overflow valve** (Step 8): past the 3,500 hard stop, the Cross-book Topic
  Index moves to a sibling `topic-index.md` loaded on demand; the router table never
  spills. Router grouping by theme past ~30 books. Fold-in re-checks the budget since `N`
  grows by one.

## [1.0.0] - 2026-07-22

### Added

- Initial release of the `books-to-skill-refs` agent skill.
- Multi-book batch distillation: one run over N sources produces one flat library.
- Flat output contract — a master `SKILL.md` router plus one `reference-<book-slug>.md`
  per book, all siblings in a single directory (no `chapters/`, no per-book subfolders).
- Cross-book Topic Index in the master `SKILL.md`, with a ≥2-book inclusion rule and a
  ~40-entry / ~600-token ceiling to bound growth.
- Three modes: Full build, Analyze only (report, write nothing), and Add-a-book fold-in.
- Per-book cost estimate presented before any generation, gated on user confirmation.
- Extractor preflight in Step 1 with bootstrap instructions, so a missing dependency
  fails immediately instead of mid-run.
- Misclassification tripwire: probes each text-mode book for indented code blocks and
  pipe-tables, and offers a technical-mode re-extract for that book alone.
- Per-book output budget matrix across `DEPTH` (reference/study) and `BOOK_TYPE`
  (text/technical).
- Strict mode switch — remove `## Decision Rules & Judgment` for a pure structural
  distillation.
- Slug collision policy: disambiguate by author and concept rather than by numeric suffix.

### Notes

- The extraction engine is reused unchanged from
  [`book-to-skill`](https://github.com/ariel-lee-1023/book-to-skill); this project only
  changes the output shape.
- Cost figures in the skill reference 2025 model pricing and should be re-checked over time.

[Unreleased]: https://github.com/ariel-lee-1023/books-to-skill-refs/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/ariel-lee-1023/books-to-skill-refs/releases/tag/v1.0.0
