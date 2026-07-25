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

CANONICAL_STATUSES = ["done", "in_progress", "awaiting_approval", "pending"]


def _frontmatter(skill_md: Path) -> str:
    text = skill_md.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{skill_md}: no frontmatter opener"
    return text.split("---")[1]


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
    """stepwise-delivery points at the rubric; it must not restate it."""
    delivery = (REPO / "skills/stepwise-delivery/SKILL.md").read_text("utf-8")
    assert "agentic-step-execution" in delivery, "no pointer to the rubric"
    assert "| **Fast**" not in delivery, "rubric table duplicated in stepwise-delivery"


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
    agents = sorted((REPO / "agents").glob("*.md"))
    assert agents, "no plugin agents found"
    tiers = {"opus", "sonnet", "haiku", "fable"}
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


def test_cast_index_template_exists():
    """The casting rule is only enforceable if the index template ships."""
    index = REPO / "skills/agentic-step-execution/templates/agents-README.md"
    assert index.exists(), "cast-index template missing"
    text = index.read_text("utf-8")
    assert "| Role | File | Tier" in text, "cast index has no table header"
    for shipped in ("uat-runner", "pipeline-architect"):
        assert shipped in text, f"cast index omits shipped agent {shipped}"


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
