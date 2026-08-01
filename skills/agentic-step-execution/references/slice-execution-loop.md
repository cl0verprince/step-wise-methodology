# The Slice Execution Loop

How a controller builds one step out of dispatched implementer subagents:
fresh implementer per slice, a two-verdict review after each, a bounded fix
loop, one whole-step review at the end. Read this at the moment of
dispatching; the doctrine — tiers, casting, the gate — is `SKILL.md`.

**Scope: this loop runs inside one step.** Execution is continuous *across
slices* — no "should I continue?" check-ins between slices; the only stops
are a BLOCKED you cannot resolve, ambiguity that genuinely prevents
progress, or the step being built. The human approval gate holds *between
steps* exactly as `stepwise-delivery` states it, and **nothing in this loop
clears that gate** — a clean whole-step review and a green UAT still stop at
`awaiting_approval`.

**Why files, not context.** Everything you paste into a dispatch prompt —
and everything a subagent prints back — stays resident in your context for
the rest of the session and is re-read on every later turn. Hand artifacts
over as files: the scripts below print paths you pass on without ever
reading the contents.

## Setup

**Slices live in the step's `design.md`** as `## Slice <N>: <name>` sections
— each the smallest unit that carries its own test cycle and is worth a
reviewer's verdict. Exact values (numbers, magic strings, signatures, test
cases) live in the slice section, and interfaces between slices are stated
explicitly (what slice 2 consumes from slice 1, with exact names and types —
a slice's implementer sees only its own brief). `plan.md` stays the
contract and never carries slice detail.

**The workspace.** Run `scripts/step_workspace.py <stepN_name>` — it prints
the step's git-ignored scratch directory (`<repo-root>/.stepwise/<stepN_name>/`),
home to every artifact for THIS step: ledger, briefs, reports, review
packages. It lives in the working tree (not `.git/`, which tools protect
from subagent writes) and ignores itself via `.stepwise/.gitignore`.
Another step's directory is never yours to read or write. `git clean -fdx`
will destroy it — it's ignored scratch; recover from `git log`.

**The ledger** is `<workspace>/progress.md`, first line
`# Step ledger — step: <stepN_name>`. Conversation memory does not survive
compaction; controllers that lost their place have re-dispatched entire
completed slice sequences — the single most expensive failure observed.
The ledger's line formats (these exact shapes — they get grepped):

```
Slice <N>: complete (commits <base7>..<head7>, review clean)
Slice <N>: complete (commits <base7>..<head7>, <K> parked)
Slice <N>: fix round <R>/5 (<X> addressed, <Y> open — <one-liners>; commits <a7>..<b7>)
Slice <N>: minor (deferred): <one-liner>
Slice <N>: parked — <finding> — ruling: <why the code stands>
Slice <N>: BLOCKED — <reason>
```

**The resume rule.** A slice with a `complete` line is DONE — never
re-dispatch it; resume at the first slice without one. A slice whose last
line is a fix round is mid-loop — resume at the next round. A ledger whose
first line names a different step is another step's progress: leave it.
After compaction, trust the ledger and `git log` over your own recollection.
The *step* is done only when the human clears its gate in `workflow.json` —
the ledger never carries step status.

**Pre-flight.** Read `design.md` once and scan the slices for conflicts —
slices that contradict each other or the plan, and anything the design
explicitly mandates that the review rubric treats as a defect. Batch
everything found into one question to the human (each finding beside the
design text that mandates it, asking which governs) before dispatching
slice 1 — not one interrupt per discovery mid-step. Clean scan → proceed
without comment.

**Commits.** Each slice's implementer commits its own work (the review
ranges below need real commits), scanning the staged diff first
(`secret-safe-commits` — subagent commits are exactly the unwatched commits
the scan exists for). The step's status flip to `awaiting_approval` rides
the step's last commit, per `stepwise-delivery`.

## The slice loop

### 1. Dispatch the implementer

Record BASE (`git rev-parse HEAD`) **before** dispatching — review packages
and fix rounds need it, and `HEAD~1` is never a substitute (it silently
drops all but the last commit of a multi-commit slice).

- Run `scripts/slice_brief.py <design.md> <N>` — it extracts the slice's
  section to `<workspace>/slice-<N>-brief.md` and prints the path. The brief
  is the single source of requirements; the dispatch adds only: one line on
  where the slice fits, interfaces and decisions from earlier slices the
  brief cannot know, your resolution of any ambiguity you noticed, and the
  report-file path (`slice-<N>-report.md`) with the report contract.
- Never paste accumulated prior-slice history into a dispatch — a fresh
  subagent needs its brief, the interfaces it touches, and the binding
  constraints. Nothing else.
- If an earlier slice parked a finding in the area this slice touches, carry
  a pointer to that ledger line.
- Record the implementer's agent identity — fix rounds 1–3 resume it.
- **Never dispatch multiple implementers in parallel** — they share one
  working tree.

Template: `templates/implementer-prompt.md`. Tier and effort per
`SKILL.md → Model fit`, named in the dispatch plan the human approved.

### 2. Handle the report

Implementers return one of four statuses:

- **DONE** → build the review package and dispatch the reviewer (below).
- **DONE_WITH_CONCERNS** → read the concerns first; correctness or scope
  concerns get addressed before review, observations get noted and carried.
- **NEEDS_CONTEXT** → provide the missing context, re-dispatch.
- **BLOCKED** → change something before any retry: more context (same
  tier), a tier up (more reasoning needed), a smaller slice, or — if the
  design itself is wrong — the human. Never ignore an escalation or force
  the same model to retry unchanged.

An implementer that asks questions gets answers, not pressure to start.

### 3. Review the slice — two verdicts, always

Run `scripts/review_package.py <workspace> slice-<N> <BASE> <HEAD>` and hand
the reviewer the printed path, plus the same brief file, the report file,
and the binding constraints copied verbatim from `design.md`/`plan.md`
(exact values and formats — the template already carries the process rules).
Template: `templates/slice-reviewer-prompt.md`.

- Both verdicts are required — **spec compliance** (matches the brief:
  nothing missing, nothing extra, nothing misunderstood) and **quality**
  (clean, tested, maintainable). Implementer self-review replaces neither.
- **Never pre-judge for the reviewer.** No "do not flag X", "at most
  Minor", "the design chose this". If you believe a finding would be a
  false positive, let it be raised and adjudicate in the loop. The
  implementer's stated rationale ("left it per YAGNI") never downgrades a
  finding — that's the implementer grading its own work.
- Don't ask the reviewer to re-run tests the implementer already ran — the
  report carries the evidence, and noise in that output is itself a finding.
- ⚠️ "cannot verify from diff" items don't block the rest of the review,
  but you resolve each one yourself — you hold the cross-slice context. A
  confirmed gap enters the fix loop as a failed spec verdict.

### 4. The fix loop — bounded, reviewed, ledgered

Triggers: spec ❌, any Critical/Important finding, or a ⚠️ you confirmed.
Two routes exit before the loop starts: **Minor findings** go straight to
the ledger as deferred (`Slice <N>: minor (deferred): …`) — the whole-step
review triages them; a roll-up nobody reads is a silent discard. A finding
that **conflicts with what the design mandates** goes to the human — the
finding beside the design text, asking which governs.

One round = one fix dispatch + one scoped re-review. **Five rounds maximum
per slice.**

- **Rounds 1–3: resume the original implementer** with the open findings
  verbatim — its context is intact. (Can't resume? Fresh dispatch carrying
  the brief path, report path, and findings — the report file is the
  persistent memory either way.)
- **Rounds 4–5: fresh implementer, one tier up** (`Model fit`), framed as:
  "A prior implementer attempted this slice N times; you own it now. Read
  the report file for what was tried."
- **Every round ends in a scoped re-review** (`templates/re-review-prompt.md`,
  package over `FIX_BASE..HEAD` where FIX_BASE is the head the previous
  review saw). It verdicts each finding **ADDRESSED / NOT ADDRESSED** —
  "attempted" is not addressed — and flags new breakage *in the fix diff
  only*. Out-of-scope observations go to the ledger, never extending the
  loop. Before dispatching it, confirm the fix report names the covering
  tests, the command, and the output.
- After each round, ledger it: `Slice <N>: fix round <R>/5 (…)`.
- **Never fix findings yourself in the controller session** — controller
  fixes pollute the coordinating context and skip review.

**The breaker.** Round 5 still leaves findings open → stop dispatching and
adjudicate each one yourself: reviewer wrong or contestable → park with a
ruling; real but nothing builds on it → park with a ruling saying so; real
and **load-bearing** (a later slice builds on it, or it reveals a design
defect) → `Slice <N>: BLOCKED — …` and stop the step: the blocker goes into
the gate report with the finding, the design text it collides with, and the
fix history. Adjudicate *only* at the cap — adjudicating earlier to end a
loop is pre-judging with a different name. Every adjudication is a ledger
line; silent discards are forbidden.

### 5. Complete the slice

Review clean — or every open finding parked-with-ruling at the cap — →
append the `Slice <N>: complete (…)` line and move to the next slice
without checking in. Never move on with open Critical/Important findings
that are neither fixed nor parked at the cap.

## The whole-step review, then the gate

All slices complete → one broad review of the whole step:
`scripts/review_package.py <workspace> step <STEP_BASE> HEAD` (STEP_BASE =
the commit the step started from). Dispatch it at **frontier tier**
(`Model fit` — final review judging), reusing
`templates/slice-reviewer-prompt.md` with the step's `design.md` as the
brief and the ledger's deferred-minor and parked lines called out for
triage — which of them must be fixed before this step can face the human.

Findings → **ONE fix dispatch** with the complete list (never one fixer per
finding — each rebuilds context; an observed fix wave cost more than all
its tasks combined), then exactly one scoped re-review. Residual findings
get the breaker treatment: park with rulings, or surface at the gate.
There is no second wave.

Then the step proceeds exactly as `stepwise-delivery` Phase 3 items 3–6:
craftsmanship bar, **UAT**, commit, and the stop at `awaiting_approval`.
The gate report carries the ledger's parked lines and any BLOCKED — the
human decides with both sides visible. **After the human clears the gate**,
delete the step's workspace in the next step's opening status commit — git
history is the record now; sibling directories belong to other steps.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "Close enough on spec compliance" | Spec gaps = not done. Fix, or hit the cap and adjudicate — the only exits. |
| "I'll fix it myself, dispatching is overhead" | Controller fixes pollute context and skip review. Resume the implementer. |
| "One more round will converge" | Past the cap the failure is structural. Adjudicate and route. |
| "The reviewer will just find something new anyway" | Scoped re-reviews cannot wander. New findings on untouched code go to the ledger. |
| "This finding is obviously wrong, I'll drop it" | Adjudicate only at the cap; every ruling is a ledger line. Silent discards are forbidden. |
| "The fix was small, skip the re-review" | Unreviewed fixes are how regressions land. Every round ends with one. |
| "Ledger bookkeeping is overhead" | The ledger is what survives compaction. Controllers without one have re-dispatched whole completed sequences. |
| "The step review passed, advance to the next step" | The review is machine output. The human clears the gate — same as everywhere else in this methodology. |
