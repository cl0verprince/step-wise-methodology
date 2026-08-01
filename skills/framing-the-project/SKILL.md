---
name: framing-the-project
description: Use when a project or feature is still only an idea and the what and why must be settled with the human before any contract, scaffold, or code — at stepwise-delivery Phase 0 (no plan.md yet), when entering Rebuild mode on an adopted project, or mid-project when a major new feature or scope change is proposed for a plan.md that already exists.
---

# Framing the Project

## Overview
Left to default, agents collapse "let's build X" straight into code — intent
unexamined, requirements guessed, the first plausible design treated as the
design. This skill holds Phase 0 open until the *what* and *why* are actually
settled with the human. Everything downstream — the `plan.md` contract, the
step UATs, the SIT — inherits its quality from this conversation.

**The hard gate: no implementation before an approved frame.** No `plan.md`,
no scaffold, no code, no file creation until the frame below has been presented
and the human has approved it. This applies to every project regardless of
perceived simplicity — "simple" projects are where unexamined assumptions
waste the most work. A truly simple project gets a short frame, never a
skipped one.

## The process

**1. Read what exists.** Current directory, docs, recent history, anything the
human pointed at. In Rebuild mode (`adopting-existing-projects`), the survey
already produced this — use it, don't redo it.

**2. Scope-check before detail.** If the ask spans multiple independent
subsystems ("a platform with chat, billing, and analytics"), say so
*immediately* and decompose with the human — which pieces exist, how they
relate, what order — then frame the first piece. Don't spend questions
refining details of a project that needs splitting first.

**3. Ask questions one at a time.** One question per message; a topic that
needs more becomes more questions, not a longer one. Prefer concrete options
over open-ended asks (`AskUserQuestion` fits). Aim at purpose, constraints,
and success criteria — the raw material of the Goal and Required Output.

**4. Propose 2–3 approaches.** Each with trade-offs, **cost, and
effectiveness** — never steer to the easiest route by presenting it alone or
first-by-default. Lead with your recommendation and its *why*. YAGNI
ruthlessly: strip every feature the goal doesn't need, in every approach.

**5. Present the frame in sections, confirming each.** Scale each section to
its complexity — a few sentences when straightforward. Cover what will exist,
the shape of the architecture, the data flow, error handling, how "done" will
be checked. Ask after each section whether it holds; revise where it doesn't.

**6. Self-review, then the human reviews.** Before handing over: any
placeholders or "TBD"s? internal contradictions? a requirement readable two
ways? scope still one project? Fix inline, then ask the human to review the
whole frame.

## Where the frame lands (the state model)

The frame is conversation until Phase 1 makes it durable — it feeds the state
model instead of adding a sixth file:

- **Goal and Required Output** → `authoring-the-master-plan` turns them into
  the `plan.md` contract. The frame's success criteria become the acceptance
  criteria, so make them objectively checkable *here*.
- **The chosen approach and what it ruled out** → carried forward and folded
  into `decisions.json` as its first `by: "human"` entries when Phase 2 seeds
  it. The ruled-out half is what stops a later session re-litigating.
- A genuinely large design that won't fit the contract may get a
  `docs/design/YYYY-MM-DD-<topic>.md` — at the human's call, not by default.

**Terminal state: invoke `authoring-the-master-plan`.** Framing ends in the
contract, never in an implementation skill — the scaffold and the code have
their own phases behind their own gates.

## Mid-project features
A major feature proposed for a project whose `plan.md` already exists gets
the same treatment, scaled down: the hard gate still holds (no contract
amendment, no new step, no code until the human approves the frame), the
questions aim at how the feature changes the Goal and Required Output, and
the approaches carry cost and effectiveness as ever. The terminal state is
`authoring-the-master-plan`'s **amend pass** — new steps appended (or
inserted with a letter suffix), Required Output extended, `plan-critic`
re-dispatched on the amendment — and the frame's decisions go straight into
the existing `decisions.json`. A small, obvious change that doesn't move
the contract doesn't need a frame; a feature that adds steps does.

## Red flags — STOP
- "This is too simple to need a frame" — simple is where assumptions hide; write the short frame
- Writing any file, scaffold, or code before the human approved the frame
- Three questions in one message — the human answers the easy one and the others silently default
- One approach presented as inevitable — or options without their cost and effectiveness
- Refining detail on a multi-subsystem ask that needs decomposing first
- Jumping from an approved frame to code — the next move is `authoring-the-master-plan`, nothing else
