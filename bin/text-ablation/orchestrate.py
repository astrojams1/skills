#!/usr/bin/env python3
"""Run the full pre-registered ablation for many repos with a worker pool.

  orchestrate.py <repo> [<repo> ...] [--jobs N]

Per repo: 9 replicates interleaved A,B,C,A,B,C,A,B,C (protocol), leak audit, one re-run of each leaking
run, blinded judge, score. Replicates of different repos run in parallel (N workers, default 4)."""
import json, os, subprocess, sys, threading, queue, time

HOME = "/Volumes/ssd/projects/agent-text-audit"
H = os.path.join(HOME, "harness", "ablate.py")


def log(repo, msg):
    with open(os.path.join(HOME, "ablation", repo, "log.txt"), "a") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def design(repo):
    d = os.path.join(HOME, "ablation", repo, "design")
    return os.path.join(d, "spec.json"), os.path.join(d, "task.json")


def tasks_of(repo):
    d = os.path.join(HOME, "ablation", repo, "design")
    return sorted(os.path.join(d, f) for f in os.listdir(d) if f.startswith("task") and f.endswith(".json"))


def run_one(repo, spec, task, cond, rep):
    p = subprocess.run([sys.executable, H, "run", spec, task, cond, str(rep)], capture_output=True, text=True)
    log(repo, f"run {os.path.basename(task)} {cond}{rep} rc={p.returncode} {p.stdout.strip()[-300:]} {p.stderr.strip()[-300:]}")


def main():
    args = sys.argv[1:]
    jobs = 4
    if "--jobs" in args:
        i = args.index("--jobs"); jobs = int(args[i + 1]); del args[i:i + 2]
    serial = set()
    if "--serial" in args:  # repos whose replicates must never overlap (fixed ports, shared build paths, size)
        i = args.index("--serial"); serial = set(args[i + 1].split(",")); del args[i:i + 2]
    locks = {r: threading.Lock() for r in serial}
    repos = args
    q = queue.Queue()

    def finished(repo):  # resume: replicates already in the key and not superseded are not run again
        d = os.path.join(HOME, "ablation", repo, "sealed")
        sup = {json.loads(l)["runid"] for l in open(os.path.join(d, "superseded.jsonl"))} \
            if os.path.exists(os.path.join(d, "superseded.jsonl")) else set()
        keys = [json.loads(l) for l in open(os.path.join(d, "key.jsonl"))] if os.path.exists(os.path.join(d, "key.jsonl")) else []
        return {(k["task"], k["cond"], k["rep"]) for k in keys if k["runid"] not in sup}
    for rep in (1, 2, 3):
        for repo in repos:
            spec, _ = design(repo)
            done = finished(repo)
            for task in tasks_of(repo):
                tid = json.load(open(task))["id"]
                for cond in "ABC":
                    if (tid, cond, rep) not in done:
                        q.put((repo, spec, task, cond, rep))
    for repo in repos:
        spec, _ = design(repo)
        if os.path.exists(os.path.join(HOME, "ablation", repo, "conditions", "A.tar")):
            log(repo, "resume: keeping existing conditions")
            continue
        subprocess.run([sys.executable, H, "build", spec], capture_output=True, text=True)
        log(repo, "built conditions")

    def worker():
        while True:
            try:
                item = q.get_nowait()
            except queue.Empty:
                return
            try:
                lock = locks.get(item[0])
                if lock:
                    with lock:
                        run_one(*item)
                else:
                    run_one(*item)
            finally:
                q.task_done()
    ts = [threading.Thread(target=worker) for _ in range(jobs)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    # leak audit and one re-run per leaking run
    for repo in repos:
        spec, _ = design(repo)
        for task in tasks_of(repo):  # amendment 5: re-probe timed-out probes one at a time
            p = subprocess.run([sys.executable, H, "reprobe", repo, spec, task], capture_output=True, text=True)
            log(repo, "reprobe: " + (p.stdout.strip()[-1500:] or "none") + p.stderr[-300:])
        subprocess.run([sys.executable, H, "audit", repo], capture_output=True, text=True)
        audit = json.load(open(os.path.join(HOME, "ablation", repo, "audit.json")))
        key = {json.loads(l)["runid"]: json.loads(l) for l in open(os.path.join(HOME, "ablation", repo, "sealed", "key.jsonl"))}
        sup = os.path.join(HOME, "ablation", repo, "sealed", "superseded.jsonl")
        for row in audit:
            if row["leak"] and row["runid"] in key:
                k = key[row["runid"]]
                task = [t for t in tasks_of(repo) if json.load(open(t))["id"] == k["task"]][0]
                with open(sup, "a") as f:
                    f.write(json.dumps({"runid": row["runid"], "reason": "leak", "outside": row["outside_paths"][:10]}) + "\n")
                log(repo, f"leak in {row['runid']} -> re-run {k['cond']}{k['rep']}")
                run_one(repo, spec, task, k["cond"], k["rep"])
        subprocess.run([sys.executable, H, "audit", repo], capture_output=True, text=True)
        for task in tasks_of(repo):
            p = subprocess.run([sys.executable, H, "judge", repo, task], capture_output=True, text=True)
            log(repo, f"judged {os.path.basename(task)}: {p.returncode} {p.stderr[-300:]}")
        p = subprocess.run([sys.executable, H, "score", repo], capture_output=True, text=True)
        log(repo, "scored:\n" + p.stdout[-3000:] + p.stderr[-1000:])


if __name__ == "__main__":
    main()
