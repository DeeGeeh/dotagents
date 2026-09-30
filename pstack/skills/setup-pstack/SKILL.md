---
name: setup-pstack
description: Configure which models pstack uses per role and at what reasoning budget. Detects your Claude and Codex models and writes the config every pstack skill reads. Use for /setup-pstack, "configure pstack models", "pstack budget", or changing pstack's model choices.
---

# Setup pstack

Write `~/.agents/pstack-models.md`, the per-role model config every pstack skill reads in both Claude Code and Codex. Entry syntax and how each entry runs are in the **poteto-mode** skill's `references/harness.md` (Model roles).

## Steps

### 1. Detect available models

- Claude: `opus`, `sonnet`, `haiku`, `fable`. Confirm `claude` is on PATH (`command -v claude`) before offering `claude:*` seats from Codex.
- Codex: `jq -r '.models[] | select(.visibility=="list") | .slug' ~/.codex/models_cache.json`, plus the `model` in `~/.codex/config.toml`. Confirm `codex` is on PATH before offering `codex:*` seats from Claude Code.

A CLI that is missing makes its whole family unavailable. `inherit-parent` and `auto` are always valid.

### 2. Load current state

If `~/.agents/pstack-models.md` exists, read it and treat its `# budget` line and role values as the current choices. Otherwise start from the defaults in step 5. Drop any line whose role is not in step 5, and any value that isn't a valid entry.

### 3. Budget, map, and confirm

**(a) Ask for a budget.** Ask with the harness's question tool. Offer these four options with these exact labels, and name the current budget when the config records one.

- `unlimited — max`
- `large — xhigh`
- `medium — high`
- `small — medium`

**(b) Apply it.** Set the `@<effort>` of every `codex:` entry to the budget's effort, capped at what that model supports. Leave `claude:` and alias entries alone. Claude subagents take no effort.

**(c) Show the roles and confirm.** Show every role with its value, and each line step 2 dropped. Ask whether to accept as-is or change specific roles. Offer the detected models plus `inherit-parent`. Panel roles (`arena runners`, `architect runners`, `interrogate reviewers`) are lists with one seat per entry, so the list length sets the panel size. Mixing families gives the diverse second opinions the panels exist for. `arena cross-judge pool` is also a list, and Arena picks the entry whose family differs from the parent's.

### 4. Validate

Every `claude:` and `codex:` entry must name a detected model. If one doesn't, stop and ask again.

### 5. Write the config

Overwrite `~/.agents/pstack-models.md` whole, so reruns stay idempotent. Defaults:

```
# pstack model configuration. One line per role. Delete a line to fall back to inherit-parent.
# Entries: inherit-parent | claude:<opus|sonnet|haiku|fable> | codex:<slug>[@effort]
# How entries run: ~/.agents/skills/poteto-mode/references/harness.md (Model roles).
# budget: large (xhigh)
feature, refactoring: inherit-parent
bug-fix: inherit-parent
perf-issue: inherit-parent
hillclimb: inherit-parent
judgment and prose: inherit-parent
hardest tasks: inherit-parent
how explorer: inherit-parent
how explainer: inherit-parent
why investigators: inherit-parent
why synthesizer: inherit-parent
reflect tooling: inherit-parent
reflect judgment, divergent, synthesizer: inherit-parent
arena runners: claude:opus, codex:gpt-6.1-sol@xhigh, codex:gpt-6-astra@xhigh
arena cross-judge pool: claude:opus, codex:gpt-6.1-sol@xhigh
swarm workers: inherit-parent
architect runners: claude:opus, codex:gpt-6.1-sol@xhigh, codex:gpt-6-astra@xhigh
interrogate reviewers: claude:opus, codex:gpt-6.1-sol@xhigh, codex:gpt-6-astra@xhigh
```

Keep the MCP-bound roles (`why *`, `reflect *`) on native entries. A CLI seat sees only the MCP servers configured for that CLI.

### 6. Confirm

Tell the user the config was written. Skills read it on every run, so it applies right away.

### 7. Offer a verification skill (optional)

Check whether the project has a way to drive the real app for proof (a `verify-*` skill, or an existing harness). If not, offer once: "want a project-local verification skill, so agents can drive the app the way a user does and prove changes work? I can generate one with /create-verification-skill." On yes, invoke `/create-verification-skill`. On no, move on without pushing.
