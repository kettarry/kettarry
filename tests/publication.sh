#!/usr/bin/env bash
# Exercise the publication boundary using a disposable local remote only.
set -euo pipefail
script=$PWD/scripts/prepare-update
sandbox=$(mktemp -d)
trap 'rm -rf -- "$sandbox"' EXIT
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1
export GITHUB_STEP_SUMMARY="$sandbox/summary"
export GIT_ALLOW_PROTOCOL=file
unset GIT_DIR GIT_INDEX_FILE GIT_WORK_TREE GIT_CONFIG_COUNT

git init --quiet --bare -b main "$sandbox/remote"
cd "$sandbox"
git init --quiet -b main source
cd source
git remote add origin "$sandbox/remote"
printf 'Profile\n' > README.md
printf '{}\n' > projects.json
printf 'fixed\n' > control
git add .
git -c user.name=Example -c user.email=example@example.invalid commit -qm base
git push -q origin HEAD:main
export GITHUB_SHA
baseline=$(git rev-parse HEAD)
GITHUB_SHA=$baseline
export GITHUB_REPOSITORY=kettarry/kettarry GITHUB_REF=refs/heads/main GITHUB_EVENT_NAME=schedule

export VERIFIED_TREE
VERIFIED_TREE=$(git write-tree)

reject() {
  if bash "$script"; then
    printf 'Unexpectedly accepted: %s\n' "$1" >&2
    exit 1
  fi
  [[ $(git ls-remote --heads origin) == "$baseline"$'\trefs/heads/main' ]]
}

bash "$script"
[[ $(git ls-remote --heads origin) == "$baseline"$'\trefs/heads/main' ]]
GITHUB_EVENT_NAME=pull_request reject 'pull request'
GITHUB_REPOSITORY=someone/other reject 'wrong owner'
GITHUB_REF=refs/heads/another reject 'non-default ref'
GITHUB_SHA=invalid reject 'wrong revision'
printf 'Unexpected\n' > control
reject 'unexpected tracked change'
git add control
reject 'unexpected staged change'
git restore --source=HEAD --staged --worktree control
printf 'Unexpected\n' > extra
reject 'unexpected new file'
rm extra
rm README.md
ln -s control README.md
reject 'symbolic link'
git restore --source=HEAD --staged --worktree README.md
printf 'Updated\n' > README.md
printf '{"demo": {}}\n' > projects.json
reject 'unverified content'
git add README.md projects.json
VERIFIED_TREE=$(git write-tree)
git restore --staged README.md projects.json
bash "$script"
result=$(git rev-parse HEAD)
[[ $(git rev-parse HEAD^) == "$GITHUB_SHA" ]]
[[ $(git diff --name-only "$GITHUB_SHA" HEAD) == $'README.md\nprojects.json' ]]
ref="refs/heads/catalog/refresh-$GITHUB_SHA-$(git rev-parse 'HEAD^{tree}')"
[[ $(git ls-remote origin "$ref") == "$result"$'\t'"$ref" ]]
[[ $(git ls-remote origin refs/heads/main) == "$baseline"$'\trefs/heads/main' ]]
# A retry at the same base reuses the exact branch and never advances main.
git switch -q --detach "$baseline"
git restore --source="$result" --worktree README.md projects.json
GITHUB_EVENT_NAME=workflow_dispatch bash "$script"
[[ $(git ls-remote origin "$ref") == "$result"$'\t'"$ref" ]]
[[ $(git ls-remote origin refs/heads/main) == "$baseline"$'\trefs/heads/main' ]]
echo 'Only the generated files reached the review branch.'
