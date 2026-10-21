---
name: sol-loop
description: Use when user says "sol loop"
---

# sol-loop

This is a workflow for making your code changes more correct before (or sometimes after)
filing a PR. tl;dr - use GPT-6.1 Sol to review your code in a loop.

Make the most minimal possible changes to appease the Sol reviewers. Be careful of scope creep and don't be scared to push back.

## Budget
- Default: 3 rounds total. 1st round is full. Later rounds check only changed code and open findings. 
- Extend to 5 only for security, permissions, auth, data loss, or state/concurrency, while a blocker or should stays open with evidence. Or when user asks. 
- Stop early if a round returns only nits. Declined nits or comment, doc, or format-only fixes don't need a new round.
- One reviewer only. Sol must not start subagents or reviewers.
- Keep a ledger: id, severity, outcome, usage if returned. Never guess it.

## 1. Scope
Run `git status --short`. Do not stash, discard or include unrelated changes. Limit review to the change paths if they separate cleanly. Otherwise stop and ask.

Find the base after `git fetch origin`:
- PR: `gh pr view <n> --json baseRefName,headRefOid` Checkout the branch only if clean. Confirm HEAD is the PR head, or ahead only by this change. Base: `git merge-base HEAD origin/<baseRefName>`.
- Local: `git merge-base HEAD origin/<default-branch>`. No remote: a base the user names, or `HEAD` for uncommitted changes only.

The change is base to working tree in those paths, with untracked files.
Use one diff command all rounds. State intent and out-of-scope in 1-2 sentences. Run covering checks. Do not send code this change breaks. Note missing or pre-failing checks in the brief.

Do not edit scoped files while review runs. Wait for the notice; don't poll or start a second reviewer. Timeout, error, or no reply is not approval. On failure, cancel, verify it stopped, and restart the ledger. 

## 2. Answer findings
Check each finding and severity your self. Another path, rare case, or small cost is a nit, whatever label came with it.
- Agree: smallest fix. Prefer deletion or narrow over new lock, cache, helper or option. Fix the case that happened.
- Disagree: say why with evidence (file:line, a test or output).

## 3. Next round
Start one only if budget remains and a blocker or should is open, code behaviour changed or approval does not cover the current behaviour diff. 

## 4. Stop and ship
Agreed: APPROVE on the current behaviour diff, no blocker or should open, no concern of your own. Stuck: an item stays disputed after 2 replies, or budget ends. The user decides. Budget end is not approval. 

Do not push during the loop. 

Report: rounds, model, what Sol changed, diff size before/after, fixed and declined findings with reason, pushed or not.
