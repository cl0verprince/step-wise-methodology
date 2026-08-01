# Step-Wise Methodology

A Claude Code **plugin** for building any new project or major feature the same disciplined way every time: plan first, work in visible **numbered steps**, acceptance-test each step, protect secrets, keep the code readable and in sync with its docs — and **stop for your approval before moving on**.

Language-agnostic. Efficient by design (skills load only when their concern is active).

## Install

```
/plugin marketplace add cl0verprince/step-wise-methodology
/plugin install step-wise-methodology@stepwise
```

> **Self-contained:** framing, test-first discipline, subagent fan-out, and branch finishing are built in — no companion plugin required. Several skills adapt ideas from Jesse Vincent's MIT-licensed [superpowers](https://github.com/obra/superpowers) plugin (details in the [CHANGELOG](CHANGELOG.md)); superpowers remains fully compatible alongside, since step-wise invokes its own skills by name.

## What's inside

| Skill | Use it when |
|---|---|
| `stepwise-delivery` *(orchestrator)* | starting a new project or major feature — drives the whole phased, gated workflow |
| `adopting-existing-projects` | bringing the methodology to a codebase that wasn't built with it — survey first, then the human picks ride / adopt / rebuild |
| `framing-the-project` | Phase 0 — settling the *what* and *why* with the human before any file exists; no code until the frame is approved |
| `authoring-the-master-plan` | writing the master `plan.md` (Goal / Required Output / ordered steps) |
| `test-first-discipline` | writing or changing production code — failing test first, watch it fail, minimal code, watch it pass |
| `deterministic-conductors` | building the reproducible run-the-pipeline entry point (any language) |
| `browser-readable-project-docs` | keeping an offline, double-clickable decision log + flow diagram |
| `secret-safe-commits` | committing — never leak `.env`, keys, or credentials |
| `craftsmanship-bar` | holding code to clean, reviewable, no-slop, matches-the-docs standards |
| `agentic-step-execution` | using subagents / parallel workflows to build a step — casting, model tiers, and the full slice-execution loop (workspace, briefs, ledger, bounded fix loop) |
| `finishing-the-branch` | the work is done and the branch needs a disposition — protection-aware menu: merge, PR, or keep; the human decides |
| `pipeline-architect` | connecting the repo to GitHub (init → push → branch protection) and deriving the right CI gates from `plan.md` + the pipeline maturity ladder, in approval-gated stages |
| `context-meter` | showing context usage, time-to-red, turns, duration, and cost as a traffic light in the Claude Code status line |
| `session-handoff` | context is running high — write a tight `HANDOFF.md` to resume in a fresh session |

## Agents it ships

Three agent roles load by name once the plugin is installed — no copying into
`.claude/agents/`. The cast index at [`agents/README.md`](agents/README.md)
carries the reasoning frontmatter has nowhere to put: why each sits at its tier.

| Role | Tier | Does |
|---|---|---|
| `uat-runner` | Fast | runs a step's acceptance test and reports `PASS` / `FAIL` / `UNCHECKABLE` per criterion |
| `pipeline-architect` | Frontier | reads `plan.md`, classifies the deliverable, proposes the archetype, gate set, and maturity level |
| `plan-critic` | Frontier, free-roaming | critiques `plan.md` — is the Goal testable, would the Required Output satisfy it, does every step trace — each finding with its minimal fix |

All three are read-only and advisory: they report, and the human clears the gate.

## Project state model

A step-wise project's durable state is five small root files, each owning exactly one concern:

| File | Owns | Maintained via |
|---|---|---|
| `plan.md` | the **contract** — goal, required output, ordered steps (never status) | `authoring-the-master-plan` |
| `workflow.json` | the **canonical step status** — `done` / `in_progress` / `awaiting_approval` / `pending` — plus each step's plan-time `model_tier` projection | every skill that starts, finishes, or adds a step |
| `decisions.json` | the **why-log** — what was decided, why, what it ruled out, and by whom (`by: "human"` is binding, `by: <agent-role>` is provisional) | `browser-readable-project-docs` (schema + rendering); appended by whoever decides |
| `pipeline.md` | the **delivery posture** — archetype, CI maturity level, active gates | `pipeline-architect` |
| `HANDOFF.md` | the **volatile last-session memory**, pointing at the rest | `session-handoff` |

`decisions.json` is rendered to `reflection.html` by `browser-readable-project-docs`. It is the only one of the five that a fresh session cannot reconstruct by reading the code: the contract, the status, and the posture are all visible in the artifacts, but *why* an option was rejected exists nowhere else.

(A step built by dispatched slices also gets `.stepwise/<step>/` — git-ignored, self-cleaning per-step scratch for briefs, reports, and the slice ledger. Scratch, not state: it is deleted once the human clears the step's gate, and it is **not** a sixth state file.)

**The re-entry rule:** every skill detects before it creates. If its artifact already exists it reconciles and extends — it never re-scaffolds. Invoked on an existing project, `stepwise-delivery` reads these five files first, reports where the project stands, and resumes at the right phase.

The **`context-meter`** ships a bundled, stdlib-only status-line script
(`skills/context-meter/scripts/context_meter.py`): a 🟢/🟡/🔴 traffic light,
live token count and window size, and a full dashboard line — model, git
branch, current `workflow.json` step, turn count and session duration, cost
and burn rate, and a time-to-red ETA against a red line that adapts to the
compaction point actually observed on this machine — rendered at the bottom
of the Claude Code pane inside PyCharm / VS Code. Setup is agent-led: ask
Claude to enable it and it wires the `settings.json` `statusLine` block for
you; see its `SKILL.md` for details.

## License

MIT
