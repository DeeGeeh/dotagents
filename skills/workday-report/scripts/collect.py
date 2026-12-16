#!/usr/bin/env python3
"""Print Diar's commits, PRs and Claude turns in a time window.

Usage: collect.py SINCE [UNTIL]   (local ISO times, e.g. 2026-12-14T17:35)
"""
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HOME = Path.home()
WORK_REPOS = HOME / "legit/repos"
PERSONAL = HOME / "Repos"
T3_WORKTREES = HOME / ".t3/worktrees"
AUTHOR = "Diar"
REPLY_CHARS = 350


def run(*cmd):
    """Return stdout, or None after printing why the command failed."""
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    except (OSError, subprocess.TimeoutExpired) as error:
        print(f"!! {' '.join(cmd[:5])}: {error}")
        return None
    if done.returncode:
        print(f"!! {' '.join(cmd[:5])}: {done.stderr.strip()[:200]}")
        return None
    return done.stdout.strip()


def show_repo(repo, since, until):
    print(f"\n## repo {repo.name}")
    git = ("git", "-C", str(repo))
    remote = run(*git, "remote")
    if remote:
        run(*git, "fetch", "--all", "-q")
    # Branches and remotes only: --all would include T3's checkpoint refs.
    log = run(*git, "log", "--branches", "--remotes", "--no-merges", f"--author={AUTHOR}",
              f"--since={since.isoformat()}", f"--until={until.isoformat()}",
              "--date=format-local:%m-%d %H:%M", "--pretty=%h %ad %s")
    for line in (log or "").splitlines():
        sha = line.split()[0]
        on_main = subprocess.run([*git, "merge-base", "--is-ancestor", sha, "origin/main"],
                                 capture_output=True).returncode == 0
        print(f"commit [{'main' if on_main else 'not on main'}] {line}")
    dirty = run(*git, "status", "--porcelain")
    if dirty:
        print(f"uncommitted: {len(dirty.splitlines())} paths (the work shows up in the Claude turns)")
    if not remote:
        return
    slug = re.sub(r"^.*github\.com[:/]|\.git$", "", run(*git, "remote", "get-url", "origin") or "")
    found = run("gh", "pr", "list", "-R", slug, "--author", "@me", "--state", "all",
                "--search", f"updated:>={since.astimezone(timezone.utc):%Y-%m-%dT%H:%M:%SZ}", "--json",
                "number,title,state,isDraft,baseRefName,mergeable,createdAt,mergedAt,url")
    for pr in json.loads(found or "[]"):
        state = "DRAFT" if pr["isDraft"] else pr["state"]
        merge = f" {pr['mergeable']}" if pr["state"] == "OPEN" else ""
        print(f"PR #{pr['number']} {state}{merge} into {pr['baseRefName']} "
              f"(created {pr['createdAt']}, merged {pr['mergedAt']}) {pr['title']} {pr['url']}")


def is_work(cwd, repos):
    path = Path(cwd)
    if path.is_relative_to(PERSONAL):
        return False
    if path.is_relative_to(T3_WORKTREES):
        return path.relative_to(T3_WORKTREES).parts[:1] in {(name,) for name in repos}
    return True


def text_of(entry):
    content = entry.get("message", {}).get("content")
    if isinstance(content, list):
        content = " ".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
    if not isinstance(content, str):
        return ""
    content = re.sub(r"<(t3_context|assistant_citations|system-reminder)\b.*?</\1>",
                     lambda m: " ".join(re.findall(r'"comment": "(.*?)"', m[0])), content, flags=re.S)
    return " ".join(content.split())


def show_sessions(since, until, repos):
    seen = set()  # forked sessions repeat their parent's entries
    for path in sorted(HOME.glob(".claude*/projects/*/*.jsonl"), key=lambda p: p.stat().st_mtime):
        if path.stat().st_mtime < since.timestamp():
            continue
        lines, reply, cwd = [], "", ""
        for raw in path.open(errors="ignore"):
            try:
                entry = json.loads(raw)
            except ValueError:
                continue
            # A fork copies its parent's entries under new uuids and keeps the original in forkedFrom.
            key = (entry.get("forkedFrom") or {}).get("messageUuid") or entry.get("uuid")
            if (entry.get("type") not in ("user", "assistant") or entry.get("isMeta")
                    or entry.get("isSidechain") or entry.get("isCompactSummary")
                    or not entry.get("timestamp") or key in seen):
                continue
            when = datetime.fromisoformat(entry["timestamp"].replace("Z", "+00:00")).astimezone()
            if not since <= when <= until:
                continue
            seen.add(key)
            cwd = cwd or entry.get("cwd", "")
            text = text_of(entry)
            if not text or text.startswith(("<task-notification", "<local-command", "This session is being continued")):
                continue
            if entry["type"] == "assistant":
                reply = text
                continue
            if reply:
                lines.append(f"    -> {reply[:REPLY_CHARS]}")
                reply = ""
            lines.append(f"{when:%m-%d %H:%M} {text[:300]}")
        if reply:
            lines.append(f"    -> {reply[:REPLY_CHARS]}")
        if lines and is_work(cwd, repos) and "<command-name>/workday-report" not in lines[0]:
            print(f"\n## session {cwd}\n{path}")
            print("\n".join(lines))


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    since = datetime.fromisoformat(sys.argv[1]).astimezone()
    until = datetime.fromisoformat(sys.argv[2]).astimezone() if len(sys.argv) == 3 else datetime.now().astimezone()
    if since >= until:
        sys.exit(f"SINCE {since} is not before UNTIL {until}")
    print(f"# {since:%Y-%m-%d %H:%M} to {until:%Y-%m-%d %H:%M}")
    repos = [p.parent for p in sorted(WORK_REPOS.glob("*/.git"))]
    for repo in repos:
        show_repo(repo, since, until)
    show_sessions(since, until, {r.name for r in repos})


main()
