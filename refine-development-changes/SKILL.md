---
name: refine-development-changes
description: Review and improve selected commits or working changes against intended behavior and repository rules. Honor review-only scope.
---

# Refine Development Changes

Bring the selected work to a correct, verified state under the current development
contracts. This workflow owns inspection, active correction, and completion;
platform specialists supply the implementation and verification methods.

When called by another workflow, inherit its agreed outcome, scope,
authorization, input revisions, and valid evidence. Reuse its existing brief or
task record. The calling workflow retains responsibility for dispatch, session
management, and correction routing.

On an independent review assignment, inspect the supplied candidate directly
and keep it read-only. Apply the relevant criteria to real entry points.
Return findings with the observed or expected consequence and supporting
evidence. Include checked behavior worth retaining and material gaps. Send
findings to the caller for correction. On recheck, compare the revised
candidate with the one reviewed, resolve or retain each finding from the
evidence, and inspect the correction for new issues within scope.

## Resolve the Requested Outcome

A refinement or finish request includes necessary fixes, cleanup, refactoring,
and reimplementation within the agreed product intent. Explicit invocation
without a read-only constraint requests this full workflow. Continue from
findings into implementation and verification without another approval for
already-authorized work. A request limited to review or findings stays read-only;
automatic skill selection alone does not expand the user's authority.

Keep commit, history-rewrite, publication, and release authority tied to the
actual request and governing contracts. Discussion of this skill does not
authorize changes. Ask only for a material missing decision, permission, or scope
boundary; continue independent work while resolving it.

## Establish the Actual Input

Resolve the repository, checkout, branch, and exact selected base/head commits,
including whether the named boundary commit is included. Inventory staged and
unstaged changes and relevant untracked deliverables separately from history.
Preserve unrelated work. Identify the intended behavior from the request,
accepted issue or design, and current code rather than guessing from the author.

Inspect each selected commit's full patch and message as well as the combined
result; a later deletion does not remove earlier content from history. Review
author/committer metadata and semantic commit boundaries against the applicable
policy. For uncommitted work, assess useful commit units without inventing prior
commits. Confirm write ownership before modifying a checkout another writer may
be using. Keep a compact record of the input and existing evidence. For a long
task, track the selected changes, applicable rules, review results, corrections,
verification, and unverified work with its reason. Reuse a private scratch note
or the caller's task record as useful; no fixed template or new handoff scaffold
is required.

## Judge Against Applicable Sources

Read the applicable global and local instructions and the task-relevant owning
documents. When repository AGENTS.md is absent, start at its README and durable
contracts; absence alone is not drift. Consult principle records and specialist
skills selected by the request or those contracts. A general workflow does not
choose an owner's private profile or recursively load every installed skill.

Evaluate behavior and failure paths, architecture and ownership, native platform
guidance, source style, naming, useful documentation, verification, and public
artifact hygiene in proportion to the change. For a product change, ask what
would happen if the next release reversed it. Identify what survives the
update and who relies on it. For records, settings, shared files or links,
trace the stored or published representation from writer to reader. For
external identifiers and public APIs, check installed clients or saved
workflows that depend on their identity, inputs, results, or effects.

For a new commitment, check that the product needs it and the representation
preserves what the user actually knows. For an existing commitment, follow an
older value or caller through the changed path and verify its meaning and
effects. A date entered as a year, for example, must retain that precision
where the product promises it, however the screen formats it. If the intended
promise is genuinely undecided and changes the design, take that choice to
the owner. Reversible presentation preferences can be refined through everyday
use once the affected task works.

Tie a finding to the concrete behavior or rule, code/commit location, practical
impact, and governing source. Distinguish required rules, preferences,
intentional divergence, and uncertainty. Evaluate the result's current
compliance; missing historical tool or skill-read evidence is unverified
process, not proof of misconduct. Keep private records out of public artifacts.

Judge earlier work against the behavior agreed at the time. A later request
may change that behavior. When an existing choice meets the requirement,
identify what a proposed change would improve or put at risk before reopening
it. For public guidance, keep the decision a reader can apply. Include project
names or history only when the reader needs them to use the guidance.

## Make the Necessary Improvements

In a refinement request, actively correct confirmed problems and evidence-backed
maintenance drift. Choose the smallest complete solution, which may still
replace an unsuitable implementation. Do not limit authorized work to cosmetic
or low-risk edits, or return only recommendations because the fix is substantial.
Preserve the product outcome and established contracts; do not impose a personal
style where the governing sources allow several valid approaches.

Use implementation guidance selected by the request or repository contract.
During a correction, keep the current review scope and reuse the caller's
platform guidance and evidence. This skill itself
requires no particular provider, second agent, or external implementation session.
Resolve routine implementation choices independently. A materially unsettled
product decision, destructive operation, or change beyond the authorized scope
needs resolution before dependent work; difficulty alone is not such a boundary.

Keep corrections in meaningful functional units and commit them as authorized,
following the repository's branch and message conventions. Before committing
public-bound corrections, apply the [pre-commit content review](../git-publication-review/SKILL.md#before-a-public-bound-commit)
when available. Reuse the caller's review of the same candidate. Prefer follow-up
commits over rewriting existing history. Before an authorized rewrite, verify
publication and other-writer status against current upstream evidence, retain a
recovery reference and original attribution, and protect unrelated work. An
"unpushed" label or stale tracking ref does not establish private history.

## Verify the Selected Changes and the Corrections

Choose evidence for the important original changes as well as the new fixes.
Relate the changed behavior and failure paths to checks that actually exercise
them. Repair missing behavior coverage where it is needed; do not add tests
that only mirror implementation or impose exhaustive UI testing on a small edit.

For a changed interaction, ask whether all supplied checks could still pass
if the control changed alone, the effect arrived late or existing work reset.
Inspect the actual before and after evidence for the candidate, including the
affected content and the outcome of the next relevant action. A correct label
can coexist with a wrong result. Separate static findings from verified
behavior. If required evidence is missing, obtain it within scope or return
the specific open check to the caller. On re-review, compare the corrected
path with the original failure and check what should have stayed unchanged.

When the user gives examples of past failures, use each relevant example to
identify the same failure mode in the current scope. Inspect a real entry
point or changed implementation where it could recur.

When a defect violates a shared rule, trace the other in-scope paths that can
violate it independently. Test the observable consequence on those paths. For
an edit that stays open across another write, check both the intended field
and unrelated newer data after saving. Stop expanding the review when the
remaining paths share the verified decision or fall outside the agreed scope.

Before expensive checks, confirm that required tools and runtimes are available,
identify a usable verification route, and assess whether existing evidence is
reusable for the current inputs and environment. Distinguish environment
failures from failures in the changed behavior. Use the relevant specialists
for platform-specific preflight and fallback procedures.

Follow the real repository contract and relevant platform guidance. Separate
logic tests, affected consumer/surface builds, repository rules, runtime/UI
observations, and production or release evidence. Use the actual supported
toolchain and relevant runtime versions. A large passing test total does not
establish coverage of every changed behavior, and a build does not prove visible
or lifecycle behavior. `ci-verify-and-summarize`, when available, can execute and
retain the existing checks without introducing another verification wrapper.

After a correction, reassess the resulting diff and repeat checks invalidated
by the change. Reuse credible evidence for matching inputs and environment.
Separate introduced failures from existing failures; do not hide either through
test exclusions, warning suppression, or weaker assertions. Record important
changes that remain untested and the reason instead of implying full coverage.
If the same correction recurs, distinguish a missed existing check from an
ambiguous implementation rule or a problem observable only in the assembled
product. This identifies where prevention belongs when workflow maintenance
is in scope.

## Finish the Requested Work

Reconcile findings, corrections, and verification against the final revision.
Report the selected range and dirty-diff scope, meaningful improvements, actual
checks and their coverage limits, and unresolved work. Close only when required
in-scope work is complete or a remaining boundary is explicitly reported.

For each user-supplied example, report what happened in the reviewed scope.
If it recurred, say whether it was fixed or remains open. If a new
implementation avoided it, show how. If existing behavior already met the
criterion, say what you checked and kept. Cite the deciding code path, test
or observation, and identify any example you could not check and why.

When publication is requested, use `git-publication-review` if available for the
final outgoing history, destination, push, and remote read-back. Keep that range
distinct from the development-review range and reassess after any new commit.
Review acceptance and local fixes alone do not authorize push, merge, or release.
