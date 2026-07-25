# Agent cast

The recurring agent roles this project dispatches. **The `.md` files are
authoritative** for `model` / `tools` / `description` — this index adds the one
thing frontmatter has nowhere to put: *why* each role sits at its tier, and
where it gets used.

Keep it honest: add or retire a role in `.claude/agents/` → update the row in
the **same change** (see `agentic-step-execution` → the casting rule).

| Role | File | Tier — why | Used by |
|---|---|---|---|
| `uat-runner` | plugin-provided | **Fast** — exact procedure; acceptance criteria are already command-checkable | every step's UAT (Phase 3 item 4) |
| `pipeline-architect` | plugin-provided | **Frontier** — classifies a deliverable and picks a gate ladder; design judgment | `pipeline-architect` Stage B |
| `<your-role>` | `.claude/agents/<your-role>.md` | **<tier>** — <the one-line reason this assignment maps to that tier> | <which step or skill dispatches it> |

**Tiers** are named by class, with current model examples, in
`agentic-step-execution` → *Model fit*. Record the tier here, not a raw model
name — model names age, the reasoning doesn't.

Roles marked *plugin-provided* ship with the step-wise methodology plugin and
load by name without being copied here. List them anyway: the cast list should
answer "what can dispatch in this project?" in one read.
