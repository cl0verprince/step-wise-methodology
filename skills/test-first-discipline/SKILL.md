---
name: test-first-discipline
description: Use when about to write or change production code — a new feature, a bugfix, a refactor, any behavior change — before any implementation code for it exists, and whenever tempted to write tests after the code.
---

# Test-First Discipline

## Overview
Write the test first. Watch it fail. Write the minimal code that passes.

**Core principle: if you didn't watch the test fail, you don't know that it
tests the right thing.** A test written after the code passes immediately —
which proves nothing about its power to catch the bug.

**Violating the letter of the rules is violating the spirit of the rules.**

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Wrote code before the test? **Delete it. Start over.** No exceptions:
- Don't keep it "as reference"
- Don't "adapt" it while writing the tests
- Don't look at it
- Delete means delete

Implement fresh from the tests.

## The cycle

**RED — write one failing test.** One behavior, a name that describes it,
real code under test (mocks only when unavoidable).

**Verify RED — watch it fail. MANDATORY.** Run the test. Confirm it *fails*
(not errors), that the failure message is the expected one, and that it fails
because the behavior is missing — not because of a typo. Passes immediately?
You're testing existing behavior — fix the test. Errors? Fix the error and
re-run until it fails correctly.

**GREEN — minimal code.** The simplest code that passes this test. No extra
options, no features the test didn't ask for, no "improving" neighboring code.

```python
# GREEN for "retries a failing operation 3 times":
def retry(operation):
    for attempt in range(3):
        try:
            return operation()
        except Exception:
            if attempt == 2:
                raise
# not: retry(operation, max_retries=..., backoff=..., on_retry=...)  — YAGNI
```

**Verify GREEN — watch it pass. MANDATORY.** This test passes, the rest of
the suite still passes, and the output is pristine — no stray errors or
warnings. Fails? Fix the code, not the test.

**REFACTOR — after green only.** Remove duplication, improve names, extract
helpers. Tests stay green; no new behavior. Then the next failing test.

**Bug fix = the same cycle.** A bug gets a failing test that reproduces it
before any fix — the test proves the fix and pins the regression. Never fix a
bug without one.

Writing or changing any test? Read
[references/writing-honest-tests.md](references/writing-honest-tests.md) —
name the break the test catches, derive expectations by hand, assert real
behavior never mock behavior, keep test-only code out of production classes.

## Where this sits in the methodology
- This is `stepwise-delivery` **Phase 3 item 2** — the build inside a step
  runs on this cycle, whether solo or fanned out (`agentic-step-execution`
  briefs carry the RED/GREEN evidence requirement).
- **A step's UAT is acceptance, not a substitute.** UAT checks the step's
  criteria from the outside; this cycle is how the code gets built. Passing
  UAT with untested internals is still a red flag.
- **The one named exception:** characterization tests in adopted projects
  (`adopting-existing-projects`' safety net) pin *current* behavior and pass
  immediately **by design** — they are golden masters, not TDD, and they
  license refactoring, not new features. New behavior in an adopted project
  still starts RED.
- Other exceptions — throwaway prototypes, generated code, configuration —
  exist, and **the human grants them**, never you. Thinking "skip it just
  this once" is the rationalization, not the exception.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "Too simple to test" | Simple code breaks too. The test takes 30 seconds. |
| "I'll test after" | Tests written after pass immediately — you never proved they can catch the bug. |
| "Tests-after achieve the same goals" | Tests-after answer *what does this do*; tests-first answer *what should this do*. After-the-fact tests are biased by the code you already wrote. |
| "Already manually tested" | Ad-hoc, unrecorded, unrepeatable. "Worked when I tried it" ≠ a suite that runs the same way every time. |
| "Deleting X hours of work is wasteful" | Sunk cost — the time is spent either way. Keeping code you can't trust is the waste. |
| "Keep it as reference while I write tests" | You'll adapt it. That's testing after. Delete means delete. |
| "I need to explore first" | Fine — explore, then throw the exploration away and start RED. |
| "The test is hard to write" | Listen to it: hard to test is hard to use. Simplify the design. |
| "TDD will slow me down" | Shortcuts mean debugging in production — slower, not faster. |

## Red flags — STOP and start over
- Code before test, or a test added "later"
- A test that passes on its first run
- You can't say why the test failed
- "Just this once", "spirit not ritual", "this is different because…"
- "I already manually tested it"
- A bug fixed with no failing test reproducing it first

## When stuck

| Problem | Move |
|---|---|
| Don't know how to test it | Write the wished-for API; write the assertion first; ask the human |
| Test too complicated | The design is too complicated — simplify the interface |
| Must mock everything | The code is too coupled — inject the dependency |
| Test setup huge | Extract helpers; still huge? simplify the design |
