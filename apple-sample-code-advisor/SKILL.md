---
name: apple-sample-code-advisor
description: Find and inspect official Apple sample projects for unfamiliar framework or lifecycle integration.
---

# Apple Sample Code Advisor

Consult an official sample when it can resolve a specific question about app
structure, framework adoption, target layout, entitlements, lifecycle or data
flow. Skip sample discovery for routine work with a clear API contract.

## Select evidence

Use relevant Apple-provided Xcode guidance when available. Check the applicable
HIG, Swift language guidance and framework contracts before adopting a sample
pattern. A sample shows how the pieces fit in one app. Product requirements,
the supported SDK and repository constraints determine what fits the target.

Use [the source map](references/source-map.md) to find current samples and
evaluate cached versions. Start with Apple Developer Documentation and the
Sample Code Library. Match the framework, platform and SDK before considering
a preferred sample. A sibling repository is an optional read-only comparison.

## Inspect a project

From the loaded skill directory, run `python3 scripts/sample_cache.py list`
and `inspect <slug>` for a relevant cached sample. Check the official source
when the cached version may be stale. If unchanged, record the completed
check with `mark-checked <slug>`.

Read [cache operations](references/cache-operations.md) before any cache
mutation, including a freshness update. Fetch only when requested or when
actual source would materially clarify the decision. For a large download,
stale source download or replacement, obtain approval unless the user already
requested that operation. Keep samples out of the product repository.

Inspect relevant entry points, manifests, targets, entitlements, models and
tests. Skip unrelated files, generated trees, dependencies and build output.
Read [the rubric](references/rubric.md) before applying the pattern. Identify
the responsibility or lifecycle decision it demonstrates. Keep demo fixtures,
placeholder data and simplified error handling out of production. Avoid
wholesale copying.

## Apply and report

Explain what fits directly, what needs adapting and why. For UI and Swift
decisions, use `apple-hig-ui-guardian` and `swift-code-guardian` when available
or consult the applicable official sources directly. Report the samples,
deciding evidence, relevant verification and remaining gaps. For cache work,
include the path, command, slug, applicable timestamps and whether cleanup
was a dry run or applied.
