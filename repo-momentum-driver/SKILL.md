---
name: repo-momentum-driver
description: Select the next repository task when the user delegates that choice. Exclude ordinary continuation of agreed work.
---

# Repo Momentum Driver

Use this when asked to choose what to work on next from repository evidence.
A request to continue an existing task keeps its original objective and stopping
point. If that work is complete, report completion. A request for options or a
priority assessment stays read-only. Selecting a task and implementing it are
separate decisions that the user may delegate together.

## Choose within the request

Start with the current repository's README, applicable instructions, worktree,
recent commits and relevant plans. Use [the optional inventory](scripts/collect_repo_signals.sh)
with the repository path for recent changes and possible check entrypoints.
Inspect current CI evidence separately when the contract calls for it.
Apply [signal priority](references/signal-priority.md)
to competing candidates. Check that an apparent issue is still present, matters
to users and can be verified. Commit proximity and TODOs alone confer no authority.

Prefer an unfinished agreed objective. Otherwise, when delegated, select one
bounded task with concrete evidence. Avoid unrelated cleanup, new product
policy, dependency migrations and cross-repository changes. If there is no
justified candidate, explain the gap. Do not manufacture work.

## Finish within scope

For authorized implementation, preserve unrelated changes, follow the actual
repository verification contract and use available native checks for uncovered
behavior. Complete the agreed scope, including multiple items when requested.
Do not restart task selection after finishing unless the user delegated further
selection. Report the choice, evidence, outcome, checks and material gaps.
