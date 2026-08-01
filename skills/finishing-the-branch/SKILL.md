---
name: finishing-the-branch
description: Use when a step-wise project's Phase 4 SIT has passed and the delivery branch needs a disposition — merge, PR, or keep — or when any completed feature branch's integration is undecided.
---

# Finishing the Branch

## Overview
The work is built and the SIT is green — what happens to the branch is the
one decision left, and it is the human's. This skill runs: verify the suite
→ detect the environment → confirm the base → present the menu → execute →
clean up. Integration is never inferred from enthusiasm.

## 1. Verify the suite — on this tree, now
Run the project's full suite (the general conductor's test gate — `pytest`,
`npm test`, whatever `pipeline.md` names). **Failures stop everything**: the
menu comes after a green suite, and a green run earlier in the session only
proves the tree it ran on.

## 2. Detect the environment
```bash
GIT_DIR=$(cd "$(git rev-parse --git-dir)" 2>/dev/null && pwd -P)
GIT_COMMON=$(cd "$(git rev-parse --git-common-dir)" 2>/dev/null && pwd -P)
WORKTREE_PATH=$(git rev-parse --show-toplevel)   # capture before any cd
```
`GIT_DIR == GIT_COMMON` → normal repo, full menu, nothing to clean up.
Different + named branch → full menu, provenance-based cleanup (step 6).
Different + detached HEAD → reduced menu (no local merge), workspace is
externally managed — leave it in place.

## 3. Confirm the base branch
The base is whatever this work forked from — the plan, the conversation, or
the branch's upstream usually names it. Not already known? Ask: "This branch
split from `<best guess>` — correct?" Merging into the wrong base is
expensive to undo.

## 4. Present the menu — protection-aware
**Read `pipeline.md` first.** If branch protection is active
(`pipeline-architect` Stage D), a local merge to the protected branch cannot
be pushed — drop option 1 and say why, instead of failing the push later.

Unprotected base, normal repo or named-branch worktree — exactly these:
```
Implementation complete. What would you like to do?

1. Merge back to <base-branch> locally
2. Push and create a Pull Request
3. Keep the branch as-is (I'll handle it later)
```
Protected base: options 2 and 3, with one line naming the protection.
Detached HEAD: push-as-new-branch + PR, or keep as-is.

Present the menu exactly as written and **wait**. Discarding the work is
not on it — that path exists only when the human asks for it in so many
words (below).

## 5. Execute
- **Merge locally:** from the main repo root — checkout base, pull, merge,
  **re-run the suite on the merged result**. A failing merged result stops
  everything; nothing was pushed, so it's recoverable — branch and worktree
  stay put while you investigate. Green → cleanup (step 6), then
  `git branch -d <feature-branch>`.
- **Push + PR:** `git push -u origin <branch>`, open the PR against the
  base with the forge's tooling (`gh pr create` here), following the repo's
  conventions; report the URL. **Keep the worktree** — PR feedback gets
  fixed there.
- **Keep as-is:** report branch and worktree location. Done.
- **Either way, log it:** the integration choice is a decision — fold it
  into `decisions.json` (`by: "human"`). Release and deploy stay behind the
  human's tag (`pipeline-architect`): finishing the branch never publishes
  a version.

**If the human asks to discard the work:** confirm first, listing exactly
what deletion covers (branch, commits, worktree path), and require the
literal typed word `discard`. "Yeah, get rid of it" does not count. Only
then: cleanup, `git branch -D`.

## 6. Cleanup — provenance-based
Runs for local merges and confirmed discards only; PR and keep-as-is
preserve the worktree. From outside the worktree, using the step-2 values:
a worktree under `.worktrees/` or `worktrees/` is ours —
`git worktree remove "$WORKTREE_PATH" && git worktree prune`. Anything else
belongs to the host environment: leave it, or use the platform's
workspace-exit tool if one exists.

## Common rationalizations

| Excuse | Reality |
|---|---|
| "Tests passed earlier this session" | Run the suite on the tree you are about to integrate. |
| "They obviously want it merged" | Integration is the human's decision. Present the menu and wait. |
| "They seem done — I'll offer to discard" | The menu is complete as written. Discard only when asked in so many words. |
| "'Yeah, get rid of it' counts as confirmation" | Only the typed word `discard` authorizes deletion. |
| "The PR is up, the worktree is clutter" | PR feedback gets fixed in that worktree. It stays until the work lands. |
| "That other worktree looks stale too" | Only `.worktrees/`/`worktrees/` are ours. Everything else is the host's. |
| "The merged-result failure is probably flaky" | A failing merged result stops everything while you investigate. |
| "The base is obviously main" | Confirm the fork point. Wrong-base merges are expensive to undo. |
| "Push rejected — force-push will fix it" | The remote moved. Investigate; force-push only on explicit request. |
| "SIT passed, so merge and tag the release" | The tag is the human's hand on the release lever — never yours. |
