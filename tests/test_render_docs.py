"""Tests for render_docs.py — escaping, status colors, determinism."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parent.parent
    / "skills/browser-readable-project-docs/scripts/render_docs.py"
)

spec = importlib.util.spec_from_file_location("render_docs", SCRIPT)
render_docs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(render_docs)


def test_reflection_escapes_html():
    page = render_docs.render_reflection(
        [{"date": "2026-07-13", "decision": "<script>alert(1)</script>", "rationale": 'a "b" & c'}]
    )
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page
    assert "&amp;" in page


def test_human_and_agent_decisions_are_distinguishable():
    """A binding human decision must not render like a provisional agent one."""
    page = render_docs.render_reflection([
        {"date": "2026-07-25", "decision": "Use Postgres", "rationale": "r", "by": "human"},
        {"date": "2026-07-25", "decision": "Median not mean", "rationale": "r",
         "by": "data-scientist"},
    ])
    # Match the rendered card, not the stylesheet — the CSS block names both
    # classes on every page, so a bare substring check passes vacuously.
    assert '<p class="by by-human">human — binding</p>' in page
    assert '<p class="by by-agent">data-scientist — provisional</p>' in page


def test_decision_without_by_renders_unbadged():
    """Back-compat: every pre-`by` entry is the human's and must still render."""
    page = render_docs.render_reflection(
        [{"date": "2026-07-13", "decision": "d", "rationale": "r"}]
    )
    assert '<p class="decision">d</p>' in page
    assert '<p class="by' not in page, "unbadged entry grew a badge"


def test_ruled_out_alternatives_render_and_escape():
    page = render_docs.render_reflection(
        [{"decision": "d", "rationale": "r", "alternatives": "<b>weekly</b> buckets"}]
    )
    assert "ruled-out" in page
    assert "&lt;b&gt;weekly&lt;/b&gt;" in page
    assert "<b>weekly</b>" not in page


def test_by_field_is_escaped():
    """`by` is agent-supplied text — it must not be a markup injection point."""
    page = render_docs.render_reflection(
        [{"decision": "d", "rationale": "r", "by": "<img src=x onerror=alert(1)>"}]
    )
    assert "<img src=x" not in page
    assert "&lt;img" in page


def test_workflow_statuses_get_distinct_colors():
    steps = [
        {"name": "s0", "status": "done"},
        {"name": "s1", "status": "in_progress"},
        {"name": "s2", "status": "awaiting_approval"},
        {"name": "s3", "status": "pending"},
    ]
    page = render_docs.render_workflow(steps)
    used = {fill for fill, _ in render_docs.STATUS_COLORS.values() if fill in page}
    assert len(used) == 4, "each canonical status must render its own color"


def test_unknown_status_falls_back_to_pending():
    page = render_docs.render_workflow([{"name": "s", "status": "no-such-status"}])
    assert render_docs.STATUS_COLORS["pending"][0] in page


def test_empty_inputs_render():
    assert "No decisions logged yet" in render_docs.render_reflection([])
    assert "<svg" in render_docs.render_workflow([])


def test_cli_is_deterministic(tmp_path):
    (tmp_path / "decisions.json").write_text(
        json.dumps([{"date": "2026-07-13", "decision": "d", "rationale": "r"}]), "utf-8"
    )
    (tmp_path / "workflow.json").write_text(
        json.dumps({"steps": [{"name": "step0", "status": "done"}]}), "utf-8"
    )

    def render() -> tuple[bytes, bytes]:
        subprocess.run(
            [sys.executable, str(SCRIPT), "--decisions", "decisions.json",
             "--workflow", "workflow.json", "--out-dir", "."],
            cwd=tmp_path, check=True, capture_output=True, timeout=15,
        )
        return ((tmp_path / "reflection.html").read_bytes(),
                (tmp_path / "workflow.html").read_bytes())

    assert render() == render(), "same data must produce identical pages"


def test_renderer_ignores_unknown_step_keys():
    """Back-compat pin: an extra key on a step must not change the diagram.

    Written before `model_tier` rendering exists, so the *absence* path is
    proven first — this is the behavior every already-vendored copy of
    render_docs.py will keep having forever.
    """
    plain = render_docs.render_workflow([{"name": "s0", "status": "done"}])
    extra = render_docs.render_workflow(
        [{"name": "s0", "status": "done", "some_future_key": "x"}]
    )
    assert plain == extra


def test_model_tier_renders_posture_summary():
    """The whole-project cost posture — what the plan-time half is for."""
    page = render_docs.render_workflow([
        {"name": "s0", "status": "done", "model_tier": "frontier"},
        {"name": "s1", "status": "pending", "model_tier": "fast"},
        {"name": "s2", "status": "pending", "model_tier": "fast"},
        {"name": "s3", "status": "pending"},
    ])
    assert "Planned model posture" in page
    assert "1 frontier" in page and "2 fast" in page and "1 unset" in page


def test_model_tier_why_lands_in_the_title_tooltip():
    page = render_docs.render_workflow([
        {"name": "s0", "status": "done", "model_tier": "mid",
         "model_tier_why": "scaffold against templates"},
    ])
    # One <title> is the document's own; the tooltip is the second.
    assert page.count("<title>") == 2
    assert "scaffold against templates" in page


def test_unknown_model_tier_is_surfaced_literally():
    """Deliberate asymmetry with unknown *statuses*, which fall back to pending.

    A typo must not be silently folded into `unset` — the count is the only
    validation this field has, and silent normalisation is how a field stops
    being trustworthy.
    """
    page = render_docs.render_workflow([{"name": "s", "status": "done",
                                         "model_tier": "frontiar"}])
    assert "frontiar" in page
    assert "unset" not in page


def test_model_tier_fields_are_escaped():
    page = render_docs.render_workflow([
        {"name": "s", "status": "done", "model_tier": "<script>",
         "model_tier_why": "<img src=x onerror=alert(1)>"},
    ])
    assert "<script>" not in page
    assert "<img src=x" not in page
    assert "&lt;script&gt;" in page


def test_non_string_model_tier_never_crashes():
    for junk in ({"a": 1}, 3, [], None, True):
        render_docs.render_workflow([{"name": "s", "status": "done",
                                      "model_tier": junk}])


def test_tierless_workflow_is_byte_identical_to_the_old_output():
    """Every already-vendored copy of this script renders the tier-less page;
    the new one must match it exactly, or existing projects see churn."""
    steps = [{"name": "s0", "status": "done"}, {"name": "s1", "status": "pending"}]
    page = render_docs.render_workflow(steps)
    # `posture` must be absent from the *whole document*, not just the body:
    # injecting the stylesheet unconditionally is how the first attempt at this
    # broke byte-identity while still passing a body-only assertion.
    assert "posture" not in page
    # Only the document's own <title>: no tooltips, so no <rect> was reopened.
    assert page.count("<title>") == 1
    assert "</rect>" not in page, "rects stay self-closing when no tier is present"
