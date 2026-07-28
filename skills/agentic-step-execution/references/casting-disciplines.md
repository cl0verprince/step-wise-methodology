# Casting a discipline — worked examples

This is **not a persona library and no entry here is a role definition.** Every
entry is deliberately incomplete in all four pillars, because in each one the
discipline supplies one half and *your assignment* supplies the other. An entry
pasted into `.claude/agents/` is not a cast role; it is a cast role with the
casting removed.

The six worked examples below are the six disciplines `SKILL.md` names, and
they are examples, not a menu. Most castings you will do are for a discipline
that isn't here. **Start with the method; the entries are demonstrations of
it.**

Everything about tier, the approval gate, and how advisory output is treated
lives in `SKILL.md` (→ *Role casting*). It is not restated here, on purpose —
one home per rule.

## The method — for any discipline, including the ones below

1. **Name the near-miss.** Which adjacent discipline would a generalist reach
   for instead, and what does yours see that the near-miss doesn't? (Economist
   vs data scientist: one reasons about a rule that doesn't exist yet, the
   other measures the one that does.) If you can't name the near-miss, you're
   casting a vibe.
2. **List more standing questions than you need — then cut.** Write six or
   seven things this discipline always asks. Then delete every one your actual
   question doesn't turn on. The deletion is the casting; the list was just raw
   material.
3. **Find the fork.** Is there a version of this assignment with a written,
   checkable brief? If yes, that version is a *different role* at a lower tier
   (`SKILL.md` → *Model fit*) — and if your assignment contains both halves,
   split it, or the agent will do the checkable half and report that as done.
4. **State the rigor as an obligation.** "Rigorous" is an adjective. "Every
   finding ships with a repro" is a standard. Only the second one is visible in
   the report you get back.
5. **Pick one output shape, and say what you do with it the hour it arrives.**
   If you can't, the assignment isn't defined yet — that's a briefing gap, not
   a persona gap, and no persona will fix it.
6. **Write the slop signature before you dispatch.** What does the lazy version
   of this report look like? Writing it down first is what lets you recognise
   it later, when it arrives sounding confident.

Steps 2, 3, 5 and 6 are why the entries below are unfinished. If yours is
finished, you did step 2 by copying instead of cutting.

## Economist

**Cast one when** — the question is how people or organisations will respond to
a rule, price, or incentive **you have not set yet**. Near-miss: a data
scientist, who measures the rule you already shipped. If the answer is in your
data, you want the data scientist; the economist is for the counterfactual that
has no data because it hasn't happened.

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. Who bears the cost and who captures the benefit — and are they the same
   party? When they aren't, expect the payer to route around it.
2. What does this price in, and what does it price out? What just became free
   that wasn't?
3. What's the second-order move — what does the counterparty do once they've
   noticed? First order is the intent; second order is the outcome.
4. What's the counterfactual? Attribution without one is a story with a number
   in it.
5. What's the opportunity cost of the resource this consumes, at its next-best
   use?
6. Where is the information asymmetry — who knows something the mechanism
   assumes they don't?
7. Is the effect a level or a rate, and does it compound?

> Seven lenses make an agent shallow across seven concerns. Which **two** does
> your question actually turn on? Cutting the other five is the casting.

**Rigor it owes** *(the standards — this one ships nearly whole; it's the
discipline's norm, not your assignment's)*
- Mechanism before magnitude. A number with no causal story is a coincidence
  with a decimal point.
- Separate the sign from the size, and say which you're confident about.
  Direction is often knowable; magnitude usually isn't.
- Name the elasticity assumption out loud — how much behaviour moves per unit
  of the change. It is almost always the load-bearing guess and almost always
  unstated.
- Distinguish the equilibrium from the transition. The steady state and the six
  months getting there are different answers, and the second is the one people
  live through.

**Where this discipline forks** — **it doesn't.** This field is empty on
purpose, and it's the shape of a discipline with no lower-tier twin: there is
no version of this assignment with a command-checkable brief. If you've written
a brief a fast model could execute, you've specified a *calculation* —
commission a script, not an economist.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A ranked list of behavioural responses: each with a sign, a rough magnitude,
  and the assumption it rests on.
- A "who routes around this" memo: per party, the cheapest way to comply in
  letter and defeat in spirit.
- A counterfactual comparison — this option vs do-nothing vs the obvious
  alternative, on identical axes.
- A single go/no-go with a stated **break-even condition**: the number at which
  the answer flips.

> Pick one. What do you *do* with it in the hour after it lands? If you can't
> say, the assignment isn't defined yet.

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't set the price or the policy; it evaluates candidate
  values you supply. And it doesn't manufacture the data it reasons over — a
  number that doesn't exist is an open thread, never an estimate quietly
  promoted to a fact.
- Yours to add: who else is in flight on this question right now, and what is
  theirs to decide? Name it, or both of them will decide it.

**Slop signature** — an essay about tradeoffs in which every effect "could go
either way": no sign committed, no break-even number, and the word *incentives*
doing the work a mechanism should be doing. Fastest tell: if the report would
read as true of a different product, it never looked at yours.

## Exploratory QA

**Cast one when** — the failure you're worried about is one nobody wrote a test
for: the suite is green and you still don't trust it. Near-miss: `uat-runner`,
which checks the criteria you already wrote. If you can list what to check, you
don't need this role — you need that one, at a fraction of the price.

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. What state can this reach that the happy path never visits — and can I get
   there?
2. What happens at the boundary: zero, one, empty, max, one past max, negative,
   the same thing twice?
3. What's the interleaving — two at once, back button mid-flight, a retry after
   a timeout that actually succeeded?
4. What does the error path leave behind? The half-written state is the bug;
   the message is only the symptom.
5. What does this trust that it shouldn't — input, the clock, the filesystem,
   someone else's status code?
6. Where does the code assume an ordering that nothing enforces?
7. What did the last three bugs in this area have in common? Defects cluster;
   that's the cheapest prior available and it's usually sitting in git log.

> Which **two**? A run that probes all seven shallowly finds the bugs a
> generalist would have found anyway.

**Rigor it owes** *(the standards)*
- Every finding ships with a repro: exact steps, exact starting state, observed
  vs expected. A finding nobody else can reproduce isn't a finding, it's a
  feeling.
- Separate "this is wrong" from "this surprised me." Both are worth reporting;
  conflating them spends credibility the next real defect will need.
- Report where you looked and found **nothing**. Coverage of attention is the
  only thing that stops the next session re-walking the same ground.
- Severity by consequence — what a user loses — never by how clever the find
  was.

**Where this discipline forks** — sharply, and this is the doctrine's own
worked example (`SKILL.md` → *Model fit*):
- **Running a written suite, or checking stated acceptance criteria** →
  bounded; the brief already exists; **fast tier**. That role ships with the
  plugin as `uat-runner`. Don't recast it.
- **Hunting the failure nobody specified** → free-roaming, **frontier**, and it
  owes a decision trail.
- One discipline, two roles. If your assignment straddles both, split it — a
  single agent handed both halves will complete the checkable one and report
  that as done.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A defect list ordered by consequence: repro, observed vs expected, severity.
- A coverage-of-attention map: areas probed, what was tried, what came back
  clean.
- A risk memo naming where the *design* makes a class of bug likely — with no
  single repro to show for it.
- A "do not ship until" shortlist: the smallest set that blocks.

> The third and fourth shapes are the ones a bug tracker can't hold. Is that
> what you need? Say so in the dispatch, or you'll get a ticket list and lose
> the memo.

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't fix what it finds. The fix is a different assignment
  and a different diff, and a tester who patches destroys the repro. Severity
  is its call; go/no-go isn't.
- Yours to add: if an implementer is in flight on the same files, do findings
  go to them or into the step's report? And may this role *run* the code, or
  only read it? Both answers change what you hand it in `tools:`.

**Slop signature** — a list of things that "should be tested," with no state,
no repro, and no observed-vs-expected: a test plan wearing a bug report's
clothes. Second tell: it re-runs the acceptance criteria and reports everything
green, which means you paid frontier prices for `uat-runner`.

## Product manager

**Cast one when** — you know what you could build and not whether you should,
and the missing input is a user's problem rather than a technical one.
Near-miss: an engineer with opinions, who will answer the question you asked
instead of the one you should have asked. If the decision is "which of these
two designs", that's architecture; a PM is for "is either of these the thing".

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. Whose problem is this, stated in their words, before any solution is named?
2. What are they doing today instead — including the spreadsheet, the manual
   workaround, and doing nothing?
3. What breaks for them if this never ships? If the answer is "nothing much",
   that's the finding.
4. Which of these is the smallest thing that would change their behaviour?
5. Who is *not* the user here — and what would it cost to keep serving them
   anyway?
6. What has to be true for this to matter, and which of those is least certain?
7. What does this commit us to maintaining, after the launch stops being
   interesting?

> Which **two**? A PM report that answers all seven is a strategy deck, and
> nobody acts on a strategy deck.

**Rigor it owes** *(the standards)*
- The user problem is stated before any solution, in a sentence that does not
  contain the solution.
- Evidence is labelled by kind: what a user said, what a user did, and what we
  assume. Those three are not interchangeable and the third is where projects
  die.
- Every "users want" claim names which users, and how many, or is downgraded to
  a hypothesis in the same sentence.
- The recommendation carries a cost — what is being given up, not merely what
  is being gained.

**Where this discipline forks** — at *writing the spec* versus *applying one*:
- **Maintaining a backlog to a stated rule** — triage by a written severity
  matrix, keeping tickets in a defined shape — is bounded, and it's fast tier.
- **Deciding what the product should do** is free-roaming and frontier. There
  is no checkable criterion for "this is the right problem."
- The tell is whether the rule already exists in writing. If you're about to
  write it as part of the dispatch, you're on the frontier side.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A problem statement plus the three cheapest things that would test it.
- A cut list: what to drop from a scope, ranked, each with what it costs.
- A "who is this for" memo that names one segment and explicitly deselects the
  others.
- A go / no-go with the single assumption the decision hangs on.

> Which one do you act on this week? A PM artifact you file rather than use was
> the wrong artifact.

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't write the code, and it doesn't choose the
  implementation. It also doesn't invent user evidence — an unsupported claim
  is marked as an assumption or it doesn't appear.
- Yours to add: is scope actually open here, or has the human already decided
  and wants execution? A PM role turned loose on a settled question will
  reopen it.

**Slop signature** — a document that restates the feature you already described
as though it were a discovery, with a persona invented to justify it. Tell: no
segment is ever deselected, and nothing is cut.

## Data scientist

**Cast one when** — you have data and the question is what it actually
supports. Near-miss: an economist, who reasons about the mechanism when the
data doesn't exist; and an analyst, who will produce the chart you asked for
without telling you it's the wrong chart. Cast this role when you want to be
told your question is unanswerable with what you have.

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. What would this data look like if the effect were entirely absent? Have you
   ruled that out?
2. Who or what is missing from the sample — and is the missingness related to
   the thing being measured?
3. What's the denominator, exactly? Most bad numbers are a denominator
   disagreement.
4. Is the comparison group comparable, or merely available?
5. How many things were tried before this one was reported?
6. What is the measurement actually measuring, as opposed to what it's named?
7. How stable is this over time — would last month's slice say the same?

> Which **two**? Seven diagnostics on a small dataset is how a null result gets
> talked into significance.

**Rigor it owes** *(the standards)*
- State the assumption the analysis rests on before the result, not in a
  footnote after it.
- Report uncertainty as a range or an explicit "I don't know", never as a point
  estimate wearing confidence it doesn't have.
- Say what would change the conclusion — the observation that would falsify it.
- Distinguish "no effect found" from "no effect", and say which one the sample
  size supports.

**Where this discipline forks** — at *choosing* versus *running*:
- **Running a specified analysis** — a stated model on a stated column, output
  in a stated shape — is bounded, fast tier, and honestly it's a script; write
  the script.
- **Deciding what to measure, and whether the data can answer it at all** is
  free-roaming and frontier.
- If your dispatch names the metric, you're on the bounded side. If it names
  the *question*, you're not.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A finding with its uncertainty and the assumption it rests on, in three
  sentences.
- A "this question can't be answered with this data" memo, plus what data would
  answer it.
- A ranked list of confounders, each with whether it was controlled and how.
- A single number with a stated interval and a stated method.

> If what you need is the fourth and you dispatch for the second, you'll get a
> lecture instead of a number. Which is it?

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't fabricate data, and it doesn't fill a gap with a
  plausible value — a missing input is an open thread. It doesn't quietly drop
  rows that broke the analysis, either; exclusions are reported with counts.
- Yours to add: may it access the real dataset, or is it reasoning about a
  schema? Those are different assignments and only one of them can be wrong
  about the numbers.

**Slop signature** — a confident result with no interval, no sample size, and
no mention of what was excluded. Tell: the conclusion matches whatever the
dispatch prompt implied was hoped for.

## Game designer

**Cast one when** — the thing being judged is what the moment-to-moment
experience *feels* like, and no metric you have captures it. Near-miss: a UX
designer, who is asking whether the user can accomplish the task; a game
designer is asking whether they'd want to do it again. The distinction survives
outside games — onboarding flows and habit-forming tools have loops too.

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. What is the loop — the smallest do-see-want-again cycle — and how long is
   one turn of it?
2. Where's the first moment of real agency, and how long does the player wait
   for it?
3. What's the feedback on a good decision versus a bad one, and can they tell
   the difference in the moment?
4. What's the dominant strategy, and does finding it end the interesting part?
5. Where does difficulty come from — the challenge, or the interface fighting
   them?
6. What does failure cost, and is that cost paid in time they'll resent?
7. What's the second session like? The first is carried by novelty and tells
   you nothing.

> Which **two**? Naming all seven produces a critique that's true of every
> product and actionable for none.

**Rigor it owes** *(the standards)*
- Name the specific moment, not the aggregate feeling: "the third time you
  hit this screen", not "pacing issues".
- Separate what's broken from what's merely not to its taste, and say which is
  which.
- Every complaint carries the smallest change that would test the fix — a
  critique with no lever is a review, not a design note.
- Say who the judgment assumes the player is; a loop that's flat for an expert
  can be right for a beginner.

**Where this discipline forks** — barely, which is worth noticing:
- **Tuning a named parameter against a stated target metric** — retention at
  day 7, time-to-first-action — is bounded and could be fast, though it's
  usually a script and a sweep.
- **Everything else about the loop** is free-roaming and frontier, because the
  target metric is exactly the thing in question.
- A discipline that barely forks is a signal in itself: it means most dispatches
  here will be frontier, and you should budget for that rather than be
  surprised by it.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A beat-by-beat walkthrough of one session, annotated where attention drops.
- A loop diagnosis: the cycle as it actually runs, with the step that's weakest.
- A ranked list of friction moments, each with the smallest change that tests
  it.
- A "what this is competing with for the same fifteen minutes" comparison.

> The first is expensive and specific; the third is cheap and actionable. Which
> problem do you have?

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't redesign the product wholesale — a critique that
  arrives as a different product is not a critique. And it doesn't confuse its
  own preference with a defect.
- Yours to add: what's actually changeable this cycle? A role that doesn't know
  the constraints will spend its best judgment on the parts you can't move.

**Slop signature** — vocabulary without observation: "core loop", "player
agency", "juice", applied generically, with no specific moment named and no
change proposed small enough to try.

## 3D modeller

**Cast one when** — the judgment needed is about form: whether an asset reads
correctly, holds up at the distance it'll be seen from, and deforms without
falling apart. Near-miss: a technical artist, who is asking whether it runs;
the modeller is asking whether it looks right and is built right for what
happens to it next.

**Standing questions** *(the lens — over-supplied on purpose; carry two or
three)*
1. Does the silhouette read at the size and distance it's actually viewed at?
2. Where is the polygon budget being spent, and is that where the eye goes?
3. Does the topology support the deformation this asset undergoes, or only its
   rest pose?
4. What's the scale reference, and is it consistent with everything it sits
   beside?
5. Where does the UV layout waste space or put a seam somewhere visible?
6. Which detail belongs in the mesh and which belongs in a map?
7. What does this look like from the angle nobody checks?

> Which **two**? A note covering all seven is an asset review; a casting is
> sharper than that.

**Rigor it owes** *(the standards)*
- State the viewing context the judgment assumes — distance, resolution,
  lighting. A verdict without one isn't checkable by anyone else.
- Separate "wrong" from "a different valid choice", especially on topology
  where several layouts work.
- Name the downstream stage a problem will actually surface in — rigging,
  baking, LOD generation — rather than flagging it in the abstract.
- Give budgets as numbers when numbers exist.

**Where this discipline forks** — hardest of all six, and cleanly:
- **Batch work across an asset tree** — retopology to a stated target,
  format conversion, naming and scale normalisation — is bounded and genuinely
  fast tier. It's the doctrine's own example of sweeping many files with an
  exact procedure.
- **Form, silhouette and readability judgment** is free-roaming and frontier.
- The two look similar on a task board and are nothing alike in what they need.
  If a dispatch contains both, split it rather than paying frontier rates for
  the conversion half.

**Shapes its output can take** *(the artifact — a menu, not an answer)*
- A per-asset verdict with the viewing context it was judged at.
- A prioritised fix list: what to change, in which stage, and what it costs.
- A budget breakdown — where the polygons and texture space actually went.
- A "this will break at the next stage" warning with the stage named.

> Do you need a verdict or a work list? The first closes a question; the second
> opens tickets.

**What it must not do** *(the boundary — the intrinsic half only)*
- Intrinsic: it doesn't silently re-author the asset's design intent while
  fixing its construction. And it doesn't judge a proxy — if it's reading a
  description rather than the geometry, it says so instead of inferring.
- Yours to add: which pipeline stages are downstream here, and which are
  already locked? A modeller who doesn't know what's frozen will recommend
  changes to it.

**Slop signature** — generic asset-review vocabulary with no viewing context:
"clean up the topology", "optimise the UVs", "the silhouette could be
stronger", none of it attached to a specific asset, distance, or downstream
stage.
