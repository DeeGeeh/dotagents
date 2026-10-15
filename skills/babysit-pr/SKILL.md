---
name: babysit-pr
description: Monitor a pull request through review and CI. Use when the user asks to monitor, watch, or babysit a PR.
---

# Babysit PR

Use native PR monitoring when the harness provides it. Otherwise execute the bundled watcher with authenticated `gh` and Python 3:

```sh
python3 ~/.agents/skills/babysit-pr/scripts/watch.py PR_URL --state SESSION_DIR/pr-N.json
```

Choose a checkpoint path unique to this session and PR; reuse it after handling each event. The first run returns a snapshot. Later runs wait silently for changed checks, feedback, head/base commits, or PR state. Await process completion using the harness's background notification or blocking wait; do not generate polling loops or repeatedly inspect empty output. Exit 0 means an event to inspect, 1 means monitoring failed, and 124 means the wait expired. Resume the same command as needed. Notifications, missing checks, errors, and timeouts never prove readiness. Read linked feedback and verify it against the latest head before acting.

Only act on checks and comments newer than the latest push. Verify every bot finding against the source before changing code. Fix real findings and CI failures, distinguish repository failures from infrastructure flakes, and reply with a written reason when dismissing false positives.

Keep an eye on changes to main and rebase when needed. If an overlapping PR makes this one obsolete, stop monitoring, report to the user, and ask before closing unless closure was explicitly authorized. If a review bot leaves feedback you believe is not worth addressing, reply and resolve the comment.

Format comments left on Diar's behalf as:

```
[MODEL-SLUG] RESPONDING ON BEHALF OF DIAR
-----

[actual reply]
```

Screenshots and videos help as well. Attach them with whatever the harness already supports; there is no `file-upload` skill.

Do not let review feedback expand the PR beyond the user's original goal. Address real shortcomings, but avoid scope creep at all costs and don't be scared to push back.

If nothing has changed, stay quiet rather than posting filler comments. Stop when the review bots and required checks are green on the latest commit. Merge only when the user explicitly requested it; otherwise report that the PR is ready.
