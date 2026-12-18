#!/usr/bin/env bash
# Boat repo setup script for dotagents (Dashboard > Environment > base > dotagents > Setup runs `bash boat-setup.sh`).
# Boat clones this repo to ~/dotagents and runs this from there on every create, resume and fork, so keep it idempotent.
set -euo pipefail

git pull -q --ff-only || true
ln -sfn "$PWD" ~/.agents

mkdir -p ~/.claude/skills ~/.codex
ln -sfn ~/.agents/AGENTS.md ~/.claude/CLAUDE.md
ln -sfn ~/.agents/AGENTS.md ~/.codex/AGENTS.md

# Boat keeps its own skill in ~/.claude/skills, so link ours beside it instead of replacing the folder.
for skill in ~/.agents/skills/*/; do ln -sfn "${skill%/}" ~/.claude/skills/; done
find ~/.claude/skills -maxdepth 1 -xtype l -delete

command -v hog >/dev/null || curl -fsSL https://posthog.com/install.sh | sh
