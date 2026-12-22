"""Read evidence of sender activity without starting a sender or printing any message."""
from datetime import datetime, timedelta, timezone
import json
import subprocess
from urllib.parse import urlencode

# The three shared-mailbox workflows each schedule six calls per hour.
WORKFLOWS = {"app-sites": "pitches", "vegas-microworks": "reply-sync", "money-coaching": "reply-sync"}
QUEUE = "https://money-coaching-eight.vercel.app/api/outreach?mode=queue"


def read(command):
    return json.loads(subprocess.run(command, capture_output=True, check=True, timeout=20).stdout)


def label_checks(now, fetch=read):
    """Keep a failed daily sweep open across an in-progress run. Never call the labeling endpoint."""
    result = {}
    for repo in ("vegas-microworks", "money-coaching"):
        endpoint = f"repos/astrojams1/{repo}/actions/workflows/labels-sweep.yml/runs?event=schedule&per_page=7"
        try:
            runs = fetch(["gh", "api", "--method", "GET", endpoint])["workflow_runs"]
            latest = runs[0]
            finished = next((r for r in runs if r["status"] == "completed"), None)
            at = datetime.fromisoformat(latest["created_at"].replace("Z", "+00:00"))
            age = (now - at).total_seconds()
            state = "unknown" if not finished else "passed" if finished["conclusion"] == "success" else "unresolved"
            result[repo] = {"last_result": state, "run": int(finished["run_number"]) if finished else None,
                            "hours_since_start": round(age / 3600, 1), "in_progress": latest["status"] != "completed",
                            "overdue": age > 36 * 3600}
        except (OSError, subprocess.SubprocessError, ValueError, LookupError, TypeError, AttributeError):
            result[repo] = {"last_result": "unavailable"}
    return result


def audit(now, fetch=read):
    # Exclude the current interval. A call can take several minutes to finish.
    end = now.astimezone(timezone.utc).replace(microsecond=0) - timedelta(minutes=10)
    start = end - timedelta(hours=1)
    query = urlencode({"event": "schedule", "status": "success", "per_page": 1,
                       "created": start.strftime("%Y-%m-%dT%H:%M:%SZ") + ".." +
                       (end - timedelta(seconds=1)).strftime("%Y-%m-%dT%H:%M:%SZ")})
    report = {"from": start.isoformat(), "until": end.isoformat(), "expected_per_job": 6,
              "successful_scheduled_runs": {}, "pending_import": {}, "unavailable": []}
    for repo, workflow in WORKFLOWS.items():
        endpoint = f"repos/astrojams1/{repo}/actions/workflows/{workflow}.yml/runs?{query}"
        try:
            count = fetch(["gh", "api", "--method", "GET", endpoint])["total_count"]
            if type(count) is not int or count < 0:
                raise ValueError()
            report["successful_scheduled_runs"][repo] = count
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
            report["unavailable"].append(repo)
    try:
        # Never follow redirects or call the bare endpoint. Only queue mode is needed.
        queue = fetch(["curl", "--disable", "--fail", "--silent", "--max-time", "15", QUEUE])
        if queue["mode"] != "queue" or not isinstance(queue["outbox"]["pending"], list):
            raise ValueError()
        report["pending_import"]["money-coaching"] = len(queue["outbox"]["pending"])
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        report["unavailable"].append("money-coaching queue")
    report["daily_label_checks"] = label_checks(now, fetch)
    return report


if __name__ == "__main__":
    print(json.dumps({"sender_evidence": audit(datetime.now(timezone.utc))}))
