#!/usr/bin/env bash
# Downloads exactly the files listed in catalog.json, each from its pinned commit,
# into artifacts/<org>--<repo>/<path>. Nothing else is fetched.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="$here/../artifacts"
jq -r '.[] | .repo as $r | .commit as $c | .files[] | [$r, $c, .] | @tsv' "$here/catalog.json" |
while IFS=$'\t' read -r repo commit path; do
  dest="$out/${repo//\//--}/$path"
  url="https://huggingface.co/$repo/resolve/$commit/$path"
  if [[ -s "$dest" ]]; then echo "have  $dest"; continue; fi
  echo "fetch $url"
  curl -fsSL --retry 3 --create-dirs -o "$dest" "$url"
done
