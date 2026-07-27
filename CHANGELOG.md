# Changelog

## Unreleased

### Model fit, agent casting, and a SessionStart hook
- **Model-fit rubric** (`agentic-step-execution`) — one table, tiers named by
  class with model names as current examples. Replaces the old
  "Opus designs, Sonnet executes" policy, which banned Haiku and Fable and
  contradicted the approved v0.8 spec §5.
- **The brief test** gates downshifting: Fast tier is licensed by a written,
  checkable spec the model can execute without inferring intent — not by the
  task sounding mechanical. No brief → write it (that's Phase 3 item 1), don't
  lower the model. A fast dispatch's brief must name the docs it keeps in sync,
  closing the fast-model doc-drift failure `craftsmanship-bar` records.
- **Fable is no longer banned** — trusted but ~2× Opus per token, so it's
  recommended only when a step needs that ceiling, with the cost stated.
- **Role casting** — free-roaming roles (PM, economist, data scientist,
  exploratory QA) fail the brief test by construction and sit at frontier.
  Name the persona, then cash it out into lens / artifact / standards /
  boundary. Their output is advisory and never clears a gate.
- **Agent decision trail** — free-roaming roles report decision · why · ruled
  out, plus open threads and next action, which double as the agent's own
  handoff. `decisions.json` gains optional `by` and `alternatives`, and
  `reflection.html` marks a human decision **binding** and an agent's
  **provisional**. Back-compatible: entries without `by` render as before.
  `browser-readable-project-docs` now documents that schema, so it has an owner.
- **Shipped agents** (`agents/`) — `pipeline-architect` (frontier) and
  `uat-runner` are real loadable plugin agents instead of copy-me templates.
  `uat-runner` moved to the fast tier: acceptance criteria are already required
  to be command-checkable, so running them is an exact procedure. It now
  reports `UNCHECKABLE` rather than guessing.
- **Cast index template** — `.claude/agents/README.md`, carrying the tier
  reasoning frontmatter has nowhere to put; update it in the same change as
  the role.
- **`decisions.json` is the fifth state file**, not a footnote. The README
  called the state model "four files" and listed it parenthetically; Phase R
  never read it, and `adopting-existing-projects` never created it — so a
  re-entering session recovered contract, status and posture but never the
  reasoning, the one part it cannot rebuild from the code. Phase R now reads
  it, Adopt mode seeds it with the adoption decisions, and the README carries
  it as a row.
- **SessionStart hook** — restores step-wise state (goal, current step,
  approval-gate count, pending handoff) and flags two silent gaps in a
  **step-wise project**: no `statusLine` (so the context-meter is off and
  `session-handoff` has no cue), and no git remote. Read-only, no network, no
  subprocess, ~80ms; any error degrades to silence and exit 0. **Outside a
  step-wise project it says nothing at all** — both nudges are gated on
  `plan.md` or `workflow.json` being present, so the plugin stays invisible in
  projects that aren't using it.

### context-meter v3
- Dashboard segments: model, git branch (from `.git/HEAD`, worktree-aware),
  current step from `workflow.json`, and cost burn rate (`$/h`).
- `CLAUDE_CONTEXT_METER_HIDE` opt-out for individual segments.
- Idle-aware time-to-red (gaps capped at 10 min), recency-weighted next-turn
  estimate, and a red line learned from observed compactions.
- Agent-led setup: interpreter auto-detection (`python`/`python3`/`py`),
  settings written for you, verified against `scripts/sample.json`.
- Golden-fixture regression suite pinning exact output lines.

## 0.7.0 — 2026-07-14
- **New skill: `adopting-existing-projects`** — brings the methodology to
  codebases that weren't built with it. Read-only survey first, then the
  human chooses the depth: **Ride** (learn conventions into `CLAUDE.md`, no
  restructuring), **Adopt** (state model mapped onto existing structures —
  the project's Makefile *is* the conductor; history as forward-only
  baseline / milestones / full reconstruction), or **Rebuild**
  (double-confirmed re-engineering). Test-less projects get a
  characterization safety net before any behavior change.
  `stepwise-delivery` Phase R now routes here when a non-empty repo has no
  state files.
- **context-meter v2**: `red ~35m` time-to-red from the median burn rate
  (timestamped samples; falls back to `next ~N%` until history suffices),
  `→ handoff?` cue at/predicted red, session cost (`$0.42`,
  feature-detected), compaction counter (`↺1`), median instead of mean for
  growth. Pre-0.7 state files reset gracefully.

## 0.6.0 — 2026-07-13
- **New `awaiting_approval` step status** (built, UAT green, stopped at the human
  gate) — added to `workflow.json`'s vocabulary, `render_docs.py` (purple),
  `stepwise-delivery`, and the `HANDOFF.md` template (which previously used a
  non-canonical `blocked`).
- **Fixed** the Stage D branch-protection command in `pipeline-architect`: the
  boolean/integer fields now use `gh api -F` (typed) — with `-f` GitHub rejects
  the request with HTTP 422.
- **Least-privilege CI template**: `ci.yml` permissions moved to job level —
  `gates` (which runs project code) is read-only; only `release` can write.
- Conductor template hardening: `conductor.sh` drops `eval` (function-per-step)
  and fixes a progress-bar off-by-one; `conductor.py` no longer KeyErrors on a
  seedless `config.json`; `conductor.mjs` exits non-zero on a failed step.
- Added `LICENSE` (MIT — previously declared but not present), this changelog,
  a `tests/` suite for the bundled scripts, and a CI workflow for this repo.
- `plan.md` template's step0 now mentions the CI pipeline; marketplace keywords
  extended (ci-cd, github, pipeline, testing).

## 0.5.0 — 2026-07-13
- **Project state model** codified: `plan.md` (contract) / `workflow.json`
  (canonical step status) / `pipeline.md` (delivery posture) / `HANDOFF.md`
  (volatile session memory), with the house re-entry rule: detect before
  create, reconcile and extend, never re-scaffold.
- `stepwise-delivery`: **Phase R re-entry** — read the state files, report the
  project's position, resume at the right phase.
- Re-invocation flows added to `authoring-the-master-plan` (review/amend),
  `deterministic-conductors` (extend, don't rebuild), `secret-safe-commits`
  (merge an existing `.gitignore`), `agentic-step-execution` (reuse roles).
- `context-meter`: **turn count + session duration** in the status line, via
  incremental (byte-offset) transcript tailing; never-crash guarantee kept.

## 0.4.0 — 2026-07-13
- `pipeline-architect` rebuilt around a **staged, approval-gated flow**
  (bootstrap → classify → commit → branch protection → first green run),
  including git/GitHub bootstrap with existing-state detection.
- **Gate maturity ladder (L0–L3)** with a per-project selection rubric and new
  unit-test / lint+format / coverage / type-check gates; state recorded in the
  project's `pipeline.md` (new template).

## 0.3.0 — 2026-07-10
- Added the `pipeline-architect` skill (archetype classification + CI baseline).

## 0.2.0 — 2026-07-08
- Model policy: Opus designs/reviews, Sonnet executes.

## 0.1.0 — 2026-07-07
- Initial skills: `stepwise-delivery`, `authoring-the-master-plan`,
  `deterministic-conductors`, `browser-readable-project-docs`,
  `secret-safe-commits`, `craftsmanship-bar`, `agentic-step-execution`,
  `context-meter`, `session-handoff`.
