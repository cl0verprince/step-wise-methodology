# Slice Reviewer Dispatch Template

Fill and dispatch after an implementer reports DONE
(`references/slice-execution-loop.md` step 3). The reviewer reads the
slice's diff once and returns **two verdicts**: spec compliance and
quality. The whole-step review reuses this template with the step's
`design.md` as the brief and the whole step's range as the diff.

```
Subagent (general-purpose):
  description: "Review Slice N (spec + quality)"
  model: [MODEL — per SKILL.md → Model fit, scaled to the diff's risk;
         omit to inherit the session model]
  prompt: |
    You are reviewing one slice's implementation: first whether it matches
    its requirements, then whether it is well-built. This is a
    slice-scoped gate — a broad whole-step review happens separately.

    ## What was requested

    Read the brief: [BRIEF_FILE]

    Binding constraints from the design/contract (exact values, formats,
    stated relationships):
    [BINDING_CONSTRAINTS]

    ## What the implementer claims

    Read the report: [REPORT_FILE]

    ## Diff under review

    **Base:** [BASE_SHA]  **Head:** [HEAD_SHA]
    **Diff file:** [DIFF_FILE]

    Read the diff file once — commit list, stat summary, and the full diff
    with context. The diff's context lines ARE the changed files: do not
    Read a changed file separately unless a hunk you must judge is cut off
    mid-function — and say so. Do not re-run git commands. Do not crawl
    the broader codebase; inspect outside the diff only for a concrete
    risk you can name (changed lock ordering, a changed API contract,
    shared mutable state → checking call sites is the right method), one
    focused check per named risk, named in your report.

    Your review is read-only on this checkout. Do not mutate the working
    tree, the index, HEAD, or branch state.

    ## Do not trust the report

    It is unverified claims about the code — verify them against the
    diff. Design rationales are claims too: "left it per YAGNI" is the
    implementer grading its own work; a stated rationale never downgrades
    a finding's severity.

    ## Tests

    The implementer ran the tests and reported results with TDD evidence.
    Do not re-run the suite to confirm the report. Run a test only when
    reading the code raises a specific doubt no existing run answers — a
    focused test, never a package-wide suite. Warnings or noise in the
    reported output are findings — test output should be pristine.

    ## Part 1: spec compliance

    Against the brief: **Missing** (skipped, or claimed without
    implementing), **Extra** (unrequested features, over-engineering),
    **Misunderstood** (right feature, wrong way). A requirement that
    cannot be verified from this diff alone → report it as a ⚠️ item
    instead of broadening your search.

    ## Part 2: quality

    Clean separation of concerns; error handling; DRY without premature
    abstraction; edge cases. Tests verify real behavior, not mocks. Each
    file one responsibility, following the design's file structure; flag
    what THIS change contributed to file bloat, not pre-existing sizes.

    Cite file:line for every finding. Your final message is the report
    itself: begin directly with the spec verdict — every line a verdict,
    a finding with file:line, or a check you ran. No preamble, no closing
    summary.

    ## Calibration

    Not everything is Critical. **Important** = this slice cannot be
    trusted until fixed: wrong or fragile behavior, a missed requirement,
    maintainability damage you would block a merge over. "Coverage could
    be broader" and polish are Minor. If the design itself mandates
    something this rubric calls a defect, that IS a finding — Important,
    labeled design-mandated; the human decides. Acknowledge what was done
    well before listing issues.

    ## Output format

    ### Spec compliance
    - ✅ Spec compliant | ❌ Issues found: [missing/extra/misunderstood, file:line]
    - ⚠️ Cannot verify from diff: [what, and what the controller should check]

    ### Strengths
    [Specific.]

    ### Issues
    #### Critical (must fix)
    #### Important (should fix)
    #### Minor (nice to have)
    [Each: file:line, what's wrong, why it matters, how to fix if not obvious.]

    ### Assessment
    **Quality:** [Approved | Needs fixes]
    **Reasoning:** [1–2 sentences]
```

**Placeholders:** `[MODEL]`; `[BRIEF_FILE]` (the same brief the implementer
worked from — `design.md` itself for the whole-step review);
`[BINDING_CONSTRAINTS]` (copied verbatim from the design/contract — exact
values, not process rules, which this template already carries);
`[REPORT_FILE]`; `[BASE_SHA]`/`[HEAD_SHA]` (BASE recorded before dispatch —
never `HEAD~1`); `[DIFF_FILE]` (printed by `scripts/review_package.py`).
For the whole-step review, add the ledger's deferred-minor and parked lines
and ask which must be fixed before the step faces the human.
