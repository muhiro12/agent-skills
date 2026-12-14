---
name: swift-code-guardian
description: Review or improve Swift API design, concurrency, ownership, types and package boundaries.
---

# Swift Code Guardian

Use official Swift documentation and API Design Guidelines as the platform baseline for
Swift APIs, concurrency, ownership, type modeling, and package boundaries.
Check whether the target toolchain still needs an existing workaround. A common
pattern alone does not establish a language rule. Preserve compatibility and
explain intentional departures from recommendations in terms of product needs.

## Scope the Guidance

Start with affected files, call sites, tests, diagnostics, and available runtime
or visual evidence. Read the relevant portions of
[references/rubric.md](references/rubric.md); a focused change does not require
reviewing every rubric category. For an explicit broad audit, use the full rubric.

Prefer matching `xcode-integration:` guidance from the active skill inventory.
Reuse guidance already read for the task.
Use [references/source-map.md](references/source-map.md) to find official pages
when a specific rule or version-sensitive behavior needs verification. Do not
invent rules, rely on outdated samples, or repeatedly fetch the same source.

## Apply and Review

Design APIs at their call sites, keep public surfaces deliberate, and preserve
source compatibility unless changing it is part of the task. Respect actor
isolation, Sendable boundaries, task lifetime/cancellation, and mutable-state
ownership. Address diagnostics without hiding unsafe behavior behind unchecked
annotations. Check the actual toolchain before adopting version-specific idioms.

Prefer standard library constructs and clear types over unnecessary helper
layers. Documentation should clarify behavior, preconditions, errors, or
concurrency, not restate the declaration. Apply the target repository's source
style and explicit task constraints, subject to language correctness. Do not
select an owner-specific style profile from this general Swift workflow.

Distinguish confirmed bugs, official-guidance conflicts, local style choices,
and uncertainty. Tie findings to concrete files, diagnostics, or inspected UI.
Do not manufacture findings from a checklist or widen a local fix into an
unrequested redesign or architecture migration.

For an audit-only request, report findings without changing code. For creation or
fixes, complete the authorized change, update affected call sites and meaningful
behavioral checks, and use the repository's verification contract. Separate
static, build/test, and runtime/visual evidence. A passing compiler alone does not
prove every quality claim, and missing runtime evidence is not itself a code bug.

## Report

Lead with important findings or the implemented result. Give the evidence,
completed checks, and material limitations; skip empty report sections. Cite the
relevant official URL when a specific official rule decides the finding.
