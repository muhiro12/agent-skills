---
name: product-overview-syncer
description: Audit an existing product or architecture overview against code, or update it when requested.
---

# Product Overview Syncer

## Check the existing overview

Start with the requested document or the best matching overview under `docs/`.
Read it before comparing the implementation. Create a missing overview only
when explicitly requested.

Check the relevant claims against current source and configuration, including
services, app surfaces, intents, widgets and capabilities. Identify the evidence
for each discrepancy. Distinguish implemented behavior from plans, design intent
and questions the code cannot settle. Preserve uncertain text.

**For an audit or review alone, report the discrepancies and stop.** Include
source locations and any material uncertainty. A mismatch does not authorize
editing the document.

## Apply requested updates

Change only the passages where the evidence establishes drift. Preserve the
document's language, tone, heading order, unrelated edits and Markdown style.
Add or remove sections only when the existing structure or a confirmed removal
requires it. Do not infer architecture, ownership or future plans from a name
or a missing search result.

Read back the affected passages and check the diff against the evidence.
Report what changed, the supporting code, verification and any unresolved claims.
