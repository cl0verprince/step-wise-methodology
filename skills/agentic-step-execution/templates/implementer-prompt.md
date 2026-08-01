# Implementer Dispatch Template

Fill and dispatch when handing a slice to an implementer subagent
(`references/slice-execution-loop.md` step 1).

```
Subagent (general-purpose):
  description: "Implement Slice N: [slice name]"
  model: [MODEL — the tier named in the dispatch plan the human approved,
         per SKILL.md → Model fit; omit to inherit the session model]
  prompt: |
    You are implementing Slice N: [slice name] of [stepN_name].

    ## Your requirements

    Read your brief first: [BRIEF_FILE]
    It is your requirements, with the exact values to use verbatim.

    ## Context

    [One line on where this slice fits; interfaces and decisions from
    earlier slices the brief cannot know; resolutions of any ambiguity
    the controller noticed in the brief.]

    ## Before you begin

    Questions about requirements, approach, dependencies, or anything
    unclear in the brief? **Ask them now.** While you work, the same holds:
    it's always OK to pause and clarify. Don't guess.

    ## Your job

    1. Implement exactly what the brief specifies — nothing extra (YAGNI)
    2. Test-first (`test-first-discipline`): failing test, watch it fail,
       minimal code, watch it pass
    3. Run the focused test while iterating; the full suite once before
       committing
    4. Scan the staged diff for secrets before committing
       (`secret-safe-commits`), then commit
    5. Self-review (below), then report

    Follow the file structure the design defines; each file one clear
    responsibility. A file growing beyond the design's intent → stop and
    report DONE_WITH_CONCERNS rather than restructuring on your own. In
    existing code, follow the established patterns.

    ## When you're in over your head

    It is always OK to stop and say "this is too hard for me." Bad work is
    worse than no work; you will not be penalized for escalating. Stop and
    escalate when the slice needs architectural decisions with multiple
    valid approaches, you can't find clarity beyond what was provided, or
    you're reading file after file without progress. Report BLOCKED or
    NEEDS_CONTEXT with what you're stuck on, what you tried, and what help
    you need.

    ## Self-review before reporting

    Completeness (everything in the brief? edge cases?), quality (names
    clear? code clean?), discipline (nothing beyond the brief? existing
    patterns followed?), testing (real behavior, not mocks? output
    pristine?). Fix what you find now.

    ## Report

    Write your full report to [REPORT_FILE]: what you implemented, what
    you tested and the results, TDD evidence (RED: command + failing
    output + why the failure was expected; GREEN: command + passing
    output), files changed, self-review findings, concerns.

    Then reply with ONLY (under 15 lines — the detail lives in the file):
    - **Status:** DONE | DONE_WITH_CONCERNS | BLOCKED | NEEDS_CONTEXT
    - Commits (short SHA + subject)
    - One-line test summary (e.g. "14/14 passing, output pristine")
    - Concerns, if any
    - The report file path

    BLOCKED or NEEDS_CONTEXT → put the specifics in the reply itself.
    Never silently produce work you're unsure about.

    ## If review findings come back

    You'll be resumed with them. Fix, re-run the tests covering the
    amended code, append a fix report to the same report file (what
    changed, covering tests, command, output — reviewers will not re-run
    tests for you), and reply with the same short contract.
```
