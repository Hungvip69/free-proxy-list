#!/usr/bin/env bash
set -euo pipefail

publisher_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
checkout="$(git -C "${1:-.}" rev-parse --show-toplevel)"
worktree_status="$(git -C "$checkout" status --porcelain)"
if [[ -n "$worktree_status" ]]; then
  echo 'Use a clean checkout to publish a snapshot.' >&2
  exit 1
fi

python3 "$publisher_dir/sync.py" --output "$checkout"
git -C "$checkout" add -- proxies/all.txt proxies/http.txt proxies/https.txt \
  proxies/socks5.txt proxies.json proxies_pretty.json status.json
if git -C "$checkout" diff --cached --quiet; then
  echo 'Snapshot is already current.'
  exit 0
fi

git -C "$checkout" commit -m 'chore: refresh public proxy list'
git -C "$checkout" push origin HEAD:refs/heads/main
