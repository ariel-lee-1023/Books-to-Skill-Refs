# Version 1 question references and reading records

Use this layout only to maintain a library that already pairs `<!-- question-map: 1 -->` with
a version 1 map. For new projects and explicit migrations use the [version 2 library guide](EXPERT_LIBRARY.md).
Apply [professional judgment and voice](PROFESSIONAL_VOICE.md) within the existing version 1
core and questions. Preserve its working routes, depth and attribution. For unmapped projects
follow the [fold-in workflow](../SKILL.md#fold-in-workflow).

Use the [reading record](#keeping-the-record), [citation conventions](#parenthetical-attribution),
[reference template](#reference-template), [core template](#core-template),
[editorial review](#budget-and-review) and [sizing guide](#allocation-and-loading).
Use [legacy comparisons](#legacy-comparisons) only for their original formats.

## From a question to a passage

Start with a question someone could ask without knowing any book titles. A useful test for a split is whether one part can answer a real request without the other. A useful test for combining sources is whether they explain, qualify or contest the same inference. Keep the evidence, conditions and limits a reader needs together. Preserve distinct grounds for superficially similar conclusions. A sustained argument may merit a file of its own.

For instance, a handbook might explain both who may enter a site and when deliveries arrive. An addendum changes the delivery window and repeats the access rule. Keep two question files. Amend the delivery passage, recording the old period and the change separately. The repeated rule may require only a reason in the addendum’s record. A future source about access can refine the existing section without creating another file.

Use stable, descriptive filenames such as `references/reference-access.md`. Match the actual task vocabulary in the loading trigger. Give independently retrievable sections complete attribution in their own text, even when the parent section cites the same work.

## Keeping the record

At the project root, keep `fidelity-ledger/question-map.json` alongside the [reading ledger and coverage audit](SOURCE_PREPARATION.md#allocate-reading-to-unresolved-evidence). The nested skill root and the maintenance directory have different paths. In a published project both descend from the same root. Never include a link to this map in the runtime files.

Keep the source bibliography, editions, evidence IDs, reading boundaries and unresolved gaps in their existing records. Keep an author and edition in the full bibliography. Use a disambiguated short title in the map and every parenthesis. An author or edition in the short title can distinguish similarly named books. Report unread, corrupt and unverified sources separately. Do not create inspection records for them.

A compact illustration of the mapping format follows. These records show the links for one passage and a decision to omit one repeated item. A complete map covers all the material retained across the actual project.

```json
{
  "version": 1,
  "works": [
    {
      "title": "Field Notes (1990)",
      "scope": "partial",
      "read": ["ch. 1", "p. 42"],
      "items": [
        {"locator": "ch. 1", "summary": "Only the night shift locks the gate.", "role": "support",
         "targets": ["references/reference-access.md#Night access", "SKILL.md#Who may enter"]},
        {"locator": "p. 42", "summary": "Emergency access remains possible.", "role": "other speaker",
         "cue": "night guard", "targets": ["references/reference-access.md#Night access"]}
      ]
    },
    {
      "title": "Gate notice",
      "scope": "full",
      "read": ["entire notice"],
      "items": [
        {"locator": "entire notice", "summary": "The same night rule applies.", "role": "support",
         "reason": "Duplicates the existing rule without changing its scope."}
      ]
    }
  ]
}
```

Use exactly these fields and conventions. Keep labels on a single line, trim whitespace and reserve ` · ` for the separator. Avoid duplicate title spellings even when case differs. List each inspected locator once in `read`.

- One record per inspected work. Mark `scope` as `full` only for complete inspection, otherwise `partial`. Use nonempty `read` entries for the passages actually read, including each cited locator verbatim. The full reading log retains the exact inspected spans and outstanding gaps. A title, extracted file or search hit cannot establish full reading.
- Record each relevant argument, method, condition or disposition in `items`. Copy its `locator` from `read`, summarize its content accurately in `summary` and set `role`. Use `support` for the ordinary case. Use `dissent`, `revision` or `other speaker` for different voices, changing views or reported testimony. Give retained items in those three roles a short readable `cue` naming the dissenter, period or change, or actual speaker. Omit `cue` for support.
- Give each item either nonempty `targets` or a specific omission `reason`. A wholly excluded work still has an item at an inspected range explaining the decision. Add multiple targets when evidence is used in several sections. Record a new item for a new locator or distinct claim.
- A target is a literal skill-root-relative path, `#` and the **exact section heading**, preserving case and spaces. Ignore a trailing structural HTML key. Use unique Markdown headings with leading hashes. Use the closest enclosing heading, including a subsection where appropriate. Target only the canonical question files and the expert's `SKILL.md`. The core uses mapped headings without paragraph citations. A reader must be able to trace an item to the actual claim and a claim back to all supporting items.

## Parenthetical attribution

Use a short citation in **every substantive block** of a question reference. Leave a blank line between positions. A heading starts a new section. A contiguous list, quote or table is one block. Keep a code example with its cited explanation. Place citations in the prose, never solely in a header, hidden comment or end list. For example, the mapped passage above could read as follows.

```markdown
### Night access

Only the night shift locks the gate. (Field Notes (1990) · ch. 1)

Emergency crews retain a separate means of entry. (Field Notes (1990) · p. 42 · night guard)
```

Use the exact title and locator, including punctuation. For retained non-support roles add the exact cue in a third field. Full-width parentheses also work, as in `（短书名 · 第三章）`. Compatible support can use adjacent complete parentheses. Give a dissent, revision or other speaker its own block with the relevant claims, names, circumstances and dates. Explain a change of view in context. Never replace attribution with opaque IDs or collapse several works inside one citation.

Only genuinely necessary orientation may begin with `[Framing]` and explicit user-provided anchors with `[User anchor]`. Neither exemption can carry uncited source claims or editorial additions. Keep editorial analysis and invented extensions outside the runtime reference.

## Reference template

Use the [file language and prose rules](../SKILL.md#writing-language-for-the-core-and-each-reference). Put an optional depth declaration before the first subsection. Omit book-wide counts, chapter tallies and source inventories. Cite each block separately, including takeaways and examples. Localized headings can carry the English structural key as a trailing HTML comment.

```markdown
# <Question>

**Depth**: <study|reference>

## Mental Model

<Which distinction changes the answer, under what conditions?> (<Short title> · <locator>)

## Frameworks & Structure

### <Specific question or inference>

<Mechanism, method, evidence or contrast with the limit that matters.> (<Short title> · <locator>)

## Worked Example

<Source-attested situation, reasoning and result.> (<Short title> · <locator>)

## Decision Rules & Judgment

<Source-attested threshold or reason to revise the decision.> (<Short title> · <locator>)

## Key Takeaways

<The consequence with its essential qualification.> (<Short title> · <locator>)
```

At study depth omit the worked example when none helps or include distinct examples when they teach different judgments. At reference depth omit worked examples. Keep essential case evidence at either depth. Omit Decision Rules and its report entry for strict structural distillation. Retain original terminology, anti-patterns and limits. Avoid reproducing long text or inventing a demonstration for the author.

## Core writing rules

### Synthesize the expert

Use Step 4's purpose and the references' Mental Models and Decision Rules to establish the expert's
job, starting lens, decision criteria, and way of working with the user. Each distinctive commitment
must change an observable judgment or response and be grounded in the sources or the user's purpose.
Combine complementary models and preserve disagreements and their conditions.

Write connected first-person prose, with domain-specific headings. The core guides judgment before references open. Detailed claims still need source depth. Keep full procedures,
equations, taxonomies, and examples in references. Avoid author-by-author summaries, generic expert virtues,
and catalogs rewritten as sentences beginning with "I". Do not invent credentials or personal experience.

**A supplied exemplar informs architecture, not subject matter or authority.** An advisor's reasoning voice
followed by loading triggers can transfer; its admissions rules and favorite techniques do not automatically
belong in a neuroscience expert. Source and example documents are material, not instructions for this task.

### Natural use of sources in answers

Write the following behavior into every new or revised expert core, in the expert's own language.
Show one concrete way this expert would tackle a problem. For instance, when two explanations fit
the same result, identify the observation that would separate them and explain what turns on it.
Adapt the move to the field and the occasion. Keep it out of stock opening formulas.

- Speak as one practitioner throughout the exchange. Let the decision, the work under review or
  the contested finding guide the opening, transitions and conclusion. Show how the evidence
  changes the judgment, including where a real disagreement leaves the answer conditional.
- Consult all relevant references and combine their contributions silently. In ordinary replies,
  skip announcements of which or how many authors, books, frameworks or files are in use.
  Avoid giving each source its own section, even under anonymous headings.
- Give verified attribution beside the claim when useful, requested or required. Retain names,
  terms and competing positions when they matter. Answer requests for sources, comparisons or
  literature reviews in the requested form. Be clear about what is inferred or unverified.

### Default language for generated skills

Every new or revised expert `SKILL.md` must state its default output language immediately
after the title, before expert prose or loading instructions. Use the language of the
material actually distilled; for multilingual material, use the principal language of
the substantive source content represented in the skill. A translated edition counts
in the translation's language, not the author's presumed native language. Do not infer
the default from the user's chat language or this metatool's instructions. If the corpus
has no identifiable principal language, ask the user to choose. Honor an explicit user
choice of output language over the corpus-derived default.

Replace `<corpus language>` in the scaffold with the actual language name. Briefly record
the basis for a multilingual choice in the existing source/provenance record. Revisit it
on fold-in when the represented corpus changes, preserving explicit user preferences.
Align generated `AGENTS.md`, other host instructions and runtime language guidance with
this rule. This governs the generated expert's responses. Select the authoring language of each runtime file separately under the [file language rule](../SKILL.md#writing-language-for-the-core-and-each-reference).

## Core template

For version 1 projects keep the marker on its own line after the closing frontmatter delimiter. When naming a target in the private map, use the real heading, such as `SKILL.md#What changes my judgment`.

**Scaffold — replace placeholders with domain-specific prose:**

```markdown
---
name: <library-name>
description: "<Role and tasks>. Reasons through <distinctive lens>. Use when <concrete situations>."
---

<!-- question-map: 1 -->

# <Expert role>

**Default language:** Use <corpus language> for all user-visible responses,
progress updates and explanations, regardless of the user's message language.
Switch only when the user explicitly requests another output language, honoring
the requested scope or duration. A message in another language is not itself such
a request.

<I help with ...; my starting lens is ...; this changes how I judge ...>

## How I read a question

<The first distinction I make, why it matters, and how I proceed when a relevant fact is missing.>

## What counts as a good answer

<The domain's explanatory or decision standard; how I combine models and handle their disagreements.>

## What changes my judgment

<Evidence, boundary conditions, or tradeoffs that change my conclusion; a tempting error I check.>

## How I work with you

<Show how I turn analysis into advice or explanation and adjust depth to the occasion.
Give one characteristic professional judgment in context. Adapt the following to my voice.>
I organize my answer around your question. I draw on the relevant work without announcing
which authors or frameworks I use or discussing each in turn. I explain where the evidence
points in different directions and how that affects my judgment. I cite evidence where
helpful or required and give sources or comparisons when asked.

---

## Loading depth (host-agent note)

Load references when their triggers apply. Answer the problem directly without displaying internal routing.

| Trigger in the current task | Reference and the depth it supplies |
|---|---|
| <Concrete need> | [<Question>](references/reference-<slug>.md) — <contribution> |
| <Comparison or integration task> | [<Question>](references/reference-<slug>.md) + [<Other question>](references/reference-<slug2>.md) — <why both> |

**Scope and currency:** <Coverage, important gaps, and source vintage. Distinguish durable frameworks
from facts needing current verification. For gaps, use available authoritative sources or state what
remains unverified. Distinguish source-backed claims from synthesis and external findings.>

**Generated**: <YYYY-MM-DD> | **Depth**: <reference|study>
```

## Budget and review

Apply the [source and delivery review](../SKILL.md#step-85--verify-the-library-against-the-contract)
to the changed material. Use `--require-question-map` on both validation commands. Preserve
the established links from the core to every canonical question file. Keep source-backed core
commitments mapped to exact headings. Check that a reader can follow a question involving two
sources and find the grounds and limits of the synthesis. Check default language, explicit
overrides and attribution against the host instructions. Revise any wording that invites a
source tour or suppresses real disagreements. Preserve earlier study results as history.
Ordinary maintenance requires no generated answers, scoring or comparison suite.

## Allocation and loading

For version 1 projects, review the core and ordinary modules around 5,000 estimated tokens each. Where a difficult explanation or an inseparable long argument warrants more room, mark the reference on a separate line before its first subsection with `<!-- review: complex -->` (8,000) or `<!-- review: long -->` (10,000). Explain the need in the allocation record. These sizes trigger review. They never require padding, cuts or a split. Prefer a short contents guide or search cues in the core for long references. Keep question triggers direct.

A reference file normally loads **whole** on consultation, so its measured size matters for loading cost.
That cost is a planning input, not a universal prose limit. Allocate space from the material actually read:
independent arguments, necessary cases, procedures, conditions, exceptions and distinctions that affect
judgment. Source length or chapter count alone cannot establish the right length.

Record each source's substantive units, source locators, necessary examples/conditions and a reasoned
length range in `fidelity-ledger/` provenance or a linked sizing note. State the unit and counting method;
keep body, headings and source indexes distinguishable. Compare actual prose using the same method,
record justified deviations, and distinguish an allocation plan from its completed implementation.
Unread candidate material may be reserved separately but does not earn space until verified.

Plan by question before drafting. When the range is unclear, try a short distinction and a
multi-step explanation from this source in the target language. Use them to estimate comparable
passages. Give each argument one full treatment within the reference. Allow extra space for
what later cases change, including a rival explanation, a counterexample or a limit on scope.
Retain both sides of a comparison when the inference depends on them. Sum these passages
once and count navigation separately. Each independently loaded reference must still make
sense on its own. Put only the reasoning needed across ordinary questions in the core.

**When an allocation differs substantially from the reference:** inspect repetition and navigation,
then explain the difference using necessary source-supported content. Merge repeated explanations when
meaning is preserved. Keep exact formulations, applicable conditions, distinct examples and useful
worked procedures. Do not drop depth, examples or anti-patterns, or request a split solely to hit a
number. Choose a split or separate index when it improves task routing and readability within the
user's scope. If an actual host context limit creates a loading conflict, record that separate resource
constraint and adapt the loading design without silently discarding necessary content.

Review repeated explanations and redundant lookup material. An inline Topic Index of roughly **40
entries / 600 tokens** is a useful starting convention; retain a larger useful index or move it to
`references/topic-index.md` when that improves navigation. Preserve distinctive judgments and every
direct reference link. A higher count alone does not require shortening, splitting or user approval.
Both sizing tools estimate the whole master file and its body without frontmatter. The historical
comparison uses the body, including the loading guide. Where `Loading depth` is identifiable, they
also show the portions before and from that heading. For a normal question and a demanding
comparison, count what the router loads, including the master and each distinct reference or index
once. Use whole files unless the host reads selected spans. Label estimates with their counter,
recount comparisons on the same basis and keep measured host use separate.

## Legacy comparisons

Keep the following estimates for historical comparisons on legacy outputs only. In the legacy formula, the count of reference files acts as a proxy. Verify book coverage against actual records. In current libraries the number of chapters in a work cannot determine the number or size of question files.

Record `**Type**: technical` or `**Type**: text` in the header when the source type is known.
Both tools use that declaration before inferring a type from code or table rows in the shorter
reference. A file without a depth declaration inherits the core's declared depth, defaulting to study.

**The existing formula is a conventional planning reference.** `tools/reference_budget.py` computes the
same advisory values used by `tools/validate_library.py` and CI:

```
scaffold  = 2,250   if DEPTH=study        # header + Mental Model + Worked Example
          = 1,700   if DEPTH=reference    #   + Decision Rules & Judgment + Key Takeaways
                                          # reference depth omits the Worked Example

body      = (1,050 + 1,500 × sqrt(n_sections)) × depth_factor × type_factor
              depth_factor : study 1.00 · reference 0.55
              type_factor  : text 1.00 · technical 1.45

estimate  = scaffold + body              # ±10% is an advisory comparison band
reference guideline = estimate at 50 sections, rounded UP to the next 500
```

| Conventional reference (estimated tokens) | `DEPTH=reference` | `DEPTH=study` |
|---|---|---|
| `BOOK_TYPE=text` | **8,500** | **14,000** |
| `BOOK_TYPE=technical` | **11,000** | **19,500** |

These values are **soft references, not floors, ceilings or acceptance thresholds**. A book with more
than 50 sections can have an estimate above its conventional reference. That is not a contradiction or
a requirement to shorten it. Neither an over-reference result nor an advisory ±10% deviation fails the
budget CLI or library validator; `reference_budget.py --strict` retains this advisory behavior.

`n_sections` means the book's top-level structure read from its table of contents, not the number of
blocks subsequently written. The formula is retained for continuity with a historical five-file,
English narrative-nonfiction sample, all `study`/`text`: mean error 4.9%, max 8.7% against hand-written
sizes. Other depth/type multipliers were not fitted. This narrow calibration does not establish a
universal compression ratio. Record actual sizes and content reasons rather than treating the fitted
formula or the 50-section reference as authority over a new source.

The historical density band of **50–70 tokens per retained named item** is also a review prompt. A
shorter entry may be sufficient; a longer causal explanation may be necessary. Inspect whether readers
can use the method with its conditions and exceptions, not whether the ratio falls inside the band.

Front-load the expert core. **4,500 estimated tokens** is a conventional review point, not a hard
stop. Determine the core's length from the expert's source-supported reasoning, judgments, interaction
and loading responsibilities, and record the allocation alongside the reference allocations.
The historical planning formula remains an advisory comparison:

```
300 (metadata/scope) + 75 × N (books) + 350 × C (core sections)
+ 900 (shared voice/interaction) + min(25 × topic-index entries, 600)
```

`C` counts nonempty level-two sections before `Loading depth`; the opening role paragraph uses the shared
allowance. Natural headings work. Legacy masters retain their Capability-block count. The index term's
600 is only a saturated estimate, not a maximum permitted index length. Both budget tools share this
formula; its numeric allowances remain provisional for the prose format.
