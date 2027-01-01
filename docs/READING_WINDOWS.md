# Reading through a tool that can shorten output

A terminal can return the first and last paragraphs and remove the objection between them.
Count a passage only after comparing the actual return and reading the displayed passage in
context. A plan, a generated file, a successful command and a pair of endpoints can all survive
that loss. None earns credit.

## Set up once per work

Check the edition and extraction boundaries against the original. Freeze each work as a
separate unfiltered UTF-8 file in private scratch space. Preserve its exact bytes, including
line breaks, and use the same short title as in `question-map.json`. Use LF for local line
numbering. Resolve empty or NUL-containing extractions before freezing a plan. A file with
only a byte order mark and whitespace is empty. Account separately for missing pages,
damaged OCR, figures, scores, translations and other evidence outside the text. Never
initialize a full work from a cleaned preview.

Run from the metatool root. For a collection, initialize all the worker files, then merge
their **empty** ledgers into a separate plan before reading. Keep one writer per work.

```sh
python3 tools/read_window.py init "$WORK/A.json" "$WORK/A.txt" --title 'Work A' --budget 1300
python3 tools/read_window.py init "$WORK/B.json" "$WORK/B.txt" --title 'Work B' --budget 900
python3 tools/read_window.py merge "$WORK/A.json" "$WORK/B.json" --out "$WORK/plan.json"
```

The merge checks for the same frozen bytes under different titles. Check the proposed
editions and file selection before reading. List alternate titles for a single work in
the bibliography. If distinct works really share an identical extraction, give each
additional one a brief `--shared-text-reason` at initialization. For example, two editions
might differ only in their plates. Check those plates separately. The reason travels
with the work and its receipts, so leave private paths out of it. Titles must differ
even when case is ignored. Reserve the spaced middle dot for source locators.

Budgets are provisional contributions, in tokens. Blocks cover at most 4,096 original bytes.
A long physical line can span several blocks. The display wraps long lines and inserts
numbered cues. Quote and locate evidence in the original, never in the decorated display.

## Read and resume

Use one window per host response with enough output allowance at **both** levels. For a
JavaScript host with `tools.exec_command`, `store`, `load` and `text`, use the local
[reader adapter](../tools/read_window_client.js). Load only the trusted helper as code.
Keep all book text as data. Example for a host with separate calls and persistent storage:

```js
const root = "/absolute/path/to/Books-to-Skill-Refs"
const r = await tools.exec_command({workdir: root, cmd: "cat tools/read_window_client.js"})
if (r.exit_code !== 0) throw Error("Reader unavailable")
store("windowClient", r.output)
store("workA", {root, source: "/absolute/work/A.txt", ledger: "/absolute/work/A.json"})
```

```js
// @exec: {"max_output_tokens": 30000}
await eval(load("windowClient"))(load("workA"))
```

Read the entire display. The **reading agent** supplies the three visible pairs in order
and one brief finding with a locator, or a specific reason for omission, on its next turn.
The following values illustrate the syntax. Use the actual pairs and finding.

```js
// @exec: {"max_output_tokens": 30000}
await eval(load("windowClient"))({...load("workA"), seen: "ad23e0",
    note: "Lines 45–62. The objection belongs to the pupil. The reply begins at line 61."})
```

That call checks the previous window and opens the next gap. Add `stop: true` to save and
pause. To reopen an incomplete display use `retry: true, take: 1` **without** a note or
pairs. The default is four blocks and the maximum is six. On loss of session state, reload
the helper and request the first gap. A display alone leaves the ledger unchanged. For an
interrupted call inspect the ledger before retrying. A previous receipt can have committed
even if the next display broke. Never extract cues automatically or acknowledge in a loop.

Other hosts can use the same protocol. Capture exactly what the host returned **after**
its output limit, including final newlines. Send that string back as literal data via stdin
or a private file. Redirecting the producer to a file before delivery bypasses the check.
If only pre-display output is available, record a partial review with the actual locators.

```sh
python3 tools/read_window.py next "$WORK/A.json" "$WORK/A.txt" --take 2
# On a later turn, after reading the returned display
python3 tools/read_window.py next "$WORK/A.json" "$WORK/A.txt" \
    --received "$OBSERVED_RETURN" --seen "$VISIBLE_PAIRS" --note "$FINDING" --stop
```

## Repair interruptions without losing the argument

- If text is missing, substituted, visibly clipped or doubtful, reopen the whole affected
  window in smaller pieces. Even three visible cues cannot rule out every display fault.
  Use `next --at N` for an unconfirmed block or omit `--at` for the earliest gap.
  Preserve the exact return, including the final newline. If the host strips or
  reformats bytes, use a byte-preserving return channel or keep the range unconfirmed.
  Never join two visible ends into a continuous argument.
- Preserve earlier notes as leads. Reopen the surrounding paragraphs, following the speaker,
  quotation, objection, reply and qualification to their actual boundaries. For praise or
  criticism, recover the precise object, what the author noticed and why it mattered.
  Carry that evidence and appropriate force into both judgment and expression where relevant.
  Correct dependent notes and references before reuse. Log unresolved issues in the
  [coverage note](SOURCE_PREPARATION.md#allocate-reading-to-unresolved-evidence).
- If a previously accepted range becomes suspect, retain the original as history. In a
  working copy remove the entire affected receipt, recheck the resulting gap and reread.
  Do not change offsets or manufacture receipts. For a changed edition start a new plan
  for that work and reconcile the inventory. Keep independent workers' valid evidence.

For example, if block 5 is missing and blocks 4 and 6 are already confirmed, use the
single-work ledger to review the entire exchange. Then request the missing block.

```sh
python3 tools/read_window.py context "$WORK/A.json" "$WORK/A.txt" --at 4 --take 3
python3 tools/read_window.py next "$WORK/A.json" "$WORK/A.txt" --at 5 --take 1
```

`context` checks the frozen text and displays up to six consecutive blocks starting
at the specified block (three by default). It leaves the ledger and any pending client
return untouched. Only a `next` window can be acknowledged. Confirm that window after
reading it through the usual host return path.

## Return to a judgment

Retrieve a work's notes after a long interval or before condensing several verdicts.
The default audit still reports coverage. This read-only view checks the entire ledger,
then shows one work in source order with its missing spans, even after out-of-order repairs.

```sh
python3 tools/reading_audit.py "$WORK/A.json" --notes 'Work A'
# Continue only when next_block supplies another block number.
python3 tools/reading_audit.py "$WORK/A.json" --notes 'Work A' --at "$NEXT_BLOCK"
```

Use the exact title. Block and line ranges here are inclusive. A page starts with the
whole note or gap containing the requested block. Follow `next_block` until null. If the
display cuts off, retrieve the affected page with more output allowance. Missing spans
and partial physical lines still require the normal reader. The view grants no credit,
accepts no `--out`, and leaves `--require-full` in force for the entire collection.

Use these notes to find the source again. Check adjacent testimony, exhibits and later
qualifications before carrying a claim into the map. For a consequential discrepancy or
revision, [follow its effect](PROFESSIONAL_VOICE.md#follow-a-judgment-through-the-work)
through the active sections. Record corrections separately from the original receipts.

## Check before claiming full scope

Merge finished workers into a fresh path. Audit against the separate initial plan to catch
a missing book and pass each current file with `--source` to catch replacement after reading.

```sh
python3 tools/read_window.py merge "$WORK/A.json" "$WORK/B.json" --out "$WORK/review.json"
python3 tools/reading_audit.py "$WORK/review.json" --against "$WORK/plan.json" \
    --source 'Work A' "$WORK/A.txt" --source 'Work B' "$WORK/B.txt" --require-full
```

For a selective review omit `--require-full`. The report gives inclusive missing block
numbers and half-open byte gaps. A line with any unconfirmed portion remains incomplete.
Version 2 `input_tokens` estimates confirmed source text once. Record retries, extra
verification, output overhead and actual costs separately where known. Check expenditure
near four times planned contribution without cutting a commissioned full read short.

Keep the reviewed ledger as `fidelity-ledger/reading-ledger.json` alongside the work map.
Preserve earlier evidence before replacing anything. Leave raw returns, source paths,
worker files and locks in private scratch space. Both library checks recompute receipt
coverage for each version 2 map claim of `full`. Each work with confirmed reading in the
active ledger also needs a map entry, including works that contributed nothing. A work
with no confirmed blocks can remain in the gap list. Compare the map against the
commission and the inventory, including material outside the ledger. A legacy line report has
`status: legacy-unverified`, `coverage_fraction: null` and a separate `declared_fraction`.
Keep it for provenance. A failed or clipped legacy event earns no declared lines.

The check establishes consistency between the captured return, its source and a reader
record. It cannot certify comprehension, detect every later rendering fault or establish
whether extraction captured every relevant page. Review consequential claims in context
before marking the work complete.
