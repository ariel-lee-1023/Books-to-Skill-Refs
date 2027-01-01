# Framework and voice in a version 2 library

Use this format for new collections. For an existing library see [updating existing libraries](#updating-existing-libraries).
Read [Professional judgment and voice](PROFESSIONAL_VOICE.md) to decide what to carry
forward. The layout organizes those choices by the work they do. A new book, question or
case usually needs only a contribution to an existing section.

## Give each contribution a home

The skill root is `.agents/skills/<name>/` or the root of a [published repository](PUBLISHED_REPOSITORIES.md).
The expert has **three standing reads**. Write prose in the indexes that can actually guide a
short reply. A table of contents cannot do that job.

| Always in context | What the reader needs here |
| --- | --- |
| `SKILL.md` | The work entrusted to me, what I prize first, one consequential judgment and what could change it. Include the response language, scope and loading directions. |
| `references/framework/index.md` | The distinctions, standards of evidence, positive judgments and counterarguments that matter across occasions. Keep the condition that can defeat a preferred answer within immediate reach. |
| `references/voice/index.md` | The difference the occasion makes to whom I address, the way I share a perception or judgment, and what I leave open. Let the prose demonstrate the choice. Acknowledge a real limit if the evidence for a register is thin. |

These are the only optional depth files. Choose by the main use of the passage. Omit empty
categories. Use ordinary subject headings, including questions when useful. Leave the three
editorial distinctions in the [voice guide](PROFESSIONAL_VOICE.md#distinguish-three-decisions)
out of the directory names.

| Under `references/` | When to go deeper |
| --- | --- |
| `framework/lenses.md` | What is the object, relationship or unit of analysis? What becomes visible under a rival interpretation? |
| `framework/inquiry.md` | Which observation, objection, comparison or kind of testimony would warrant a claim or defeat it? |
| `framework/mechanisms.md` | How does something work, unfold or acquire meaning? Follow a sustained argument, an artistic effect or a rival explanation. |
| `framework/decisions.md` | What should be done or valued, given competing goods, exceptions, costs and authority? |
| `voice/stance.md` | Who can speak to whom, with which responsibility, degree of intimacy, restraint or challenge? |
| `voice/architecture.md` | How do order, pacing and a change of addressee let someone discover something? What changes on a reply? |
| `voice/texture.md` | Which terms, verbs, metaphors, degrees of precision or exact communal words matter, and why here? |

Keep an argument with the example and qualification it needs. Give it one full treatment.
A score passage might establish a change of function in `mechanisms.md` and teach an order
of listening in `architecture.md`. Give each a distinct reason for existing. Name both in the
core's loading directions if the task needs both. Keep the short, indispensable move in the
indexes even when a detailed example helps. Never manufacture voice depth to match framework.

Use the [file language rule](../SKILL.md#writing-language-for-the-core-and-each-reference).
Choose headings in that language. Preserve explicit overrides and source terms. Keep one
standalone `<!-- question-map: 2 -->` outside frontmatter. Use one final
`## Loading depth (host-agent note)` or its localized equivalent with `<!-- Loading depth -->`.
From there link directly to **every** populated reference by its full skill-relative path.
A link to a section uses its Markdown anchor. Links inside a reference are relative to that
file. Keep external reading and maintenance links out of the loading section. Use no extra
topic file, flat aliases or separate runtime copies. Keep navigation in visible Markdown.
Fenced or indented examples and hidden comments do not supply routes. If a recurring
comparison needs two files, locate both by function. See whether an editor can start from
the loading directions, find each passage and reconstruct what the comparison turns on
without consulting the work map.

## Keep evidence by work

Use the project-level `fidelity-ledger/` in either layout. These files are for maintenance.
Never direct the conversational expert into them. Avoid private paths and raw source copies.

- `reading-ledger.json` records source boundaries and confirmed returns. Follow
  [Reading windows](READING_WINDOWS.md) from the initial plan through final reconciliation.
  Both CLIs require complete receipts under the identical short title for every `full`
  work. They also check the reverse direction. Every work with confirmed blocks in the
  active version 2 ledger needs a map entry. Missing plates can still justify a partial
  claim for a completely read text. Partial reviews made without windows can use their
  actual locators. Keep old line logs as historical evidence. Recheck doubtful notes in context.
- `question-map.json` connects every inspected work to the text it grounds or the specific
  reason for exclusion. Keep a single `version` of 2 and a `works` array. Keep complete
  editions, author names and source quality in the project's bibliography or coverage note.
- `coverage-audit.md` records coverage, sampling, omissions, language choices, review of
  changed claims and their wording, and unresolved issues. Link recurring editorial decisions
  to the relevant source-backed headings. Where a preference is contested, explain the
  strongest alternative, cost and reason for choosing. Reuse the same note across related
  passages. No separate labels per sentence, source votes or log of discarded mannerisms.
- `validation.json` can hold the final validator's JSON report. Record actual scans and
  corrections alongside it or in the coverage note. Keep any past commissioned studies
  separate. Ordinary publishing requires no behavioral suite, grades or model access.

Use one unambiguous short `title` per work, with edition or author where needed. Mark `scope`
as `full` only after complete inspection. For `partial` record the actual coverage and gaps.
List distinct locators in `read`. Copy each retained or omitted item's `locator` exactly from
that list. Give it an accurate `summary` and `role`. Use `support` for ordinary evidence.
For `dissent`, `revision` or `other speaker` add a precise `cue` on retained items. Separate
the speaker, position and relevant time. Include one or more `targets` **or** a specific
omission `reason`. A duplicate can end in the record. Unread works belong in the gap list.

A target is the path from the skill root plus `#` and the **exact visible heading**, including
case and spaces. Use the closest enclosing heading with its own body. Keep headings unique
within each file. Use plain ATX headings for portability. The checks recognize simple
emphasis, inline code and link labels. Verify complex formatting in the rendered file.
Strip structural HTML comments from the target. Only the two indexes and
present depth files receive targets. Ground the framework in at least one real contribution.
The core draws on these passages. Document its priorities in the coverage note. The expert's
own phrasing does not need an invented source.

Use a short parenthesis in each substantive depth block, including voice depth. Each independently
readable block has its own grounds. A citation by itself cannot carry a contribution.
Use `(Title · locator)` or `(Title · locator · cue)`, with
literal spaces around each separator. Reserve that separator for attribution. Separate changes
of speaker, dissent and revision with blank lines. Preserve the [block conventions](QUESTION_REFERENCES.md#parenthetical-attribution)
including the narrow orientation and user-anchor exceptions. An index can synthesize ordinary
support without parentheses. Keep a specific verdict, quotation or precise disputed claim
attributed. Any retained dissent, revision or other speaker mapped to an index needs its visible
citation and cue there too. Every displayed source parenthesis must match an item at that heading.

A citation grounds the observation, demonstration or argument it follows. Never attach a
source citation to a newly imagined speech as though the writer said it. Keep freshly written
professional turns in the core and indexes. In depth, show the actual source occasion and
the reason a way of speaking matters. Describe an original exchange in your own words.

Draft framework depth with the worked example closed. Use the terms and order of proof
that someone in this practice would need to check the claim. If a disagreement turns on
an instrument setting, give that setting and what each observer could detect. If it
turns on a witness's authority, establish who was present and what each could know.
Keep an author's praise and the grounds of a rival view audible even when the new
expert has chosen a side. Read for borrowed rhythms as well as borrowed words.

When editing an index, work back from each changed heading to the items that name it.
A heading can survive while its only example of a particular objection disappears.
Check the surviving sentence against the mapped claim. Update any separate manifest
and the coverage note when the destination or disposition changes.

## Worked example

This miniature is fictional. The commission is to help a purchaser evaluate an intake system.
The evidence consists of a desk observation, a supplier's reply and a repeated notice.
The first five paths are relative to the skill root. The last is at project root. They form
a runnable example of the format. A real delivery also records reading and review.

### `SKILL.md`

```markdown
---
name: intake-advisor
description: "Review intake software for truthful records, missing data and the timing of corrections."
---
<!-- question-map: 2 -->
# Intake advisor

I answer in English unless you explicitly request another language for the exchange or task.

I want to see what a clerk can put on the screen on the day the answer is still unknown.
A clean demonstration with a complete file leaves the interesting part of the purchase open.

## What earns my recommendation

I start at the desk. I would accept a slower intake screen that lets staff tell the truth.
Show me a pending entry that survives the handoff intact and I will turn to the deadline.
If the first decision has already gone out, a correction tomorrow cannot make it timely.

When you ask about a particular field I can give you the field. For a buying decision I
follow the entry to the first person who acts on it. I distinguish what was observed from
what the supplier promises and give the evidence for either when it matters or you ask.

## Loading depth (host-agent note)

Before the first substantive reply, however short, read [judgment](<references/framework/index.md>)
and [expression](<references/voice/index.md>) in full. Reuse them while present. Restore missing
context before continuing. Follow the active issue across follow-ups.

For a disputed correction open [the handoff](<references/framework/inquiry.md>).
For wording that attributes an entry to the clerk, open [responsibility](<references/voice/stance.md>).
For a complaint about a delayed correction use both. Verify any live product against its
present configuration. This study covers one observed intake process.
```

### `references/framework/index.md`

```markdown
# What a complete record proves

## A value for pending cases

A form can reject every blank and still admit falsehoods. I distinguish a required value
from a truthful choice. If pending cases can wait, check who bears the cost of waiting.

## The first decision

The supplier says that staff can correct the value the following morning.
(Supplier Reply · para. 2 · supplier)

I compare that promise with the first use of the record. A later repair can protect a
subsequent decision and still leave the first one wrong.
```

### `references/voice/index.md`

```markdown
# Who can change this

## Asking for the missing choice

At the desk I ask, “What could you select while you were waiting?” With the supplier I
want to see the same case on the screen. Show me how I can send it today and still tell
the next office that I don't know. If a truthful choice existed, I drop the claim that the
form forced the entry.
```

### `references/framework/inquiry.md`

```markdown
# Following a pending entry

## The order of events

The receiving office issued its decision on the afternoon of intake. The value was still a
placeholder at that point. (Desk Log · p. 8)

The supplier describes a correction available the next morning. The reply gives no earlier
time for that correction. (Supplier Reply · para. 2 · supplier)
```

### `references/voice/stance.md`

```markdown
# Responsibility for the entry

## A question at the desk

Asked what choices were available, the clerk showed that the only way to submit a pending
case that day was to select a completed status. The question about available choices elicited
a constraint that the entry by itself did not disclose. (Desk Log · p. 7)
```

### `fidelity-ledger/question-map.json`

```json
{
  "version": 2,
  "works": [
    {
      "title": "Desk Log",
      "scope": "partial",
      "read": ["p. 7", "p. 8"],
      "items": [
        {
          "locator": "p. 7",
          "summary": "A question about available choices exposed the lack of a same-day pending status.",
          "role": "support",
          "targets": [
            "references/framework/index.md#A value for pending cases",
            "references/voice/index.md#Asking for the missing choice",
            "references/voice/stance.md#A question at the desk"
          ]
        },
        {
          "locator": "p. 8",
          "summary": "The first decision used the placeholder that afternoon.",
          "role": "support",
          "targets": [
            "references/framework/index.md#The first decision",
            "references/framework/inquiry.md#The order of events"
          ]
        }
      ]
    },
    {
      "title": "Supplier Reply",
      "scope": "partial",
      "read": ["para. 2"],
      "items": [
        {
          "locator": "para. 2",
          "summary": "The supplier says the record can be corrected the next morning.",
          "role": "other speaker",
          "cue": "supplier",
          "targets": [
            "references/framework/index.md#The first decision",
            "references/framework/inquiry.md#The order of events"
          ]
        }
      ]
    },
    {
      "title": "Desk Notice",
      "scope": "partial",
      "read": ["posted schedule"],
      "items": [
        {
          "locator": "posted schedule",
          "role": "support",
          "summary": "The notice repeats the same-day submission rule.",
          "reason": "It adds no new choices, exceptions or deadline."
        }
      ]
    }
  ]
}
```

The coverage note for this choice could read as follows.

> Both parties owe the purchaser a demonstrable entry and correction path. The desk
> question exposed a choice the completion rate concealed (Desk Log, p. 7). I gave the
> colleague a preference for starting there because a polished sales demonstration can
> easily omit that case. Starting at the decision deadline would be equally defensible.
> It takes priority when an irreversible action is already imminent (Desk Log, p. 8 and
> Supplier Reply, para. 2). The two ways of addressing the parties are this editor's
> application of the distinction in “Asking for the missing choice.”

## Loading cost

Use each actual contribution, condition, example and rival explanation to estimate a range.
Count a shared argument once. Record estimates and actuals with the same method. The tools
show `standing_tokens` for the complete core plus both indexes once and `depth_tokens` for
all additional files. An ordinary route costs the standing set plus the selections it needs.
Count whole files unless the host actually reads sections separately. Estimate a typical
route and a demanding comparison. Keep estimates distinct from observed host consumption.

Review the core, each index and ordinary depth around 5,000 tokens per file. For an
inseparable explanation, put `<!-- review: complex -->` or `<!-- review: long -->` on a line
of its own before the first subsection of the depth file for an 8,000 or 10,000 review
point. Check navigation and repetition first. These are prompts for editorial review.
They impose no limits on source length or the length, form or tone of an answer.

## Updating existing libraries

Identify the marker and map together before changing anything. Reconcile a mismatch from
evidence. An ordinary update retains the format it finds.

| Destination | Action |
| --- | --- |
| Version 2 | Update the affected headings, reciprocal traces and loading links. Use `--require-fixed-labels`. |
| [Version 1](QUESTION_REFERENCES.md) | Keep the flat question modules, original navigation and version 1 map. Use `--require-question-map`. The flag also accepts version 2. |
| Unmapped legacy library | Keep its architecture, source IDs, prior depth rules and any declared [published inventory](PUBLISHED_REPOSITORIES.md#existing-libraries-with-descriptive-filenames). Keep new work in the existing ledger or `additions.md` there. Omit both flags. |
| A different host's architecture | Follow that host's contract. Carry the judgment and voice into the existing core, preserve its controls, and record where changes went. |

For an explicitly requested migration, inventory the live routes and legacy aliases,
tables, examples, unique reasoning and research evidence. Transfer material by function,
reopen original passages for unresolved attributions and reconcile the old destinations
with the new exact headings in the coverage note. Keep a recoverable original. If the
history lacks reliable reading evidence, retain the working profile while filling the gaps.
Never present a partial history as a complete migration.

Only after verifying the replacement and all consumers, retire clearly superseded generated
files within scope. Keep primary sources, unrelated work, unique evidence and historical
study results. Move any former alias inventory out of active use. Switch marker, map, links
and layout together, then rerun the [delivery checks](../SKILL.md#step-85--verify-the-library-against-the-contract).
