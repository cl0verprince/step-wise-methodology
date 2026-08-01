---
name: stepwise-delivery
description: Use when starting any new project or building a major new feature, component, or subsystem from scratch — greenfield "let's build X" work worth doing in deliberate, planned, acceptance-tested, approval-gated numbered steps — AND when resuming or continuing an existing step-wise project ("continue the project", "where were we", a repo that already has plan.md/workflow.json). Drives the whole phased workflow and calls the other step-wise skills in order.
---

# Stepwise Delivery (orchestrator)

## Overview
This is the **conductor for the methodology itself** — it sequences the other
step-wise skills and enforces the one rule that makes the process safe: **the
human approves every step before the next one starts.** It does not re-implement
planning, testing, or fan-out; it says *when* each concern is active and *who
clears the gate*.

Left to default, agents collapse "build X" into one undifferentiated sprint —
no checkable contract, no per-step stop, docs drifting behind code. This skill
holds the shape.

## The phases (run in order)

**Phase R — Re-enter (whenever the project isn't empty).** Step-wise files
already exist? Read the **project state model** first — `plan.md` (the
contract), `workflow.json` (the canonical step status), `decisions.json` (the
why-log — enough of it not to re-litigate settled ground; `by: "human"` entries
are binding, `by: <agent-role>` entries are provisional judgment you may
revisit), `pipeline.md` (the delivery posture), `HANDOFF.md` (the last
session's volatile memory) — then
**report where the project stands** (current step, gate state, open threads)
and continue at the matching phase below. Never re-run scaffolding that
already exists, and never re-open a step marked `done` unless the human asks.
A missing file means that concern hasn't come up yet — supply it when its
phase arrives (a missing `HANDOFF.md` just means no handoff happened), never
by restarting. **No state files at all in a non-empty repo?** The project
predates the methodology — → `adopting-existing-projects` (survey it, then
the human chooses ride / adopt / rebuild).

**Phase 0 — Frame.** Before any file exists, settle *what* and *why*.
→ `framing-the-project` (required). Do not skip to planning until intent,
requirements, and design are actually explored — and its hard gate holds:
no file, scaffold, or code until the human approves the frame.

**Phase 1 — Contract.** Write the master `plan.md`: a testable `# Goal`, a
concrete `# Required Output`, then the ordered `# Steps`.
→ `authoring-the-master-plan`. No steps until Goal + Required Output are nailed.
Then critique the contract before it hardens — dispatch `plan-critic`, whose
findings are advisory; the human decides which to apply.

**Phase 2 — Scaffold (step 0).** Stand up the skeleton once:
→ `secret-safe-commits` (`.gitignore` + `.env.example` **before the first commit**),
→ `deterministic-conductors` (the reproducible entry-point skeleton),
→ `browser-readable-project-docs` (copy `render_docs.py`, seed `decisions.json` /
`workflow.json` — including each step's `model_tier` projection, reported as
the project's cost posture for this phase's existing approval),
→ `pipeline-architect` (connect the repo to GitHub if it isn't — init, first
push, branch protection — then derive the CI gates from `plan.md`'s Required
Output and the maturity ladder, in staged, per-stage-approved setup; record
the level in `pipeline.md`; deploy/release stays behind the human gate).

**Phase 3 — The step loop.** For each numbered step, in order. `workflow.json`
is the **canonical step status**: mark the step `in_progress` when it starts,
`awaiting_approval` when you stop at its gate (built, UAT reported), and
`done` only when the human clears the gate — `plan.md` stays the contract and
never carries progress markers.
1. Write the step's `stepN_name/design.md` (traces to the Required Output).
2. Build the slice — solo, or via `agentic-step-execution` when independent
   slices fan out. Implement test-first (`test-first-discipline`).
   **Re-check the step's recorded `model_tier` against the brief test** now
   that item 1's `design.md` exists — this is where a projection becomes, or
   fails to become, a licence (see **Model policy**); the user runs `/model`.
3. Hold the bar (`craftsmanship-bar`): clean code **and** docs updated in the
   same change — including `plan.md`, the `design.md`, `decisions.json`,
   `workflow.json`.
4. Run the step's **UAT** against its acceptance criteria (a subagent may run
   and report; see `agentic-step-execution`).
5. Commit (`secret-safe-commits`: scan the staged diff — mandatory, not a glance).
6. **STOP at the approval gate** (below).

If context runs high mid-step (the `context-meter` shows 🟡/🔴), use
`session-handoff` to write a `HANDOFF.md` and continue in a fresh session — the
gate travels with you: a new session does not clear a step just because the
handoff said "next".

**Phase 4 — SIT & close.** Run the whole general conductor end-to-end and check
the full `# Required Output` (System Integration Test). Regenerate the browser
docs. Then `finishing-the-branch` — the suite re-verified on this tree, the
menu presented, and the human choosing merge, PR, or keep.

## Model policy
Since this methodology hands work to models of different cost, be deliberate
about which tier each step gets. **The rubric lives in
`agentic-step-execution` (`## Model fit`) — one table, one source of truth; do
not restate it here.** In short: plan, design, and review at the frontier
tier; implement against a clear spec at mid; downshift to fast **only when the
step's brief already exists** (a `design.md`, criteria a test or command can
check, a deterministic entry point). Writing that brief *is* item 1 of this
loop — never downshift to compensate for its absence.

**Plan-time, the projection is recorded per step** as `model_tier` in
`workflow.json` (schema: `browser-readable-project-docs`) — never in `plan.md`,
which stays the contract. Report the whole ladder at the Phase 2 approval so
the human sees the cost posture before it is spent. **A recorded tier is a
budget projection, not a licence to downshift**: at plan time no step has a
`design.md`, so the brief test cannot have passed yet. It decides at step
start. When the tier actually used differs from the projection, leave the
recorded value alone, say so in the gate report, and fold it into
`decisions.json` when a future session would be worse off not knowing —
overwriting the projection with the actual would destroy the very distinction
that makes it useful.

You cannot switch your own model: **recommend the tier with its *why*, and the
user runs `/model`.** Frontier-of-frontier models (Fable) are trusted but cost
roughly twice Opus per token — suggest one only when the step genuinely needs
that ceiling, say why the cost is worth it, and honor it without argument when
the user asks for it.

## The approval gate (non-negotiable)
After each step's UAT, **stop and report to the human** — what was built, UAT
result per criterion, what the next step is **and the tier it's planned at
with its *why*; run `/model` before clearing if you want to switch.** (The
*next* step's tier, not this one's: this step is already built, so its tier
here would be a post-mortem. The gate is the last stop before the next step
starts, which is the only moment the hint is actionable.) If this step ran at
a different tier than projected, say so here. **Only the human advances to the
next step.** A subagent, a passing UAT, or your own confidence never clears the
gate. This is the single invariant every other skill defers to.

Stopping at the gate sets the step to `awaiting_approval` in `workflow.json`
(inside the step's own commit — item 5). When the human clears the gate, flip
it to `done` (and the next step to `in_progress` as it starts) in a small
status commit at the top of the next step's work — the build commits
themselves stay one per gated step. (A step built by dispatched slices lands
one commit per slice — the review ranges need them; see
`agentic-step-execution` — with the status flip riding the step's last
commit. The gate, not the commit count, is the invariant.)

## Red flags — STOP
- Re-scaffolding (Phase 0–2) a project whose `plan.md` / conductor already exist — re-enter via Phase R instead
- Starting to code before `plan.md` has a testable Goal + Required Output
- Building step N+1 because step N's UAT passed — the *human* clears the gate, not the test
- One big commit for "the whole feature" instead of a commit per gated step
- Reaching Phase 4 with `plan.md` / `design.md` / `decisions.json` describing behavior the code no longer has
- Downshifting a step to a cheaper tier before its brief exists — write the spec, don't lower the model
- Treating a recorded `model_tier` as licence to downshift — it is a plan-time projection made before any `design.md` existed; the brief test decides at step start
- Recommending a model tier without its *why*, or running a whole step at one tier out of habit
