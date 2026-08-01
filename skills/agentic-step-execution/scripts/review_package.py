#!/usr/bin/env python3
"""Write a review package — commit list, stat summary, full diff — to a file.

Usage: review_package.py <workspace> <label> <BASE> <HEAD>

Writes ``<workspace>/<label>-review.md`` and prints the path, so the diff
never enters the controller's context and the reviewer sees everything in
one Read. ``<label>`` names the range (``slice-2``, ``slice-2-fix-1``,
``step``), so each re-review gets a distinct file. BASE is the commit
recorded before dispatching the implementer — never ``HEAD~1``, which
silently drops all but the last commit of a multi-commit slice.
"""
import subprocess
import sys
from pathlib import Path


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True)


def package(base: str, head: str) -> str:
    rng = f"{base}..{head}"
    return (
        f"# Review package {rng}\n\n"
        f"## Commits\n\n```\n{git('log', '--oneline', rng)}```\n\n"
        f"## Stat\n\n```\n{git('diff', '--stat', rng)}```\n\n"
        f"## Diff (-U10)\n\n```diff\n{git('diff', '-U10', rng)}```\n"
    )


def main() -> None:
    if len(sys.argv) != 5:
        raise SystemExit(__doc__.strip().splitlines()[2])
    ws, label, base, head = sys.argv[1:5]
    workspace = Path(ws)
    if not workspace.is_dir():
        raise SystemExit(f"workspace not found: {workspace} (run step_workspace.py first)")
    out = workspace / f"{label}-review.md"
    out.write_text(package(base, head), encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
