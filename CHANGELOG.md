# Changelog

## Unreleased

### Context meter: total tokens burned (`Σ`)
- New status-line segment `Σ 3.4M` — the session's cumulative token burn:
  input + cache creation + cache reads + output, summed over every API call
  in the transcript and deduplicated per assistant message id (Claude Code
  writes a multi-block response as several lines repeating the same usage).
  Distinct from the window gauge, which drops at compaction; Σ only grows.
- Rides the existing incremental transcript tally (one regex pass, only on
  assistant lines carrying a usage block), so idle ticks stay O(new bytes).
  Hide with `tokens` in `CLAUDE_CONTEXT_METER_HIDE`. State files written by
  older meters are upgraded in place. As with every meter feature, the
  vendored-copy caveat applies: projects that already copied
  `context_meter.py` keep their frozen renderer until it is re-copied.

## 0.8.0

### Self-contained: the superpowers dependency is internalized
The plugin no longer requires (or references) the superpowers plugin. The
five skills it used to compose are adapted in-house, rewritten around the
five-file state model — with attribution: the originals are from Jesse
Vincent's MIT-licensed [superpowers](https://github.com/obra/superpowers)
plugin (v6.2.0). Both plugins remain fully compatible side by side; each
step-wise skill is now invoked by its own name, so nothing double-triggers.

- **`framing-the-project`** (from `superpowers:brainstorming`) — the Phase 0
  hard gate, one-question-at-a-time, scope-check-before-detail, and 2–3
  approaches each carrying **cost and effectiveness**. Adapted: the terminal
  state is `authoring-the-master-plan` (not a plan-writing skill of its
  own), and the frame lands in the state model — Goal/Required Output feed
  `plan.md`, the chosen approach and its ruled-out alternatives become
  `decisions.json`'s first binding entries. Dropped: the visual companion,
  the mandatory spec file (Phase 0 often predates the repo; commits start at
  Phase 2 behind `secret-safe-commits`).
- **`test-first-discipline`** (from `superpowers:test-driven-development`) —
  the Iron Law, delete-it-and-start-over, mandatory verify-RED/verify-GREEN,
  and the rationalization table, kept nearly whole because discipline skills
  work by prohibition. Added: UAT is acceptance and never a TDD substitute,
  and adopted projects' characterization tests are the one named exception.
  `references/writing-honest-tests.md` carries the test-quality half.
- **`agentic-step-execution`** absorbs the fan-out mechanics (from
  `superpowers:subagent-driven-development` and
  `superpowers:dispatching-parallel-agents`) instead of deferring to them.
  SKILL.md gains the fan-out rules and the turn-count-beats-token-price
  economics inside the existing Model fit rubric — one home, still.
  `references/slice-execution-loop.md` holds the controller loop, adapted to
  the state model: the workspace is per-**step** (`.stepwise/<step>/`,
  self-ignoring), the ledger tracks **slices** while `workflow.json` stays
  the canonical step status, briefs are cut from the step's `design.md`
  (never `plan.md`, which stays the contract), and the doctrine clash is
  resolved in one sentence — execution is continuous *across slices*, the
  human gate *between steps* stands, and nothing in the loop clears it.
  Kept intact because they were the point: report-file indirection,
  BASE-never-`HEAD~1`, the two-verdict review, the anti-pre-judging rule,
  the five-round fix loop with its breaker, park-with-ruling, and the
  no-silent-discards ledger. The three scripts are ported to stdlib-only
  Python and behavior-tested. Slice implementers commit per slice (review
  ranges need real commits); `stepwise-delivery`'s gate section now states
  the reconciliation — the gate, not the commit count, is the invariant.
- **`finishing-the-branch`** (from
  `superpowers:finishing-a-development-branch`) — suite-green-on-this-tree
  first, the exact three-option menu, discard only via the typed literal
  `discard`, provenance-based cleanup. Adapted: the menu is
  **protection-aware** (reads `pipeline.md`; a protected base drops the
  local-merge option instead of failing the push), the integration choice
  is logged to `decisions.json`, and the release tag stays the human's
  lever per `pipeline-architect`.
- **The session bootstrap, scaled to the house doctrine.** Superpowers'
  routing came from an unconditional SessionStart dump of its
  using-superpowers skill into every session. The internalized version is
  one gated suggestion: a **greenfield** directory (no visible content
  beyond a README/LICENSE — a fresh `git init` still counts) gets a
  one-line nudge routing "build X" to `stepwise-delivery` / Phase 0
  framing. Established non-step-wise projects keep total silence, step-wise
  projects already get the Phase R state restore, and the
  `startup|resume|clear|compact` matcher means the nudge survives
  compaction — the part of the superpowers mechanism actually worth
  keeping.
- Not internalized, deliberately: `writing-plans`/`executing-plans`
  (redundant with `authoring-the-master-plan` + per-step `design.md` + the
  slice loop) and the visual companion (orthogonal to the methodology).
- `test_no_superpowers_dependency` pins the independence; the new skills'
  own invariants (Iron Law one home, ledger formats one home, the loop's
  gate disclaimer, the typed-discard literal) are each pinned in
  `tests/test_skills_structure.py`, and the three scripts get behavior
  tests in `tests/test_step_workspace_scripts.py`.

### Plan-time model fit — `model_tier` in `workflow.json`
- **The plan-time half of §5 closes.** Each step can carry `model_tier`
  (`frontier` | `mid` | `fast`) and `model_tier_why`. Both optional and flat,
  following `decisions.json`'s `by` / `alternatives` precedent — every reader
  stays a one-line `.get()` and the file stays hand-editable. **Absent means
  no recommendation was recorded, so inherit the session model** — the
  back-compat default is also the correct one. No `fable` value: Fable is a
  cost-gated member of Frontier, and a step needing that ceiling says so in
  the *why*. No effort field either — effort is per-dispatch, and one step can
  fan out to several dispatches at different efforts.
- **A recorded tier is a budget projection, never a licence to downshift.**
  §5's plan-time design predates its own 2026-07-25 amendment, which re-gated
  Fast on a written brief — and at Phase 2 no step has a `design.md`, so the
  brief test cannot have passed. Left implicit, the field would have
  re-legalised exactly what `stepwise-delivery` red-flags. The brief test
  decides at step start; `test_projection_is_not_a_downshift_license` holds
  both the schema owner and the orchestrator to saying so.
- **Surfaced where it's actionable.** The whole ladder at the Phase 2 approval
  (cost posture before it's spent), and at each gate the **next** step's tier
  with its why. The spec said "at the step-approval gate", but step N's gate
  comes *after* step N is built — its own tier there is a post-mortem. The gate
  is the last stop before step N+1 starts, which is the only moment the hint
  can change anything.
- **Divergence policy**, which the spec left silent: the projection stays
  immutable through the step, the difference is stated at the gate, and it's
  folded into `decisions.json` when a future session would be worse off not
  knowing. Overwriting the projection with the actual was rejected — it
  destroys the plan/actual distinction, the same error as putting status in
  `plan.md`.
- **`workflow.html`** gains a native SVG tooltip per step and a "Planned model
  posture" summary line. Both are zero-geometry: the 300×54 box is untouched,
  and a project with no tiers renders **byte-identically** to the old script —
  verified by diffing the two renderers, not just asserted. That matters
  because `render_docs.py` is *copied* into each project, so every existing
  step-wise project has a frozen renderer that will never learn this field.
  Degradation is correct, but it makes the chat gate report the only surface
  that works everywhere — and it relocates the cost the spec put on "a schema
  change": adding an optional key is trivial, the vendored copies are not.
- Unknown tier values render as themselves and are never folded into `unset` —
  the deliberate opposite of unknown *statuses*, which fall back to `pending`.
  The count is this field's only validation, and silent normalisation is how a
  field stops being trustworthy.
- Adopted projects get **no retroactive tier** on historical steps: a cost
  projection for finished work is fiction.
- Back-compat proven before the field was written anywhere — pins on the
  context-meter, the SessionStart hook (a deliberate non-change; that context
  is spent every session and stays terse) and the renderer's extra-key
  tolerance all landed green first.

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
- **Cast index template** — carrying the tier reasoning frontmatter has nowhere
  to put; update it in the same change as the role. The invariant is *the index
  sits beside the cast*: `.claude/agents/README.md` for a project's own roles,
  `agents/README.md` for a plugin that publishes them. Either way it carries no
  frontmatter, or a loader would offer the index itself as a phantom role.
- **This repo now keeps its own cast index** (`agents/README.md`) instead of
  only shipping the template — it published two agents and had no cast list,
  which is the rule contradicting itself. **And the casting rule is enforced**:
  `test_cast_index_lists_every_shipped_agent_and_nothing_else` checks parity in
  both directions, that each Tier cell names a tier rather than a raw model
  name, and that the File cell resolves;
  `test_free_roaming_roles_carry_the_decision_trail` checks a role the index
  calls free-roaming actually has Decisions / Open threads / Next action in its
  definition. It keys on `free-roaming`, not on Frontier — `pipeline-architect`
  is frontier *and* bounded, and a biconditional on tier would force a trail
  into it that it correctly doesn't have.
- **`plan-critic`** — the free-roaming path had been documented and never
  exemplified; both shipped agents were bounded/procedural. It reads `plan.md`
  and asks whether the Goal is testable, whether the Required Output would
  actually satisfy it, and whether every step traces — each finding with its
  minimal fix. The general rule it demonstrates: **a plugin can ship a
  free-roaming role only when the discipline it embodies is the methodology
  itself.** A domain discipline (economist, game designer) has no universal
  input and a project-specific Boundary; a methodology discipline inherits both
  from the plugin. It carves out the structural half of plan review explicitly
  — headings and bullet counts are command-checkable and belong to a linter —
  or the role would collapse into one wearing a persona.
- **Casting reference** (`agentic-step-execution/references/casting-disciplines.md`)
  — the method for casting any discipline, then six worked examples for the six
  the skill names. **All four pillars appear in every entry and none is
  complete in any entry**, because the discipline supplies one half and the
  assignment supplies the other. Anti-copy-paste is structural, not a
  disclaimer: it addresses the *caster* in the interrogative, so pasting an
  entry into an agent file yields questions addressed to nobody; the lens is
  over-supplied ("carry two or three") so verbatim transfer is visibly wrong;
  and it is one file, never a directory of per-discipline files that are one
  `mv` from being agent definitions. Read on demand — it is not inlined into
  `SKILL.md`, and a test pins that.
  **Kill criteria**, so this stays checkable: (a) an agent definition turns up
  containing a sentence lifted verbatim from it — `test_no_verbatim_transfer…`
  catches this inside the repo, and one sighting outside is the signal;
  (b) entries grow past the six the doctrine names, which
  `test_reference_covers_exactly_the_doctrine_disciplines` blocks without a
  doctrine edit first; (c) anyone calls it "the persona library" — the name
  people reach for is the honest indicator of how they're using it. If the
  method section ever shrinks to a preamble while entries multiply, it has
  become the failure it was built to prevent and should be deleted, not
  repaired.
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
