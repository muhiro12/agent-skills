# App Store "What's New" Style Guide

## Goals

- Explain user-visible improvements clearly.
- Keep text concise and easy to scan.
- Keep meaning consistent across all locales.

## Preferred Style

When the app has no established format, a short release note can use:

1. Intro sentence (one short paragraph)
2. Bullet list (2-5 items)
3. Optional closing sentence

## Writing Rules

- Describe the task in terms a person using the app would recognize. For a
  confirmed crash when opening a saved document, “Fixed a crash when opening
  a saved document” gives readers the relevant detail.
- Keep one change per bullet.
- Focus on outcomes and behavior changes.
- Avoid internal terms (class names, refactors, file paths).
- Mention migration actions when behavior changed.

## Localization Rules

- Keep semantic meaning equivalent across locales.
- Use natural wording for each locale (not literal word-for-word translation).
- Preserve product names, proper nouns, established app feature names, and official platform feature names unless an official localized name is known.
- Keep bullet count roughly aligned across locales.

## Commit Filtering Guidance

- Exclude internal-only commits such as docs/agent updates or pure version bump labels.
- Mention a performance change when a reader would notice the effect, such as
  a long list opening faster. A brief maintenance line can cover several minor
  fixes. Include it only when supported by the release.

## Final Checklist

- Confirm git range is correct.
- Confirm version and release date are correct.
- Confirm all app-supported locales are present.
- Confirm no duplicate bullets.
- Confirm no internal-only implementation noise.
