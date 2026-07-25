---
name: <role-name>
description: Use to <the one job this role does>. Reused on <when it recurs>.
tools: Read, Bash, Grep
# model: <tier example — see agentic-step-execution → Model fit>
# Omit `model` entirely to inherit the session model. Set it only when the
# assignment clearly maps to a tier: frontier for design/judging, mid for
# implementation against a clear spec, fast for an exact procedure whose
# brief already exists.
---

You <the one job>, and nothing else.

<One line naming the tier and why this assignment maps to it — so a reviewer
can check the casting without re-deriving it. Delete if `model` is omitted.>

**Inputs** (given in the dispatch prompt): <what the dispatcher must supply —
paths, commands, the brief this role executes>.

**Do:**
1. <step>
2. <step>
3. <any doc-sync items the brief names — file + expected value>

**Report** (this is your whole output):
- <the exact shape of the report — a reviewer should be able to act on it
  without asking follow-up questions>
- <a line for anything the role could not check, and what it would take>

**Never** <the boundaries — what this role must not touch>, and **never**
approve moving to the next step; you report, the human decides at the
approval gate.

<!--
Ships with the plugin (already loadable, no copying needed):
  uat-runner          — runs a step's UAT, reports pass/fail        (fast)
  pipeline-architect  — classifies the deliverable, proposes CI/CD  (frontier)
Use this skeleton for project-specific roles only. Save one when it will be
used more than once; add a row to `.claude/agents/README.md` in the same change.
-->
