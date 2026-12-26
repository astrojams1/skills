#!/usr/bin/env bash
# Vercel ignoreCommand returns zero to skip, one to build. FORCE_VERCEL_BUILD=1
# or a dashboard redeploy with the ignore step disabled forces a fresh build.
set -o pipefail
output="$PWD/example/build-inputs.txt"
domain=skills-topaz.vercel.app
root=$(git rev-parse --show-toplevel) || { [[ "$1" == --stamp ]] && exit 0; exit 1; }
cd "$root" || exit 1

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

# Hash tracked paths, modes and blob IDs in Git order. Only the digest is published.
# Both sides must have a Git index matching HEAD, with the same project exclusions.
fingerprint() {
  git diff --cached --quiet HEAD -- || return 1
  git ls-files --stage -z -- . "${ignore[@]}" | git hash-object --stdin
}
if [[ "$1" == --stamp ]]; then
  # A missing stamp only costs an extra preview. Never block the site's build.
  if digest=$(fingerprint); then printf '%s\n' "$digest" > "$output"; fi
  exit 0
fi

base=${VERCEL_GIT_PREVIOUS_SHA:-}
tip=${VERCEL_GIT_COMMIT_SHA:-}
[[ -z "$FORCE_VERCEL_BUILD" && "$tip" =~ ^[0-9a-f]{40}$ && "$tip" == "$(git rev-parse HEAD)" ]] || exit 1
if [[ -z "$base" && "$VERCEL_ENV" == preview ]]; then
  # First previews have neither a previous deployment nor a local main ref.
  # An exact match against the deployed inputs is sufficient, otherwise build.
  local_digest=$(fingerprint) || exit 1
  live=$(curl -qfs --max-time 4 --max-filesize 80 "https://$domain/build-inputs.txt") || exit 1
  [[ "$live" =~ ^[0-9a-f]{40}$ && "$live" == "$local_digest" ]] || exit 1
  echo 'Preview inputs match production.'
  exit 0
fi
[[ "$base" =~ ^[0-9a-f]{40}$ && "$tip" =~ ^[0-9a-f]{40}$ && "$base" != "$tip" ]] || exit 1
git merge-base --is-ancestor "$base" "$tip" || exit 1

# Empty commits can intentionally request a rebuild. Treat moves as a deletion and an addition.
diff=(git diff --quiet --no-renames --ignore-submodules=none "$base" "$tip" -- .)
"${diff[@]}"
[[ $? == 1 ]] || exit 1
"${diff[@]}" "${ignore[@]}" || exit 1
echo 'No deployed inputs changed.'
exit 0
