# Harness reference

pstack runs in Claude Code and Codex. Skills state intent ("spawn a read-only subagent on the `how explorer` role"). This page maps intent to each harness. Every pstack skill that spawns, asks, loops, or reads transcripts defers here.

## Subagents

| Intent | Claude Code | Codex |
|---|---|---|
| Spawn | `Agent` tool. `subagent_type: "general-purpose"` unless the skill names an agent. | `spawn_agent` with `task_name` and `message`. `agent_type` only when the skill names an agent. |
| Named agent | `subagent_type: "poteto-agent"` or `"comment-sicko"` (from `~/.claude/agents/`). | `agent_type: "poteto-agent"` or `"comment-sicko"` (from `~/.codex/agents/`). |
| Model | `model`: `opus`, `sonnet`, `haiku`, or `fable`. | `model` slug plus `reasoning_effort`. |
| Background | `run_in_background: true`. You are notified on completion. | Children always run concurrently. Collect with `wait_agent`. |
| Follow up | `SendMessage` to the agent. | `followup_task` (new turn) or `send_message` (no turn). |
| Isolation | `isolation: "worktree"`. | Create a git worktree yourself and put its path in the brief. |
| Context | The child starts cold. Pass file pointers. | `fork_turns: "none"` for independent reviewers and panels, so they don't inherit your framing. `"all"` only when the child needs the conversation. |

**Read-only.** Neither harness has a read-only switch for subagents. When a skill says read-only, put "Read-only. Do not edit files, commit, or push." in the brief. Subagents keep the parent's MCP servers in both harnesses.

**No cloud workers.** Where a skill or playbook says cloud, cloud VM, or `environment: "cloud"`, run a local background subagent in its own git worktree. In Claude Code, `isolation: "remote"` is an option when it is available. A brief never assumes the worker can read your conversation.

## Model roles

Role lines live in `~/.agents/pstack-models.md`, one line per role, written by `/setup-pstack`. A missing file or missing line means `inherit-parent`. A missing panel line means three `inherit-parent` seats. Each entry is one of:

- `inherit-parent` (alias `auto`). A native subagent on the parent model. Omit `model`.
- `claude:<model>`. A Claude model: `opus`, `sonnet`, `haiku`, or `fable`.
- `codex:<model>` or `codex:<model>@<effort>`. An OpenAI model through Codex, such as `codex:gpt-6.1-sol@xhigh`.

Run an entry that names your own harness as a native subagent with that model. Claude Code takes `model: opus`. Codex takes `model: gpt-6.1-sol, reasoning_effort: xhigh`. Claude Code subagents take no effort, so ignore `@<effort>` there.

Run an entry that names the other harness headless through its CLI, as a background shell command. Write the brief to a file, since the child can't see your conversation. Inline everything it needs.

```bash
# Claude seat from Codex. Drop --disallowedTools when the seat must write.
claude -p --model opus --disallowedTools Edit,Write,NotebookEdit < brief.md > out.md

# Codex seat from Claude Code. Use -s workspace-write -C <worktree> when the seat must write.
codex exec -m gpt-6.1-sol -c model_reasoning_effort=xhigh -s read-only --skip-git-repo-check -o out.md - < brief.md
```

A CLI child sees only the MCP servers configured for that CLI. If the CLI is missing, not logged in, or fails, rerun that seat as `inherit-parent` and say so. Never block a review on a seat.

## Asking the user

Claude Code uses `AskUserQuestion`. Codex uses `request_user_input` when it is listed, and otherwise asks one plain-text question. Where a skill says AskQuestion, use these.

## Todo list

Claude Code uses its todo or task tools. Codex uses `update_plan`.

## Transcripts

Only read transcripts for the active workspace. Never sweep every project. That reads private chats from unrelated work.

- **Claude Code.** `~/.claude/projects/<slug>/<session-id>.jsonl`. `<slug>` is the absolute cwd with every `/` and `.` replaced by `-`, so `/home/me/proj` becomes `-home-me-proj`. Subagent transcripts sit in `<slug>/<session-id>/subagents/`. The current session is the newest-modified `.jsonl` in the slug dir. Lines carry `type` (`user`, `assistant`, and metadata types) with the text under `message.content`.
- **Codex.** `~/.codex/sessions/YYYY/MM/DD/rollout-<timestamp>-<id>.jsonl`. The first line is `session_meta` whose `payload.cwd` names the workspace. Filter by it: `rg -l --fixed-strings '"cwd":"<abs-path>"' ~/.codex/sessions`. Messages and tool calls are `response_item` lines.

## Wake loops

Use the harness's native loops. Claude Code uses its built-in `/loop` for intervals and `Monitor` for events. Codex uses `/goal` to run until a predicate holds, and its `sleep` tool or a `wait_agent` timeout between checks. Where a playbook says `/loop`, pick the one that fits.

## Skills

User skills live in `~/.agents/skills/`. Codex reads it directly and `~/.claude/skills` points to it. Project skills go in `<repo>/.agents/skills/<name>/`, plus a `<repo>/.claude/skills/<name>` symlink to it so Claude Code finds them too. To author or edit a skill, use the **create-skill** skill.

## Companion skills

Where pstack names a skill that isn't installed, use these.

- `deslop` → the **clean-up** skill.
- `control-ui` / `control-cli` → the project's `verify-*` skill. With none, drive the surface yourself (browser or preview tools for UIs, a real terminal for CLIs), and offer **create-verification-skill**.
- PR-status requests → the Babysit playbook, not `babysit-pr`.
