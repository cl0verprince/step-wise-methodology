"""End-to-end tests for context_meter.py — run as a subprocess, stdin JSON in,
one line out, exactly as Claude Code's status line invokes it."""
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

SCRIPT = str(
    Path(__file__).resolve().parent.parent
    / "skills/context-meter/scripts/context_meter.py"
)

START = datetime.now(timezone.utc) - timedelta(hours=1, minutes=42)


def ts(minutes: int) -> str:
    return (START + timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def jline(**kw) -> str:
    return json.dumps(kw, separators=(",", ":"))


@pytest.fixture()
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("CLAUDE_CONTEXT_METER_DIR", str(tmp_path / "state"))
    monkeypatch.delenv("CLAUDE_CONTEXT_METER_HIDE", raising=False)
    return tmp_path


def run(payload) -> str:
    data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    p = subprocess.run([sys.executable, SCRIPT], input=data, capture_output=True, timeout=15)
    assert p.returncode == 0, p.stderr
    return p.stdout.decode("utf-8")


def transcript_lines():
    """3 real user prompts, 1 meta, 2 tool results, 3 assistant messages."""
    return [
        jline(type="user", timestamp=ts(0), message={"role": "user", "content": "hello"}),
        jline(type="assistant", timestamp=ts(1), message={"role": "assistant"}),
        jline(type="user", timestamp=ts(2), isMeta=True, message={"content": "<command>"}),
        jline(type="user", timestamp=ts(3), message={"role": "user", "content": "second"}),
        jline(type="assistant", timestamp=ts(4), message={"role": "assistant"}),
        jline(type="user", timestamp=ts(5), toolUseResult={"x": 1}, message={}),
        jline(type="user", timestamp=ts(6), toolUseResult={"x": 2}, message={}),
        jline(type="user", timestamp=ts(7), message={"role": "user", "content": "third"}),
        jline(type="assistant", timestamp=ts(8), message={"role": "assistant"}),
    ]


def payload_for(transcript: Path, session="s1", inp=90_000, out=8_000):
    return {
        "session_id": session,
        "transcript_path": str(transcript),
        "context_window": {
            "context_window_size": 1_000_000,
            "total_input_tokens": inp,
            "total_output_tokens": out,
        },
    }


def test_first_tick_counts_turns_and_duration(env):
    t = env / "t.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    out = run(payload_for(t))
    assert out.startswith("🟢 10% (98k/1.0M)")
    assert "3 turns" in out          # meta + tool results excluded
    assert "1h4" in out              # ~1h42m elapsed


def test_idle_retick_is_stable(env):
    t = env / "t.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    run(payload_for(t))
    assert "3 turns" in run(payload_for(t))


def test_incremental_append_and_torn_line(env):
    t = env / "t.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    run(payload_for(t))
    with t.open("a", encoding="utf-8") as fh:
        fh.write(jline(type="user", timestamp=ts(9), toolUseResult={}, message={}) + "\n")
        fh.write(jline(type="user", timestamp=ts(10), message={"content": "fourth"}) + "\n")
        fh.write('{"type":"user","timestamp":"' + ts(11) + '","message":{"cont')  # torn
    out = run(payload_for(t, inp=120_000))
    assert "4 turns" in out
    assert "next ~" in out           # growth history now exists
    with t.open("a", encoding="utf-8") as fh:
        fh.write('ent":"fifth"}}\n')  # complete the torn line
    out = run(payload_for(t, inp=130_000))
    assert "5 turns" in out


def usage_line(msg_id, inp, cc, cr, out, minute=1):
    return jline(type="assistant", timestamp=ts(minute), message={
        "role": "assistant", "id": msg_id,
        "usage": {"input_tokens": inp, "cache_creation_input_tokens": cc,
                  "cache_read_input_tokens": cr, "output_tokens": out},
    })


def test_token_total_sums_all_usage_fields(env):
    t = env / "tok.jsonl"
    t.write_text("\n".join([
        jline(type="user", timestamp=ts(0), message={"role": "user", "content": "hi"}),
        usage_line("msg_a", 1_000, 2_000, 100_000, 500, 1),
        usage_line("msg_b", 2_000, 0, 200_000, 1_500, 2),
    ]) + "\n", encoding="utf-8")
    out = run(payload_for(t, session="tok"))
    # 103,500 + 203,500 hand-summed — the window gauge stays untouched.
    assert "Σ 307k" in out
    assert out.startswith("🟢 10% (98k/1.0M)")


def test_token_total_dedupes_multiblock_and_accumulates(env):
    t = env / "tok2.jsonl"
    t.write_text("\n".join([
        jline(type="user", timestamp=ts(0), message={"role": "user", "content": "hi"}),
        # One API call written as two lines (text + tool_use): same message id,
        # same usage repeated — must count once.
        usage_line("msg_a", 10_000, 0, 0, 2_000, 1),
        usage_line("msg_a", 10_000, 0, 0, 2_000, 1),
    ]) + "\n", encoding="utf-8")
    out = run(payload_for(t, session="tok2"))
    assert "Σ 12k" in out

    # A later tick sees only the appended call — dedupe survives the offset.
    with t.open("a", encoding="utf-8") as fh:
        fh.write(usage_line("msg_b", 20_000, 0, 0, 3_000, 2) + "\n")
    out = run(payload_for(t, session="tok2"))
    assert "Σ 35k" in out


def test_token_total_hidden_on_request(env):
    t = env / "tok3.jsonl"
    t.write_text(usage_line("msg_a", 10_000, 0, 0, 2_000) + "\n", encoding="utf-8")
    p = payload_for(t, session="tok3")
    out = run_env(p, {
        "CLAUDE_CONTEXT_METER_DIR": str(env / "state"),
        "CLAUDE_CONTEXT_METER_HIDE": "tokens",
    })
    assert "Σ" not in out


def test_missing_transcript_is_graceful(env):
    out = run(payload_for(env / "nope.jsonl"))
    assert out.startswith("🟢 10% (")
    assert "turns" not in out


def test_no_transcript_path_key(env):
    out = run({
        "session_id": "s2",
        "context_window": {
            "context_window_size": 200_000,
            "total_input_tokens": 180_000,
            "total_output_tokens": 0,
        },
    })
    assert out.startswith("🔴 90% (")


def test_garbage_stdin_never_crashes(env):
    out = run(b"not json")
    assert "ctx n/a" in out


def test_legacy_payload(env):
    assert run({"exceeds_200k_tokens": True}) == "🔴 ctx >200k"


def seed_state(env, session, state):
    d = env / "state"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{session}.json").write_text(json.dumps(state), encoding="utf-8")


def payload_tokens(session, inp, window=200_000, extra=None):
    p = {
        "session_id": session,
        "context_window": {
            "context_window_size": window,
            "total_input_tokens": inp,
            "total_output_tokens": 0,
        },
    }
    if extra:
        p.update(extra)
    return p


def test_red_eta_shown_with_enough_history(env):
    t0 = time.time() - 360
    seed_state(env, "eta", {"samples": [
        [120_000, t0], [130_000, t0 + 120], [140_000, t0 + 240], [150_000, t0 + 360],
    ]})
    out = run(payload_tokens("eta", 150_000))
    # 20k tokens to red at ~83 tok/s -> ~4m; predicted next (160k = 80%) < red
    assert "red ~4m" in out
    assert "next ~" not in out
    assert "handoff" not in out


def test_next_fallback_when_history_thin(env):
    t0 = time.time() - 300
    seed_state(env, "thin", {"samples": [[90_000, t0], [110_000, t0 + 120]]})
    out = run(payload_tokens("thin", 110_000))
    assert "next ~" in out           # 1 growth sample: ETA refuses, next~ steps in
    assert "red ~" not in out


def test_handoff_cue_at_red(env):
    out = run(payload_tokens("red", 180_000))
    assert out.startswith("🔴 90% (")
    assert "→ handoff?" in out


def test_compaction_counter(env):
    t0 = time.time() - 120
    seed_state(env, "comp", {"samples": [[100_000, t0], [120_000, t0 + 60]]})
    out = run(payload_tokens("comp", 60_000))
    assert "↺1" in out


def test_cost_segment_feature_detected(env):
    out = run(payload_tokens("cost", 50_000, extra={"cost": {"total_cost_usd": 0.4234}}))
    assert "$0.42" in out
    out2 = run(payload_tokens("cost2", 50_000))
    assert "$" not in out2


def test_pre_07_int_samples_reset_not_crash(env):
    seed_state(env, "old", {"samples": [90_000, 110_000, 130_000]})
    out = run(payload_tokens("old", 140_000))
    assert out.startswith("🟡 70% (")


def test_big_transcript_incremental_tick_is_fast(env):
    big = env / "big.jsonl"
    lines = transcript_lines()
    with big.open("w", encoding="utf-8") as fh:
        for i in range(20_000):
            fh.write(lines[i % len(lines)] + "\n")
    p = payload_for(big, session="big", inp=50_000, out=0)
    run(p)                                    # first pass pays the full read
    t0 = time.perf_counter()
    run(p)
    assert time.perf_counter() - t0 < 2.0     # incremental tick (mostly startup)


def test_v3_line_drops_ctx_label(env):
    out = run(payload_tokens("fmt", 98_000))
    assert out.startswith("🟢 49% (98k/200k)")
    assert " ctx (" not in out


def test_model_segment(env):
    out = run(payload_tokens("model", 98_000, extra={
        "model": {"id": "claude-fable-5", "display_name": "Claude Fable 5"},
    }))
    assert "· fable" in out


def test_model_segment_unknown_family(env):
    out = run(payload_tokens("model2", 98_000, extra={
        "model": {"display_name": "Futuremodel XL 9"},
    }))
    assert "· futuremodel" in out


def test_non_dict_workspace_degrades_gracefully(env):
    out = run(payload_tokens("ws1", 98_000, extra={"workspace": "oops"}))
    assert out.startswith("🟢 49% (98k/200k)")


def test_model_absent_no_segment(env):
    # No model, transcript, or cost: the line is exactly the gauge.
    assert run(payload_tokens("model3", 98_000)) == "🟢 49% (98k/200k)"


def branch_payload(session, project_dir, inp=98_000):
    return payload_tokens(session, inp, extra={
        "workspace": {"current_dir": str(project_dir)},
    })


def test_branch_segment(env, tmp_path):
    proj = tmp_path / "proj"
    (proj / ".git").mkdir(parents=True)
    (proj / ".git" / "HEAD").write_text("ref: refs/heads/feature-x\n", encoding="utf-8")
    sub = proj / "src"
    sub.mkdir()
    out = run(branch_payload("br1", sub))     # found by walking up from src/
    assert "· feature-x" in out


def test_branch_worktree_gitdir_file(env, tmp_path):
    real = tmp_path / "repo" / ".git" / "worktrees" / "wt"
    real.mkdir(parents=True)
    (real / "HEAD").write_text("ref: refs/heads/wt-branch\n", encoding="utf-8")
    wt = tmp_path / "wt"
    wt.mkdir()
    (wt / ".git").write_text(f"gitdir: {real}\n", encoding="utf-8")
    out = run(branch_payload("br2", wt))
    assert "· wt-branch" in out


def test_branch_detached_head(env, tmp_path):
    proj = tmp_path / "det"
    (proj / ".git").mkdir(parents=True)
    (proj / ".git" / "HEAD").write_text("a1b2c3d4e5f60718293a4b5c6d7e8f9012345678\n", encoding="utf-8")
    out = run(branch_payload("br3", proj))
    assert "· a1b2c3d" in out


def test_branch_with_slash(env, tmp_path):
    proj = tmp_path / "slashy"
    (proj / ".git").mkdir(parents=True)
    (proj / ".git" / "HEAD").write_text("ref: refs/heads/feature/login\n", encoding="utf-8")
    out = run(branch_payload("br5", proj))
    assert "· feature/login" in out


def test_no_git_no_branch_segment(env, tmp_path):
    plain = tmp_path / "plain"
    plain.mkdir()
    out = run(branch_payload("br4", plain))
    assert "feature" not in out and "· a1b2c3d" not in out


def project_with_git(tmp_path, name="p"):
    proj = tmp_path / name
    (proj / ".git").mkdir(parents=True)
    (proj / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    return proj


def test_step_segment_in_progress(env, tmp_path):
    proj = project_with_git(tmp_path)
    (proj / "workflow.json").write_text(json.dumps({"steps": [
        {"name": "a", "status": "done"},
        {"name": "b", "status": "in_progress"},
        {"name": "c", "status": "pending"},
    ]}), encoding="utf-8")
    out = run(branch_payload("st1", proj))
    assert "· step 2/3" in out


def test_step_segment_awaiting_approval_counts_as_current(env, tmp_path):
    proj = project_with_git(tmp_path, "p2")
    (proj / "workflow.json").write_text(json.dumps({"steps": [
        {"name": "a", "status": "done"},
        {"name": "b", "status": "awaiting_approval"},
        {"name": "c", "status": "pending"},
    ]}), encoding="utf-8")
    out = run(branch_payload("st2", proj))
    assert "· step 2/3" in out


def test_step_segment_all_done(env, tmp_path):
    proj = project_with_git(tmp_path, "p3")
    (proj / "workflow.json").write_text(json.dumps({"steps": [
        {"name": "a", "status": "done"},
        {"name": "b", "status": "done"},
    ]}), encoding="utf-8")
    out = run(branch_payload("st3", proj))
    assert "· step 2/2" in out


def test_no_workflow_no_step_segment(env, tmp_path):
    proj = project_with_git(tmp_path, "p4")
    out = run(branch_payload("st4", proj))
    assert "step " not in out


def test_broken_workflow_never_crashes(env, tmp_path):
    proj = project_with_git(tmp_path, "p5")
    (proj / "workflow.json").write_text("{not json", encoding="utf-8")
    out = run(branch_payload("st5", proj))
    assert out.startswith("🟢") and "step " not in out


def test_non_object_workflow_never_crashes(env, tmp_path):
    proj = project_with_git(tmp_path, "p6")
    (proj / "workflow.json").write_text("[1, 2, 3]", encoding="utf-8")
    out = run(branch_payload("st6", proj))
    assert out.startswith("🟢") and "step " not in out


def test_non_list_steps_never_crashes(env, tmp_path):
    proj = project_with_git(tmp_path, "p7")
    (proj / "workflow.json").write_text('{"steps": true}', encoding="utf-8")
    out = run(branch_payload("st7", proj))
    assert out.startswith("🟢") and "step " not in out


def test_burn_rate_shown_after_ten_minutes(env):
    t = env / "t.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    p = payload_for(t)                          # transcript starts ~1h42m ago
    p["cost"] = {"total_cost_usd": 0.42}
    out = run(p)
    assert "· $0.42" in out
    assert "· $0.25/h" in out                   # 0.42 / 1.7h


def test_burn_rate_hidden_early(env):
    t = env / "young.jsonl"
    recent = (datetime.now(timezone.utc) - timedelta(minutes=5)).strftime(
        "%Y-%m-%dT%H:%M:%S.000Z"
    )
    t.write_text(
        jline(type="user", timestamp=recent, message={"role": "user", "content": "hi"})
        + "\n",
        encoding="utf-8",
    )
    p = payload_for(t, session="young")
    p["cost"] = {"total_cost_usd": 0.10}
    out = run(p)
    assert "$0.10" in out and "/h" not in out


def run_env(payload, extra_env):
    import os as _os
    data = json.dumps(payload).encode()
    p = subprocess.run(
        [sys.executable, SCRIPT], input=data, capture_output=True, timeout=15,
        env={**_os.environ, **extra_env},
    )
    assert p.returncode == 0, p.stderr
    return p.stdout.decode("utf-8")


def test_hide_segments(env, tmp_path):
    proj = project_with_git(tmp_path, "hideproj")
    p = branch_payload("hide1", proj)
    p["model"] = {"display_name": "Claude Fable 5"}
    p["cost"] = {"total_cost_usd": 0.42}
    out = run_env(p, {
        "CLAUDE_CONTEXT_METER_DIR": str(env / "state"),
        "CLAUDE_CONTEXT_METER_HIDE": "model,branch,cost",
    })
    assert "fable" not in out
    assert "main" not in out
    assert "$" not in out


def test_hide_unset_shows_everything(env, tmp_path):
    proj = project_with_git(tmp_path, "showproj")
    p = branch_payload("hide2", proj)
    p["model"] = {"display_name": "Claude Fable 5"}
    out = run(p)
    assert "· fable" in out and "· main" in out


def test_red_eta_ignores_idle_gap(env):
    now = time.time()
    seed_state(env, "idle", {"samples": [
        [100_000, now - 3780],
        [110_000, now - 3720],
        [120_000, now - 3660],   # then a 1h lunch break
        [130_000, now - 120],
    ]})
    out = run(payload_tokens("idle", 140_000))
    # growths 4x10k over an effective span of 60+60+600(capped)+~120 ≈ 840s
    # -> ~47.6 tok/s; 30k tokens to red (85% of 200k) -> ~10m.
    # Without idle capping the span would be ~3780s -> a wildly wrong ~47m.
    assert "red ~10m" in out


def test_next_estimate_weights_recent_turns(env):
    now = time.time()
    # growths oldest->newest: 9k, 9k, 1k, 1k — the pace has slowed.
    seed_state(env, "recent", {"samples": [
        [100_000, now - 50], [109_000, now - 40], [118_000, now - 30],
        [119_000, now - 20], [120_000, now - 10],
    ]})
    out = run(payload_tokens("recent", 120_000))   # == last sample: no new growth
    # plain median of [9k,9k,1k,1k] = 5k -> next ~62%; recency-weighted
    # median = 1k -> next ~60%. Span < MIN_ETA_SPAN so next~ (not red~) shows.
    assert "next ~60%" in out


def test_compaction_records_observed_pct(env):
    t0 = time.time() - 120
    seed_state(env, "learn", {"samples": [[100_000, t0], [150_000, t0 + 60]]})
    run(payload_tokens("learn", 60_000))          # drop => compaction at 75%
    state = json.loads((env / "state" / "learn.json").read_text(encoding="utf-8"))
    assert state["compaction_pcts"] == [75.0]


def test_learned_red_line_lowers_threshold(env):
    seed_state(env, "learned", {"compaction_pcts": [72.0]})
    out = run(payload_tokens("learned", 136_000))  # 68% >= learned red (67%)
    assert out.startswith("🔴 68% (")
    assert "→ handoff?" in out


def test_default_red_line_without_observations(env):
    out = run(payload_tokens("plain84", 168_000))  # 84% < default red 85%
    assert out.startswith("🟡 84% (")
    assert "handoff" not in out


def test_hide_burn_only(env):
    t = env / "t2.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    p = payload_for(t, session="hb1")
    p["cost"] = {"total_cost_usd": 0.42}
    out = run_env(p, {
        "CLAUDE_CONTEXT_METER_DIR": str(env / "state"),
        "CLAUDE_CONTEXT_METER_HIDE": "burn",
    })
    assert "· $0.42" in out and "/h" not in out


def test_hide_step_turns_duration_compactions(env, tmp_path):
    proj = project_with_git(tmp_path, "hideall")
    (proj / "workflow.json").write_text(
        json.dumps({"steps": [{"name": "a", "status": "in_progress"}]}), encoding="utf-8"
    )
    t = env / "t3.jsonl"
    t.write_text("\n".join(transcript_lines()) + "\n", encoding="utf-8")
    t0 = time.time() - 120
    seed_state(env, "hide3", {"samples": [[100_000, t0], [120_000, t0 + 60]]})
    p = branch_payload("hide3", proj, inp=60_000)
    p["transcript_path"] = str(t)
    out = run_env(p, {
        "CLAUDE_CONTEXT_METER_DIR": str(env / "state"),
        "CLAUDE_CONTEXT_METER_HIDE": "step,turns,duration,compactions,branch",
    })
    assert "step " not in out
    assert "turns" not in out
    assert "1h" not in out
    assert "↺" not in out


def test_step_segment_ignores_model_tier(env, tmp_path):
    """Back-compat pin: the meter tolerates the plan-time tier field.

    Written before anything emitted `model_tier`, so tolerance is proven
    rather than assumed. The meter reports position, not cost posture.
    """
    proj = project_with_git(tmp_path, "mt1")
    (proj / "workflow.json").write_text(json.dumps({"steps": [
        {"name": "a", "status": "done", "model_tier": "mid"},
        {"name": "b", "status": "in_progress", "model_tier": "fast",
         "model_tier_why": "projected: design.md makes it checkable"},
        {"name": "c", "status": "pending", "model_tier": "frontier"},
    ]}), encoding="utf-8")
    out = run(branch_payload("mt1", proj))
    assert "· step 2/3" in out
    for leak in ("fast", "frontier", "model_tier"):
        assert leak not in out, f"the meter leaked '{leak}' into the status line"
