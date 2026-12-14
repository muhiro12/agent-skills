---
name: repo-agent-contract-maintainer
description: Decide where repository instructions belong or audit and maintain README and optional AGENTS.md guidance.
---

# Repo Agent Contract Maintainer

Start with the task, README, applicable instructions and linked durable docs.
Check the relevant manifests, scripts and CI configuration. Audit requests are
read-only. For requested edits, preserve useful instructions in the smallest
place a contributor can find them from a fresh clone.

## Choose where the information belongs

| Information | Owner |
| --- | --- |
| Project entrypoints, commands, verification, language and style requirements | README or linked repository docs |
| Architectural boundaries and decisions | Existing design docs or ADRs |
| Agent-specific entrypoints or missing local constraints | Optional repository `AGENTS.md` within the authorized scope |
| Machine-specific routing, preferences and private judgment | User configuration or private principles |
| Reusable procedures, specialist advice and tool use | Skills or the runtime integration |
| Temporary plans and open work | Issues or working notes |

An absent repository `AGENTS.md` is valid. Do not create one just to repeat
the README. Keep existing actionable rules available even if they also exist
globally. Link to the maintained source for details. Avoid copying personal
history, private paths or machine-specific instructions into a public project.

For a cross-repository routing request, inspect the applicable user instructions
(`$CODEX_HOME/AGENTS.md` or `~/.codex/AGENTS.md` for Codex) within scope.
Use supplied constraints without searching private archives. Match the role of
the target app, package or utility. Preserve intentional differences.

## Verify the result

Trace the relevant instructions from a fresh clone. Verify links, commands,
working directories and required inputs against the actual project. Flag
instructions that rely on a private checkout, undocumented step or stale command.

For Apple projects, distinguish native build, test and runtime evidence from
retained script checks such as lint and static repository rules. Verify the
documented project or workspace, schemes and destination families. Keep volatile
action names and selection handling in runtime guidance. If changing selection,
record it first, restore scheme, test plan and destination in order, and avoid
overwriting another user's later selection. Report restoration failures.

For changes to verification behavior, follow the project's checks and use
`verify-contract-maintainer` if available. Do not add scaffolding just to
document an existing workflow. Check touched diffs with `git diff --check`.
Report the placement decision, changes, checks and remaining gaps, including
any changed user files outside version control.
