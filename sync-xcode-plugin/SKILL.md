---
name: sync-xcode-plugin
description: "Refresh Apple's official Xcode integration plugin for Codex from the newest installed Xcode. Use to install or update Apple-provided guidance without rewriting individual skills."
---

# Sync Xcode Plugin

Use this skill when Xcode is installed or updated, or the user requests a refresh.
Use the conversation's language.

## Workflow

1. Discover installed Xcodes with `python3 scripts/sync_xcode_plugin.py --list-xcodes`.
   Choose the newest numeric version, then numeric bundle build, including betas,
   unless the user explicitly requests another Xcode. Do not change global
   `xcode-select` or the app's build toolchain.
2. Run `python3 scripts/sync_xcode_plugin.py` from this skill directory. The
   script pins the selected developer directory for the Apple command
   `xcrun agent plugin path --plugin-format codex`, validates the returned
   package, and copies the complete package unchanged into a fixed local
   marketplace (independent of Xcode build paths).
3. Register the marketplace and install/update through the official Codex CLI
   (`codex plugin marketplace add`, then `codex plugin add`). Use the same
   plugin identity on subsequent updates. Never edit runtime-owned caches.
4. Verify the installed package against the Apple output and record the exact
   source Xcode release/build. If the source is older or cannot be verified,
   preserve the last good package; use `--allow-downgrade` only when explicitly
   requested, together with `--developer-dir /path/to/Xcode.app` to pin the
   intended source. Supply `--codex /path/to/codex` if the CLI is outside PATH.
   A first installation that reaches Codex leaves a verified marketplace source
   for retry. On update failure, the helper restores the previous source and
   reinstalls it. Rerun the same command after an interruption or CLI failure.
   Keep the pending transaction in place if recovery still reports an error.
5. Check `codex plugin list --marketplace apple-xcode-local --json` for an
   installed and enabled plugin. Report the source Xcode, build, plugin identity,
   and skill count. If the
   running client has not refreshed its skill inventory, start a new chat or
   restart the app; distinguish installed from actually usable. Apple MCP
   capabilities are separate; verify required tools for tasks that depend on them.

## Design

Apple owns the plugin name and all packaged content, metadata, references and
internal skill dependencies. Codex owns installation, activation, and the
cache. The custom skill only coordinates update selection and provenance,
stable local distribution, and verification. The local marketplace is
user-maintained, not an Apple marketplace. Keep only the latest verified
package, outside the user skill discovery root, and do not publish it.

Prefer the active `xcode-integration:` plugin skill inventory. Do not rename or
repackage individual skills.
If a future official marketplace handles this lifecycle, prefer it.
