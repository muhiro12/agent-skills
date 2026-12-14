---
name: git-publication-review
description: Review public-bound commit content, audit outgoing Git history, and verify authorized pushes.
---

# Git Publication Review

Choose the scope from the current request and repository contract.

- For a local commit, use the pre-commit review below. No remote operation is needed.
- For a readiness check, review-only request or dry run, audit the requested
  scope and report findings without publishing.
- For an authorized push, audit and push when the checks pass. Reuse existing
  authorization for the agreed destination. Automatic selection of this skill
  grants no permission to publish.

For outgoing history or publication, read [Outgoing History and Push](references/push.md).
This workflow does not install hooks or change Git settings.

## Before a public-bound commit

During development in a public or intended-public repository, inspect the
candidate files and proposed message while they can still be corrected.
Immediately before committing, compare the index (`git diff --cached` for an
ordinary staged commit) with the reviewed content, including additions,
binaries, fixtures and generated output. For a path-limited commit, inspect
the paths and content that command will record. Apply the
[exposure criteria](#inspect-what-will-be-exposed) to the candidate. Resolve
unintended disclosure and recheck changed content before the authorized commit.
This local review neither requires a remote update nor authorizes one.
At push time, independently check the actual destination and newly reachable
history, including intermediate commits.

## Inspect What Will Be Exposed

Review the final content and intermediate history; a later deletion does not
remove a secret or private file from an earlier outgoing commit. Use the [tool preflight](references/publication-tools.md) for search or scanning.
Use bounded inventories and available scanners as aids, then inspect relevant context.
Do not execute repository code merely to scan it or send material to an external
scanner without authorization.

Check for credentials and authentication material, private personal/customer
information, internal endpoints and documents, machine-specific paths or
configuration, real identifiers in examples, generated reports/logs/media,
and unexpected large or binary artifacts. Inspect commit messages, author and
committer metadata, and annotated tag messages where in scope. An email address
or identifier is not automatically a leak: distinguish intended public identity
and documented public examples from unintended disclosure. Never change identity
or invent a universal naming, language, or commit-format policy.

Consider whether third-party source or assets have an evident publication
restriction or missing attribution; report concrete uncertainty instead of
claiming a legal clearance. Flag uninspected binary/LFS content and truncated
history as coverage gaps, not clean results. Avoid echoing sensitive values in
commands, logs, or reports; cite the commit and path with a redacted explanation.

Keep exposure findings separate from code correctness, verification, and release
readiness. Reuse trustworthy verification for the same revision and relevant
repository requirements. Run appropriate checks if the requested readiness
assessment needs them, including required repository pre-push checks. Missing
build evidence does not by itself prove a leak, but an unmet required check
prevents declaring the push gate passed.
Other skills can provide evidence when available, but are not prerequisites.
