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
    return report


if __name__ == "__main__":
    print(json.dumps({"sender_evidence": audit(datetime.now(timezone.utc))}))
