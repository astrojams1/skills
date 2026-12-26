#!/usr/bin/env bash
# Vercel's ignored build step. Zero skips, one builds. Never guess from HEAD^.
# A dashboard redeploy can bypass this step. FORCE_VERCEL_BUILD=1 also forces a build.
cd "$(git rev-parse --show-toplevel)" || exit 1
base=${VERCEL_GIT_PREVIOUS_SHA:-}
tip=${VERCEL_GIT_COMMIT_SHA:-}
[[ -z "$FORCE_VERCEL_BUILD" && "$tip" == "$(git rev-parse HEAD)" ]] || exit 1
if [[ -z "$base" && "$VERCEL_ENV" == preview ]]; then
  # A new preview has no previous deploy. Use its branch point only if present locally.
  base=$(git merge-base "$tip" refs/remotes/origin/main) || exit 1
fi
[[ "$base" =~ ^[0-9a-f]{40}$ && "$tip" =~ ^[0-9a-f]{40}$ && "$base" != "$tip" ]] || exit 1
git merge-base --is-ancestor "$base" "$tip" || exit 1

# The static demo lives in example/. Leave every new top-level input buildable.
ignore=(
  ':!skills'
  ':!docs'
  ':!tests'
  ':!bin'
  ':!tasks'
  ':!.agents'
  ':!.claude'
  ':!AGENTS.md'
  ':!README.md'
  ':!cap-allowlist.txt'
)

# Empty commits can intentionally request a rebuild. Treat moves as a deletion and an addition.
diff=(git diff --quiet --no-renames --ignore-submodules=none "$base" "$tip" -- .)
"${diff[@]}"
[[ $? == 1 ]] || exit 1
"${diff[@]}" "${ignore[@]}" || exit 1
echo 'No deployed inputs changed.'
exit 0
