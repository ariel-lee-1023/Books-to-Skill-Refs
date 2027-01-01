# Published repository profile

Use this optional layout to distribute one expert as a standalone repository. It keeps the skill at the repository root and makes it discoverable through a relative symlink. The [default nested layout](../README.md#generated-library) remains available for projects that store the skill under `.agents/skills/`.

Choose the destination from the task or workspace settings. When updating an existing project, follow its established structure and keep maintainer records separate from runtime references. Packaging and validation can be completed entirely locally.

## Deliverable layout

```text
<destination>/
├── SKILL.md
├── references/
│   ├── framework/
│   │   └── index.md
│   └── voice/
│       └── index.md
├── AGENTS.md
├── README.md
├── LICENSE
├── .gitignore
├── .agents/
│   └── skills/
│       └── <skill-name> -> ../..
└── fidelity-ledger/
    ├── question-map.json
    ├── reading-ledger.json
    ├── coverage-audit.md
    └── validation.json
```

New [version 2 projects](EXPERT_LIBRARY.md) keep a single canonical `SKILL.md` and `references/` at the root. Add supported depth files beside either index as needed. Mark the core with `<!-- question-map: 2 -->` on its own line outside frontmatter. The relative discovery symlink resolves to the repository root. On hosts without symlinks, load the complete root skill and reference tree directly.

For domain work read the core and both indexes before the first substantive answer, including a short one. Restore them if context is lost. Use the core's task-specific links for additional depth. Exclude `fidelity-ledger/` from runtime loading. Keep project infrastructure such as existing `.github/` workflows, `CHANGELOG.md` and `NOTICE.md` separate from the runtime tree.

## Existing libraries with descriptive filenames

For legacy and [version 1](QUESTION_REFERENCES.md) projects only, use an explicit `fidelity-ledger/published-layout.json` when preserving existing source names, cross-source guides, compatibility links or test infrastructure. The fixed version 2 tree does not take an alias manifest. Keep the bibliography and evidence in separate ledger files. An example with one source and one guide follows.

```json
{
  "version": 1,
  "sources": ["cost-of-capital.md"],
  "guides": ["comparison.md"],
  "aliases": {"old-cost.md": "cost-of-capital.md"},
  "support": ["tests"]
}
```

* List every canonical source or topic module, including files with the standard prefix. Each must pass the ordinary reference checks. The validator and budget tool measure the same set. The published inventory’s `sources` lists canonical question filenames. The question map records works inspected and retained independently. In legacy reports `books` is a module proxy and the actual work count may be unknown.
* Guides contain navigation or synthesis with a heading and body. They have their own token totals and cannot carry the reference template. Route every source and guide by its canonical path in Loading depth. Keep source and guide filenames flat, lower-case and hyphenated. A separate `topic-index.md` keeps its usual rules.
* An existing non-book evidence collection can list its entries in an optional `tables` array, such as `["field-observations/variants.md"]`. Each entry needs one directory level, a heading, a Markdown table with data and its own link from Loading depth. The validator reports these token costs separately. Extra files, symlinks, chapter folders, book metadata and deeper trees fail the check.
* A compatibility name must be a relative symlink to a listed source or guide, or to `../WORKFLOW.md` if declared. A second copy, alias chain, unreachable file, duplicate name, unlisted reference or escaping link fails validation.
* List only infrastructure the project actually ships. Supported directories include `tests`, `scripts`, `tools`, `demos`, `examples`, `evals`, `schemas` and `maintenance`. The [inventory reader](../tools/published_layout.py) lists the permitted root documents. Keep other skills and source modules out of those directories. A manuscript in `evals/results/` may include a chapter directory. Loading depth can point to a declared workflow or worked Markdown example. It must keep evaluation records, scripts and private notes out of answers.
* Static documentation and images may live under `docs/`. In a Git checkout the report identifies literal, ignored local `.work/`, `outputs/` and JSON artifacts only if Git confirms they contain no tracked or otherwise visible files. These paths receive no exemption in an exported tree. Check a clean export as well as the active checkout before publishing.

Update the inventory, bibliography, provenance and loading links together after an addition, removal or rename. Reconcile module counts with the actual works inspected. A file list alone cannot establish source coverage.

## What to add

- **SKILL.md** opens in the expert's first person with the [default language](../SKILL.md#default-language-for-generated-skills) immediately below the title. Follow the [file language rule](../SKILL.md#writing-language-for-the-core-and-each-reference) and [natural use of sources](../SKILL.md#natural-use-of-sources-in-answers). Record specific language choices or overrides in the ledger. Correct affected prose from the source editions.
- **References** follow the [direct-statement contract](../SKILL.md#required-direct-statement-references). Preserve conditions, exact locators, speaker distinctions and historical actors. The [professional voice guide](PROFESSIONAL_VOICE.md) explains when an expert's own expression carries a substantive distinction. Keep invented source claims and unsupported application advice out of the runtime.
- **README.md** introduces the expert in [first person](../SKILL.md#writing-the-experts-readme-introduction) immediately below the title, fully visible. Show what the expert notices, values and would reconsider in a concrete situation. The [README template](README_TEMPLATE.md) covers section order, three Mermaid diagrams, installation, usage, limitations and licensing. Document the actual loading paths before the sources and their responsibilities. Use the real destination URL when available.
- **AGENTS.md** instructs the host to follow the core and loading rules for domain work without requiring explicit invocation. For version 2, explicitly require the core and both indexes before the first substantive reply. Respect the default language, explicit user instructions, source boundaries and maintenance requests.
- **LICENSE** retains existing terms and third-party notices. For a new MIT project, include the standard title, verified copyright holder and year, and unmodified permission and warranty text. Explain scope and third-party exclusions in the README's License section.
- **.gitignore** excludes editor artifacts, build output, temporary extractions and raw books. Keep the runtime Markdown and intended ledger files visible to Git.
- **Fidelity records** document editions and source quality, repaired extractions, actual reading scope, contributions and omissions, the grounds for synthesis and unresolved disagreements. Record source hashes where applicable without private absolute paths. Save real verification results. Retain historical studies under their original scope. No behavioral suite or evaluation report is required for delivery.

Avoid badges for nonexistent workflows, secrets and unsupported claims. A website, CI deployment and release are optional.

## Validation and publication

Run from the tool repository with `PROJECT` set to the destination. The example is for a new version 2 project.

```sh
python3 tools/validate_library.py "$PROJECT" --layout published-repo --json --require-fixed-labels
python3 tools/reference_budget.py "$PROJECT" --require-fixed-labels
python3 tools/scan_generated_skill.py "$PROJECT/SKILL.md" --strict
python3 tools/scan_generated_skill.py "$PROJECT/references" --strict
```

For a version 1 project, replace `--require-fixed-labels` with `--require-question-map` in both checks. Omit that flag for an unmapped legacy project. Follow the existing profile unless an evidence-based migration was requested.

1. Save the validator result to `fidelity-ledger/validation.json`. Confirm packaging, links, reference structure, loading costs and applicable license checks. For a declared MIT license, the validator permits line wrapping and rejects changed terms or extra scope text. Sizing is advisory.
2. Inspect scan findings. Review changed material against the actual sources and record checks, locations, omissions and residual uncertainty. Look closely at who speaks, who is addressed and what changed a judgment. The tools cannot certify the accuracy of those choices.
3. Verify repository-relative Markdown links, source counts, discovery link resolution and Git symlink mode `120000`. Inspect tracked files for temporary or raw source material.
4. Reconcile language and loading directions across the core, host instructions and README. An explicit language request overrides the default within its stated scope. Read the introduction against the finished expert. Apply the [README layout review](README_TEMPLATE.md#layout-and-review) to section order, diagrams, links and attribution.
5. If moving the validated project, check the destination first. Integrate only into the intended checkout, preserving Git history and unrelated edits. Recheck relative links and discovery at the final location.

### Optional publication

For local delivery, report the output path, validation results, and any limitations. Publish only when authorized for the intended destination. Verify the remote and branch, review the diff, and commit only the intended files. Push without overwriting unrelated history, then compare the remote commit and tree with the local result. Report the remote URL on success. If publication fails, preserve the local result and report what remains incomplete.
