#!/usr/bin/env bash
set -euo pipefail

repo_path="${1:-.}"
max_todos="${MAX_TODOS:-80}"
max_changed_files="${MAX_CHANGED_FILES:-120}"
max_recent_paths="${MAX_RECENT_PATHS:-60}"

section() {
  printf "\n## %s\n" "$1"
}

if ! command -v git >/dev/null 2>&1; then
  echo "error: git is required" >&2
  exit 1
fi

cd "$repo_path"

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "error: not a git repository: $repo_path" >&2
  exit 1
fi

has_make_target() {
  local target="$1"
  [ ! -L Makefile ] && [ -f Makefile ] && grep -Eq "^[[:space:]]*$target:" Makefile
}

has_just_recipe() {
  local target="$1"
  [ ! -L justfile ] && [ -f justfile ] && grep -Eq "^[[:space:]]*$target:" justfile
}

has_package_script() {
  local script_name="$1"
  [ ! -L package.json ] && [ -f package.json ] && grep -Eq "\"$script_name\"[[:space:]]*:" package.json
}

print_verification_candidates() {
  local candidate_index=0

  print_candidate() {
    local command="$1"
    candidate_index=$((candidate_index + 1))
    printf "%d. %s\n" "$candidate_index" "$command"
  }

  if [ -f "ci_scripts/tasks/verify_task_completion.sh" ]; then
    print_candidate "bash ci_scripts/tasks/verify_task_completion.sh"
  fi

  if [ -f "ci_scripts/tasks/check_repository_rules.sh" ]; then
    print_candidate "bash ci_scripts/tasks/check_repository_rules.sh"
  fi

  if [ -f "ci_scripts/tasks/verify.sh" ]; then
    print_candidate "bash ci_scripts/tasks/verify.sh"
  fi

  if [ -f "ci_scripts/tasks/verify_repository_state.sh" ]; then
    print_candidate "bash ci_scripts/tasks/verify_repository_state.sh"
  fi

  if [ -f "ci_scripts/tasks/run_required_builds.sh" ]; then
    print_candidate "bash ci_scripts/tasks/run_required_builds.sh"
  fi

  if has_make_target "verify"; then
    print_candidate "make verify"
  fi
  if has_make_target "check"; then
    print_candidate "make check"
  fi
  if has_make_target "test"; then
    print_candidate "make test"
  fi

  if has_just_recipe "verify"; then
    print_candidate "just verify"
  fi
  if has_just_recipe "check"; then
    print_candidate "just check"
  fi
  if has_just_recipe "test"; then
    print_candidate "just test"
  fi

  if has_package_script "verify"; then
    print_candidate "npm run verify"
  fi
  if has_package_script "check"; then
    print_candidate "npm run check"
  fi
  if has_package_script "test"; then
    print_candidate "npm run test"
  fi

  if [ -f "Package.swift" ]; then
    print_candidate "swift test"
  fi
  if [ -f "Cargo.toml" ]; then
    print_candidate "cargo test"
  fi
  if [ -f "go.mod" ]; then
    print_candidate "go test ./..."
  fi
  if [ -f "pyproject.toml" ] || [ -f "pytest.ini" ] || [ -f "tox.ini" ] || [ -f "setup.cfg" ]; then
    print_candidate "pytest"
  fi

  if [ "$candidate_index" -eq 0 ]; then
    echo "(no obvious repo-wide entrypoint found)"
  fi
}

recent_paths=()
while IFS= read -r line; do
  [ -n "$line" ] || continue
  recent_paths+=("$line")
done < <(
  {
    git --no-pager diff --name-only HEAD 2>/dev/null || true
    git --no-pager show --name-only --format='' --no-renames HEAD 2>/dev/null || true
  } | awk 'NF && !seen[$0]++' | head -n "$max_recent_paths"
)

recent_existing_paths=()
for path in "${recent_paths[@]}"; do
  case "/$path/" in
    */.build/*|*/build/*|*/DerivedData/*|*/.swiftpm/*|*/Pods/*|*/Carthage/*) continue ;;
  esac
  if [ -f "$path" ] && [ ! -L "$path" ]; then
    recent_existing_paths+=("$path")
  fi
done

section "Repo"
printf "path: %s\n" "$(pwd)"

section "Branch"
git rev-parse --abbrev-ref HEAD

section "Status (--short --branch)"
git status --short --branch

section "Recent Commits (last 12)"
git --no-pager log --oneline --decorate -n 12

section "Recent Paths (working tree + HEAD)"
if [[ "${#recent_paths[@]}" -eq 0 ]]; then
  echo "(none)"
else
  printf "%s\n" "${recent_paths[@]}"
fi

section "Changed Files (HEAD vs working tree/index)"
git --no-pager diff --name-status HEAD | head -n "$max_changed_files" || true

section "Unmerged Paths"
git diff --name-only --diff-filter=U || true

section "TODO/FIXME in Recent Paths"
if [[ "${#recent_existing_paths[@]}" -eq 0 ]]; then
  echo "(none)"
else
  recent_todos="$(
    git --literal-pathspecs grep -nIwE 'TODO|FIXME|HACK|XXX' -- "${recent_existing_paths[@]}" \
      | head -n "$max_todos" || true
  )"
  if [ -n "$recent_todos" ]; then
    printf "%s\n" "$recent_todos"
  else
    echo "(none)"
  fi
fi

section "Potential Build/Test Entry Points"
git ls-files --cached --others --exclude-standard \
  | awk '
      /(^|\/)(\.build|build|DerivedData|\.git|\.swiftpm|Pods|Carthage)(\/|$)/ { next }
      /\.xcodeproj\/project\.(pbxproj|xcproj)$/ {
        sub(/\/project\.(pbxproj|xcproj)$/, "")
        print "./" $0
        next
      }
      /\.xcworkspace\/contents\.xcworkspacedata$/ {
        sub(/\/contents\.xcworkspacedata$/, "")
        print "./" $0
        next
      }
      /(^|\/)(Package\.swift|Makefile|justfile|pyproject\.toml|package\.json|Cargo\.toml|go\.mod|build\.gradle)$/ {
        print "./" $0
      }
    ' \
  | sort -u

section "Verification Entrypoint Candidates"
print_verification_candidates
