---
name: mh-swift-style
description: Apply MH naming, initializer and control-flow preferences when editing or reviewing Swift.
---

# MH Swift Style

Apply these preferences to touched Swift code in MH repositories. Follow current
user instructions, compiler requirements, Swift semantics, SwiftLint, the
repository's README and applicable conventions. Defer to official Swift guidance
for clarity, safety and API usability. For substantive API, concurrency or package
decisions, consult `swift-code-guardian` when available.

- Use complete names such as `result`, `image` and `button`. Keep established
  domain abbreviations.
- Prefer `.init(...)` when the type is explicit. Spell out the type to clarify
  overloads, complex generics or a strong local pattern.
- Use multiline control flow and trailing closures, including early returns.
  Keep tiny shorthand expressions only where idiomatic locally and clear.

For review alone, report style issues without edits or autofix. When editing,
run the applicable repository formatter or SwiftLint autofix within the
authorized scope before final verification. Explain material exceptions.
