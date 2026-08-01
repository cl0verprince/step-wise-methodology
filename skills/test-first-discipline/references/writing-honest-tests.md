# Writing Honest Tests

Read this when writing or changing tests, adding mocks, or adding
cleanup/helper methods for tests. Two principles govern everything here:

```
1. Every test names the break it catches
2. Every test exercises the real thing
```

Strict test-first produces both naturally: a test written first and watched
failing against real code has already proven it can fail, and only earns a
mock when the real dependency proves slow or external.

## Principle 1: name the break

Before writing the test body, answer: **what production change should make
this test fail — and is that change a bug or a decision?** A test earns its
place by catching a wrong branch, a missing side effect, a wrong argument, a
boundary case, or a broken contract.

**Derive expectations independently.** Use literals and hand-checked
fixtures; table-driven tests with literal expected values are the preferred
shape. An expectation computed by the code under test — or its helpers —
passes no matter what that code does:

```python
# ❌ mirror assertion: the same builder computes both sides — always true
assert build_query(tag="urgent") == build_query(tag="urgent")

# ✅ hand-derived literal
assert build_query(tag="urgent") == 'tag:"urgent"'
```

**No change detectors.** If only *intentional decisions* can fail a test — a
constant's value, exact message wording, private structure — it fires on
redesign and sleeps through bugs. Test the behavior that depends on the
decision: not `assert MAX_RETRIES == 5` but "a failing call is retried 5
times and a 6th attempt never happens."

**Behavior, not text.** Asserting that a script or config contains an exact
line proves only that the source is the source. Run scripts against
controlled inputs and assert outputs, side effects, or exit codes. (This
repo's own structure tests pin *doctrine* — one rule, one home — which is a
deliberate, documented exception: there the text **is** the contract.)

**Your code, not the framework.** Test the contract your code makes at its
boundaries — the route you register, the query you emit, the payload you
produce. Upstream mechanics are their maintainers' tests to write. When
upstream behavior genuinely surprised you, write one narrow characterization
test naming the assumption. The same boundary applies inside your code:
constructors, getters, constants, and trivial forwarding earn tests only when
they validate, normalize, default, derive, enforce, or cause side effects.

### Gate function

```
BEFORE writing the test body:
  Name the production change that would make this test fail.

  Cannot name one            → redesign around an observable behavior
  "The source text changed"  → run the artifact and assert its effects
  Only intentional decisions → change detector; test the behavior
                               that depends on the decision

  Confirm the expected value is derived without the code under test.
  IF it reuses the code's logic or helpers:
    Replace it with a literal or hand-checked fixture
```

## Principle 2: exercise the real thing

**The mock earns no assertions.** A mock assertion passes when the mock is
present and fails when it is absent — it says nothing about the component.
Assert the real component's behavior; if the mock is what you are checking,
unmock it or delete the assertion. The question to ask yourself: *"am I
testing the behavior of a mock?"*

**Mock at the right level.** Learn every side effect of the real method
before replacing it; mock the slow or external operation and keep what the
test depends on real. When unsure, run the test against the real
implementation first and observe what actually needs to happen.

**Make doubles specific.** When arguments, call counts, or ordering are part
of the contract, assert them — a fake that accepts anything verifies nothing.
Give each branch (success, error, malformed) its own fixture, so the wrong
branch cannot satisfy the expectation.

**Mirror real data completely.** Mock the complete structure as it exists in
reality — all documented fields — not just the ones your test reads. Partial
mocks fail silently when downstream code reads an omitted field: the test
passes while integration breaks.

**Production classes carry production methods only.** Cleanup that only tests
need lives in test utilities, never as a `destroy()` on the production class.
Is this method called only from tests? Then it belongs in a test utility.

**Prefer real components over complex mocks.** When mock setup outgrows the
test logic, or tests break when the mock changes rather than when the code
changes, switch to an integration test with real components.

## The mutation check

Before finishing, mentally mutate the production code; at least one test
should fail for each realistic mutation:

- Wrong constant or argument
- Wrong branch handler
- Missing state change or side effect
- Empty or default return
- Missing validation for zero, empty, nil, unauthorized, or malformed input

A mutation nothing catches marks the behavior as unprotected — or the test
as tautological.

## Warning signs
- Setup and assertion share the same object, guaranteeing equality
- The test fails on every intentional change, never on accidental breakage
- Expected values hidden behind loops, builders, or helpers
- The test greps source text where behavior was checkable
- An assertion that fails only if you remove the mock
- A method called only from test files
- Mock setup over half the test, or mocking "just to be safe"
- The test exists for coverage, checking no side effect or outcome
