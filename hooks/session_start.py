#!/usr/bin/env python3
"""SessionStart hook — restore step-wise project state and flag setup gaps.

Two promises in this methodology are only kept if someone remembers them, and
this makes the harness keep them instead:

1. `stepwise-delivery` Phase R says to read the state model before doing
   anything in a non-empty project. Remembered, not enforced.
2. `session-handoff` is user-invoked *because* an agent cannot read its own
   token count — only the human sees the context-meter. If the meter was never
   configured, the handoff cue never fires and the whole context discipline
   silently does not exist, with nothing detecting that.
3. "Let's build X" in an empty directory should route through
   `stepwise-delivery` (Phase 0 framing before any file). With no `plan.md`
   to trigger on, nothing restores that routing after a fresh start or a
   compaction — so a **greenfield** directory gets a one-line routing nudge.

The setup nudges are gated on the project actually being step-wise (`plan.md`
or `workflow.json` present). Ungated, the statusLine nudge fires in every
unrelated directory on every session start, forever, with no way to dismiss
it. Phase-1-and-later is also where those nudges belong: Phase 2 is where
context-meter setup happens anyway. The greenfield nudge is gated the other
way — it fires only when the directory has no visible content yet, so an
*established* project that isn't step-wise still gets total silence.

Contract (verified against the Claude Code plugin-hooks reference):
  stdin  — JSON with `cwd`, `source`, `session_id`, ...
  stdout — {"hookSpecificOutput": {"hookEventName": "SessionStart",
                                   "additionalContext": "..."}}
  exit 0 always.

Guarantees, mirroring context_meter.py:
  * Never breaks a session. Any error → print nothing, exit 0.
  * Read-only. Writes nothing, creates nothing, suggests only.
  * No network and no subprocess. The git remote is read from .git/config,
    not from `git remote -v`.
  * Bounded: four small files, one .git/config, up to three settings files.

`additionalContext` is spent on every single session, so it stays terse — a
few lines that a fresh session could not cheaply work out for itself.
"""
import json
import os
import sys
from pathlib import Path

# A truncated goal is a pointer, not a substitute for reading plan.md.
GOAL_CHARS = 120
# Guard against pathological files; the state model's files are all tiny.
MAX_READ = 64_000

CANONICAL_STATUSES = ("done", "in_progress", "awaiting_approval", "pending")


def _read(path: Path) -> str:
    """Read a small text file, or return '' for anything unreadable."""
    try:
        if path.is_file() and path.stat().st_size <= MAX_READ:
            return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        pass
    return ""


def _goal(root: Path) -> str:
    """First non-empty line under `# Goal` in plan.md — the contract in brief."""
    text = _read(root / "plan.md")
    if not text:
        return ""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.strip().lower().startswith("# goal"):
            for candidate in lines[i + 1:]:
                if candidate.strip() and not candidate.startswith("#"):
                    goal = candidate.strip()
                    return goal[:GOAL_CHARS] + ("…" if len(goal) > GOAL_CHARS else "")
            break
    return ""


def _step_state(root: Path) -> str:
    """Current position from workflow.json — the canonical step status.

    Mirrors the context-meter's rule: the first `in_progress` step, else the
    first step that isn't `done`.
    """
    text = _read(root / "workflow.json")
    if not text:
        return ""
    try:
        steps = json.loads(text).get("steps", [])
    except (ValueError, AttributeError):
        return ""
    if not isinstance(steps, list) or not steps:
        return ""

    named = [s for s in steps if isinstance(s, dict)]
    total = len(named)
    current = next((s for s in named if s.get("status") == "in_progress"), None)
    if current is None:
        current = next((s for s in named if s.get("status") != "done"), None)
    if current is None:
        return f"all {total} steps done"

    index = named.index(current) + 1
    label = f"step {index}/{total} `{current.get('name', '?')}` {current.get('status', '?')}"
    waiting = sum(1 for s in named if s.get("status") == "awaiting_approval")
    if waiting:
        label += f" — {waiting} at the approval gate (only the human clears it)"
    return label


def _why_log(root: Path) -> str:
    """Point at decisions.json and say how much of it is still provisional.

    This is the one state file a fresh session cannot reconstruct by reading
    the code — the contract, status and posture are all visible in artifacts,
    but *why* an option was rejected exists nowhere else. Counts only; reading
    it is Phase R's job, not this hook's.
    """
    text = _read(root / "decisions.json")
    if not text:
        return ""
    try:
        entries = json.loads(text)
    except ValueError:
        return ""
    if not isinstance(entries, list) or not entries:
        return ""
    provisional = sum(
        1 for e in entries
        if isinstance(e, dict) and str(e.get("by", "human")).lower() != "human"
    )
    label = f"{len(entries)} entries"
    if provisional:
        label += (
            f", {provisional} provisional (agent judgment — revisitable; "
            "human entries are binding)"
        )
    return label


def _pipeline_level(root: Path) -> str:
    """The maturity level line from pipeline.md, if it states one."""
    for line in _read(root / "pipeline.md").splitlines():
        stripped = line.strip()
        if stripped.startswith("**Level") or stripped.lower().startswith("level:"):
            return stripped.lstrip("*").replace("**", "").strip()
    return ""


def _has_status_line(root: Path) -> bool:
    """Is a status line configured anywhere Claude Code would read one?

    Absence is the signal that matters: no status line means no context meter,
    which means `session-handoff` has no cue to fire on.
    """
    candidates = [
        root / ".claude" / "settings.local.json",
        root / ".claude" / "settings.json",
    ]
    try:
        candidates.append(Path.home() / ".claude" / "settings.json")
    except (OSError, RuntimeError):
        pass
    for settings in candidates:
        text = _read(settings)
        if not text:
            continue
        try:
            if json.loads(text).get("statusLine"):
                return True
        except (ValueError, AttributeError):
            continue
    return False


# A repo is born with these; their presence alone doesn't make it a project.
GREENFIELD_ALLOWED = {
    "readme", "readme.md", "readme.txt", "license", "license.md", "license.txt",
}


def _is_greenfield(root: Path) -> bool:
    """No visible content yet — the Phase 0 shape.

    Dotfiles don't count (a fresh `git init` or a `.claude/` dir is still
    greenfield), and neither does a lone README or LICENSE. Anything else
    visible means an established project, where this plugin stays silent
    unless the project is step-wise.
    """
    try:
        return all(
            entry.name.startswith(".") or entry.name.lower() in GREENFIELD_ALLOWED
            for entry in root.iterdir()
        )
    except OSError:
        return False


def _has_origin(root: Path) -> bool:
    """Read .git/config directly — no subprocess, per this hook's guarantees.

    Only *absence* is reported. Confirming a remote actually resolves needs
    the network, which this hook does not touch.
    """
    git = root / ".git"
    if git.is_file():  # worktree: ".git" is a file pointing at the real dir
        pointer = _read(git).strip()
        if pointer.startswith("gitdir:"):
            git = Path(pointer.split(":", 1)[1].strip())
    return '[remote "origin"]' in _read(git / "config")


def build_context(root: Path) -> str:
    """Compose the state summary. Empty string when there is nothing to say."""
    state, gaps = [], []

    goal = _goal(root)
    step = _step_state(root)
    why = _why_log(root)
    level = _pipeline_level(root)
    stepwise = bool(goal or step)

    if goal:
        state.append(f"- Goal (plan.md): {goal}")
    if step:
        state.append(f"- Status (workflow.json): {step}")
    if why:
        state.append(f"- Why-log (decisions.json): {why} — read before re-deciding")
    if level:
        state.append(f"- Delivery (pipeline.md): {level}")
    if stepwise and not why:
        gaps.append(
            "- No decisions.json. The project has nowhere to record *why* — the "
            "one thing a later session cannot recover from the code. Offer to "
            "start one (browser-readable-project-docs)."
        )
    if (root / "HANDOFF.md").is_file():
        state.append(
            "- HANDOFF.md present — read it before resuming. It carries the last "
            "session's volatile memory; it does NOT clear a step's approval gate."
        )

    if stepwise and not _has_status_line(root):
        gaps.append(
            "- No statusLine configured, so the context-meter is off and "
            "`session-handoff` has no cue to fire on. Offer to enable it "
            "(context-meter skill) — do not configure it unasked."
        )
    if stepwise and not _has_origin(root):
        gaps.append(
            "- No git remote `origin`. Offer `pipeline-architect` Stage A to "
            "connect it — creating or wiring a remote stays behind the gate."
        )

    if not state and not gaps:
        if _is_greenfield(root):
            # The routing that superpowers solved with a full bootstrap dump,
            # scaled to one suggestion: enough to put the orchestrator in
            # reach when "build X" arrives, cheap enough to spend every time.
            return (
                "Greenfield directory (no plan.md yet). If the human asks to "
                "build something here, `stepwise-delivery` drives it: Phase 0 "
                "frames the what and why (`framing-the-project`) with the "
                "human before any file, scaffold, or code exists."
            )
        return ""

    out = []
    if state:
        out.append(
            "Step-wise project state (read `stepwise-delivery` Phase R before acting):"
        )
        out.extend(state)
    if gaps:
        out.append("Setup gaps — suggestions only, the human decides:")
        out.extend(gaps)
    return "\n".join(out)


def main() -> None:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        root = Path(payload.get("cwd") or os.getcwd())
        context = build_context(root)
        if context:
            json.dump(
                {
                    "hookSpecificOutput": {
                        "hookEventName": "SessionStart",
                        "additionalContext": context,
                    }
                },
                sys.stdout,
            )
    except Exception:  # noqa: BLE001 — a hook must never break a session
        pass
    sys.exit(0)


if __name__ == "__main__":
    main()
