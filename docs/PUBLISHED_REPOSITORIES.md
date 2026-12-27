# Published repository profile

Use this optional layout to distribute one expert as a standalone repository. It keeps the skill at the repository root and makes it discoverable through a relative symlink. The [default nested layout](../README.md#what-it-does) remains available for projects that store the skill under `.agents/skills/`.

Choose the destination from the task or workspace settings. When updating an existing project, follow its established structure and keep maintainer records separate from runtime references. Packaging and validation can be completed entirely locally.

## Deliverable layout

```text
<destination>/
├── SKILL.md
├── references/
│   └── reference-<source-slug>.md
├── AGENTS.md
├── README.md
├── LICENSE
├── .gitignore
├── .agents/
│   └── skills/
│       └── <skill-name> -> ../..
└── fidelity-ledger/
    ├── source-and-coverage-ledger.md
    ├── source-manifest.json
    ├── evaluation.md
    └── validation.json
```

`SKILL.md` and `references/` are the canonical runtime content. The relative directory symlink makes the root skill discoverable when the repository is opened as a project; it must resolve to that repository's root. Do not keep divergent root and nested copies. Hosts or checkouts that do not preserve symlinks can load the root skill directly or install the complete root skill/reference tree in their configured skill location.

Existing or task-relevant `.github/` CI scaffolding, `CHANGELOG.md`, and `NOTICE.md` are allowed at the repository root. They are project infrastructure and attribution, not runtime references; the nested-library contract and prohibition on per-book chapter folders remain unchanged.

The exact filenames within `fidelity-ledger/` may vary with the build; its directory name does not. It holds human-facing provenance and quality records, and is never included in the skill's task-triggered reference table. Domain answers load `SKILL.md` and the required reference files explicitly, not every Markdown file in the root. `AGENTS.md` may direct maintainers to the ledger when the task is repository maintenance.

## Existing libraries with descriptive filenames

Use the default filenames for new libraries. When an established root library needs its existing source names, cross-source guides, compatibility links or test infrastructure, commit an explicit `fidelity-ledger/published-layout.json`. Keep the bibliography and evidence in separate ledger files. An example with one source and one guide follows.

```json
{
  "version": 1,
  "sources": ["cost-of-capital.md"],
  "guides": ["comparison.md"],
  "aliases": {"old-cost.md": "cost-of-capital.md"},
  "support": ["tests"]
}
```

* List every canonical source or topic module, including files with the standard prefix. Each must pass the ordinary reference checks. The validator and budget tool measure the same set. The legacy JSON field `books` counts these modules. For a thematic module covering several works, report the underlying work count separately in the source ledger.
* Guides contain navigation or synthesis with a heading and body. They have their own token totals and cannot carry the reference template. Route every source and guide by its canonical path in Loading depth. Keep source and guide filenames flat, lower-case and hyphenated. A separate `topic-index.md` keeps its usual rules.
* An existing non-book evidence collection can list its entries in an optional `tables` array, such as `["field-observations/variants.md"]`. Each entry needs one directory level, a heading, a Markdown table with data and its own link from Loading depth. The validator reports these token costs separately. Extra files, symlinks, chapter folders, book metadata and deeper trees fail the check.
* A compatibility name must be a relative symlink to a listed source or guide, or to `../WORKFLOW.md` if declared. A second copy, alias chain, unreachable file, duplicate name, unlisted reference or escaping link fails validation.
* List only infrastructure the project actually ships. Supported directories include `tests`, `scripts`, `tools`, `demos`, `examples`, `evals`, `schemas` and `maintenance`. The [inventory reader](../tools/published_layout.py) lists the permitted root documents. Keep other skills and source modules out of those directories. A manuscript in `evals/results/` may include a chapter directory. Loading depth can point to a declared workflow or worked Markdown example. It must keep evaluation records, scripts and private notes out of answers.
* Static documentation and images may live under `docs/`. In a Git checkout the report identifies literal, ignored local `.work/`, `outputs/` and JSON artifacts only if Git confirms they contain no tracked or otherwise visible files. These paths receive no exemption in an exported tree. Check a clean export as well as the active checkout before publishing.

Run both commands below after an addition, removal or rename. Update the inventory, bibliography, provenance and loading links together. The nested profile remains unchanged. The inventory check cannot tell whether a source has been correctly classified, so reconcile the counts with the bibliography too.

```sh
python3 tools/validate_library.py PROJECT --layout published-repo --json
python3 tools/reference_budget.py PROJECT
```

## What to add

- **Runtime file languages:** choose the core language from the principal substantive corpus, and each reference language from that file’s actual source edition. Honor explicit choices at their stated scope and record them in the fidelity ledger. For a language correction, return to the source. Check the rendered headings and the prose, examples and decision rules against the [file language rule](../SKILL.md#writing-language-for-the-core-and-each-reference).
- **SKILL:** immediately after the title, state the actual distilled corpus language (or its principal language) as the default output language, unless the user explicitly selects another. Follow [the language writing standard](../SKILL.md#default-language-for-generated-skills), including translated and multilingual sources. Apply [natural use of sources](../SKILL.md#natural-use-of-sources-in-answers) in the core and review both an ordinary question and a request for evidence before delivery.
- **References:** apply the [direct-statement contract](../SKILL.md#required-direct-statement-references) to all new or revised source/topic modules: state views, reasoning, causal links and conditions directly; retain source locators, quotation attribution and historical actors' normal names. Keep editor-invented inferences and application advice in labelled maintainer notes outside runtime references. Apply this during creation and upgrades/fold-ins as well as before delivery.
- **README:** open with the particular constructed expert introducing itself in first person, following [the writing standard](../SKILL.md#writing-the-experts-readme-introduction). Show how it approaches real questions, makes domain-specific distinctions, weighs evidence, and revises judgments. Source counts and conceptual-layer summaries belong in later background sections, not the opening identity. Keep the introduction fully expanded immediately under the title. Follow the [README template](README_TEMPLATE.md) for content order and three Mermaid diagrams: workflow, repository/loading map, and sources by responsibility. Repository layout comes before Sources and their responsibilities. Retain installation using the real destination URL and skill slug, usage examples, full-title/author/edition source tables, progressive loading, coverage and validation, limits, and license scope. Keep these supporting sections as ordinary documentation. Avoid generic expert praise, invented personal credentials, and copying domain content from other projects.
- **AGENTS:** read the root skill at the start of a new domain conversation; follow its reasoning and loading triggers without requiring explicit invocation; follow the core's corpus-derived default output language and switch only on an explicit user language request; preserve source/evidence boundaries; let explicit user instructions and maintenance tasks take precedence over the default domain role.
- **`LICENSE`** — Preserve existing terms and third-party notices. For a new project, use the license selected for its original material. If it uses MIT, include the standard title, verified copyright holder and year, and unmodified permission and warranty text. Explain scope and third-party exclusions in the README's License section.
- **.gitignore:** editor and platform artifacts, temporary extraction/build output, and raw source material. Do not ignore the intended reference Markdown or fidelity ledger.
- **Fidelity ledger:** source editions and quality, recovery of damaged extractions, retained/compressed/dropped concepts, explicit cross-source synthesis, relevant source hashes without private absolute paths, editorial evaluation cases and their limits, and actual validation results.

Do not add a badge for a nonexistent workflow, fabricate evaluation runs, copy secrets or raw books, or invent current facts to fill the README. Use judgment about additional repository features; a website, CI deployment, or release is not required by this profile.

## Validation and publication

1. Run `python3 tools/validate_library.py <destination> --layout published-repo --json` and save the result to `<destination>/fidelity-ledger/validation.json`. This validates root content, required packaging files, the discovery alias, routing and reference layout, and reports advisory token-size comparisons without failing on length alone. When `LICENSE` declares MIT, it also checks the standard text, allowing line wrapping but rejecting extra scope text or altered terms. Nested libraries continue to use the validator without the profile flag.
2. Run `scan_generated_skill.py` on `<destination>/SKILL.md` and `<destination>/references/` separately. A scan over the entire repository would mix authored project instructions and maintainer documents with source-derived runtime material.
   Also complete the reference contract's evidence-based prose review for every produced or revised reference and record files, source locations, results and unresolved gaps in the existing source/coverage ledger. Verify direct statements, preserved reasoning and conditions, attribution, and the exclusion of unsupported editorial additions. Neither a clean scan nor structural validation proves this review; correct failures and disclose anything unverified before claiming compliance.
3. Resolve repository-relative Markdown links, check the expected source count and reference sections, verify symlink resolution and Git mode `120000`, and inspect tracked files for source or temporary material.
4. Review ordinary, ambiguous/conflicting, and outside-corpus questions. Check the opening language rule against the corpus and any explicit user choice, and reconcile host instructions. A question written in another language retains the default; an explicit output-language request overrides it for the stated scope. Also check the README introduction against the final expert core: it must express this expert's distinctive reasoning in first person, rather than merely announce the source collection. Apply the writing standard's unrelated-expert substitution check. Also apply the [README layout review](README_TEMPLATE.md#layout-and-review): visible introduction, section order, three accurate connection diagrams, rendered legibility, working links and preserved attribution. Record editorial review honestly; neither this review nor structural validation is an independent model benchmark.
5. If you move the validated project, check the destination first. Integrate changes only into the intended checkout, preserving its Git history and unrelated edits. Recheck relative links and the discovery symlink at the final location.

### Optional publication

For local delivery, report the output path, validation results, and any limitations. Publish only when authorized for the intended destination. Verify the remote and branch, review the diff, and commit only the intended files. Push without overwriting unrelated history, then compare the remote commit and tree with the local result. Report the remote URL on success. If publication fails, preserve the local result and report what remains incomplete.
