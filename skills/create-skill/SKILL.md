---
name: create-skill
description: >-
  Create shared Agent Skills. Use when authoring a new skill or asking about
  SKILL.md structure.
---
# Creating Shared Agent Skills

For how to write the text, follow [`writing-for-agents`](../writing-for-agents/SKILL.md). This file covers where a skill goes and what it must contain.

## Gather

Infer the skill from the conversation when it already shows the workflow. Ask only for what is still missing: the task it covers, where it belongs, when it should run, and what the agent would not already know.

If the user includes exact wording to use in the skill, use it **verbatim** in `SKILL.md` (same words, same order). Do not paraphrase, soften, or expand their copy, and do not add unrequested headings or commentary around it.

## Location

| Type | Path | Scope |
|------|------|-------|
| Personal | ~/.agents/skills/skill-name/ | Available across all your projects |
| Project | .agents/skills/skill-name/ | Shared with anyone using the repository |

Keep app-native configuration and skills solely about configuring an app in that app's own directory. Do not modify app-managed built-in skills.

## Frontmatter

- `name`: max 64 characters, lowercase letters, numbers and hyphens only.
- `description`: max 1024 characters, non-empty, third person.
- `disable-model-invocation: true` by default, so the skill only loads when named explicitly. Omit it only when the agent should auto-invoke from ambient context.

## Files

- Keep `SKILL.md` under 500 lines. Put detail that only some runs need in separate files.
- Link every reference file directly from `SKILL.md`, one level deep.
- For a bundled script, say whether the agent should run it or read it.

## Check

Confirm that every file the skill links to exists and that the skill shows up in a new session.
