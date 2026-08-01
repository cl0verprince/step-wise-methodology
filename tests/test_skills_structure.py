"""Structural gates for the plugin itself: manifests, frontmatter, templates.

These are the checks that have historically regressed by hand-editing:
version drift between the two manifests, frontmatter typos, a template
ci.yml that no longer parses, and status-vocabulary drift across files.
"""
import json
import re
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
SKILLS = sorted(p for p in (REPO / "skills").iterdir() if p.is_dir())

# One source of truth for "what is a shipped agent", so the README exclusion
# cannot drift between the tests that glob this directory.
AGENTS = sorted(p for p in (REPO / "agents").glob("*.md") if p.name != "README.md")
CAST_INDEX = REPO / "agents" / "README.md"
TIERS = ("**Frontier**", "**Mid**", "**Fast**")
MODEL_NAMES = ("opus", "sonnet", "haiku", "fable")

CANONICAL_STATUSES = ["done", "in_progress", "awaiting_approval", "pending"]


def _frontmatter(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{skill_md}: no frontmatter opener"
    return text.split("---")[1]


def _cast_rows(index_md: Path) -> list:
    """The cast index's five-column table, as rows of stripped cells.

    Header, separator and any non-five-column line are skipped, so the prose
    around the table stays free-form. Cell text must not contain a literal `|`.
    """
    rows = []
    for line in index_md.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) != 5 or cells[0] == "Role" or set(cells[0]) <= set("-: "):
            continue
        rows.append(cells)
    return rows


def test_every_skill_has_valid_frontmatter():
    assert SKILLS, "no skills found"
    for skill_dir in SKILLS:
        skill_md = skill_dir / "SKILL.md"
        assert skill_md.exists(), f"{skill_dir.name}: missing SKILL.md"
        fm = _frontmatter(skill_md)
        assert len(fm) <= 1024, f"{skill_dir.name}: frontmatter over 1024 chars"
        name = re.search(r"^name: ([a-z0-9-]+)$", fm, re.M)
        assert name, f"{skill_dir.name}: bad or missing name"
        assert name.group(1) == skill_dir.name, (
            f"{skill_dir.name}: frontmatter name '{name.group(1)}' != dir name"
        )
        assert re.search(r"^description: \S", fm, re.M), (
            f"{skill_dir.name}: missing description"
        )


def test_manifests_parse_and_versions_match():
    plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text("utf-8"))
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text("utf-8"))
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"])
    assert market["plugins"][0]["version"] == plugin["version"], (
        "plugin.json and marketplace.json versions differ"
    )


def test_ci_template_is_valid_yaml_with_expected_jobs():
    ci = yaml.safe_load(
        (REPO / "skills/pipeline-architect/templates/ci.yml").read_text("utf-8")
    )
    assert set(ci["jobs"]) == {"gates", "release"}
    # Least privilege: permissions live on jobs, not the workflow.
    assert "permissions" not in ci, "workflow-level permissions reintroduced"
    assert ci["jobs"]["gates"]["permissions"] == {"contents": "read"}
    assert ci["jobs"]["release"]["permissions"] == {"contents": "write"}


def test_state_model_is_five_files_everywhere():
    """decisions.json is part of the state model, not a footnote.

    It was the fifth file the docs called four, and Phase R never read it —
    so a re-entering session recovered contract, status and posture but never
    the reasoning, which is the only part it cannot rebuild from the code.
    """
    readme = (REPO / "README.md").read_text("utf-8")
    assert "five small root files" in readme, "state model still says four"
    assert "| `decisions.json` |" in readme, "decisions.json not a state-model row"

    phase_r = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    assert "decisions.json" in phase_r, "Phase R does not read the why-log"

    adopt = (REPO / "skills/adopting-existing-projects/SKILL.md").read_text("utf-8")
    assert "decisions.json" in adopt, "Adopt mode never creates the why-log"
    assert "four state files" not in adopt, "Adopt mode still says four"


def test_status_vocabulary_is_consistent():
    """The canonical statuses must agree everywhere they're spelled out."""
    render = (REPO / "skills/browser-readable-project-docs/scripts/render_docs.py").read_text("utf-8")
    for status in CANONICAL_STATUSES:
        assert f'"{status}"' in render, f"render_docs.py missing status {status}"
    handoff = (REPO / "skills/session-handoff/templates/HANDOFF.md").read_text("utf-8")
    assert "blocked" not in handoff, "HANDOFF.md uses non-canonical 'blocked'"
    for status in CANONICAL_STATUSES:
        assert status in handoff, f"HANDOFF.md missing status {status}"


def test_model_fit_rubric_is_complete():
    """The model-fit rubric lives in exactly one place and covers every tier.

    Spec 2026-07-22 §5 puts the rubric in agentic-step-execution. A tier that
    silently drops out of the table is how the old Opus/Sonnet-only doctrine
    came back.
    """
    rubric = (REPO / "skills/agentic-step-execution/SKILL.md").read_text("utf-8")
    assert "## Model fit" in rubric, "rubric section missing"
    for tier in ("**Frontier**", "**Mid**", "**Fast**"):
        assert tier in rubric, f"rubric missing tier {tier}"
    for signal in ("design", "implementation", "extractions", "verification"):
        assert signal in rubric, f"rubric missing assignment signal '{signal}'"
    # The downshift gate and the doc-drift rule are the two things that make
    # the Fast row safe; without them the table is just a price list.
    assert "brief test" in rubric, "rubric missing the brief test"
    assert "craftsmanship-bar" in rubric, "rubric missing the doc-sync rule"


def test_role_casting_is_documented():
    """The rubric covers free-roaming roles, not only mechanical executors.

    Without this the skill reads as extraction-only and nothing says whether a
    persona role is well-cast or just wearing a costume.
    """
    skill = (REPO / "skills/agentic-step-execution/SKILL.md").read_text("utf-8")
    assert "## Role casting" in skill, "role-casting section missing"
    assert "casting test" in skill.lower(), "no casting test"
    for pillar in ("Lens", "Artifact", "Standards", "Boundary"):
        assert f"**{pillar}**" in skill, f"casting test missing the {pillar} pillar"
    # Free-roaming roles must resolve to frontier *via* the brief test.
    assert "free-roaming" in skill.lower()
    assert "advisory" in skill.lower(), "missing the cannot-clear-a-gate rule"


def test_decision_trail_is_documented():
    """Frontier roles owe a decision trail; the two deciders stay distinguishable."""
    skill = (REPO / "skills/agentic-step-execution/SKILL.md").read_text("utf-8")
    assert "decision trail" in skill.lower(), "decision-trail section missing"
    assert "decisions.json" in skill, "trail not wired to the project why-log"
    assert "provisional" in skill and "binding" in skill, (
        "agent vs human decision authority not stated"
    )
    # The renderer must actually support what the skill promises.
    renderer = (
        REPO / "skills/browser-readable-project-docs/scripts/render_docs.py"
    ).read_text("utf-8")
    assert '"by"' in renderer and '"alternatives"' in renderer, (
        "render_docs.py does not read the fields the rubric tells agents to write"
    )
    docs_skill = (REPO / "skills/browser-readable-project-docs/SKILL.md").read_text("utf-8")
    assert '"by"' in docs_skill, "decisions.json schema owner does not document `by`"


def test_model_rubric_has_one_home():
    """The rubric table lives in exactly one skill; everyone else points at it.

    Broadened from stepwise-delivery to every skill when `model_tier` gave a
    second skill (the schema owner) a reason to talk about tiers: the moment
    two files carry the table, they drift, and the cheaper one wins by being
    read first.

    The literal `| **Fast**` is deliberate — pipe plus bold is a table row.
    Loosening it to `**Fast**` would false-positive on the legitimate
    tier-vocabulary prose the schema owner now carries.
    """
    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    assert "agentic-step-execution" in delivery, "no pointer to the rubric"
    for skill_dir in SKILLS:
        if skill_dir.name == "agentic-step-execution":
            continue
        text = (skill_dir / "SKILL.md").read_text("utf-8")
        assert "| **Fast**" not in text, (
            f"{skill_dir.name}: rubric table duplicated — point at "
            "`agentic-step-execution` → Model fit instead"
        )


def test_no_stale_model_bans():
    """The pre-rubric bans must not creep back into any skill.

    Regression guard: these phrasings contradicted the approved spec for four
    months before anyone noticed.
    """
    banned = [
        "never recommend haiku",
        "never recommend or suggest fable",
        "only downshift is sonnet",
    ]
    for skill_dir in SKILLS:
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8").lower()
        for phrase in banned:
            assert phrase not in text, f"{skill_dir.name}: stale model ban '{phrase}'"


def test_plugin_agents_have_valid_frontmatter():
    """Shipped agents must be loadable: name matches file, model is a known tier."""
    agents = AGENTS
    assert agents, "no plugin agents found"
    tiers = set(MODEL_NAMES)
    for agent_md in agents:
        fm = _frontmatter(agent_md)
        name = re.search(r"^name: ([a-z0-9-]+)$", fm, re.M)
        assert name, f"{agent_md.name}: bad or missing name"
        assert name.group(1) == agent_md.stem, (
            f"{agent_md.name}: frontmatter name '{name.group(1)}' != file stem"
        )
        assert re.search(r"^description: \S", fm, re.M), f"{agent_md.name}: no description"
        model = re.search(r"^model: (\S+)$", fm, re.M)
        assert model, f"{agent_md.name}: missing model"
        assert model.group(1) in tiers, (
            f"{agent_md.name}: model '{model.group(1)}' is not a rubric tier example"
        )


def test_cast_index_is_not_loadable_as_an_agent():
    """The index lives in an agent-loader directory and must not register as one.

    A loader builds an agent from `name` + `description` frontmatter, so an
    index carrying none is skipped rather than offered as a phantom role.
    """
    assert CAST_INDEX.exists(), "agents/README.md — the cast index — is missing"
    text = CAST_INDEX.read_text(encoding="utf-8")
    assert not text.startswith("---"), (
        "cast index opens with frontmatter — a loader would register it as an agent"
    )
    for field in ("name:", "description:", "model:", "tools:"):
        assert not re.search(rf"^{re.escape(field)}", text, re.M), (
            f"cast index has a top-level `{field}` line — it reads as agent frontmatter"
        )


def test_cast_index_lists_every_shipped_agent_and_nothing_else():
    """The casting rule, enforced: a role and its row change in the same commit.

    This was prose, and nothing checked it — which is exactly how a cast index
    goes stale one role at a time. `agents/README.md` is the publisher's copy
    of the list the template describes for consuming projects.
    """
    rows = _cast_rows(CAST_INDEX)
    assert rows, "cast index has no role rows"

    listed = {}
    for cells in rows:
        match = re.fullmatch(r"`([a-z0-9-]+)`", cells[0])
        assert match, f"Role cell {cells[0]!r} must be a single `backticked-name`"
        assert match.group(1) not in listed, f"duplicate row for {match.group(1)}"
        listed[match.group(1)] = cells

    shipped = {p.stem for p in AGENTS}
    assert set(listed) == shipped, (
        f"cast index out of sync — missing rows: {sorted(shipped - set(listed))}; "
        f"rows for no such agent: {sorted(set(listed) - shipped)}"
    )

    for role, (_role, file_cell, tier_cell, _logs, used_by) in listed.items():
        path = file_cell.strip("`")
        assert (REPO / path).is_file(), f"{role}: File cell '{path}' does not exist"
        assert Path(path).stem == role, f"{role}: File cell points at '{path}'"
        assert any(t in tier_cell for t in TIERS), (
            f"{role}: Tier cell names no tier from the Model fit rubric"
        )
        assert not any(m in tier_cell.lower() for m in MODEL_NAMES), (
            f"{role}: Tier cell names a raw model — record the tier; "
            "frontmatter is authoritative for `model`"
        )
        assert used_by, f"{role}: no 'Used by'"


def test_free_roaming_roles_carry_the_decision_trail():
    """Red flag: a free-roaming role returning conclusions with nothing to
    resume from. The index's Tier cell is where a role declares itself
    free-roaming; this checks the declaration is backed by the file.

    Keyed on `free-roaming`, deliberately not on Frontier: `pipeline-architect`
    is Frontier and logs decisions, but is bounded/procedural and correctly has
    no three-section trail. The doctrine's dichotomy is fast-and-bounded vs
    frontier-and-free-roaming; a biconditional on tier would force scope creep
    into a shipped agent.
    """
    for role, file_cell, tier_cell, logs, _used in _cast_rows(CAST_INDEX):
        logs = logs.lower()
        assert logs.startswith(("yes", "no")), (
            f"{role}: 'Logs decisions?' must start with yes or no"
        )
        if "free-roaming" not in tier_cell.lower():
            if "**Fast**" in tier_cell:
                assert logs.startswith("no"), (
                    f"{role}: a fast role's decisions were made in its brief"
                )
            continue
        assert "**Frontier**" in tier_cell, (
            f"{role}: free-roaming roles fail the brief test by construction — "
            "they belong at frontier tier"
        )
        assert logs.startswith("yes"), f"{role}: a free-roaming role owes a decision trail"
        body = (REPO / file_cell.strip("`")).read_text(encoding="utf-8")
        for section in ("**Decisions**", "**Open threads**", "**Next action**"):
            assert section in body, (
                f"{role}: the index declares it free-roaming but its definition "
                f"has no {section}"
            )


def test_cast_index_template_exists():
    """The casting rule is only enforceable if the index template ships."""
    index = REPO / "skills/agentic-step-execution/templates/agents-README.md"
    assert index.exists(), "cast-index template missing"
    text = index.read_text("utf-8")
    assert "| Role | File | Tier" in text, "cast index has no table header"
    for agent in AGENTS:
        assert agent.stem in text, f"cast index template omits shipped agent {agent.stem}"


def test_no_references_to_moved_templates():
    """pipeline-architect became a real agent — no dangling template pointers."""
    for skill_dir in SKILLS:
        text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        assert "templates/pipeline-architect.md" not in text, (
            f"{skill_dir.name}: points at a template that no longer exists"
        )


def test_repo_hygiene():
    assert (REPO / "LICENSE").exists()
    assert (REPO / "CHANGELOG.md").exists()
    version = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text("utf-8"))["version"]
    assert f"## {version}" in (REPO / "CHANGELOG.md").read_text("utf-8"), (
        f"CHANGELOG.md has no entry for current version {version}"
    )


# ---------------------------------------------------------------- casting reference

REFERENCE = REPO / "skills/agentic-step-execution/references/casting-disciplines.md"
CASTING_SKILL = REPO / "skills/agentic-step-execution/SKILL.md"

# The six the doctrine itself names. Pinned here so a seventh entry costs a
# doctrine edit first — that is what stops the reference growing into a library.
DOCTRINE_DISCIPLINES = (
    "product manager", "economist", "data scientist",
    "game designer", "3D modeller", "exploratory QA",
)
ENTRY_FIELDS = (
    "**Cast one when**", "**Standing questions**", "**Rigor it owes**",
    "**Where this discipline forks**", "**Shapes its output can take**",
    "**What it must not do**", "**Slop signature**",
)
PILLAR_GLOSSES = ("the lens", "the standards", "the artifact", "the boundary")


def _entry_sections(text: str) -> dict:
    """Every `## ` section except the method one, as {heading: body}."""
    sections, heading, buf = {}, None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if heading is not None:
                sections[heading] = "\n".join(buf)
            heading, buf = line[3:].strip(), []
        elif heading is not None:
            buf.append(line)
    if heading is not None:
        sections[heading] = "\n".join(buf)
    return {h: b for h, b in sections.items() if not h.lower().startswith("the method")}


def _shingles(text: str, n: int = 8) -> set:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def test_casting_reference_exists_and_is_linked():
    """A pointer outside the `## Role casting` section is a pointer nobody
    reaches at the moment they are actually casting a role."""
    assert REFERENCE.exists(), "casting reference missing"
    text = CASTING_SKILL.read_text(encoding="utf-8")
    start = text.index("## Role casting")
    end = text.find("\n## ", start + 1)
    section = text[start:end if end != -1 else len(text)]
    assert "references/casting-disciplines.md" in section, (
        "the casting reference is not linked from inside the Role casting section"
    )


def test_casting_reference_is_not_shaped_like_an_agent_definition():
    """The whole thesis, as an assertion: this is a reference, not a template.

    Fails the day someone 'helpfully' regularises the entries into the shape of
    a system prompt — which is the exact copy-paste path the design prevents.
    """
    text = REFERENCE.read_text(encoding="utf-8")
    assert not text.startswith("---"), "reference opens with frontmatter"
    for field in ("name:", "model:", "description:", "tools:"):
        assert not re.search(rf"^{re.escape(field)}", text, re.M), (
            f"reference has a top-level `{field}` line — that is agent frontmatter"
        )
    assert not re.search(r"^You are ", text, re.M), (
        "reference addresses an agent — it must address the caster"
    )
    for marker in ("**Do:**", "**Report**", "**Inputs**", "**Never**"):
        assert marker not in text, (
            f"reference uses agent-definition section marker {marker}"
        )


def test_reference_covers_exactly_the_doctrine_disciplines():
    """No extras: growing the catalog costs a doctrine edit first."""
    # Whitespace-normalised because the doctrine's list wraps mid-name across
    # two lines; a raw substring check passes only by coincidence.
    doctrine = re.sub(r"\s+", " ", CASTING_SKILL.read_text(encoding="utf-8"))
    for name in DOCTRINE_DISCIPLINES:
        assert name in doctrine, f"SKILL.md no longer names the discipline '{name}'"
    entries = {h.lower() for h in _entry_sections(REFERENCE.read_text(encoding="utf-8"))}
    assert entries == {d.lower() for d in DOCTRINE_DISCIPLINES}, (
        f"reference entries {sorted(entries)} != doctrine's list "
        f"{sorted(d.lower() for d in DOCTRINE_DISCIPLINES)}"
    )


def test_every_entry_leaves_the_assignment_half_open():
    """An entry with no question in it has been finished — which makes it a
    role definition, which is the thing this file must never contain."""
    for heading, body in _entry_sections(REFERENCE.read_text(encoding="utf-8")).items():
        for field in ENTRY_FIELDS:
            assert field in body, f"{heading}: missing field {field}"
        for gloss in PILLAR_GLOSSES:
            assert gloss in body, f"{heading}: no '{gloss}' pillar gloss"
        assert body.count("?") >= 2, (
            f"{heading}: fewer than two caster-directed questions — the "
            "incompleteness is what stops it being pasted as a role"
        )


def test_method_precedes_the_worked_examples():
    """Ordering is the non-exhaustiveness mechanism, so pin it."""
    text = REFERENCE.read_text(encoding="utf-8")
    method = text.index("## The method")
    first_entry = min(text.index(f"\n## {h}") for h in _entry_sections(text))
    assert method < first_entry, "the worked examples precede the method"
    opening = text[:600]
    assert "not a persona library" in opening
    assert "no entry here is a role definition" in opening


def test_no_verbatim_transfer_from_reference_into_shipped_agents():
    """A template is meant to leave fingerprints on the artifact; a reference
    is not. The positive control keeps the metric from going vacuous."""
    control = _shingles((REPO / "skills/agentic-step-execution/templates"
                         / "agent-definition.md").read_text(encoding="utf-8"))
    control &= _shingles((REPO / "agents/uat-runner.md").read_text(encoding="utf-8"))
    assert control, "positive control empty — the shingler is broken, not the prose"

    reference = _shingles(REFERENCE.read_text(encoding="utf-8"))
    for agent in AGENTS:
        shared = reference & _shingles(agent.read_text(encoding="utf-8"))
        assert not shared, (
            f"{agent.name} shares wording with the casting reference: "
            f"{sorted(' '.join(s) for s in shared)[:2]} — the reference supplies "
            "the discipline's half; point at SKILL.md rather than restating it"
        )


def test_no_seniority_inflation_in_casting_material():
    """SKILL.md bans it in prose; this makes the ban checkable."""
    banned = ("world-class", "world class", "years of experience", "20 years",
              "top firms", "seasoned", "renowned", "expert-level", "10x")
    for path in [REFERENCE, *AGENTS]:
        text = path.read_text(encoding="utf-8").lower()
        for phrase in banned:
            assert phrase not in text, f"{path.name}: seniority inflation '{phrase}'"


def test_reference_is_not_inlined_into_skill_md():
    """Progressive disclosure: the catalog is read on demand, not on every load."""
    text = CASTING_SKILL.read_text(encoding="utf-8")
    for label in ("Standing questions", "Slop signature", "Rigor it owes"):
        assert label not in text, (
            f"SKILL.md inlines the reference's '{label}' field — keep it in "
            "references/, which is only read when someone is casting"
        )


# ------------------------------------------------- plan-time model tier (§5)

def test_projection_is_not_a_downshift_license():
    """The single most important assertion in the plan-time half.

    Spec §5's plan-time design predates its own 2026-07-25 amendment, which
    re-gated Fast on a written brief. At Phase 2 no step has a `design.md`, so
    a recorded `"fast"` cannot mean the brief test passed — but a reader who
    finds one in `workflow.json` will cite it as permission unless both the
    schema owner and the orchestrator say otherwise in words.

    Without this, the field silently re-legalises what stepwise-delivery
    already red-flags.
    """
    owner = (REPO / "skills/browser-readable-project-docs/SKILL.md").read_text("utf-8")
    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    for path, text in (("schema owner", owner), ("stepwise-delivery", delivery)):
        low = text.lower()
        assert "model_tier" in text, f"{path}: never mentions model_tier"
        assert "licence to downshift" in low or "license to downshift" in low, (
            f"{path}: does not say a recorded tier is not a licence to downshift"
        )
    assert "budget projection" in owner.lower(), (
        "schema owner does not frame model_tier as a projection"
    )
    assert "brief test" in delivery.lower(), (
        "stepwise-delivery does not say what actually decides the tier"
    )


def test_gate_report_names_the_next_steps_tier():
    """Step N's gate is *after* step N is built, so its own tier there is a
    post-mortem. The actionable content is step N+1's — the gate is the last
    stop before it starts."""
    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    start = delivery.index("## The approval gate")
    end = delivery.find("\n## ", start + 1)
    gate = delivery[start:end if end != -1 else len(delivery)]
    assert "tier" in gate.lower(), "the gate report never mentions the planned tier"
    assert "/model" in gate, "the gate report gives the human no way to act on it"


def test_plan_md_never_carries_model_tier():
    """Execution posture belongs to workflow.json; plan.md is the contract.

    The same rule that keeps status out of plan.md — spec:181 is explicit that
    the tier is recorded in workflow.json and never in the contract.
    """
    for rel in ("skills/authoring-the-master-plan/SKILL.md",
                "skills/authoring-the-master-plan/templates/plan.md"):
        text = (REPO / rel).read_text("utf-8")
        assert "model_tier" not in text, f"{rel}: the contract carries execution posture"
    skill = (REPO / "skills/authoring-the-master-plan/SKILL.md").read_text("utf-8")
    assert "Status never lives here" in skill, (
        "the rule that keeps posture out of plan.md was removed"
    )


def test_model_tier_vocabulary_is_consistent():
    """The three tier tokens agree between the renderer and the schema owner."""
    render = (REPO / "skills/browser-readable-project-docs/scripts/render_docs.py").read_text("utf-8")
    for tier in ("frontier", "mid", "fast"):
        assert f'"{tier}"' in render, f"render_docs.py missing tier {tier}"
    owner = (REPO / "skills/browser-readable-project-docs/SKILL.md").read_text("utf-8")
    for tier in ("frontier", "mid", "fast"):
        assert tier in owner, f"schema owner does not document tier {tier}"


def test_adopted_projects_get_no_retroactive_tier():
    """A tier for work already done is fiction — the projection is a forecast."""
    adopt = (REPO / "skills/adopting-existing-projects/SKILL.md").read_text("utf-8")
    assert "model_tier" in adopt, "Adopt mode says nothing about the tier field"


# ------------------------------------------- internalized methodology skills

def test_framing_is_wired_in():
    """Phase 0 and Rebuild both route to the in-house framing skill, and the
    skill itself terminates in the contract, never in implementation.

    The terminal-state pin matters because the observed failure mode (upstream,
    in the skill this one adapts) was agents jumping from an approved design
    straight to an implementation skill.
    """
    framing = (REPO / "skills/framing-the-project/SKILL.md").read_text("utf-8")
    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    adopt = (REPO / "skills/adopting-existing-projects/SKILL.md").read_text("utf-8")

    assert "framing-the-project" in delivery, "Phase 0 does not route to the skill"
    assert "framing-the-project" in adopt, "Rebuild mode does not route to the skill"

    assert "authoring-the-master-plan" in framing, "no terminal state"
    assert "Terminal state" in framing, "terminal state not stated as a rule"
    assert "decisions.json" in framing, "the frame's decisions never reach the why-log"
    assert "hard gate" in framing.lower(), "the no-implementation gate is missing"
    # The frame feeds the five files; it must not invent a sixth.
    assert "sixth file" in framing, "state-model discipline not stated"
    # Framing is not only Phase 0: a mid-project feature with an existing
    # plan.md gets framed too, or "add X" jumps straight to the contract.
    assert "Mid-project" in framing, "mid-project features never get framed"
    fm = _frontmatter(REPO / "skills/framing-the-project/SKILL.md")
    assert "already exists" in fm, (
        "the description does not trigger on projects whose plan.md exists"
    )


def test_tdd_iron_law_has_one_home():
    """The Iron Law lives in test-first-discipline; everyone else points at it.

    Same shape as the model-rubric one-home rule: the moment two files carry
    the law, they drift, and the softer copy wins by being read first.
    """
    IRON_LAW = "NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST"
    homes = [
        d.name for d in SKILLS
        if IRON_LAW in (d / "SKILL.md").read_text(encoding="utf-8")
    ]
    assert homes == ["test-first-discipline"], (
        f"Iron Law homes: {homes} — expected exactly test-first-discipline"
    )

    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    pipeline = (REPO / "skills/pipeline-architect/SKILL.md").read_text("utf-8")
    assert "test-first-discipline" in delivery, "Phase 3 does not point at the skill"
    assert "test-first-discipline" in pipeline, "the unit-test gate row lost its pointer"

    tdd = (REPO / "skills/test-first-discipline/SKILL.md").read_text("utf-8")
    # The two moves that make the skill fit the methodology, not just restate TDD:
    assert "UAT" in tdd, "the UAT-is-not-a-substitute boundary is missing"
    assert "characterization" in tdd.lower(), (
        "the adopted-project golden-master exception is missing — without it "
        "the Iron Law contradicts adopting-existing-projects' safety net"
    )


def test_slice_loop_has_one_home_and_is_linked_not_inlined():
    """The slice-execution mechanics live in one reference; SKILL.md points.

    The ledger line formats and the fix-loop cap are the two grep-able
    contracts of the loop — duplicated anywhere, they drift, and a controller
    resuming from the stale copy re-dispatches finished work.
    """
    ref = REPO / "skills/agentic-step-execution/references/slice-execution-loop.md"
    assert ref.exists(), "slice-execution-loop reference missing"
    ref_text = ref.read_text(encoding="utf-8")

    LEDGER_LINE = "Slice <N>: complete"
    CAP_PHRASE = "Five rounds maximum"
    assert LEDGER_LINE in ref_text and CAP_PHRASE in ref_text

    for path in sorted((REPO / "skills").rglob("*.md")):
        if path == ref:
            continue
        text = path.read_text(encoding="utf-8")
        for marker in (LEDGER_LINE, CAP_PHRASE):
            assert marker not in text, (
                f"{path.relative_to(REPO)}: duplicates the slice loop's "
                f"'{marker}' — one home, in the reference"
            )

    skill = (REPO / "skills/agentic-step-execution/SKILL.md").read_text("utf-8")
    assert "references/slice-execution-loop.md" in skill, "reference not linked"
    assert "## Fan-out mechanics" in skill, "fan-out mechanics section missing"
    assert "superpowers" not in skill.lower(), "fan-out still deferred externally"


def test_continuous_execution_stays_inside_the_step():
    """The internalized loop must not import its parent's gate philosophy.

    Upstream, continuous execution ran to the end of the plan. Here it runs
    to the end of the *step*, and the human gate between steps stands — the
    one sentence that reconciles the two doctrines has to actually be there.
    """
    ref = (
        REPO / "skills/agentic-step-execution/references/slice-execution-loop.md"
    ).read_text("utf-8")
    assert "inside one step" in ref, "the loop's scope is not stated"
    assert "nothing in this loop" in ref.lower() and "gate" in ref.lower(), (
        "the loop never disclaims the approval gate"
    )
    assert "awaiting_approval" in ref, (
        "the loop does not land on the canonical gate status"
    )


def test_fan_out_templates_carry_the_dispatch_contract():
    """The three dispatch templates exist, defer model choice to the rubric,
    and never carry a rubric table of their own (one rule, one home)."""
    tdir = REPO / "skills/agentic-step-execution/templates"
    for name in ("implementer-prompt.md", "slice-reviewer-prompt.md",
                 "re-review-prompt.md"):
        text = (tdir / name).read_text(encoding="utf-8")
        assert "[MODEL" in text, f"{name}: no model placeholder"
        assert "Model fit" in text, f"{name}: model choice not deferred to the rubric"
        assert "| **Fast**" not in text, f"{name}: duplicates the rubric table"
    implementer = (tdir / "implementer-prompt.md").read_text(encoding="utf-8")
    assert "test-first-discipline" in implementer, "implementer not bound to TDD"
    assert "secret-safe-commits" in implementer, (
        "subagent commits are exactly the unwatched commits the scan exists for"
    )


def test_branch_finish_discipline():
    """The close-out keeps its three teeth: typed discard, protection
    awareness, and the human's hand on the release lever."""
    skill = (REPO / "skills/finishing-the-branch/SKILL.md").read_text("utf-8")
    assert "`discard`" in skill and "typed" in skill, (
        "deletion is not gated on the typed literal"
    )
    assert "pipeline.md" in skill, (
        "the menu is not protection-aware — option 1 would fail the push "
        "on any project past pipeline-architect Stage D"
    )
    assert "decisions.json" in skill, "the integration choice is never logged"
    assert "tag" in skill.lower(), "the release lever is not named"

    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    assert "finishing-the-branch" in delivery, "Phase 4 does not route to the skill"


def test_no_superpowers_dependency():
    """The shipped surface never invokes a superpowers skill.

    v0.8.0 internalized the five composed skills; a `superpowers:` reference
    creeping back in would silently reintroduce the dependency — and the
    doctrine clashes (two state models, two gate philosophies) that came
    with it. `docs/` is deliberately out of scope: it is the repo's own
    build history, which legitimately names the tools that built it. A
    colon-less mention (the README's attribution) is fine; an invocation
    is not.
    """
    shipped = [
        *sorted((REPO / "skills").rglob("*.md")),
        *sorted((REPO / "skills").rglob("*.py")),
        *sorted((REPO / "agents").glob("*.md")),
        *sorted((REPO / "hooks").glob("*")),
        REPO / "README.md",
    ]
    for path in shipped:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8").lower()
        assert "superpowers:" not in text, (
            f"{path.relative_to(REPO)}: invokes a superpowers skill — "
            "the methodology is self-contained as of 0.8.0"
        )
    readme = (REPO / "README.md").read_text(encoding="utf-8")
    assert "Recommended companion" not in readme, (
        "README still recommends installing superpowers"
    )
    assert "Self-contained" in readme, "README does not state the independence"


def test_honest_tests_reference_is_linked_not_inlined():
    """Progressive disclosure, same pattern the casting reference is held to."""
    ref = REPO / "skills/test-first-discipline/references/writing-honest-tests.md"
    assert ref.exists(), "writing-honest-tests reference missing"
    skill = (REPO / "skills/test-first-discipline/SKILL.md").read_text("utf-8")
    assert "references/writing-honest-tests.md" in skill, "reference not linked"
    for label in ("mutation check", "Mirror real data"):
        assert label.lower() not in skill.lower(), (
            f"SKILL.md inlines the reference's '{label}' material — keep it in "
            "references/, read when someone is writing tests"
        )
