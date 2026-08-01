#!/usr/bin/env python3
"""Resolve (and create) a step's git-ignored scratch workspace.

Usage: step_workspace.py <stepN_name>

Prints the absolute path to ``<repo-root>/.stepwise/<stepN_name>/`` — home
to that step's ledger, slice briefs, implementer reports, and review
packages. The directory ignores itself via ``.stepwise/.gitignore`` so no
tracked file is modified. Idempotent: safe to run when everything already
exists. Single source of truth for the location, so the other scripts and
the controller cannot drift.
"""
import subprocess
import sys
from pathlib import Path


def workspace(step_name: str) -> Path:
    if not step_name or any(sep in step_name for sep in ("/", "\\", "..")):
        raise SystemExit(f"step name must be a bare directory name, got {step_name!r}")
    root = Path(
        subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"], text=True
        ).strip()
    )
    base = root / ".stepwise"
    base.mkdir(exist_ok=True)
    gitignore = base / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("*\n", encoding="utf-8")
    ws = base / step_name
    ws.mkdir(exist_ok=True)
    return ws


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__.strip().splitlines()[2])
    print(workspace(sys.argv[1]))


if __name__ == "__main__":
    main()
