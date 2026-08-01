#!/usr/bin/env python3
"""Extract one slice's section from a step's design.md into a brief file.

Usage: slice_brief.py <path/to/stepN_name/design.md> <N>

Writes the ``## Slice <N>`` section (heading through the line before the
next ``## `` heading) to ``<workspace>/slice-<N>-brief.md`` and prints the
path, so the slice's requirements never pass through the controller's
context. The workspace is resolved from the design file's parent directory
name via step_workspace.py. Fence-aware: ``##`` lines inside code fences
are content, not headings.
"""
import re
import sys
from pathlib import Path

from step_workspace import workspace


def extract_slice(design_text: str, n: str) -> str:
    lines = design_text.splitlines(keepends=True)
    heading = re.compile(rf"^## Slice {re.escape(n)}\b")
    in_fence = False
    start = None
    collected = []
    for line in lines:
        if re.match(r"^(```|~~~)", line):
            in_fence = not in_fence
        if not in_fence and line.startswith("## ") and start is not None:
            break
        if start is None and not in_fence and heading.match(line):
            start = True
        if start is not None:
            collected.append(line)
    if start is None:
        raise SystemExit(
            f"no '## Slice {n}' heading found — the slice must exist in "
            "design.md before it can be dispatched"
        )
    return "".join(collected)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__.strip().splitlines()[2])
    design = Path(sys.argv[1])
    n = sys.argv[2]
    if not design.is_file():
        raise SystemExit(f"design file not found: {design}")
    section = extract_slice(design.read_text(encoding="utf-8"), n)
    brief = workspace(design.resolve().parent.name) / f"slice-{n}-brief.md"
    brief.write_text(section, encoding="utf-8")
    print(brief)


if __name__ == "__main__":
    main()
