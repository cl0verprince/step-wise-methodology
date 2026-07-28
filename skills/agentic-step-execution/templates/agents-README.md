# Agent cast

The recurring agent roles this project dispatches. **The `.md` files are
authoritative** for `model` / `tools` / `description` — this index adds the one
thing frontmatter has nowhere to put: *why* each role sits at its tier, and
where it gets used.

Keep it honest: add or retire a role in `.claude/agents/` → update the row in
the **same change** (see `agentic-step-execution` → the casting rule).

| Role | File | Tier — why | Logs decisions? | Used by |
|---|---|---|---|---|
| `uat-runner` | plugin-provided | **Fast** — exact procedure; acceptance criteria are already command-checkable | no — its brief holds them | every step's UAT (Phase 3 item 4) |
| `pipeline-architect` | plugin-provided | **Frontier** — classifies a deliverable and picks a gate ladder; design judgment | yes — archetype + level, with what it ruled out | `pipeline-architect` Stage B |
| `plan-critic` | plugin-provided | **Frontier** — free-roaming; it judges whether a checkable brief exists yet, so there is none to downshift onto | yes → `decisions.json` as `by: plan-critic` | `authoring-the-master-plan`'s review pass — Phase 1, and each amendment |
| `<bounded-role>` | `.claude/agents/<name>.md` | **<tier>** — <why this assignment maps to that tier> | no | <which step or skill dispatches it> |
| `<free-roaming-role>` | `.claude/agents/<name>.md` | **Frontier** — free-roaming; no checkable brief exists to downshift onto | yes → `decisions.json` as `by: <name>` | <the open question it's dispatched on> |

**Tiers** are named by class, with current model examples, in
`agentic-step-execution` → *Model fit*. Record the tier here, not a raw model
name — model names age, the reasoning doesn't.

**Logs decisions?** Free-roaming roles (the ones whose judgment *is* the
deliverable) return decisions with what they ruled out, and the dispatcher
folds the durable ones into `decisions.json` tagged `by: <role-name>`. Those
entries are **provisional** — an agent's judgment inside the latitude it was
given — and never override a `by: "human"` entry, which is binding. Bounded
roles log nothing: their decisions were made in the brief, before the dispatch.

Roles marked *plugin-provided* ship with the step-wise methodology plugin and
load by name without being copied here. List them anyway: the cast list should
answer "what can dispatch in this project?" in one read.

**Authoring a plugin rather than using one?** The invariant is *the index sits
beside the cast*. Roles in `.claude/agents/` → the index is
`.claude/agents/README.md`. Roles published from a plugin's own `agents/` →
the index is `agents/README.md`, and the File column carries the real path
instead of the *plugin-provided* marker. The step-wise plugin keeps its own
copy that way; it is the worked example. Either way the index carries no
frontmatter — it shares a directory with agent definitions, and a loader
registers anything with a `name` + `description` block.
