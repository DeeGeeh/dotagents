from contextlib import redirect_stdout
from copy import deepcopy
import io
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from unittest.mock import patch


def test_watch_flow():
    url = "https://github.com/example/project/pull/7"
    pull = {"head": {"sha": "a"}, "base": {"sha": "base"}, "state": "open"}
    checks = [{"check_runs": [{
        "id": 1, "name": "Tests", "status": "in_progress", "conclusion": None,
        "html_url": f"{url}/checks/1",
    }]}, {"check_runs": [{
        "id": 2, "name": "Review", "status": "queued", "conclusion": None,
        "html_url": f"{url}/checks/2",
    }]}]
    comments = [[], [{
        "id": 3, "body": "First review", "html_url": f"{url}#comment-3",
        "user": {"login": "reviewer"}, "updated_at": "2026-10-07T00:00:00Z",
    }]]
    reviews = [[{
        "id": 4, "body": "Please fix", "html_url": f"{url}#review-4",
        "user": {"login": "reviewer"}, "commit_id": "a", "state": "CHANGES_REQUESTED",
        "submitted_at": "2026-10-07T00:00:00Z",
    }]]
    failures = []
    race = []

    def transport(command, **kwargs):
        if failures:
            raise failures.pop(0)
        endpoint = command[2].split("?")[0]
        if endpoint.endswith("/pulls/7"):
            data = race.pop(0) if race else pull
        elif endpoint.endswith("/check-runs"):
            data = checks
        elif endpoint.endswith("/status"):
            data = [{"statuses": [{"context": "Legacy CI", "state": "pending", "target_url": None}]}]
        elif endpoint.endswith("/issues/7/comments"):
            data = comments
        elif endpoint.endswith("/pulls/7/comments"):
            data = [[]]
        elif endpoint.endswith("/reviews"):
            data = reviews
        else:
            raise AssertionError(endpoint)
        if isinstance(data, list) and "--paginate" not in command:
            data = data[:1]
        if isinstance(data, list) and "--slurp" not in command:
            output = "\n".join(json.dumps(page) for page in data)
        else:
            output = json.dumps(data)
        return subprocess.CompletedProcess(command, 0, output, "")

    with tempfile.TemporaryDirectory() as directory:
        state = Path(directory) / "state.json"

        def run(pr=url):
            clock = [0]
            output = io.StringIO()

            def sleep(seconds):
                clock[0] += seconds

            argv = ["watch.py", pr, "--state", str(state), "--interval", "1", "--timeout", "20"]
            with patch.object(sys, "argv", argv), patch("subprocess.run", transport), \
                    patch("time.monotonic", lambda: clock[0]), patch("time.sleep", sleep), \
                    redirect_stdout(output):
                try:
                    runpy.run_path(str(Path(__file__).with_name("watch.py")), run_name="__main__")
                except SystemExit as error:
                    code = error.code
            lines = output.getvalue().splitlines()
            assert len(lines) == 1, lines
            return code, json.loads(lines[0])

        code, event = run()
        assert code == 0 and event["event"] == "snapshot"
        assert event["checks"]["check:1"]["status"] == "in_progress"
        assert "check:2" in event["checks"] and "status:Legacy CI" in event["checks"]
        assert "comment:3" in event["feedback"] and "review:4" in event["feedback"]
        checkpoint = state.read_bytes()
        code, event = run()
        assert code == 124 and event["event"] == "timeout"
        assert state.read_bytes() == checkpoint

        failures.extend(subprocess.CalledProcessError(1, "gh", stderr="offline") for _ in range(3))
        code, event = run()
        assert code == 1 and event["event"] == "error"
        assert state.read_bytes() == checkpoint

        failures.append(subprocess.CalledProcessError(1, "gh", stderr="temporary failure"))
        comments[1][0]["body"] = "Edited review"
        code, event = run()
        assert code == 0 and set(event["feedback"]) == {"comment:3"}
        assert "checks" not in event

        checks[1]["check_runs"][0].update(status="completed", conclusion="failure")
        code, event = run()
        assert code == 0 and event["checks"]["check:2"]["conclusion"] == "failure"
        assert "feedback" not in event

        old = deepcopy(pull)
        pull["head"]["sha"] = "b"
        checks[0]["check_runs"][0].update(status="completed", conclusion="success")
        race.extend([old, deepcopy(pull)])
        code, event = run()
        assert code == 0 and event["head"] == "b"
        assert json.loads(state.read_text())["snapshot"]["head"] == "b"

        reviews[0][0]["state"] = "DISMISSED"
        code, event = run()
        assert code == 0 and event["feedback"]["review:4"]["state"] == "DISMISSED"
        checkpoint = state.read_bytes()
        code, event = run(url.replace("/7", "/8"))
        assert code == 1 and event["event"] == "error"
        assert state.read_bytes() == checkpoint

        pull["state"] = "closed"
        code, event = run()
        assert code == 0 and event["state"] == "closed"


if __name__ == "__main__":
    test_watch_flow()
    print("watcher flow passed")
