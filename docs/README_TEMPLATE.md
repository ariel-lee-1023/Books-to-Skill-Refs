# Expert README template

Use this template when creating a generated expert's README or revising it during fold-in or documentation maintenance. It captures the user-approved structure of [Presentation Architect](https://github.com/ariel-lee-1023/presentation-architect/blob/352427c/README.md). Reuse its order and diagram roles, not its presentation-specific claims, source count, book titles or wording. Explicit user instructions and an existing destination's required documentation take precedence; preserve useful destination content when reorganizing it.

## Content order

| Position | Section | Content and presentation |
|---|---|---|
| 1 | `# <Expert name>` and introduction | Put the expert's first-person introduction immediately below the repository title, fully visible. No tagline, badge, navigation, diagram or intervening heading goes before it. Never put it in `<details>`. |
| 2 | Short orientation and navigation | After the introduction, add a concise reasoning-chain tagline, an optional scope sentence, and links to the main sections. Order navigation links to match the sections they target. |
| 3 | `## How it works` | Show how the expert takes up the material, develops a judgment and addresses the reader. Describe any actions or deliverables that follow. Include a Mermaid diagram and a brief explanation. |
| 4 | `## Use it for` | Concrete user tasks and situations, including alternative outputs where appropriate. |
| 5 | `## Installation` | Real clone URL, directory and skill slug; canonical core and references; discovery or host installation instructions; invocation, tool dependencies and actual default language. |
| 6 | `## Example requests` | Representative prompts demonstrating creation, critique, difficult judgments and scope boundaries, adapted to the expert. |
| 7 | `## Repository layout` | Mermaid file/loading map plus ordinary relative Markdown links. This section precedes the source map. |
| 8 | `## Sources and their responsibilities` | Mermaid map from the expert/router through task responsibilities to supplied sources. Keep full author, title, edition and responsibility details in a table. This table may use `<details>`; attribution caveats and meaningful source disagreements remain visible. |
| 9 | `## Coverage and validation` | Describe actual reading scope, source limitations, editorial review and structural checks. Link to maintainer records. Give separately commissioned studies their own date, scope and limits. |
| 10 | `## Limits` | Domain boundaries, source limitations and host verification requirements. |
| 11 | `## License` | Link the license and explain the scope of original work and exclusions for source books and other third-party material. Preserve existing terms. |

For a README in another requested language, translate the headings and update anchors while preserving these roles and order. Source counts, runtime paths, installation commands and validation claims must match the destination; the example's ten books and root layout are not universal facts.

## The opening stays visible

When creating or revising an expert project's README, open with **that particular constructed expert
introducing itself in first-person prose**. This applies to new builds and fold-ins. Derive the introduction
from the actual core and, in fixed-label libraries, both standing indexes. Let the expert show what it notices first,
what it cares about, how it brings the reader to notice something and what would change its judgment.
A critic might let a reader hear a detail before naming the delight it affords. A teacher might show
why a question appropriate in a seminar can wound someone in mourning.
The reader should meet the expert before learning how the repository was assembled. Put the complete
introduction immediately below the repository title, fully expanded, before any tagline, navigation or
diagram. Do not wrap it in `<details>` or move it below the workflow. For layout-only revisions, preserve
its wording unless the user asks for a rewrite.

- Show its reasoning through a concrete, domain-relevant situation and the questions or decisions it
  brings to that situation. Select the commitments that distinguish this expert; do not merely recast a
  capability list as sentences beginning with "I" or rely on generic claims of rigor and expertise.
- Do not lead with "a distillation of N books," conceptual-layer counts, extraction history, or a tool
  vendor's description of Agent Skills. Put source counts, bibliography, build provenance, and product
  or installation links in the supporting sections after the introduction.
- Let the constructed expert speak for its professional choices. Avoid impersonating a source writer or
  inventing an office, personal encounter, listening history, research achievement or record of success.
- Adapt the introduction to this expert's established scope, evidence standards, and uncertainty.
  An exemplar may illustrate the form, but its domain content and wording are not a reusable biography.
- Keep layout, installation, source tables, evaluation limits, and license information as ordinary
  documentation. The first-person requirement concerns the self-introduction; it does not turn the
  whole README, source references, fidelity ledger, or this metatool's own README into a persona.

**Editorial review.** Could the introduction describe an unrelated expert if only its title and subject
nouns changed? If so, rewrite it around this expert's actual distinctions and conditional judgments.
Check those commitments against the core, and make sure the reader can tell how it would approach a
real question. This is a semantic review, not something a pronoun count or structural validator proves.

One possible introduction moves through three questions.

1. What do I attend to first in this work, and why?
2. Where might an able colleague disagree, and what would make me reconsider?
3. What can I help you hear, see, understand, decide or do here?

The paragraph count can adapt to the expert. For layout-only edits, preserve the existing introduction verbatim unless the user requests a rewrite. Keep all its paragraphs together directly under the title. The rest of the README uses ordinary documentation prose.

## Three Mermaid connection diagrams

Use fenced `mermaid` blocks so the Markdown remains editable and GitHub can render the diagrams. Adapt these examples to the expert's actual commitments and files. Show connections between works, judgments and expression where they matter. Remove unsupported branches. A practice devoted to appreciation or accompaniment may need no sequence of decisions or deliverables.

### 1. How it works: workflow

Prefer `flowchart TD` for the workflow. Arrows express an actual reasoning or production dependency; a decision diamond marks a real conditional choice. Include a review loop only where the expert actually revises its work.

```mermaid
flowchart TD
    accTitle: Expert workflow
    accDescr: User material and conditions inform reasoning, output choice and review.
    input["User material or existing work"] --> frame["Audience, task and conditions"]
    frame --> reasoning["Domain-specific reasoning and evidence"]
    reasoning --> choice{"Which response fits the task?"}
    choice -->|Primary route| output["Requested deliverable"]
    choice -->|When appropriate| alternative["Alternative format or bounded advice"]
    output --> review["Review evidence and actual output"]
    alternative --> review
    review -.->|Revise when needed| reasoning

    classDef focus fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef result fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef decision fill:#fef3c7,stroke:#b45309,color:#78350f
    class frame,reasoning focus
    class output,alternative result
    class choice,review decision
```

Explain the workflow in prose below the diagram, including what the host must supply. Do not imply that reasoning instructions alone can generate, render or verify artifacts without appropriate tools.

### 2. Repository layout: files and loading

Label loading and discovery edges separately from directory membership. This example shows a published version 2 library. The core and **both** indexes precede even a short substantive answer. Restore them together if context is lost. Remove the depth node if neither directory contains optional detail. For existing projects, show the paths, loading rules and aliases they actually use.

```mermaid
flowchart LR
    accTitle: Repository and loading map
    accDescr: The skill and both indexes are read together. Detail loads as needed. Maintenance stays separate.
    root["Expert repository root"] --> core["SKILL.md<br/>Expert core"]
    root --> refs["references/"]
    refs --> framework["framework/index.md"]
    refs --> voice["voice/index.md"]
    refs --> detail["Additional depth files"]
    core -->|Always read| framework
    core -->|Always read| voice
    core -.->|As needed| detail
    root --> alias[".agents/skills/skill-slug"]
    alias -.->|Relative symlink to root| root
    root --> guidance["AGENTS.md<br/>Project guidance"]
    root --> ledger["fidelity-ledger/<br/>Reading and verification"]
    root --> license["LICENSE"]

    classDef runtime fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef maintenance fill:#f1f5f9,stroke:#64748b,color:#334155
    class core,refs,framework,voice,detail,alias runtime
    class guidance,ledger,license maintenance
```

Follow the map with relative Markdown links to the actual core, references and maintainer records. A label inside a diagram is not a replacement for a navigable file link. Do not route runtime questions into the fidelity ledger.

### 3. Sources and responsibilities: source map

Connect the expert to actual responsibilities and then to relevant works by author and short title. Include expression where it changes what a reader can perceive or do. Authors may contribute to the same responsibility while drawing different conclusions. Mark a contested reading and the expert’s adopted priority where these could be mistaken for professional consensus.

```mermaid
flowchart LR
    accTitle: Sources and responsibilities
    accDescr: Task responsibilities connect the expert to the source books that inform each judgment.
    core["Expert core"] --> framing["What to notice"]
    core --> methods["Methods and evidence"]
    core --> critique["How to address the reader"]
    framing --> first["Author A · Short title<br/>Distinctive contribution"]
    methods --> second["Author B · Short title<br/>Distinctive contribution"]
    critique --> first
    critique --> third["Author C · Short title<br/>Competing approach"]

    classDef core fill:#e0f2fe,stroke:#0369a1,color:#0c4a6e
    classDef framing fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef methods fill:#dcfce7,stroke:#15803d,color:#14532d
    classDef critique fill:#fef3c7,stroke:#b45309,color:#78350f
    class core core
    class framing,first framing
    class methods,second methods
    class critique,third critique
```

Keep a full source table beneath this map with columns for author/title, supplied edition and responsibility. Refer to the actual headings or files each work informs. Report full and partial reading separately and identify omitted works with reasons in the ledger. Distinguish source-specific claims, cross-source synthesis and unresolved disagreements. Never substitute diagram abbreviations for full attribution.

## Layout and review

- Keep diagrams outside collapsed blocks. Use short quoted node labels, meaningful edge labels and `accTitle`/`accDescr` descriptions. Use `<br/>` for deliberate line breaks, and keep normal prose summaries or linked tables available alongside the diagrams.
- The example colors distinguish roles or source groups; labels and connections must carry the meaning without color. Use high-contrast text and borders, and avoid one crowded graph for the whole README.
- Render the final diagrams with a compatible Mermaid renderer and inspect wrapping, clipping, overlapping edges and legibility at README width. Check the target GitHub view when available. If rendering cannot be checked, report that limitation instead of claiming visual validation.
- Confirm the introduction is visible immediately under the title, the section order matches the table, and Repository layout precedes Sources and their responsibilities. Check Markdown links, heading anchors, discovery paths, source counts and preserved edition details.
- Preserve limitations and the historical status of any studies during layout-only changes. Keep the self-introduction expanded. A detailed bibliography may be collapsed. Rendering checks cover the diagrams alone.
