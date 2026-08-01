---
name: agentic-step-execution
description: Use when building a step with subagents or parallel workflows — to fan out independent slices, reuse agent roles consistently, keep reusable agent definitions and workflow scripts in standard loadable locations, choose the fitting model tier and effort for each assignment, and preserve the human approval gate.
---

# Agentic Step Execution

## Overview
A step can be built by subagents — several independent slices in parallel, a dedicated reviewer, a scripted workflow. This skill sets **where the agentic pieces live, which model tier each assignment gets, and who approves** — and carries the fan-out mechanics itself.

## Fan-out mechanics
Subagents never inherit your session's context — you construct exactly what
each needs, which is also what keeps your own context free for coordination.

- **One agent per independent problem domain.** Fan out only slices that can
  be understood and built without each other; anything with a real dependency
  stays sequential. Don't fan out related failures (fixing one may fix the
  others), exploratory debugging (you don't know what's broken yet), or
  anything sharing files or state.
- **All dispatches in one message run in parallel**; one per message runs
  sequentially. Parallel is for independent investigation and read-only
  work — never dispatch parallel *implementers* into one working tree (the
  slice loop below runs implementers one at a time).
- **Every dispatch names four things:** scope (one domain, never "fix all
  the tests"), context (the agent starts blank — paste the error, name the
  files), constraints (what it must not touch), and output shape (what comes
  back). Each missing item is its own observed failure: lost agents, wrong
  guesses, drive-by refactors, unusable returns.
- **After they return:** read each summary, check the changes don't
  conflict, run the full suite, spot-check — agents make systematic errors.

Building a step out of dispatched slices — the workspace, briefs, ledger,
reviews, and the bounded fix loop — is
`references/slice-execution-loop.md`. Read it when you are actually about to
dispatch an implementer, not before.

## Where reusable agentic pieces live
Agents readily invent ad-hoc, non-loadable locations for a role they will reuse (observed: `roles/uat-runner.md`, a bare `uat-runner.md` — never the loadable one). Standardize:
- **Reusable agent roles → `.claude/agents/<name>.md`** — native format (`name` / `description` / `tools` / `model` frontmatter + a system-prompt body). Version-controlled, human-reviewable, and actually loadable as a named subagent. Start from `templates/agent-definition.md`.
- **Reusable workflow scripts → `workflows/`.**
- **The save rule:** save an agent role when it will be used **more than once** (a recurring `uat-runner`, `step-implementer`, `reviewer`). A genuinely single-use dispatch stays **inline** — don't clutter the repo, and don't ask each time; the >1× rule decides.
- **The reuse rule:** before creating a role, check `.claude/agents/` — if it already exists, **load and dispatch it as-is**; edit it only when the step's contract actually changed. Never mint a `uat-runner-2`.
- **The casting rule:** the cast list sits **beside the cast** — `.claude/agents/README.md` for a project's own roles, `agents/README.md` for a plugin that publishes them. One row per role: tier + *why*, and where it's used. Frontmatter stays authoritative for `model` / `tools` / `description`; the index carries the reasoning frontmatter has nowhere to put. Add or retire a role → update the index **in the same change** (`craftsmanship-bar`'s docs-with-code rule, applied to the cast). Start from `templates/agents-README.md`. The index itself carries no frontmatter — it shares a directory with agent definitions, and a loader registers anything with a `name` + `description` block.

## Model fit — which tier for which assignment
Handing work to a cheaper model saves real money, and picking the tier by vibe
("this feels mechanical") drifts. Gate on the artifact instead:

> **The brief test.** Fast tier is licensed by a **written, checkable spec the
> fast model can execute without inferring intent** — the step's `design.md`,
> acceptance criteria that a test or command could verify, and a deterministic
> entry point to run. If that spec doesn't exist, *writing it* is the frontier
> work, and it is already Phase 3 item 1 of `stepwise-delivery`. **Never
> downshift to compensate for a missing spec.**

Tiers are the contract; model names are **current examples** that change as
models ship.

| Assignment signal | Tier (current example) |
|---|---|
| Orchestration, planning, synthesis, architecture/design, final review judging | **Frontier** — Opus; Fable when the work genuinely needs the top of the range (~2× Opus per token — say so when you recommend it) |
| Standard implementation against a clear spec | **Mid** — Sonnet |
| Rigorous, well-specified mechanical work — extractions, bulk renames, format conversions, sweeping many files with an exact procedure — **and the brief test passes** | **Fast** — Haiku. The rigor lives in the spec, not the model |
| Adversarial verification of findings | **Frontier** at high effort; the *finders* it checks can be fast or mid |

**Docs are part of the brief.** Observed failure (`craftsmanship-bar` §A): a
strong model updates the design doc alongside the code, a fast one changes the
code and leaves the doc stale — silently making the spec lie. So a fast
dispatch's brief **names the docs to update as checkable items** (which file,
which value), and the step's UAT verifies them. A brief that says "update the
docs" is not checkable and doesn't license the downshift.

**Fast-execute → frontier-verify** (on request, not a default). For a
high-blast-radius sweep — a bulk rename across many files, a format conversion
of a whole tree — have the fast model execute the exact procedure and a
frontier agent adversarially verify the diff before the gate. Use it when a
silent wrong answer would be expensive to find later; skip it when the sweep is
small enough that the verify costs more than doing the work a tier up.

**Fleet patterns.** Mixed fleets by default — frontier orchestrator, fast
extractors, frontier judge. Never a uniform fleet chosen by habit.

**Effort dial.** Low effort for mechanical stages; high/xhigh only for the
hardest verify and judge stages.

**Turn count beats token price.** The cheapest models routinely take 2–3×
the turns on multi-step work — costing more overall, not less. Mid is the
floor for reviewers and for implementers working from prose; when the brief
contains the complete code to write, the work is transcription plus testing
and Fast earns it. A fix loop that survives three rounds resumes **one tier
up** — the implementer can't see its own problem, and fresh eyes plus a
capability bump is one move. Scoped re-reviews of small fix diffs take
cheap-to-mid.

**Two halves, one rubric.** This table is applied twice. At **plan time**
`stepwise-delivery` records a per-step projection as `model_tier` in
`workflow.json` — a budget forecast the human sees at the Phase 2 approval,
never a licence to downshift, since no `design.md` exists yet for the brief
test to pass. At **dispatch time** it picks tier *and* effort per subagent,
which may differ from the step's projection: one step can fan out to several
dispatches at different tiers.

**Guardrails.** Recommend tiers, not just names. When uncertain, **omit the
model override and inherit the session model** — that's what the dispatch tools
do anyway. You cannot switch your own model: recommend it with its *why* and
the user runs `/model`. The human approves every dispatch plan, same gate as
everything else.

## Role casting — free-roaming agents, not just executors
Not every role executes a procedure. A **free-roaming role** brings a
discipline's judgment to an open question — product manager, economist, data
scientist, game designer, 3D modeller, exploratory QA. Casting one is a
different job from picking its tier.

**Their tier is already decided by the brief test — they fail it by
construction.** You cannot write command-checkable criteria for "work out
whether this is worth building", so there is no brief to downshift onto:
free-roaming roles run at **frontier tier**. That is the rule applying, not an
exception to it. Note the discipline doesn't fix the tier — the *assignment*
does: an **automatic** QA role running a suite is Fast, an **exploratory** QA
role hunting edge cases is Frontier. One discipline can span tiers; when it
does, make it two roles or state the tier per dispatch.

**Name the persona — it earns its keep.** "Economist", "exploratory QA",
"game designer" is real compression: the role noun carries a bundle of priors
(what that discipline treats as evidence, its characteristic concerns, its
vocabulary) that would take paragraphs to spell out, and it's what makes a cast
list legible at a glance. Keep it. It just can't carry the *whole* definition.

> **The casting test.** Cash the persona out — name what it makes the agent
> **look at** and **produce**. If you can't, the persona hasn't started working
> yet. What doesn't help is seniority inflation: *"world-class"*, *"20 years at
> top firms"* adds confidence signalling, not domain content. The noun does the
> work; the flattery is padding.

So: persona is the headline, and these four are the contract.
- **Lens** — what it notices that a generalist misses (an economist sees incentives and second-order effects; exploratory QA sees boundary conditions and state transitions; a game designer sees the moment-to-moment loop).
- **Artifact** — what it returns, in a shape the dispatcher can act on.
- **Standards** — its discipline's own rigor, stated (a data scientist states assumptions and confidence; a PM states the user problem before any solution).
- **Boundary** — what it must not do (a PM role doesn't write the code; a QA role doesn't fix the bug it found).

Casting a discipline you don't cast often? `references/casting-disciplines.md`
works those four pillars through six disciplines — and, first, the method for
the ones it doesn't cover, which is most of them. **Nothing in it is a role
definition.** Every pillar there arrives half-written on purpose: the
discipline supplies one half, your assignment supplies the other, and the
second half is the casting. Read it to cast; a pillar you pasted is a pillar
you didn't fill.

**Its output is advisory and cannot clear a gate.** `uat-runner` returns
PASS/FAIL a human can re-check against criteria; an economist returns judgment
nobody can re-run. That makes a well-cast persona's confident wrong answer the
most persuasive failure mode in this whole skill — the human still decides.

### The decision trail (frontier roles owe one; fast roles don't)
The obligation is the **mirror of the brief test**: the further an assignment
sits from a written brief, the more of its reasoning must be written down after.

- **Fast, bounded roles** — their decisions are the brief's, already recorded before the dispatch. Nothing to log; that's what made them downshiftable.
- **Frontier, free-roaming roles** — the judgment *is* the deliverable. Unlogged, the dispatch returns a conclusion with no traceable why, and the next dispatch re-litigates it from zero.

So a free-roaming role's report ends with:
- **Decisions** — each as *decision · why · what it ruled out*. The ruled-out half is what stops the next dispatch relitigating.
- **Open threads** — what it could not settle, and what would settle it.
- **Next action** — the single concrete next move if this role is resumed.

Those last two **are the agent's handoff.** A long-running role that runs out
of room doesn't need a new artifact — it returns this report, and a fresh
dispatch of the same role resumes from it (`session-handoff`'s shape, scaled
to one agent).

**The dispatcher folds the durable ones into `decisions.json`** — the project's
existing why-log — tagging each with `by: <role-name>`. The human's own
decisions are `by: "human"` (or untagged, as every pre-existing entry is). Keep
them distinguishable, because their authority differs: **a human decision is
binding until the human changes it; an agent decision is provisional and never
overrides one.** Curate — fold in what a future session would be worse off not
knowing, not every judgment call the agent narrates.

## Discipline
- **Fan out only independent slices.** Anything with a real dependency stays sequential.
- **Name the casting in the dispatch plan.** Every subagent / workflow dispatch states its **tier, effort, and the brief it executes** in the plan the human approves — cost posture is visible before it's spent, not after.
- **Subagents report — the human approves.** A subagent may run a step's UAT and report pass/fail, but it never clears the approval gate or advances to the next step. That is the human's call (see `stepwise-delivery`).
- **Keep the conductor deterministic.** The agents' nondeterminism is in *building* the step; the built pipeline must still seed and pin so it reproduces (see `deterministic-conductors`).

## Red flags — STOP
- Downshifting to Fast when the brief doesn't exist yet — write the spec, don't lower the model
- A fast dispatch whose brief doesn't name the docs it must keep in sync
- Recommending a tier without its *why*, or a uniform fleet chosen by habit
- A recurring role added to `.claude/agents/` (or a plugin's `agents/`) without a row in the cast index
- A role that stops at the persona line — name it, then cash it out into lens, artifact, standards, boundary
- An agent definition with a sentence lifted verbatim from `references/casting-disciplines.md` — that file supplies the discipline's half; if none of the text is yours, the casting hasn't happened
- A free-roaming role returning conclusions with no decisions, no ruled-out alternatives, and nothing to resume from
- An agent decision logged as if it were the human's — provisional judgment must not read as binding
