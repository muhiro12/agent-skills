---
name: apple-ios-dev-flow
description: Implement Apple app and Swift package changes using the owner's development and review workflow.
---

# Apple iOS Dev Flow

Start with the affected code, tests, diagnostics, worktree and repository
contract. Resolve personal guidance and reference checkouts from the current
inventory or explicit paths. Report material gaps.

## Choose Guidance for the Actual Decision

For requested Issue creation, updates, or Project reconciliation in this personal
workflow, use `mh-issue-workflow`. Keep code-grounded plans in
`issue-implementation-planner`.
For implementation or QA already linked to an Issue, also use
`mh-issue-workflow` at actual work start, a confirmed unfinished pause, or
completion with evidence.

- Use current Apple and Swift official guidance, native APIs, and official tools
  as the platform baseline. Verify version-sensitive behavior against the app's
  actual SDK and release toolchain. A newer installed beta is not automatically
  the app's release baseline.
- For UI and processing decisions, first check what the OS already supplies.
  If that leaves a concrete gap, try the standard API with its default behavior,
  then a shared capability already available to the target. Stop at the
  first option that meets the product and compatibility requirements. If a gap
  remains, propose a shared enhancement when other apps have the same need or
  keep the behavior local when it belongs to this product.
- Consult the relevant developer-principle domain when a reusable architectural,
  product, or workflow tradeoff matters. Current user instructions and hard
  repository constraints take precedence over older principles.
- Prefer matching Apple-provided `xcode-integration:` plugin skills from the
  active skill inventory. If no matching guidance is available, use current
  Apple documentation; do not repeatedly reload the same guidance.
- Load only specialists that change the current decision. HIG, Swift correctness,
  and local style remain constraints without requiring a full portfolio audit
  for a small edit. Reuse guidance already read in this task.

| Need | Guidance |
| --- | --- |
| UI composition, navigation, accessibility, resizing and platform fit | `apple-hig-ui-guardian`; matching Xcode SwiftUI guidance |
| Swift API, concurrency, ownership, package boundaries | `swift-code-guardian` |
| Shared business behavior or ordering consumed by multiple surfaces | [Operations and ordering](references/operations-and-ordering.md) |
| Local Swift formatting and naming | `mh-swift-style` |
| Framework adoption, lifecycle, entitlements, unfamiliar data wiring | `apple-sample-code-advisor` when a relevant sample clarifies implementation |
| Preview capture or live screen audit | `xcode-preview-auditor` or `xcode-ui-smoke-auditor` |
| Added or changed user-facing text | Apply the lookup and coverage checks in `string-catalog-maintainer` to the affected targets |
| Schema, release risk, release notes | The corresponding focused skill when that is the requested work |
| App Intents, SwiftUI performance, leaks, browser mirroring | A matching installed specialist with the required runtime capabilities |

Check tool dependencies only for the selected work. Guidance may still be
useful without its execution tools.

Treat an example from another app as a question about this product. Identify
the local need before proposing adoption. Use a reference selected by the user
or applicable guidance read-only, with a matching comparison skill if available.
No sibling checkout is required for ordinary development. Keep an unavailable
comparison explicit and continue independent work.

## Implement and Verify

The session working with the user owns implementation, corrections and final
verification. Before changing an interaction, identify the user action, when
its effect should reach each affected surface and what must survive the
change. Include behavior inherited from updated dependencies.

Review each completed unit, even on an implementation-only request.
For behavior shared across surfaces, a past failure that could recur,
or an explicit independent-review request, delegate the review as follows.
For routine, isolated edits, apply `refine-development-changes` directly.

1. Start a reviewer with a fresh context and a read-only assignment using
   `refine-development-changes`. Give it the exact revision range or a stable
   snapshot of the working diff, the agreed behavior, affected surfaces,
   applicable quality criteria and material constraints. Preserve the user's
   actual requirements. Leave out the planning transcript, the implementer's
   verdict and speculative diagnoses. Keep the candidate stable during review.
   Supply the relevant test results and original runtime observations for that
   candidate. If source review starts earlier, return the missing evidence to
   the reviewer before closing the behavior check.
2. Assess findings against the agreed intent. Fix confirmed in-scope issues in
   the original session and rerun affected checks. If retaining the behavior,
   give the reviewer the deciding evidence. Refer unresolved product choices
   to the user and continue other authorized work.
3. Return the updated candidate and evidence to the same reviewer to recheck
   its findings and inspect the corrective diff for regressions. Repeat for
   actionable issues. Close when the reviewed candidate has no outstanding
   required correction and the applicable checks are complete. Report any
   verification blocker, or a disagreement that requires the user's decision.

If the host cannot provide a fresh reviewer or delegation is disallowed, do
the available local checks and disclose the coverage limit. An explicitly
requested independent check remains open until it can be performed. A
review-only request keeps the entire workflow read-only.

For work intended for publication, include the [pre-commit content review](../git-publication-review/SKILL.md#before-a-public-bound-commit)
before each authorized commit. A later authorized push gets its own outgoing-history review.

Choose the smallest complete change and verify it against the repository contract.
When editing code covered by a documented formatter/autofix, run it before
the final non-destructive checks. Include regression tests added during a fix
in the same repository style checks as the production change.

| Changed boundary | Evidence |
| --- | --- |
| Library/package behavior | Relevant library/package tests and retained repository rules |
| App, widget, watch, extension, or UI adapter | Build the affected surface |
| Public API, persisted schema, wire format, products, adopter wiring | Relevant tests plus an affected consumer/surface build |
| Static presentation | Inspect the affected layout in a Preview or running app |
| Control wiring, navigation, live updates or state retention | Exercise the changed path in the running app using targeted [interaction checks](../xcode-ui-smoke-auditor/SKILL.md#verify-a-live-transition) |
| Runtime wiring for lifecycle, persistence, sync, notifications or entitlements | Exercise the relevant event and inspect the resulting state or logs |

Before repeating a Simulator flow, trace the affected entry points to the code
that decides the outcome. Check that changing that decision would fail a unit or
integration test of the production path. Cover missing behavior there, including
persistence after reopen or edits made while work is pending when relevant.
When adding a write path beside an existing one, check how the existing path
preserves later edits and exercise that behavior through the new entry point.
Then exercise the remaining native interaction on the affected surface, such as
Back followed by reselection or a Shortcut presenting the app. Record what the
interaction established. Follow the repository's test policy; repeated captures
during one redesign do not by themselves justify a new XCUITest suite.

Mixed changes need both relevant test and surface evidence. Do not infer runtime
success from a build, visual acceptance from source, or release approval from a
risk score. Report the action and observed outcome separately from code review.
If a required interaction cannot be checked, identify the missing observation
and keep that check open through handoff or publication review. Report
current-change failures separately from pre-existing failures.

A missing aggregate verify command does not prevent ordinary implementation.
Derive proportionate checks from the real project/package/CI configuration and
state the limits. Use `verify-contract-maintainer` only when verification
setup is requested or necessary to unblock the task; do not add scaffolding as
an unrelated prerequisite. `ci-verify-and-summarize` can summarize an existing
shell or Xcode-native contract without creating another wrapper.

## Xcode Execution

For builds, runs, or runtime verification, read
[the Xcode execution procedure](references/xcode-execution.md). Source-only work
needs no runtime setup. Keep Xcode MCP first; use an official-tool fallback only
for a demonstrated capability gap.

At completion, PR handoff or a pause for later resumption, remove
reproducible build caches created exclusively for this run once their
consumers finish.
Include dedicated DerivedData or package scratch paths outside the worktree.
For mixed directories, remove only the disposable contents. Preserve shared
caches, source changes and any built app, test result or diagnostic needed
for review or resumption. In the private handoff, identify retained paths,
their next use and when the receiving task can release them. If ownership or
continued use is unclear, leave the directory in place.

Report changes, material decisions, completed checks and limits. Apply
`track-developer-principles` to reusable user judgment within host policy,
including read-only and no-record constraints.
