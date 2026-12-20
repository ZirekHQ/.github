#!/usr/bin/env bash
# Prints the next X.Y.Z version from the Conventional Commit subjects since the latest vX.Y.Z tag.
# Exit 1: nothing release-worthy since that tag. Exit 2: the highest vX.Y.Z tag is not in HEAD's
# history, or the path comparison with it fails. With no vX.Y.Z tag yet, prints 1.0.0.
# feat -> minor, `!` or a BREAKING CHANGE footer -> major, any other type that is not docs/chore/
# style/refactor/test/ci/build/perf, or an unprefixed subject -> patch.
# When no subject or footer asks for a bump, a change since that tag under actions/ or
# .github/workflows is a patch, whatever its type. release.yaml and test-scripts.yaml do not count.
set -euo pipefail

semver_tags() {
  git tag --list 'v*' "$@" --sort=-v:refname | grep -E '^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$' || true
}

highest_tag="$(semver_tags | head -1)"
if [ -z "$highest_tag" ]; then
  echo "1.0.0"
  exit 0
fi

last_tag="$(semver_tags --merged HEAD | head -1)"
if [ "$last_tag" != "$highest_tag" ]; then
  echo "::error::${highest_tag} exists but is not in HEAD's history, so the next version could collide with it; repair the tag before releasing" >&2
  exit 2
fi

version="${last_tag#v}"
major="${version%%.*}"
rest="${version#*.}"
minor="${rest%%.*}"
patch="${rest#*.}"

subjects="$(git log "${last_tag}..HEAD" --pretty='%s')"
bodies="$(git log "${last_tag}..HEAD" --pretty='%b')"

if [ -z "$subjects" ]; then
  echo "::notice::No commits since ${last_tag} -- nothing to release" >&2
  exit 1
fi

bump=""
while IFS= read -r subject; do
  [ -z "$subject" ] && continue
  if echo "$subject" | grep -qE '^[a-zA-Z]+(\([^)]*\))?!:'; then
    bump="major"
    break
  fi
  if echo "$subject" | grep -qE '^feat(\([^)]*\))?:'; then
    [ "$bump" != "major" ] && bump="minor"
    continue
  fi
  if echo "$subject" | grep -qE '^(docs|chore|style|refactor|test|ci|build|perf)(\([^)]*\))?:'; then
    continue
  fi
  [ -z "$bump" ] && bump="patch"
done <<< "$subjects"

if echo "$bodies" | grep -qE '^BREAKING[ -]CHANGE:'; then
  bump="major"
fi

if [ -z "$bump" ]; then
  # `git diff --quiet` exits 1 for a difference and higher when it cannot compare.
  compared=0
  git diff --quiet "$last_tag" HEAD -- .github/workflows actions \
    ':!.github/workflows/release.yaml' ':!.github/workflows/test-scripts.yaml' || compared=$?
  if [ "$compared" -eq 1 ]; then
    bump="patch"
  elif [ "$compared" -ne 0 ]; then
    echo "::error::could not compare ${last_tag} with HEAD (git diff exit ${compared})" >&2
    exit 2
  fi
fi

if [ -z "$bump" ]; then
  echo "::notice::Only docs/chore/style/refactor/test/ci/build/perf commits since ${last_tag} -- nothing to release" >&2
  exit 1
fi

case "$bump" in
  major) echo "$((major + 1)).0.0" ;;
  minor) echo "${major}.$((minor + 1)).0" ;;
  patch) echo "${major}.${minor}.$((patch + 1))" ;;
esac
