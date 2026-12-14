---
name: repo-consistency-refiner
description: Compare related files, workflows and documentation within one repository for unintended drift.
---

# Repo Consistency Refiner

Audit the requested scope in one repository. Report findings by default.
An explicit request for fixes permits small, low-risk changes inside that scope.
Leave sibling repositories, external worktrees and dependencies untouched.

Read applicable instructions, the README and relevant contracts. Use a shallow
inventory and targeted searches to find comparable paths. Respect ignore rules
and exclude generated, vendored, cached, private and runtime-owned trees. Do not
walk `.build`. If a current contract uses `.build/ci/runs/<RUN_ID>`, inspect
only the newest relevant run when needed.

Choose the relevant [consistency lenses](references/consistency-lenses.md).
Compare equivalent cases, such as two consumers of one API, a documented
command and its CI invocation, or a feature and its tests. Establish which
behavior the code or contract supports before recommending alignment. Explain
intentional differences and distinguish personal suggestions from requirements.

Lead with confirmed problems and their effect. Cite both sides by path, separate
uncertainty and prioritize by maintenance benefit and risk. Use structural,
architectural, workflow or documentation categories only when helpful.

For requested fixes, verify the affected behavior, callers or links and check
the diff. Flag broad moves, module splits and public API changes separately.
Distinguish completed work from recommendations.
