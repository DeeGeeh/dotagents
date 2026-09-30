#!/usr/bin/env bash
# Installs pstack for Claude Code and Codex. Idempotent, so rerun after every update.
#   skills -> ~/.agents/skills/<name>   (Codex reads it; ~/.claude/skills points to it)
#   agents -> ~/.claude/agents/<name>.md and ~/.codex/agents/<name>.toml
# Model roles live in ~/.agents/pstack-models.md, written by /setup-pstack.
set -euo pipefail

src=$(cd "$(dirname "$0")" && pwd)
skills="$HOME/.agents/skills"
mkdir -p "$skills" "$HOME/.claude/agents" "$HOME/.codex/agents"

# Drop links to skills that no longer exist.
find "$skills" -maxdepth 1 -xtype l -print -delete

# Relative links, so the ~/.agents repo stays portable.
for dir in "$src"/skills/*/; do
	ln -sfn "$(realpath --relative-to="$skills" "$dir")" "$skills/$(basename "$dir")"
done

for md in "$src"/agents/*.md; do
	ln -sfn "$md" "$HOME/.claude/agents/$(basename "$md")"
	python3 - "$md" "$HOME/.codex/agents/$(basename "$md" .md).toml" <<'EOF'
import json, re, sys
text = open(sys.argv[1]).read()
front, body = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S).groups()
meta = dict(line.split(": ", 1) for line in front.splitlines() if ": " in line)
# JSON strings are valid TOML basic strings.
toml = "".join(f"{k} = {json.dumps(v, ensure_ascii=False)}\n" for k, v in
               [("name", meta["name"]), ("description", meta["description"]), ("developer_instructions", body.strip())])
open(sys.argv[2], "w").write(toml)
EOF
done

echo "pstack: $(ls -d "$src"/skills/*/ | wc -l) skills, $(ls "$src"/agents/*.md | wc -l) agents installed"
