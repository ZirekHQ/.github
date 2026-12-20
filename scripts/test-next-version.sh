#!/usr/bin/env bash
# Checks next-version.sh against throwaway repositories.
set -euo pipefail

script="$(cd "$(dirname "$0")" && pwd)/next-version.sh"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_SYSTEM=/dev/null
export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid
export GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid

failed=0

# check <name> <expected version, or "exit 1"> <commit subject> <changed path>
check() {
  local repo="$tmp/$1" actual
  git init -q "$repo"
  git -C "$repo" commit -q --allow-empty -m 'feat: initial'
  git -C "$repo" tag v1.2.3
  mkdir -p "$repo/$(dirname "$4")"
  echo changed >"$repo/$4"
  git -C "$repo" add -A
  git -C "$repo" commit -q -m "$3"
  actual="$(cd "$repo" && bash "$script" 2>/dev/null)" || actual="exit $?"
  if [ "$actual" != "$2" ]; then
    echo "FAIL $1: expected '$2', got '$actual'"
    failed=1
  fi
}

check docs-only 'exit 1' 'docs: reword' README.md
check ci-elsewhere 'exit 1' 'ci: tune' scripts/other.sh
check ci-shared-workflow 1.2.4 'ci: bump action' .github/workflows/org-policy.yaml
check ci-shared-action 1.2.4 'ci: bump action' actions/sonar-fork-reports/action.yaml
check ci-release-workflow 'exit 1' 'ci: tune release' .github/workflows/release.yaml
check ci-test-workflow 'exit 1' 'ci: tune tests' .github/workflows/test-scripts.yaml
check feat-shared-workflow 1.3.0 'feat: add input' .github/workflows/org-policy.yaml
check breaking-shared-workflow 2.0.0 'ci!: drop input' .github/workflows/org-policy.yaml
check fix 1.2.4 'fix: typo' README.md

# A comparison that cannot run must not cut a release. The `docs:` subject sets no bump, so the
# script reaches the comparison, and the missing tree object makes it fail.
broken="$tmp/broken-comparison"
git init -q "$broken"
mkdir "$broken/actions"
echo old >"$broken/actions/action.yaml"
git -C "$broken" add -A
git -C "$broken" commit -q -m 'feat: initial'
git -C "$broken" tag v1.2.3
echo new >"$broken/actions/action.yaml"
git -C "$broken" commit -q -am 'docs: reword'
tree="$(git -C "$broken" rev-parse v1.2.3:actions)"
rm -f "$broken/.git/objects/${tree:0:2}/${tree:2}"
actual="$(cd "$broken" && bash "$script" 2>/dev/null)" || actual="exit $?"
if [ "$actual" != 'exit 2' ]; then
  echo "FAIL broken-comparison: expected 'exit 2', got '$actual'"
  failed=1
fi

exit "$failed"
