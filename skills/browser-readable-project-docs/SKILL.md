---
name: browser-readable-project-docs
description: Use when keeping a project's decision log and step-flow diagram as offline, double-clickable HTML (reflection.html and workflow.html), updated as decisions are made and the flow changes — for a human who wants to open and read the record in a browser.
---

# Browser-Readable Project Docs

## Overview
Two offline, self-contained HTML pages let a human **double-click and read** the project's living record — no server, no internet:
- `reflection.html` — a log of key decisions, each with its rationale.
- `workflow.html` — a visual diagram of the current step flow.

**Do not hand-write the HTML.** Maintain two small data files and let the bundled script own the markup. Hand-rolled HTML comes out a different size and style every time (observed: 90 vs 300+ lines for the *same* content across agents), drifts on every edit, and burns tokens. Data + one script → one consistent house style, deterministic, auto-escaped, guaranteed offline.

## How to use
1. **At step 0** (already copied? skip — never overwrite a project's copy), copy the bundled `scripts/render_docs.py` into the project (e.g. `scripts/`), and create two data files:
   ```json
   // decisions.json
   [{"date": "2026-07-07", "decision": "...", "rationale": "...",
     "by": "human", "alternatives": "what was ruled out"}]
   // workflow.json
   {"steps": [{"name": "step0_setup", "status": "done"},
              {"name": "step1_cli",   "status": "in_progress",
               "model_tier": "fast",
               "model_tier_why": "projected: design.md + a command-checkable UAT"}]}
   ```
   `status` is `done` | `in_progress` | `awaiting_approval` | `pending`
   (`awaiting_approval` = built, UAT green, stopped at the human gate).
   Convert relative dates ("today") to absolute.

   **`model_tier` is a budget projection, never a licence to downshift.** It
   records what a step is *expected* to cost so the human sees the posture at
   the Phase 2 approval, before it is spent. It cannot be permission, because
   at plan time no step has a `design.md` yet — so the brief test cannot have
   passed. The brief test decides at step start, against the spec that exists
   by then; a recorded `"fast"` that the brief doesn't support runs a tier up
   and the divergence is stated at the gate. Values are `frontier` | `mid` |
   `fast`, and `model_tier_why` carries the reasoning. Both optional —
   **absent means no recommendation was recorded, so inherit the session
   model**, which is the right default anyway. What the tiers *mean* is
   `agentic-step-execution` → *Model fit*: one table, one home, not restated
   here.

   **`decisions.json` holds two kinds of decision, and they don't carry the
   same authority.** `by` names the decider: `"human"` (or absent — every
   pre-`by` entry is the human's) is **binding until the human changes it**;
   any other value is an agent role's **provisional** judgment, made inside the
   latitude it was given, and never overrides a human entry. `alternatives`
   records what was ruled out — the field that stops a later session
   relitigating settled ground. Both are optional; the page marks them when
   present. Which agent decisions are worth folding in is the dispatcher's
   call — see `agentic-step-execution` → *The decision trail*.

   `workflow.json` is the project's **canonical step status** — the one
   answer to "where are we?". Other skills (`stepwise-delivery`,
   `session-handoff`) read it on re-entry, so keep it truthful the moment a
   step starts or the human clears its gate; `plan.md` stays the contract and
   never carries status.
2. **As each decision is made,** append to `decisions.json`; **when the flow changes,** update `workflow.json`. Don't batch — record as it happens.
3. Regenerate the pages:
   ```
   python scripts/render_docs.py --decisions decisions.json --workflow workflow.json --out-dir .
   ```
   Open `reflection.html` / `workflow.html` by double-clicking.

The script is stdlib-only and self-contained (inline CSS + inline SVG). Same data → the same pages, every run. Wire the regenerate command into the conductor so the docs never go stale.
