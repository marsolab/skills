#!/usr/bin/env bash
# Publish an already-tested full checkout's packages to its distribution branch.
set -euo pipefail

archives=$(cd "${1:?expected the plugin archive directory}" && pwd)
source_sha=$(git rev-parse HEAD)
main_head=$(git ls-remote --exit-code origin refs/heads/main | cut -f1)
if [[ "$main_head" != "$source_sha" ]]; then
  echo "A newer main revision will publish the marketplace."
  exit 0
fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir "$stage/tree"
unzip -q "$archives/marsolab-marketplace.zip" -d "$stage/tree"
mkdir "$stage/tree/archives"
cp "$archives"/*.zip "$stage/tree/archives/"

export GIT_DIR
GIT_DIR=$(git rev-parse --absolute-git-dir)
export GIT_INDEX_FILE="$stage/index" GIT_WORK_TREE="$stage/tree"
cd "$GIT_WORK_TREE"
git add --force --all -- .
tree=$(git write-tree)
commit_args=("$tree" -m "Build plugins from $source_sha")
# An empty result means this is the first publication. Network errors must fail.
previous=$(git ls-remote origin refs/heads/plugins)
if [[ -n "$previous" ]]; then
  git fetch --quiet origin refs/heads/plugins
  commit_args+=(-p FETCH_HEAD)
  if [[ $(git rev-parse 'FETCH_HEAD^{tree}') == "$tree" ]]; then
    echo "The marketplace already contains this build."
    exit 0
  fi
fi
commit=$(git -c user.name='github-actions[bot]' \
  -c user.email='41898282+github-actions[bot]@users.noreply.github.com' \
  commit-tree "${commit_args[@]}")
git push origin "$commit:refs/heads/plugins"
