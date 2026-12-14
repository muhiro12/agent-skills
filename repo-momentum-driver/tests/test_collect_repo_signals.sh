#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
collector="$script_dir/../scripts/collect_repo_signals.sh"
temporary_root="$(mktemp -d)"
trap 'rm -rf "$temporary_root"' EXIT

repo="$temporary_root/repo"
mkdir -p "$repo/Sources" "$repo/ignored-cache/Sample" "$repo/.build/Hidden"
git -C "$repo" init -q
git -C "$repo" config user.email "test@example.com"
git -C "$repo" config user.name "Test User"

printf '// package\n' > "$repo/Package.swift"
printf 'ignored-cache/\n' > "$repo/.gitignore"
printf '// tracked\n' > "$repo/Sources/App.swift"
printf '// ignored sample\n' > "$repo/ignored-cache/Sample/Package.swift"
printf '// generated sample\n' > "$repo/.build/Hidden/Package.swift"
git -C "$repo" add Package.swift .gitignore Sources/App.swift
mkdir -p "$repo/Legacy.xcodeproj" "$repo/Apps/Modern.xcodeproj"
touch "$repo/Legacy.xcodeproj/project.pbxproj" "$repo/Apps/Modern.xcodeproj/project.xcproj"
git -C "$repo" add Legacy.xcodeproj Apps/Modern.xcodeproj
git -C "$repo" commit -qm "Add fixture"

output="$(bash "$collector" "$repo")"
entrypoints="$(
  printf '%s\n' "$output" \
    | awk '/^## Potential Build\/Test Entry Points$/ { capture=1; next } /^## / { capture=0 } capture'
)"

if ! grep -Fxq './Package.swift' <<< "$entrypoints"; then
  echo "expected tracked Package.swift entrypoint" >&2
  exit 1
fi

for project in './Legacy.xcodeproj' './Apps/Modern.xcodeproj'; do
  if ! grep -Fxq "$project" <<< "$entrypoints"; then
    echo "missing project entrypoint: $project" >&2
    exit 1
  fi
done

if grep -Fq 'ignored-cache' <<< "$entrypoints"; then
  echo "ignored cache leaked into entrypoint discovery" >&2
  exit 1
fi

if grep -Fq '.build' <<< "$entrypoints"; then
  echo "generated .build tree leaked into entrypoint discovery" >&2
  exit 1
fi

# Task discovery stays with recent tracked source. Verification evidence is
# interpreted separately against the active contract.
mkdir -p "$repo/.build/ci/runs/old"
printf 'See .build/ci/runs/<RUN_ID>\n' > "$repo/AGENTS.md"
printf 'old-run-marker\n' > "$repo/.build/ci/runs/old/summary.md"
printf '// TODO: ignored-marker\n' > "$repo/ignored-cache/Sample/Package.swift"
printf '// TODO: unrelated-marker\n' > "$repo/Sources/Older.swift"
git -C "$repo" add AGENTS.md Sources/Older.swift
git -C "$repo" commit -qm "Add older work"
printf '// TODO: recent-marker\n' >> "$repo/Sources/App.swift"
git -C "$repo" add Sources/App.swift
git -C "$repo" commit -qm "Change recent source"

output="$(bash "$collector" "$repo")"
grep -Fq 'recent-marker' <<< "$output"
if grep -Eq 'old-run-marker|ignored-marker|unrelated-marker' <<< "$output"; then
  echo "unrelated evidence leaked into task selection" >&2
  exit 1
fi
