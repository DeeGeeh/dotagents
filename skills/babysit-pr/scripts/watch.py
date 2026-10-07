import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time


def api(endpoint, deadline, paginate=False):
    command = ["gh", "api", endpoint]
    if paginate:
        command += ["--paginate", "--slurp"]
    result = subprocess.run(
        command, check=True, capture_output=True, text=True,
        timeout=max(0.01, min(30, deadline - time.monotonic())),
    )
    return json.loads(result.stdout)


def snapshot(repo, number, deadline):
    endpoint = f"repos/{repo}/pulls/{number}"
    pull = api(endpoint, deadline)
    head = pull["head"]["sha"]
    result = {
        "head": head, "base": pull["base"]["sha"],
        "state": pull["state"], "checks": {}, "feedback": {},
    }
    for page in api(f"repos/{repo}/commits/{head}/check-runs?per_page=100", deadline, True):
        for check in page["check_runs"]:
            result["checks"][f"check:{check['id']}"] = {
                "name": check["name"], "status": check["status"],
                "conclusion": check["conclusion"], "url": check["html_url"],
            }
    for page in api(f"repos/{repo}/commits/{head}/status?per_page=100", deadline, True):
        for status in page["statuses"]:
            result["checks"][f"status:{status['context']}"] = {
                "name": status["context"], "status": status["state"],
                "url": status["target_url"],
            }
    for kind, path in (
        ("comment", f"repos/{repo}/issues/{number}/comments"),
        ("inline", f"{endpoint}/comments"),
        ("review", f"{endpoint}/reviews"),
    ):
        for page in api(f"{path}?per_page=100", deadline, True):
            for item in page:
                result["feedback"][f"{kind}:{item['id']}"] = {
                    "url": item["html_url"], "author": item["user"]["login"],
                    "updated_at": item.get("updated_at", item.get("submitted_at")),
                    "commit": item.get("commit_id"), "state": item.get("state"),
                    "digest": hashlib.sha256((item["body"] or "").encode()).hexdigest(),
                }
    latest = api(endpoint, deadline)
    if (latest["head"]["sha"], latest["base"]["sha"], latest["state"]) != (
        head, result["base"], result["state"],
    ):
        raise ValueError("PR changed during the read; retrying a consistent snapshot")
    return result


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as file:
        temporary = Path(file.name)
        try:
            json.dump(data, file)
            file.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description="Wait for a PR change, never declare it ready.")
    parser.add_argument("pr", help="https://github.com/OWNER/REPO/pull/NUMBER")
    parser.add_argument("--state", required=True, type=Path, help="Checkpoint unique to this session and PR")
    parser.add_argument("--interval", type=float, default=60, help="Poll interval in seconds (default: 60)")
    parser.add_argument("--timeout", type=float, default=1800, help="Wait limit in seconds (default: 1800)")
    args = parser.parse_args()
    match = re.fullmatch(r"https://github\.com/([\w.-]+/[\w.-]+)/pull/([1-9]\d*)/?", args.pr)
    if not match or not 0 < args.interval <= 3600 or not 0 < args.timeout <= 86400:
        parser.error("Use a GitHub PR URL, interval in (0, 3600], and timeout in (0, 86400].")
    repo, number = match.groups()
    pr = args.pr.rstrip("/")
    previous = None
    if args.state.exists():
        saved = json.loads(args.state.read_text())
        if saved["pr"] != pr:
            raise ValueError("Checkpoint belongs to another PR; choose a separate --state path")
        previous = saved["snapshot"]
        if not isinstance(previous, dict) or not {"head", "base", "state", "checks", "feedback"} <= previous.keys():
            raise ValueError("Invalid checkpoint; choose a new --state path")
    deadline = time.monotonic() + args.timeout
    failures = 0
    while time.monotonic() < deadline:
        try:
            current = snapshot(repo, number, deadline)
        except (subprocess.SubprocessError, ValueError, KeyError, TypeError) as error:
            failures += 1
            if failures == 3:
                detail = error.stderr if isinstance(error, subprocess.CalledProcessError) else str(error)
                print(json.dumps({"event": "error", "detail": detail}), flush=True)
                return 1
            time.sleep(max(0, min(5, deadline - time.monotonic())))
            continue
        failures = 0
        if current != previous or current["state"] == "closed":
            event = {
                "event": "snapshot" if previous is None else "changed",
                "pr": pr, "head": current["head"], "state": current["state"],
            }
            for key, value in current.items():
                old = previous.get(key) if previous else None
                if value == old:
                    continue
                if isinstance(value, dict):
                    event[key] = {
                        name: {k: v for k, v in item.items() if k != "digest"}
                        for name, item in value.items() if item != (old or {}).get(name)
                    }
                    event[f"removed_{key}"] = sorted((old or {}).keys() - value.keys())
                else:
                    event[key] = value
            save(args.state, {"pr": pr, "snapshot": current})
            print(json.dumps(event), flush=True)
            return 0
        time.sleep(max(0, min(args.interval, deadline - time.monotonic())))
    print(json.dumps({"event": "timeout", "pr": pr}), flush=True)
    return 124


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"event": "error", "detail": str(error)}), flush=True)
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
