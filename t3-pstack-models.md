# pstack model configuration (T3). One line per role. Delete a line to fall back to the skill default.
# `inherit-parent` or `auto` as a value: the role runs on the parent chat's model (`delegate_task` omits `target`). Alias entries in a panel list still count toward its fan-out.
# defaults: 3
# budget: medium (high)
feature, refactoring: inherit-parent
bug-fix: inherit-parent
perf-issue: inherit-parent
hillclimb: inherit-parent
judgment and prose: inherit-parent
arena runners: claudeWork/claude-fable-5-2 effort=medium, claudeAgent/claude-opus-5-5 effort=high
arena cross-judge pool: claudeWork/claude-fable-5-2 effort=medium, claudeAgent/claude-opus-5-5 effort=high
swarm workers: inherit-parent
interrogate reviewers: claudeWork/claude-fable-5-2 effort=medium, claudeAgent/claude-opus-5-5 effort=high
session hook: off
