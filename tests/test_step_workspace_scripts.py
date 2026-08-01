"""Behavior tests for the slice-execution-loop scripts.

Run against a scratch git repo, asserting outputs and side effects — not
script text. The review-package test is the executable regression test for
the BASE-never-HEAD~1 rule: a package built over a two-commit range must
contain both commits.
"""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "skills/agentic-step-execution/scripts"


def run(script, *args, cwd):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=cwd, capture_output=True, text=True,
    )


def git(*args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=True
    ).stdout


@pytest.fixture
def repo(tmp_path):
    git("init", "-q", cwd=tmp_path)
    git("config", "user.email", "test@example.invalid", cwd=tmp_path)
    git("config", "user.name", "test", cwd=tmp_path)
    (tmp_path / "seed.txt").write_text("seed\n", encoding="utf-8")
    git("add", ".", cwd=tmp_path)
    git("commit", "-q", "-m", "seed", cwd=tmp_path)
    return tmp_path


def test_step_workspace_creates_self_ignoring_scratch(repo):
    result = run("step_workspace.py", "step1_cli", cwd=repo)
    assert result.returncode == 0, result.stderr
    ws = Path(result.stdout.strip())
    assert ws.is_dir()
    assert ws == repo / ".stepwise" / "step1_cli"
    assert (repo / ".stepwise" / ".gitignore").read_text(encoding="utf-8") == "*\n"
    # The self-ignore works: git sees nothing to track.
    assert ".stepwise" not in git("status", "--porcelain", cwd=repo)

    again = run("step_workspace.py", "step1_cli", cwd=repo)
    assert again.returncode == 0 and again.stdout == result.stdout, "not idempotent"


def test_step_workspace_rejects_path_traversal(repo):
    result = run("step_workspace.py", "../evil", cwd=repo)
    assert result.returncode != 0


def test_slice_brief_extracts_exactly_the_requested_slice(repo):
    step = repo / "step1_cli"
    step.mkdir()
    design = step / "design.md"
    design.write_text(
        "# Step 1 design\n\n"
        "## Slice 1: parser\n\nParse the input.\n\n"
        "```\n## Slice 9: not a heading, fenced\n```\n\n"
        "## Slice 2: writer\n\nWrite the output. Use `SEP = ';'` verbatim.\n\n"
        "## UAT\n\nCriteria here.\n",
        encoding="utf-8",
    )
    result = run("slice_brief.py", str(design), "2", cwd=repo)
    assert result.returncode == 0, result.stderr
    brief = Path(result.stdout.strip()).read_text(encoding="utf-8")
    assert brief.startswith("## Slice 2: writer")
    assert "SEP = ';'" in brief
    assert "## UAT" not in brief, "ran past the next heading"
    assert "Parse the input" not in brief, "captured the wrong slice"

    # Slice 1's extraction must stop at Slice 2 and keep the fenced pseudo-heading.
    one = run("slice_brief.py", str(design), "1", cwd=repo)
    body = Path(one.stdout.strip()).read_text(encoding="utf-8")
    assert "not a heading, fenced" in body, "fence-blind: fenced ## treated as heading"
    assert "writer" not in body


def test_slice_brief_fails_clearly_on_missing_slice(repo):
    step = repo / "step1_cli"
    step.mkdir()
    (step / "design.md").write_text("## Slice 1: only\n\nBody.\n", encoding="utf-8")
    result = run("slice_brief.py", str(step / "design.md"), "7", cwd=repo)
    assert result.returncode != 0
    assert "Slice 7" in result.stderr


def test_review_package_keeps_every_commit_in_the_range(repo):
    base = git("rev-parse", "HEAD", cwd=repo).strip()
    for i in (1, 2):
        (repo / f"file{i}.txt").write_text(f"content {i}\n", encoding="utf-8")
        git("add", ".", cwd=repo)
        git("commit", "-q", "-m", f"slice commit {i}", cwd=repo)

    ws = Path(run("step_workspace.py", "step1_cli", cwd=repo).stdout.strip())
    result = run("review_package.py", str(ws), "slice-1", base, "HEAD", cwd=repo)
    assert result.returncode == 0, result.stderr
    out = Path(result.stdout.strip())
    assert out == ws / "slice-1-review.md"
    text = out.read_text(encoding="utf-8")
    # Both commits — HEAD~1 as base would have dropped the first.
    assert "slice commit 1" in text and "slice commit 2" in text
    assert "file1.txt" in text and "file2.txt" in text
    assert "+content 1" in text, "package has no actual diff content"
