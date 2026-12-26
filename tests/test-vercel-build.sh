#!/usr/bin/env bash
# Use a throwaway history. No GitHub, Vercel or application credentials required.
set -eu
root=$(git rev-parse --show-toplevel)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE FORCE_VERCEL_BUILD
cd "$tmp"
git init -q -b main
git config user.name Test
git config user.email test@example.invalid
git config commit.gpgsign false

commit() {
  mkdir -p "$(dirname "$1")"
  echo changed >> "$1"
  git add -A
  git commit -qm fixture
  export VERCEL_GIT_COMMIT_SHA
  VERCEL_GIT_COMMIT_SHA=$(git rev-parse HEAD)
}
expect() {
  local status=0
  bash "$root/scripts/ignore-vercel-build.sh" > /dev/null 2>&1 || status=$?
  if [[ $status != "$1" ]]; then
    echo "Expected $1 for $2, got $status" >&2
    exit 1
  fi
}

export VERCEL_ENV=production VERCEL_GIT_PREVIOUS_SHA=
commit example/index.html
base=$VERCEL_GIT_COMMIT_SHA
# Mock only the HTTPS response. Exercise the real stamp writer and both comparison paths.
mkdir -p example
bash "$root/scripts/ignore-vercel-build.sh" --stamp
stamp=$(cat example/build-inputs.txt)
[[ $stamp =~ ^[0-9a-f]{40}$ ]]
rm example/build-inputs.txt
export stamp
curl() { [[ -n "$stamp" ]] && echo "$stamp"; }
export -f curl
for path in skills/cloud/SKILL.md docs/marketing-system.md tests/unit.test.mjs; do commit "$path"; done
expect 1 missing-baseline
VERCEL_ENV=preview expect 0 identical-preview
VERCEL_ENV=preview stamp= expect 1 missing-stamp
VERCEL_ENV=preview stamp=invalid expect 1 invalid-stamp
VERCEL_GIT_PREVIOUS_SHA=0000000000000000000000000000000000000000 expect 1 missing-commit
VERCEL_GIT_PREVIOUS_SHA=$VERCEL_GIT_COMMIT_SHA expect 1 redeploy
VERCEL_GIT_PREVIOUS_SHA=$base
expect 0 records
FORCE_VERCEL_BUILD=1 expect 1 override

for path in example/index.html vercel.json package.json api/route.js .vercelignore unknown.input; do
  VERCEL_GIT_PREVIOUS_SHA=$VERCEL_GIT_COMMIT_SHA
  commit "$path"
  commit skills/cloud/SKILL.md
  expect 1 "$path followed by a report"
  VERCEL_GIT_PREVIOUS_SHA= VERCEL_ENV=preview expect 1 "new preview changes $path"
done
VERCEL_GIT_PREVIOUS_SHA=$VERCEL_GIT_COMMIT_SHA
mkdir -p docs
git mv unknown.input docs/moved.md
commit docs/additional.md
expect 1 moved-input
echo 'Vercel build decisions passed'
