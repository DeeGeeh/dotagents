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
