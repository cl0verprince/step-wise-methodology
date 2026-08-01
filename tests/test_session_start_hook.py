"""Tests for the SessionStart hook — state restore, setup nudges, and safety.

The safety tests matter more than the content ones: a hook that can break or
slow a session is worse than no hook, so the never-crash and read-only
guarantees are asserted directly rather than assumed.

Every test runs against an **isolated home directory**. `_has_status_line()`
consults `Path.home()/.claude/settings.json`, so without this the suite's
outcome depends on whose machine runs it — which is exactly how the
`stepwise`-gating bug reached CI: it passed on a developer whose own home had a
`statusLine` configured, and failed on a runner that had none.
"""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "hooks/session_start.py"

spec = importlib.util.spec_from_file_location("session_start", SCRIPT)
session_start = importlib.util.module_from_spec(spec)
spec.loader.exec_module(session_start)


@pytest.fixture(autouse=True)
def isolated_home(tmp_path_factory, monkeypatch):
    """Point `Path.home()` at an empty directory for every test.

    Autouse and unconditional: a test that reads real user state is a test that
    reports the developer's configuration rather than the code's behavior.
    Both env vars are set because `Path.home()` reads HOME on POSIX and
    USERPROFILE on Windows, and the CLI tests run the hook as a subprocess that
    inherits this environment.
    """
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    return home


def _project(tmp_path: Path, *, plan=True, workflow=True, handoff=False,
             pipeline=False, origin=True, status_line=True, decisions=True) -> Path:
    """Build a project tree. Defaults to a healthy step-wise project."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    if decisions:
        (tmp_path / "decisions.json").write_text(
            json.dumps([
                {"date": "2026-07-25", "by": "human",
                 "decision": "Ship the CLI first", "rationale": "r"},
                {"date": "2026-07-25", "by": "data-scientist",
                 "decision": "Median not mean", "rationale": "r"},
                {"date": "2026-07-07", "decision": "Python-only", "rationale": "r"},
            ]),
            encoding="utf-8",
        )
    if plan:
        (tmp_path / "plan.md").write_text(
            "# Goal\nShip a reproducible CLI that renders the report.\n\n"
            "# Required Output\n- **Deliverable:** a CLI\n",
            encoding="utf-8",
        )
    if workflow:
        (tmp_path / "workflow.json").write_text(
            json.dumps({"steps": [
                {"name": "step0_setup", "status": "done"},
                {"name": "step1_cli", "status": "in_progress"},
                {"name": "step2_render", "status": "pending"},
            ]}),
            encoding="utf-8",
        )
    if pipeline:
        (tmp_path / "pipeline.md").write_text(
            "# Pipeline\n\n**Level:** L2 Hygiene\n", encoding="utf-8"
        )
    if handoff:
        (tmp_path / "HANDOFF.md").write_text("# Handoff\n", encoding="utf-8")

    git = tmp_path / ".git"
    git.mkdir(exist_ok=True)
    config = '[core]\n\trepositoryformatversion = 0\n'
    if origin:
        config += '[remote "origin"]\n\turl = https://github.com/o/r.git\n'
    (git / "config").write_text(config, encoding="utf-8")

    if status_line:
        claude = tmp_path / ".claude"
        claude.mkdir(exist_ok=True)
        (claude / "settings.json").write_text(
            json.dumps({"statusLine": {"type": "command", "command": "meter"}}),
            encoding="utf-8",
        )
    return tmp_path


def test_reports_goal_and_current_step(tmp_path):
    out = session_start.build_context(_project(tmp_path, pipeline=True))
    assert "Ship a reproducible CLI" in out
    assert "step 2/3 `step1_cli` in_progress" in out
    assert "L2 Hygiene" in out


def test_why_log_is_surfaced_with_provisional_count(tmp_path):
    """The why-log is the one state file a session can't rebuild from the code."""
    out = session_start.build_context(_project(tmp_path))
    assert "decisions.json" in out
    assert "3 entries" in out
    # An untagged entry is the human's; only the agent-tagged one is provisional.
    assert "1 provisional" in out


def test_missing_why_log_is_flagged_for_stepwise_projects(tmp_path):
    out = session_start.build_context(_project(tmp_path, decisions=False))
    assert "No decisions.json" in out


def test_malformed_why_log_never_raises(tmp_path):
    root = _project(tmp_path)
    for junk in ("{not json", '{"not": "a list"}', "[]", '[1, 2]', "null"):
        (root / "decisions.json").write_text(junk, encoding="utf-8")
        session_start.build_context(root)  # must not raise


def test_awaiting_approval_names_the_gate(tmp_path):
    root = _project(tmp_path)
    (root / "workflow.json").write_text(
        json.dumps({"steps": [
            {"name": "step0", "status": "done"},
            {"name": "step1", "status": "awaiting_approval"},
        ]}),
        encoding="utf-8",
    )
    out = session_start.build_context(root)
    assert "approval gate" in out and "human clears it" in out


def test_handoff_does_not_imply_the_gate_is_cleared(tmp_path):
    """The one thing a resumed session most often gets wrong."""
    out = session_start.build_context(_project(tmp_path, handoff=True))
    assert "HANDOFF.md present" in out
    assert "does NOT clear" in out


def test_missing_status_line_is_flagged(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path / "nohome"))
    out = session_start.build_context(_project(tmp_path, status_line=False))
    assert "No statusLine configured" in out
    assert "session-handoff" in out, "the nudge must say why it matters"


def test_configured_status_line_is_silent(tmp_path):
    out = session_start.build_context(_project(tmp_path, status_line=True))
    assert "statusLine" not in out


def test_missing_origin_is_flagged_only_for_stepwise_projects(tmp_path):
    stepwise = _project(tmp_path / "a", origin=False)
    assert "No git remote" in session_start.build_context(stepwise)

    plain = (tmp_path / "b")
    plain.mkdir(parents=True)
    plain_root = _project(plain, plan=False, workflow=False, origin=False)
    assert "No git remote" not in session_start.build_context(plain_root)


def test_established_non_stepwise_project_produces_nothing_to_say(tmp_path):
    """The plugin must stay invisible in projects that aren't using it.

    'Established' is the operative word since the greenfield nudge landed:
    a visible source file is what separates someone else's project (total
    silence) from an empty directory (one routing line).
    """
    root = _project(tmp_path, plan=False, workflow=False, decisions=False, origin=True)
    (root / "main.py").write_text("print('existing project')\n", encoding="utf-8")
    assert session_start.build_context(root) == ""


def test_greenfield_directory_gets_the_routing_nudge(tmp_path):
    """An empty dir is where 'build X' must route to the orchestrator.

    This is the internalized replacement for the superpowers session
    bootstrap, scaled to one suggestion: no plan.md exists yet, so nothing
    else can put `stepwise-delivery` in reach.
    """
    empty = tmp_path / "empty"
    empty.mkdir()
    out = session_start.build_context(empty)
    assert "stepwise-delivery" in out and "framing-the-project" in out
    assert "statusLine" not in out and "git remote" not in out, (
        "setup nudges belong to Phase 1+, not to an empty directory"
    )

    # A fresh `git init` plus a README is still greenfield...
    seeded = _project(tmp_path / "seeded", plan=False, workflow=False,
                      decisions=False, status_line=False)
    (seeded / "README.md").write_text("# soon\n", encoding="utf-8")
    assert "stepwise-delivery" in session_start.build_context(seeded)

    # ...but one visible source file makes it an established project.
    (seeded / "app.js").write_text("// code\n", encoding="utf-8")
    assert session_start.build_context(seeded) == ""


def test_missing_status_line_is_flagged_only_for_stepwise_projects(tmp_path):
    """The nudge is gated the same way the git-remote nudge is.

    Ungated, it fires in every unrelated directory on every session start,
    forever, with no way to dismiss it — and `additionalContext` is spent on
    every one of those sessions. The nudge exists because `session-handoff`
    has no cue without the meter, so a step-wise project is exactly where it
    belongs and nowhere else.
    """
    stepwise = _project(tmp_path / "a", status_line=False)
    assert "No statusLine configured" in session_start.build_context(stepwise)

    plain = tmp_path / "b"
    plain.mkdir(parents=True)
    plain_root = _project(plain, plan=False, workflow=False, decisions=False,
                          status_line=False)
    (plain_root / "main.go").write_text("package main\n", encoding="utf-8")
    assert session_start.build_context(plain_root) == "", (
        "the statusLine nudge fired in a project that isn't step-wise"
    )


def test_garbage_files_never_raise(tmp_path):
    root = _project(tmp_path)
    (root / "workflow.json").write_text("{not json at all", encoding="utf-8")
    (root / "plan.md").write_text("\x00\x01 no goal here", encoding="utf-8")
    session_start.build_context(root)  # must not raise


def test_workflow_with_wrong_shape_never_raises(tmp_path):
    root = _project(tmp_path)
    for junk in ('{"steps": "not-a-list"}', '{"steps": [1, 2, 3]}', "[]", "null"):
        (root / "workflow.json").write_text(junk, encoding="utf-8")
        session_start.build_context(root)  # must not raise


def _run(cwd: Path, stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT)], input=stdin, cwd=cwd,
        capture_output=True, text=True, timeout=15,
    )


def test_cli_emits_valid_hook_output(tmp_path):
    root = _project(tmp_path)
    result = _run(root, json.dumps({"cwd": str(root), "source": "startup",
                                    "hook_event_name": "SessionStart"}))
    assert result.returncode == 0
    payload = json.loads(result.stdout)["hookSpecificOutput"]
    assert payload["hookEventName"] == "SessionStart"
    assert "step 2/3" in payload["additionalContext"]


def test_cli_exits_zero_and_silent_on_garbage_stdin(tmp_path):
    """A broken payload must degrade to silence, never to a session error.

    The cwd gets a visible file first: empty stdin legitimately falls back
    to cwd, and a bare tmp dir would then be greenfield — this test is about
    garbage input, not the greenfield nudge.
    """
    (tmp_path / "app.py").write_text("# established\n", encoding="utf-8")
    for stdin in ("", "not json", "[]", '{"cwd": "/no/such/dir/anywhere"}'):
        result = _run(tmp_path, stdin)
        assert result.returncode == 0, f"non-zero exit on stdin={stdin!r}"
        assert result.stdout.strip() == "", f"noise on stdin={stdin!r}"


def test_hook_writes_nothing(tmp_path):
    """Read-only guarantee: the tree must be byte-identical afterwards."""
    root = _project(tmp_path, handoff=True, pipeline=True)
    before = {p.relative_to(root): p.read_bytes()
              for p in root.rglob("*") if p.is_file()}
    _run(root, json.dumps({"cwd": str(root)}))
    after = {p.relative_to(root): p.read_bytes()
             for p in root.rglob("*") if p.is_file()}
    assert before == after, "hook mutated the project"


def test_hooks_config_is_well_formed():
    config = json.loads((REPO / "hooks/hooks.json").read_text("utf-8"))
    entries = config["hooks"]["SessionStart"]
    assert entries, "no SessionStart entry"
    handler = entries[0]["hooks"][0]
    assert handler["type"] == "command"
    assert "${CLAUDE_PLUGIN_ROOT}" in handler["command"], (
        "hook must resolve via the plugin-root placeholder, not an absolute path"
    )
    assert "hooks/session_start.py" in handler["command"]
    assert SCRIPT.exists(), "hooks.json points at a script that does not exist"
    for source in ("startup", "resume"):
        assert source in entries[0]["matcher"]


def test_model_tier_does_not_change_the_state_line(tmp_path):
    """Back-compat pin, and a deliberate non-change.

    `additionalContext` is spent on every session, so the hook stays terse:
    the plan-time tier is surfaced at the approval gate, where it is
    actionable, not here. This pins that decision rather than leaving the
    hook's silence looking like an oversight.
    """
    plain = _project(tmp_path / "plain")
    tiered = _project(tmp_path / "tiered")
    (tiered / "workflow.json").write_text(json.dumps({"steps": [
        {"name": "step0_setup", "status": "done", "model_tier": "mid"},
        {"name": "step1_cli", "status": "in_progress", "model_tier": "fast",
         "model_tier_why": "projected"},
        {"name": "step2_render", "status": "pending", "model_tier": "frontier"},
    ]}), encoding="utf-8")
    assert session_start.build_context(tiered) == session_start.build_context(plain)
