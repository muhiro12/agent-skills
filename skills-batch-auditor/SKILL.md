---
name: skills-batch-auditor
description: Audit or maintain custom skills for drift, duplication, usability and fit with current tools.
---

# Skills Batch Auditor

Review skills for the work the user actually does. Prefer specific reusable
knowledge, reliable helpers, and important boundaries over generic prompting,
fixed report ceremonies, and instructions already supplied by Codex. Keep
explanations concise.

## Scope and Authorization

Choose the audit mode from the request:

- `maintenance`: apply small, deterministic consistency fixes that preserve the
  skill's responsibility and public interface.
- `refresh`: evaluate roles, invocation, current tool fit, and portfolio changes.
  Propose changes by default. If the user already asks you to decide and implement
  the review, that authorizes in-scope edits; use `skill-creator` to apply the
  selected design and verify it. Do not ask the user to approve the same scope
  again. The bundled script's refresh mode itself remains read-only.

Honor clean-worktree gates in the current task or automation. Do not infer that
an old automation's gate applies to a separate interactive review. Inventory and
preserve existing tracked and untracked changes; do not stash, commit, or discard
work merely to pass a gate. A request for proposals alone remains read-only.

Read the repository README, applicable instructions when present, and selected skills' full `SKILL.md` before
judging or editing them. Use user-specific constraints supplied by the request or
applicable contracts when they affect portfolio decisions. Current instructions
override older preferences.

## Ownership

Separate maintained custom skills from other installed material:

- Tracked top-level skills are repository-owned custom definitions.
- Untracked custom drafts may be reviewed when the task includes them; identify
  them separately and preserve pre-existing work.
- Git-ignored runtime/workspace skills and `.system` are outside normal custom
  maintenance. Report ownership without rewriting provider-managed content.
- Installed plugins are owned by the runtime and are outside this skill audit.
- Exclude this auditor from its own script targets unless explicitly selected.

Do not scan private `records/`, `archives/`, sample caches, or generated build
history as part of definition review. Usage evidence can come from bounded
recent task summaries and selected skill-read/tool events. Distinguish an
available skill, an actual read, and a successfully completed workflow. A few
recent tasks are not a complete usage census; absence alone does not justify
retirement.

## Static Baseline

Run the bundled script from this skill directory:

```bash
python3 scripts/audit_skills_batch.py \
  --repo-root /path/to/repository \
  --skills-root /path/to/skills \
  --scope custom --mode refresh --format json
```

Use `--skill NAME` for a selected subset, `--format markdown` for a human-readable
baseline, and `--mode maintenance` only for deterministic automatic corrections.
Inspect the script's selected repository entrypoint before trusting CI findings.
Without AGENTS, the baseline reads README as context but does not derive a command
from its code blocks or promote conventional script names to a verification gate.
Review its native/shell contract directly; missing AGENTS is not drift.

Compare description and instruction character counts with the previous revision
or audit when assessing growth. They measure text, not runtime tokens. Check
whether a new rule supersedes old advice, belongs in an existing check, or
applies to just one mode. Keep the decision in one place. Verify scan scope
before acting on a heuristic warning about repository traversal.

The baseline analyzes definitions and lists conventional test paths. It does
not execute those tests, arbitrary skill scripts, or runtime capability probes.
`static-aligned` means only its static checks passed; runtime fit and execution
remain unverified. Heuristic scores and recommendations need human/agent judgment.
Do not add boilerplate merely to silence a keyword-based finding. Output-language
preferences belong to the active conversation unless the deliverable requires a
specific language; their omission is not definition drift.

## Dependency Direction and Reuse

Classify intended roles before proposing generalization. A personal profile or
orchestrator may depend on general specialists; a general specialist must not
select a particular owner's profile, archives, reference apps, or orchestration.
Receive applicable constraints from the current request and repository contract.
Keep tool/platform prerequisites distinct from owner-specific policy.

If removing personal policy would remove the skill's intended behavior, identify
it as a portable personal workflow rather than labeling it general. Preserve
that role and resolve machine-dependent paths from explicit inputs or discovery.
For a general specialist, check whether its own directory supplies the required
instructions and helpers. Try the ordinary path without sibling skills or
private checkouts. Keep optional advice optional. For an orchestrator, identify
required collaborators and what remains possible when one is missing.
Do not create duplicate general/personal editions without a concrete consumer.

Review supporting references and UI prompts as well as entrypoints. Remove
unnecessary personal application histories from general guidance; retain useful
technical methods with appropriate evidence, never anonymize an unsupported
personal observation into a framework fact. Keep user-response language in the
active host/user configuration, preserving genuine locale-specific artifacts.

## Review What Changes Decisions

Compare each relevant skill against:

- Its distinct purpose and whether the description selects the right requests.
- Actual recent use, costly repetition, stalls, and recurring missing knowledge.
- Current official capabilities and installed specialist tools/skills. Resolve
  volatile action names from the active inventory, not remembered namespaces.
- Instructions that unnecessarily halt authorized work, force new scaffolding,
  repeat global rules, or demand unrelated audits.
- Detail that belongs in a reference loaded only for a particular mode.
- Scripts and data invariants whose reliability justifies precise procedures.

Do not merge skills solely because they share words such as verify, CI, HIG, or
repository. A live UI audit, Preview capture, static risk scan, and distribution
check prove different things. The helper derives merge vocabulary from the name,
first description sentence, and explicit purpose/trigger sections, excluding
general procedure and reporting text. Its suggestions still require checking the actual guarantees
and callers. Keep useful boundaries; remove duplicated
routing. Do not build cross-agent compatibility layers without a concrete current
consumer. Portable English definitions and Git history can remain useful alone.

Create a new skill only for a repeated workflow with non-obvious knowledge or a
useful deterministic helper that existing capabilities do not cover. Retire a
skill only after checking callers, unique resources, invocation policy, and data
ownership. Never delete its ignored user data as part of definition retirement.

## Decisions and Verification

For a model or tool update, sample a workflow whose failure would matter.
Use matched requests on fresh copies of a disposable fixture, changing only
the decision under test. For example, ask for an audit, then separately for
a correction. Define the expected outcome first. Preserve unrelated edits
and use synthetic data with no live publication target.

Check actual diffs, commits or tool results. Record the model, skill revision,
and limits of the test. Explicit invocation tests execution, not automatic
selection. Compare one change at a time before attributing improvements.
Keep these checks separate from routine static maintenance.

When editing, preserve names and CLI compatibility unless the chosen change
requires otherwise. Keep `SKILL.md`, `agents/openai.yaml`, referenced resources,
callers, and README inventory consistent. Do not reset unrelated policy or tool
dependencies when editing UI metadata.

Re-run static checks after edits and run the repository's documented verification
command. Test changed scripts against meaningful behavior. For a substantial
instruction change, use a realistic independent forward test when available and
authorized, following `skill-creator`; do not test wording alone.

Report recommendations with reasons, changes, retained roles, evidence gaps
and when to revisit deferred options. Put detailed inventory in a reviewable
local artifact when it would overwhelm the answer.
