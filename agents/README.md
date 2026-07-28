# Agent cast — the roles this plugin ships

The agent roles the **step-wise methodology plugin publishes**. Installing the
plugin makes every row here loadable by name in any project; none of them has
to be copied into a project's `.claude/agents/`.

**The `.md` files are authoritative** for `model` / `tools` / `description` —
this index adds the one thing frontmatter has nowhere to put: *why* each role
sits at its tier, and where it gets used.

Keep it honest: add or retire a role in `agents/` → update the row in the
**same change** (`agentic-step-execution` → the casting rule; `craftsmanship-bar`
→ docs-with-code). `tests/test_skills_structure.py` enforces both directions.

| Role | File | Tier — why | Logs decisions? | Used by |
|---|---|---|---|---|
| `uat-runner` | `agents/uat-runner.md` | **Fast** — an exact procedure; acceptance criteria are already required to be command-checkable, so the rigor is in the criteria | no — its brief holds them | every step's UAT (`stepwise-delivery` Phase 3 item 4) |
| `pipeline-architect` | `agents/pipeline-architect.md` | **Frontier** — classifies a deliverable and picks a gate ladder; design judgment against a contract, not a procedure | yes — archetype and maturity level, with the rubric rows it ruled out | `pipeline-architect` Stage B (classify and propose) |
| `plan-critic` | `agents/plan-critic.md` | **Frontier** — free-roaming; it judges whether a checkable brief exists yet, so there is none to downshift onto | yes → `decisions.json` as `by: plan-critic` | `authoring-the-master-plan`'s review pass — `stepwise-delivery` Phase 1, and each amendment |

**Tiers** are named by class, with current model examples, in
`agentic-step-execution` → *Model fit*. Record the tier here, not a raw model
name — model names age, the reasoning doesn't. Frontmatter still carries the
concrete `model:`.

**Logs decisions?** Free-roaming roles — the ones whose judgment *is* the
deliverable — end their report with decisions, what each one ruled out, open
threads, and a next action; the dispatcher folds the durable ones into the
project's `decisions.json` tagged `by: <role-name>`. Those entries are
**provisional** — an agent's judgment inside the latitude it was given — and
never override a `by: "human"` entry, which is binding. Bounded roles log
nothing: their decisions were made in the brief, before the dispatch.

**This file carries no frontmatter on purpose.** It lives in an agent-loader
directory, and a loader registers an agent from `name` + `description`
frontmatter — so an index without any is skipped rather than offered as a
phantom role. `test_cast_index_is_not_loadable_as_an_agent` pins that.

**This is the publisher's copy.** A project that *uses* the plugin keeps its own
cast list at `.claude/agents/README.md` (start from
`skills/agentic-step-execution/templates/agents-README.md`), listing these three
as *plugin-provided* alongside its project-local roles.
