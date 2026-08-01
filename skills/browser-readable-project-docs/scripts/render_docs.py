"""Render project docs to self-contained, offline HTML.

Reads two small data files and writes two double-clickable HTML pages with
NO external dependencies (inline CSS, inline SVG — no CDN, no network):

  decisions.json  ->  reflection.html   (decision log, one card per entry)
  workflow.json   ->  workflow.html     (vertical step-flow diagram)

The agent edits the JSON; this script owns the markup. Same input -> same
output, every run.

Usage:
  python render_docs.py [--decisions decisions.json] [--workflow workflow.json]
                        [--out-dir .]

decisions.json:  [{"date": "2026-07-07", "decision": "...", "rationale": "...",
                   "by": "human" | "<agent-role>",   # optional; absent = human
                   "alternatives": "what was ruled out"}]  # optional
workflow.json :  {"steps": [{"name": "step0_setup", "status": "done"}, ...]}
                 status: done | in_progress | awaiting_approval | pending
"""
import argparse
import html
import json
from pathlib import Path

# Status -> (fill, border) colours. Chosen to read in both light and dark.
STATUS_COLORS = {
    "done": ("#1a7f37", "#0f5323"),
    "in_progress": ("#9a6700", "#7a5200"),
    "awaiting_approval": ("#8250df", "#6639ba"),  # built + UAT green, at the gate
    "pending": ("#57606a", "#424a53"),
}

# Plan-time model tiers, in cost order. The literals live here so the schema's
# vocabulary is greppable from the renderer, the way STATUS_COLORS is.
TIER_ORDER = ("frontier", "mid", "fast")
UNSET_TIER = "unset"

_WORKFLOW_CSS = """
  .posture { margin: 1.25rem 0 0; opacity: .85; font-size: .9rem; }
"""

_PAGE_CSS = """
  :root { color-scheme: light dark; }
  * { box-sizing: border-box; }
  body { margin: 0; padding: 2rem 1rem; font: 16px/1.5 system-ui, sans-serif;
         background: #f6f8fa; color: #1f2328; }
  main { max-width: 820px; margin: 0 auto; }
  h1 { font-size: 1.5rem; margin: 0 0 1.5rem; }
  @media (prefers-color-scheme: dark) {
    body { background: #0d1117; color: #e6edf3; }
    .card { background: #161b22 !important; border-color: #30363d !important; }
  }
"""

_CARD_CSS = """
  .card { background: #fff; border: 1px solid #d0d7de; border-radius: 10px;
          padding: 1rem 1.25rem; margin-bottom: 1rem; }
  .decision { font-weight: 600; margin: 0 0 .35rem; }
  .rationale { margin: 0; }
  .rationale::before { content: "Why: "; font-weight: 600; opacity: .8; }
  .ruled-out { margin: .35rem 0 0; opacity: .85; }
  .ruled-out::before { content: "Ruled out: "; font-weight: 600; opacity: .8; }
  .date { float: right; font-size: .8rem; opacity: .6; }
  .by { display: inline-block; margin: .5rem 0 0; padding: .1rem .5rem;
        border-radius: 999px; font-size: .75rem; border: 1px solid #d0d7de; }
  .by-human { background: #dafbe1; border-color: #2da44e; }
  .by-agent { background: #fff8c5; border-color: #d4a72c; }
  @media (prefers-color-scheme: dark) {
    .by-human { background: #12261e !important; }
    .by-agent { background: #2d2611 !important; }
  }
"""


def _page(title: str, body: str, extra_css: str = "") -> str:
    """Wrap body in a minimal, self-contained HTML document."""
    return (
        "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
        f"<title>{html.escape(title)}</title>\n<style>{_PAGE_CSS}{extra_css}</style>\n"
        f"</head>\n<body>\n<main>\n<h1>{html.escape(title)}</h1>\n{body}\n"
        "</main>\n</body>\n</html>\n"
    )


def render_reflection(decisions: list) -> str:
    """One card per decision: what was decided, why, what it ruled out, and by whom.

    `by` separates the two kinds of decision the log holds. A human decision is
    binding until the human changes it; an agent's is provisional judgment made
    inside the latitude it was given. Flattening them means a later session
    can't tell what it is allowed to revisit. Absent `by` reads as the human's
    — that is what every pre-`by` entry was.
    """
    cards = []
    for d in decisions:
        date = html.escape(str(d.get("date", "")))
        decision = html.escape(str(d.get("decision", "")))
        rationale = html.escape(str(d.get("rationale", "")))
        alternatives = html.escape(str(d.get("alternatives", "")))
        by = str(d.get("by", "")).strip()

        date_html = f'<span class="date">{date}</span>' if date else ""
        ruled_out_html = (
            f'<p class="ruled-out">{alternatives}</p>' if alternatives else ""
        )
        if not by:
            by_html = ""
        elif by.lower() == "human":
            by_html = '<p class="by by-human">human — binding</p>'
        else:
            by_html = (
                f'<p class="by by-agent">{html.escape(by)} — provisional</p>'
            )

        cards.append(
            f'<div class="card">{date_html}'
            f'<p class="decision">{decision}</p>'
            f'<p class="rationale">{rationale}</p>'
            f"{ruled_out_html}{by_html}</div>"
        )
    body = "\n".join(cards) if cards else "<p>No decisions logged yet.</p>"
    return _page("Reflection — decision log", body, _CARD_CSS)


def render_workflow(steps: list) -> str:
    """Vertical flow of step boxes joined by arrows, as inline SVG."""
    box_w, box_h, gap = 300, 54, 34
    width = box_w + 40
    height = len(steps) * (box_h + gap) + gap if steps else 120
    parts = [
        f'<svg width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" '
        'style="max-width:100%;height:auto">',
        '<defs><marker id="arrow" markerWidth="10" markerHeight="10" refX="8" '
        'refY="3" orient="auto"><path d="M0,0 L8,3 L0,6 Z" fill="#8b949e"/>'
        "</marker></defs>",
    ]
    x = 20
    posture = {}
    for i, step in enumerate(steps):
        name = html.escape(str(step.get("name", "")))
        status = step.get("status", "pending")
        fill, border = STATUS_COLORS.get(status, STATUS_COLORS["pending"])
        y = gap + i * (box_h + gap)

        # Plan-time budget projection. Counted for the posture line, and shown
        # as a native SVG tooltip -- neither touches the box geometry, so a
        # tier-less project's page stays byte-for-byte what it always was.
        raw_tier = step.get("model_tier")
        tier = str(raw_tier).strip() if isinstance(raw_tier, str) else ""
        posture[tier or UNSET_TIER] = posture.get(tier or UNSET_TIER, 0) + 1
        rect = (
            f'<rect x="{x}" y="{y}" width="{box_w}" height="{box_h}" rx="10" '
            f'fill="{fill}" stroke="{border}" stroke-width="1.5"'
        )
        if tier:
            why = step.get("model_tier_why")
            tip = f"{name} — {html.escape(tier)}"
            if isinstance(why, str) and why.strip():
                tip += f" · {html.escape(why.strip())}"
            parts.append(f"{rect}><title>{tip}</title></rect>")
        else:
            parts.append(f"{rect}/>")
        parts.append(
            f'<text x="{x + box_w / 2}" y="{y + box_h / 2 + 5}" fill="#fff" '
            f'font-family="system-ui,sans-serif" font-size="16" font-weight="600" '
            f'text-anchor="middle">{name}</text>'
        )
        if i < len(steps) - 1:  # arrow down to the next box
            cx = x + box_w / 2
            parts.append(
                f'<line x1="{cx}" y1="{y + box_h}" x2="{cx}" y2="{y + box_h + gap}" '
                'stroke="#8b949e" stroke-width="2" marker-end="url(#arrow)"/>'
            )
    parts.append("</svg>")

    # Only when at least one step carries a tier, so an untiered project's
    # page is unchanged. Unknown values are shown as themselves, never folded
    # into "unset" -- this count is the field's only validation.
    body = "".join(parts)
    if not posture.keys() - {UNSET_TIER}:
        # No step carries a tier: emit exactly what this script always emitted,
        # stylesheet included. Every project that vendored an older copy renders
        # this path forever, and it must not drift from them.
        return _page("Workflow — step flow", body)

    order = [*TIER_ORDER, *sorted(posture.keys() - set(TIER_ORDER) - {UNSET_TIER})]
    counts = [f"{posture[t]} {html.escape(t)}" for t in order if t in posture]
    if UNSET_TIER in posture:
        counts.append(f"{posture[UNSET_TIER]} {UNSET_TIER}")
    body += '<p class="posture">Planned model posture: ' + " · ".join(counts) + "</p>"
    return _page("Workflow — step flow", body, _WORKFLOW_CSS)


def _load(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--decisions", default="decisions.json")
    ap.add_argument("--workflow", default="workflow.json")
    ap.add_argument("--out-dir", default=".")
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    decisions = _load(Path(args.decisions), [])
    workflow = _load(Path(args.workflow), {"steps": []})

    (out / "reflection.html").write_text(render_reflection(decisions), encoding="utf-8")
    (out / "workflow.html").write_text(
        render_workflow(workflow.get("steps", [])), encoding="utf-8"
    )
    print(f"wrote {out/'reflection.html'} and {out/'workflow.html'}")


if __name__ == "__main__":
    main()
