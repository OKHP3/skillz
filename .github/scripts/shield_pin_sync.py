"""Advance the Skillz Shield pin to the newest verified Shield commit on main.

A Shield commit qualifies only when its `contracts` and `live-engines` checks both
succeeded on that exact commit. The pin moves only forward (the candidate must
descend from the current pin) and only when Shield's control code changed, so
documentation-only Shield commits cause no churn here. Standard library only;
uses GH_TOKEN for read-only public API calls.
"""
import json
import os
from pathlib import Path
import re
import sys
from urllib.request import Request, urlopen

SHIELD = "OKHP3/skillz-shield"
WORKFLOW = Path(".github/workflows/skill-security.yml")
PIN = re.compile(r"(OKHP3/skillz-shield@)([0-9a-f]{40})( # [^\n]*)?")
CONTROL = ("action.yml", "entrypoint.py", "skill_security/")
REQUIRED = ("contracts", "live-engines")


def api(path: str):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "OKHP3-skillz-shield-pin-sync"}
    if os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urlopen(Request("https://api.github.com/" + path, headers=headers), timeout=30) as response:
        return json.loads(response.read(8 * 1024 * 1024))


def verified(sha: str, fetch=api) -> bool:
    runs = fetch(f"repos/{SHIELD}/commits/{sha}/check-runs?per_page=100")["check_runs"]
    best = {}
    for run in sorted(runs, key=lambda r: r.get("started_at") or ""):
        name = run["name"].rsplit(" / ", 1)[-1]
        if name in REQUIRED and run["status"] == "completed":
            best[name] = run["conclusion"]
    return all(best.get(name) == "success" for name in REQUIRED)


def current_pin(text: str) -> str:
    pins = {match[2] for match in PIN.finditer(text)}
    if len(pins) != 1:
        raise ValueError("inconsistent-shield-pins")
    return pins.pop()


def candidate(pin: str, fetch=api):
    """Newest verified main commit that descends from the pin and changes control code."""
    for commit in fetch(f"repos/{SHIELD}/commits?sha=main&per_page=30"):
        sha = commit["sha"]
        if sha == pin:
            return None
        if not verified(sha, fetch):
            continue
        compare = fetch(f"repos/{SHIELD}/compare/{pin}...{sha}")
        if compare["status"] != "ahead":
            continue
        if any(f["filename"].startswith(CONTROL) for f in compare.get("files", [])):
            return sha, commit["commit"]["committer"]["date"][:10]
    return None


def rewrite(text: str, sha: str, date: str) -> str:
    return PIN.sub(lambda m: f"{m[1]}{sha} # verified Shield main {date}", text)


def main() -> int:
    text = WORKFLOW.read_text(encoding="utf-8")
    pin = current_pin(text)
    found = candidate(pin)
    changed = found is not None
    if changed:
        sha, date = found
        WORKFLOW.write_text(rewrite(text, sha, date), encoding="utf-8")
        message = f"Advance Skillz Shield to verified {sha[:12]} ({date})"
        print(message)
    else:
        message = f"Skillz Shield pin {pin[:12]} is the newest verified control commit."
        print(message)
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write(f"changed={str(changed).lower()}\nmessage={message}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
