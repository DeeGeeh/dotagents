#!/usr/bin/env bash
# Applies upstream pstack changes made since the commit in pstack/UPSTREAM.
# Hunks that clash with the port are left as conflict markers: resolve, then commit.
set -euo pipefail
cd "$(dirname "$0")/.."

base=$(cat pstack/UPSTREAM)
git remote get-url pstack-upstream >/dev/null 2>&1 ||
	git remote add pstack-upstream https://github.com/cursor/plugins.git
git fetch --quiet --filter=blob:none pstack-upstream main
new=$(git rev-parse pstack-upstream/main)
[ "$base" = "$new" ] && { echo "pstack: up to date"; exit 0; }

# Paths the port deleted stay deleted.
git diff "$base" "$new" -- pstack ':!pstack/automations' ':!pstack/.cursor-plugin' \
	':!pstack/assets' ':!pstack/skills/make-bot-ui' |
	git apply --3way || echo "pstack: resolve the conflicts above, then commit"
echo "$new" >pstack/UPSTREAM
pstack/install-harness.sh
git status --short -- pstack
