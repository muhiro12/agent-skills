# Outgoing History and Push

## Establish the Publication Boundary

- Resolve the repository, worktree/index state, intended source revision and
  destination repository/ref. Inspect push URLs and applicable refspecs; do not
  assume `origin`, the fetch URL, or the upstream is the push destination.
  Account for multiple destinations or refs when they are actually in scope.
- Determine destination visibility from current host metadata or a verified
  repository settings surface when available. Record the source and observation
  time. A remote URL, successful authentication, local visibility cache, or
  failed unauthenticated request does not establish public/private status.
  Distinguish public, private, internal/restricted, and unknown.
- Honor intended future publication even if the destination is currently
  private. If visibility cannot be established, continue content inspection
  under an explicitly stated public-exposure assumption, but leave destination
  confirmation unresolved. Ask only when target ambiguity prevents selecting
  the relevant history or giving the requested conclusion.
- Compare against freshly observed destination refs using available read-only
  host/Git access. Local remote-tracking refs may be stale. Record immutable
  source and destination object IDs and the reviewed commit set. A branch diff
  alone is not the full set of content introduced by a push.
- Inspect every newly reachable commit, including merged side histories, and
  its relevant tree content. For a new destination or a change from private to
  public, review the full reachable history in scope; do not substitute a
  recent release range. Identify additional refs, LFS objects, submodules, or
  host artifacts whose disclosure is outside the inspected Git content.
  A visibility change can expose existing issues, releases, and other host
  content too; Git review alone cannot clear that operation.
- Keep uncommitted and untracked proposed additions separate from committed
  outgoing history. They are not sent by pushing existing commits. Ignored
  private directories are not a reason to inspect unrelated local data.

## Mechanical Tools

Use [the publication tools reference](publication-tools.md) for
portable rg/Betterleaks setup, supported versions and the passive scanner helper.
Run the relevant preflight before claiming that search or mechanical scanning
was available. Missing/unsupported tools or execution errors leave evidence
incomplete; do not silently substitute a different scanner or a regex search.
The helper records the exact immutable outgoing commit set and scans added text
in patches, including merge changes. It supplies limited evidence for the
contextual review below, not a full-tree audit or an application QA receipt.
Do not enable live credential validation or install a hook through this workflow.

Apply the [exposure criteria](../SKILL.md#inspect-what-will-be-exposed) to the
full outgoing range. Stop after the audit for a review-only request.

## Push After the Gate Passes

For each outgoing change, match the checks required by the task and repository
to the candidate being pushed. Include earlier commits outside the latest fix.
Where a behavior check is required, confirm that the evidence covers the
action and its outcome. A clean content audit, successful build or source
review alone leaves that check open. Reuse results unaffected by later edits.

Push when the intended destination/ref and audience are established, the outgoing
content has been inspected, no publication blocker remains, and required
checks have passed or have an explicitly accepted exception. No
findings is not the same as no audit: unresolved visibility, incomplete relevant
history, or uninspected outgoing artifacts leave the gate incomplete. Finish
available checks and ask only for a material missing decision or permission.
If the destination already contains the intended commits, report up to date.

Before pushing, recheck the source object ID and destination ref. If either
changed, reassess the affected range; never publish unreviewed replacement
commits. Use an explicit reviewed source object ID and destination refspec,
limited to the selected destination. Avoid defaults that push other branches,
follow tags, mirror refs, or recursively push submodules. Account for LFS content
and existing hook side effects before invoking the command; do not bypass hooks.

Use a normal fast-forward push (or create the intended new ref). A rejection is
not permission to force, merge, rebase, or rewrite history. If such work is needed,
explain the concrete conflict and proceed only within existing authorization.
Do not stage or commit unrelated working-tree content just to enable a push.

After the command, read the destination ref back and confirm it points to the
reviewed source object ID. If the response is ambiguous, inspect remote state
before retrying. If multiple explicitly selected refs/destinations are involved,
report success and failure separately; do not claim an atomic operation across
destinations or roll back completed writes automatically. A later remote change
must be reported instead of being overwritten to reproduce the expected state.

## Report and Handle Blockers

Lead with pushed and verified, already up to date, blocked, or review-only.
Include the destination/ref, visibility evidence, reviewed and published object
IDs, checks performed, remaining findings, and relevant exclusions. Keep pending
uncommitted additions separate. A successful command without remote read-back
is not verified completion. A clean scanner result is not a safety guarantee.

If a blocker remains, do not push. Cite safe commit/path references and the
necessary correction without echoing sensitive values. When fixes are also
requested, perform authorized ordinary edits and re-review. If sensitive material
remains in history, explain why a new deletion commit is insufficient. Establish
which refs are already shared before any separately authorized history rewrite.
Recommend credential revocation/rotation separately when exposure may already
have occurred. Push authorization does not authorize destructive rewrites,
force pushes, ref deletion, visibility changes, or credential operations.
