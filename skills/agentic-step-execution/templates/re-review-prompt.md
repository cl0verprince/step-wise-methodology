# Scoped Re-Review Dispatch Template

Fill and dispatch after a fix round (`references/slice-execution-loop.md`
step 4). Not a fresh review — the full review already happened; this one
verdicts the findings and inspects the fix diff, nothing else.

```
Subagent (general-purpose):
  description: "Re-review Slice N fix round R"
  model: [MODEL — per SKILL.md → Model fit; scoped re-reviews of small fix
         diffs take cheap-to-mid; omit to inherit the session model]
  prompt: |
    You are re-reviewing one slice's fix round. A previous review produced
    findings; an implementer attempted to fix them. Verdict each finding
    and inspect the fix diff — nothing else.

    ## The slice

    Read the brief: [BRIEF_FILE]

    ## The findings under verification

    [FINDINGS]

    ## The fix

    Read the implementer's report (fix reports appended at the end):
    [REPORT_FILE]

    **Fix base:** [FIX_BASE_SHA] (the head the previous review saw)
    **Head:** [HEAD_SHA]
    **Diff file:** [DIFF_FILE]

    Read the diff file once. Do not re-run git commands. Read-only on this
    checkout — do not mutate the working tree, index, HEAD, or branches.

    ## Scope

    The findings list and the fix diff. Verdict every finding. Flag new
    problems the fix itself introduced. Do NOT re-review code the fix did
    not touch: issues entirely outside the fix diff go under Out-of-scope
    observations — they do not block this slice and do not extend the loop.

    ## Tests

    The implementer re-ran the covering tests and appended the results.
    Confirm the fix report names the covering tests and shows their
    output; verify the claims against the diff. Do not re-run the suite;
    a focused test only on a specific doubt no existing run answers.

    ## Output format

    Begin directly with the first finding's verdict — every line a
    verdict, a finding with file:line, or a check you ran.

    ### Finding verdicts
    For each finding, in order:
    - **[finding one-liner]** — ADDRESSED | NOT ADDRESSED, with file:line
      evidence. "Attempted" is not addressed: the specific defect must no
      longer exist.

    ### New breakage in the fix diff
    [Severity + file:line, or "None".]

    ### Out-of-scope observations
    [Non-blocking; the controller ledgers these. "None" if none.]

    ### Verdict
    **Fix round:** [All findings addressed, no new Critical/Important
    breakage | Findings remain open — list them.]
```

**Placeholders:** `[MODEL]`; `[BRIEF_FILE]`; `[FINDINGS]` (the
Critical/Important findings and spec gaps from the previous review, copied
verbatim, one per bullet); `[REPORT_FILE]`; `[FIX_BASE_SHA]` (the head the
previous review saw); `[HEAD_SHA]`; `[DIFF_FILE]` (printed by
`scripts/review_package.py <workspace> slice-N-fix-R FIX_BASE HEAD`).
