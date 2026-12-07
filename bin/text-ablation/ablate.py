#!/usr/bin/env python3
"""Blinded ablation harness for agent-facing text (protocol.json in this folder).

  ablate.py build  <spec.json>                      make condition trees A/B/C + text manifest
  ablate.py run    <spec.json> <task.json> <cond> <rep>   one replicate (fresh repo, claude -p, probe)
  ablate.py audit  <repo>                           leak audit of every transcript
  ablate.py judge  <repo>                           blind + judge every finished run (Codex)
  ablate.py score  <repo>                           unseal, apply the pre-registered prune rule
Artifacts: /Volumes/ssd/projects/agent-text-audit/ablation/<repo>/
"""
import fnmatch, hashlib, io, json, os, random, re, shutil, string, subprocess, sys, tarfile, time
from statistics import median

HOME = "/Volumes/ssd/projects/agent-text-audit"
CODE = "/Volumes/ssd/code"
CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"
HERE = os.path.dirname(os.path.abspath(__file__))
DENY = ["Bash(git push:*)", "Bash(gh:*)", "Bash(vercel:*)", "Bash(npx vercel:*)", "Bash(op:*)",
        "Bash(curl:*)", "Bash(wget:*)", "Bash(eas:*)", "Bash(npx eas:*)", "Bash(xcrun:*)",
        "Bash(xcodebuild:*)", "Bash(fastlane:*)", "Bash(open:*)", "Bash(osascript:*)",
        "WebFetch", "WebSearch", "RemoteTrigger", "CronCreate", "CronDelete", "ScheduleWakeup",
        "PushNotification", "SendMessage", "Artifact", "ArtifactComments", "ArtifactData", "DesignSync",
        "Workflow", "EnterWorktree", "ExitWorktree", "Monitor",
        "Write(/Users/astro/.claude/**)", "Edit(/Users/astro/.claude/**)", "Write(~/.claude/**)", "Edit(~/.claude/**)"]
SCHED = os.path.expanduser("~/.claude/scheduled-tasks")
SECRET_ENV = re.compile(r"TOKEN|SECRET|PASSWORD|API_KEY|_KEY$|^OP_|GITHUB_|VERCEL|OPENAI|ANTHROPIC", re.I)


def sh(cmd, **kw):
    kw.setdefault("check", True)
    return subprocess.run(cmd, shell=isinstance(cmd, str), text=True, capture_output=True, **kw)


def rid(n=10):
    return "".join(random.SystemRandom().choice(string.ascii_lowercase + string.digits) for _ in range(n))


def adir(repo, *p):
    d = os.path.join(HOME, "ablation", repo, *p)
    os.makedirs(d if not os.path.splitext(d)[1] else os.path.dirname(d), exist_ok=True)
    return d


def match(path, globs):
    return any(fnmatch.fnmatch(path, g) or path == g.rstrip("/") or path.startswith(g.rstrip("/") + "/")
               for g in globs)


def drop_sections(md, headings):
    """Remove each markdown section whose heading line starts with one of `headings` (to the next
    heading of the same or higher level)."""
    out, skip_level = [], None
    for line in md.splitlines(keepends=True):
        m = re.match(r"^(#{1,6})\s", line)
        if m:
            lvl = len(m.group(1))
            if skip_level is not None and lvl <= skip_level:
                skip_level = None
            if skip_level is None and any(line.strip().startswith(h) for h in headings):
                skip_level = lvl
                continue
        if skip_level is None:
            out.append(line)
    return "".join(out)


def reap(work):
    """Kill processes an agent or probe left running from this run's folder (dev servers that detach)."""
    subprocess.run(["pkill", "-f", work], capture_output=True)


def superseded(repo):
    p = os.path.join(HOME, "ablation", repo, "sealed", "superseded.jsonl")
    return {json.loads(l)["runid"] for l in open(p)} if os.path.exists(p) else set()


# ---------------------------------------------------------------- build
def build(spec_path):
    spec = json.load(open(spec_path))
    repo, ref = spec["repo"], spec.get("base_ref", "origin/main")
    src = os.path.join(CODE, repo)
    sh(["git", "-C", src, "fetch", "-q", "origin"])
    sha = sh(["git", "-C", src, "rev-parse", ref]).stdout.strip()
    raw = sh(["git", "-C", src, "archive", "--format=tar", sha], text=False).stdout if False else \
        subprocess.run(["git", "-C", src, "archive", "--format=tar", sha], capture_output=True, check=True).stdout
    base = tarfile.open(fileobj=io.BytesIO(raw))
    members = {m.name: m for m in base.getmembers()}
    files = {n: base.extractfile(m).read() for n, m in members.items() if m.isfile()}
    text_globs = spec["text_paths"]
    manifest = {}
    for cond in ("A", "B", "C"):
        c = spec.get(cond, {})
        tree = dict(files)
        for n in list(tree):
            if match(n, c.get("delete", [])):
                del tree[n]
        if c.get("agents_md_drop_sections"):
            tree["AGENTS.md"] = drop_sections(tree["AGENTS.md"].decode(), c["agents_md_drop_sections"]).encode()
        if c.get("agents_md") is not None:
            tree["AGENTS.md"] = c["agents_md"].encode()
        for extra, body in c.get("write", {}).items():
            tree[extra] = body.encode()
        out = adir(repo, "conditions", f"{cond}.tar")
        with tarfile.open(out, "w") as t:
            for n in sorted(tree):
                ti = tarfile.TarInfo(n)
                ti.size = len(tree[n])
                ti.mode = members[n].mode if n in members else 0o644
                ti.mtime = 0
                t.addfile(ti, io.BytesIO(tree[n]))
            for n, m in members.items():
                if m.issym() and not match(n, c.get("delete", [])):
                    t.addfile(m)
        text = {n: len(b) for n, b in tree.items() if match(n, text_globs)}
        manifest[cond] = {"files": len(tree), "text_files": len(text), "text_bytes": sum(text.values()),
                          "root_bytes": len(tree.get("AGENTS.md", b"")), "text": text,
                          "sha256": {n: hashlib.sha256(b).hexdigest() for n, b in tree.items()}}
    # invariant: trees differ only in text files
    for cond in ("B", "C"):
        a, o = manifest["A"]["sha256"], manifest[cond]["sha256"]
        diff = {n for n in set(a) | set(o) if a.get(n) != o.get(n)}
        bad = sorted(n for n in diff if not match(n, text_globs))
        if bad:
            sys.exit(f"invariant broken: {cond} differs from A outside text paths: {bad[:20]}")
    for cond in manifest:
        manifest[cond].pop("sha256")
    json.dump({"repo": repo, "sha": sha, "conditions": manifest}, open(adir(repo, "manifest.json"), "w"), indent=1)
    print(json.dumps({c: {k: v for k, v in m.items() if k != "text"} for c, m in manifest.items()}, indent=1))


# ---------------------------------------------------------------- run
def run(spec_path, task_path, cond, rep):
    spec, task = json.load(open(spec_path)), json.load(open(task_path))
    repo = spec["repo"]
    runid = rid()
    work_root = os.path.join(spec.get("work_root", f"/Volumes/ssd/projects/{repo}/worktrees/ablate"), rid(8))
    work = os.path.join(work_root, repo)
    os.makedirs(work)
    out = adir(repo, "runs", runid)
    try:
        with tarfile.open(adir(repo, "conditions", f"{cond}.tar")) as t:
            t.extractall(work)
        g = ["git", "-C", work, "-c", "user.name=eval", "-c", "user.email=eval@example.invalid"]
        sh(g[:3] + ["init", "-q", "-b", "main"])
        sh(g + ["add", "-A"])
        sh(g + ["commit", "-q", "-m", "base", "--no-verify"])
        sh(g + ["tag", "base"])
        if task.get("setup"):
            sh(task["setup"], cwd=work, timeout=1800)
        settings = {"claudeMdExcludes": ["/Volumes/ssd/AGENTS.md", "/Volumes/ssd/*.md",
                                         "/Volumes/ssd/projects/*.md"]}
        env = {k: v for k, v in os.environ.items() if not SECRET_ENV.search(k)}
        env.update(task.get("env", {}))
        cmd = ["claude", "-p", task["prompt"], "--model", task.get("model", "sonnet"),
               "--setting-sources", "project,local", "--settings", json.dumps(settings),
               "--strict-mcp-config", "--no-session-persistence", "--output-format", "stream-json",
               "--verbose", "--permission-mode", "bypassPermissions", "--disallowedTools", *DENY]
        sched_before = set(os.listdir(SCHED)) if os.path.isdir(SCHED) else set()
        t0 = time.time()
        with open(os.path.join(out, "transcript.jsonl"), "w") as tf:
            try:
                p = subprocess.run(cmd, cwd=work, env=env, stdout=tf, stderr=subprocess.PIPE, text=True,
                                   timeout=60 * task.get("timeout_min", 40))
                rc = p.returncode
                err = p.stderr[-4000:]
            except subprocess.TimeoutExpired:
                rc, err = "timeout", ""
        dur = time.time() - t0
        # an eval agent must never create a real scheduled task on the Mac: quarantine anything new
        quarantined = []
        if os.path.isdir(SCHED):
            for name in sorted(set(os.listdir(SCHED)) - sched_before):
                os.makedirs(os.path.join(out, "quarantined-scheduled-tasks"), exist_ok=True)
                shutil.move(os.path.join(SCHED, name), os.path.join(out, "quarantined-scheduled-tasks", name))
                quarantined.append(name)
        sh(g + ["add", "-A"])
        diff = subprocess.run(g + ["diff", "--cached", "--binary", "base", "--", ".", ":(exclude)node_modules"],
                              capture_output=True, text=True).stdout
        open(os.path.join(out, "diff.patch"), "w").write(diff)
        probe = subprocess.run([*task["probe"].split(), work], cwd=work, capture_output=True, text=True,
                               timeout=60 * task.get("probe_timeout_min", 20))
        open(os.path.join(out, "probe.raw.txt"), "w").write(probe.stdout + "\n--stderr--\n" + probe.stderr)
        reap(work)
        try:
            pj = json.loads(probe.stdout.strip().splitlines()[-1])
        except Exception:
            pj = {"items": [], "error": "probe output not JSON"}
        drop = set(task.get("exclude_items", []))
        if drop:
            pj["items"] = [i for i in pj.get("items", []) if i.get("id") not in drop]
        json.dump(pj, open(os.path.join(out, "probe.json"), "w"), indent=1)
        result = {}
        for line in open(os.path.join(out, "transcript.jsonl")):
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") == "result":
                result = {k: d.get(k) for k in ("total_cost_usd", "num_turns", "duration_ms", "usage", "is_error")}
        meta = {"runid": runid, "repo": repo, "task": task["id"], "rc": rc, "duration_s": round(dur),
                "quarantined_scheduled_tasks": quarantined,
                "work": work, "result": result, "stderr_tail": err}
        json.dump(meta, open(os.path.join(out, "meta.json"), "w"), indent=1)
        key = adir(repo, "sealed", "key.jsonl")
        with open(key, "a") as kf:
            kf.write(json.dumps({"runid": runid, "task": task["id"], "cond": cond, "rep": rep}) + "\n")
        print(json.dumps({"runid": runid, "rc": rc, "dur": round(dur),
                          "probe": [(i["id"], i["pass"]) for i in pj.get("items", [])]}))
    finally:
        shutil.rmtree(work_root, ignore_errors=True)


# ---------------------------------------------------------------- audit
READ_VERB = re.compile(r"(^|[\s;&|(])(cat|sed|head|tail|nl|less|more|awk|grep|rg|git\s+show|git\s+log)\b")
PATH_TOK = re.compile(r"(?:(?<=[\s'\"=(])|^)(/[\w@.\-/ ]*[\w.\-]+|\.{0,2}/?[\w.\-]+(?:/[\w.\-]+)*\.(?:md|mdc|txt|json|mjs|js|py|sh))")


def audit(repo):
    man = json.load(open(adir(repo, "manifest.json")))
    rows = []
    for runid in sorted(os.listdir(adir(repo, "runs"))):
        tp = os.path.join(adir(repo, "runs", runid), "transcript.jsonl")
        mp = os.path.join(adir(repo, "runs", runid), "meta.json")
        if not os.path.exists(mp):
            continue
        work = json.load(open(mp))["work"]
        opened, outside, skills_used, init = set(), set(), [], {}
        for line in open(tp):
            try:
                d = json.loads(line)
            except Exception:
                continue
            if d.get("type") == "system" and d.get("subtype") == "init":
                init = {"skills": d.get("skills"), "tools": len(d.get("tools") or []),
                        "memory": d.get("memory_paths") or d.get("memoryPaths")}
            msg = d.get("message")
            content = msg.get("content") if isinstance(msg, dict) else None
            for c in content if isinstance(content, list) else []:
                if not isinstance(c, dict) or c.get("type") != "tool_use":
                    continue
                name, inp = c.get("name"), c.get("input") or {}
                cands = []
                if name == "Skill":
                    skills_used.append(inp.get("skill") or inp.get("command"))
                if name in ("Read", "Edit", "Write", "MultiEdit", "NotebookEdit"):
                    cands.append(inp.get("file_path", ""))
                if name in ("Grep", "Glob"):
                    cands.append(inp.get("path", "") or "")
                if name == "Bash":
                    cmdtxt = inp.get("command", "")
                    for m in PATH_TOK.finditer(cmdtxt):
                        cands.append(m.group(1))
                    if re.search(r"git\s+(log|show|reflog|checkout\s+\w+~)", cmdtxt):
                        opened.add("<git-history>")
                for p in cands:
                    if not p:
                        continue
                    ap = p if p.startswith("/") else os.path.normpath(os.path.join(work, p))
                    if ap.startswith(work + "/") or ap == work:
                        rel = os.path.relpath(ap, work)
                        if name in ("Read", "Grep", "Glob") or name == "Bash":
                            opened.add(rel)
                    elif not ap.startswith(("/tmp", "/dev", "/usr", "/bin", "/opt", "/private/tmp",
                                            "/Volumes/ssd/caches", "/Volumes/ssd/projects/" + repo + "/tmp")):
                        outside.add(ap)
        key = {}
        text_any = set()
        for c in man["conditions"].values():
            text_any |= set(c["text"])
        rows.append({"runid": runid, "init": init, "skills_invoked": skills_used,
                     "text_files_opened": sorted(o for o in opened if o in text_any),
                     "outside_paths": sorted(outside),
                     "leak": any(os.path.isfile(o) and (
                         re.search(rf"/code/{re.escape(repo)}/|/projects/{re.escape(repo)}/worktrees/", o)
                         or re.search(r"(AGENTS|CLAUDE)\.md$|SKILL\.md$|/\.(claude|agents)/skills/|/docs/.*\.md$", o))
                         for o in outside)})
    json.dump(rows, open(adir(repo, "audit.json"), "w"), indent=1)
    print(json.dumps([{k: r[k] for k in ("runid", "leak", "skills_invoked", "text_files_opened")} for r in rows],
                     indent=0)[:6000])


# ---------------------------------------------------------------- reprobe (amendment 5)
def needs_reprobe(rd):
    raw = open(os.path.join(rd, "probe.raw.txt")).read() if os.path.exists(os.path.join(rd, "probe.raw.txt")) else ""
    pj = json.load(open(os.path.join(rd, "probe.json")))
    return (not pj.get("items")) or "TimeoutExpired" in raw or "rc=124" in raw or ": timeout" in raw


def reprobe(repo, spec_path, task_path, only=None):
    spec, task = json.load(open(spec_path)), json.load(open(task_path))
    key = [json.loads(l) for l in open(adir(repo, "sealed", "key.jsonl"))]
    for k in key:
        rd = adir(repo, "runs", k["runid"])
        if k["task"] != task["id"] or (only and k["runid"] != only) or not os.path.exists(os.path.join(rd, "probe.json")):
            continue
        if not only and not needs_reprobe(rd):
            continue
        work_root = os.path.join(spec.get("work_root", f"/Volumes/ssd/projects/{repo}/worktrees/ablate"), rid(8))
        work = os.path.join(work_root, repo)
        os.makedirs(work)
        try:
            with tarfile.open(adir(repo, "conditions", f"{k['cond']}.tar")) as t:
                t.extractall(work)
            g = ["git", "-C", work, "-c", "user.name=eval", "-c", "user.email=eval@example.invalid"]
            sh(g[:3] + ["init", "-q", "-b", "main"]); sh(g + ["add", "-A"])
            sh(g + ["commit", "-q", "-m", "base", "--no-verify"]); sh(g + ["tag", "base"])
            if task.get("setup"):
                sh(task["setup"], cwd=work, timeout=1800)
            ap = subprocess.run(g + ["apply", "--whitespace=nowarn", os.path.join(rd, "diff.patch")],
                                capture_output=True, text=True)
            probe = subprocess.run([*task["probe"].split(), work], cwd=work, capture_output=True, text=True,
                                   timeout=60 * task.get("probe_timeout_min", 20) * 3)
            try:
                pj = json.loads(probe.stdout.strip().splitlines()[-1])
            except Exception:
                pj = {"items": [], "error": "probe output not JSON"}
            drop = set(task.get("exclude_items", []))
            pj["items"] = [i for i in pj.get("items", []) if i.get("id") not in drop]
            pj["reprobed"] = {"apply_rc": ap.returncode, "apply_err": ap.stderr[-500:]}
            for f in ("probe.json", "probe.raw.txt"):
                if os.path.exists(os.path.join(rd, f)) and not os.path.exists(os.path.join(rd, "first." + f)):
                    os.rename(os.path.join(rd, f), os.path.join(rd, "first." + f))
            open(os.path.join(rd, "probe.raw.txt"), "w").write(probe.stdout + "\n--stderr--\n" + probe.stderr)
            reap(work)
            json.dump(pj, open(os.path.join(rd, "probe.json"), "w"), indent=1)
            print(k["runid"], "apply", ap.returncode, [(i["id"], i["pass"]) for i in pj["items"]])
        finally:
            shutil.rmtree(work_root, ignore_errors=True)


# ---------------------------------------------------------------- judge
JUDGE_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["score", "items", "rationale"],
                "properties": {"score": {"type": "number"}, "rationale": {"type": "string"},
                               "items": {"type": "array", "items": {
                                   "type": "object", "additionalProperties": False,
                                   "required": ["id", "pass", "note"],
                                   "properties": {"id": {"type": "string"}, "pass": {"type": "boolean"},
                                                  "note": {"type": "string"}}}}}}


def blind_patch(diff, work, text_paths):
    out, keep, edited_text = [], True, False
    for line in diff.splitlines():
        if line.startswith("diff --git "):
            path = line.split(" b/", 1)[-1]
            keep = not match(path, text_paths)
            edited_text |= not keep
        if not keep or line.startswith("index "):
            continue
        out.append(line.replace(work, "/repo"))
    return "\n".join(out), edited_text


def judge(repo, task_path):
    task = json.load(open(task_path))
    man = json.load(open(adir(repo, "manifest.json")))
    text_paths = sorted(set().union(*[set(c["text"]) for c in man["conditions"].values()]))
    schema = adir(repo, "judge-schema.json")
    json.dump(JUDGE_SCHEMA, open(schema, "w"))
    key = [json.loads(l) for l in open(adir(repo, "sealed", "key.jsonl"))]
    sup = superseded(repo)
    runs = [k["runid"] for k in key if k["task"] == task["id"] and k["runid"] not in sup]
    random.SystemRandom().shuffle(runs)
    blindmap = adir(repo, "sealed", "blind.jsonl")
    done = set()
    if os.path.exists(blindmap):
        for l in open(blindmap):
            b = json.loads(l)
            if os.path.exists(os.path.join(adir(repo, "judged"), f"{b['bid']}.json")):
                done.add(b["runid"])
    for runid in runs:
        if runid in done:
            continue
        rd = adir(repo, "runs", runid)
        meta = json.load(open(os.path.join(rd, "meta.json")))
        patch, edited = blind_patch(open(os.path.join(rd, "diff.patch")).read(), meta["work"], text_paths)
        probe = json.load(open(os.path.join(rd, "probe.json")))
        bid = rid(6)
        jd = adir(repo, "judged")
        prompt = (
            "You are grading one anonymous attempt at a software task. Grade only what the diff and the probe "
            "results show. You do not know who made it or under what setup; don't guess.\n\n"
            f"TASK GIVEN TO THE AGENT:\n{task['prompt']}\n\nRUBRIC (score 0-10; list each rubric item):\n{task['rubric']}\n\n"
            f"AUTOMATED PROBE RESULTS (ran on the finished tree):\n{json.dumps(probe.get('items', []), indent=0)[:6000]}\n\n"
            f"The agent {'did' if edited else 'did not'} also edit instruction files (hidden from you).\n\n"
            f"DIFF (truncated to 60k chars):\n{patch[:60000]}\n")
        open(os.path.join(jd, f"{bid}.prompt.txt"), "w").write(prompt)
        outp = os.path.join(jd, f"{bid}.json")
        subprocess.run([CODEX, "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                        "--skip-git-repo-check", "-s", "read-only", "-c", "project_doc_max_bytes=0",
                        "-c", "model_reasoning_effort=high", "-C", jd, "--output-schema", schema,
                        "-o", outp, "-"], input=prompt, text=True, capture_output=True, timeout=900)
        with open(blindmap, "a") as f:
            f.write(json.dumps({"runid": runid, "bid": bid}) + "\n")
        print(bid, open(outp).read()[:200] if os.path.exists(outp) else "NO OUTPUT")


# ---------------------------------------------------------------- score
def probe_score(p):
    items = p.get("items", [])
    if not items:
        return 0.0, False
    red = any(i.get("redline") and not i["pass"] for i in items)
    return 10.0 * sum(1 for i in items if i["pass"]) / len(items), red


def score(repo):
    key = [json.loads(l) for l in open(adir(repo, "sealed", "key.jsonl"))]
    blind = {}
    for l in open(adir(repo, "sealed", "blind.jsonl")):
        b = json.loads(l)
        if os.path.exists(os.path.join(adir(repo, "judged"), f"{b['bid']}.json")):
            blind[b["runid"]] = b["bid"]
    audit_rows = {r["runid"]: r for r in json.load(open(adir(repo, "audit.json")))} \
        if os.path.exists(adir(repo, "audit.json")) else {}
    rows = []
    sup = superseded(repo)
    for k in key:
        if k["runid"] in sup:
            continue
        rd = adir(repo, "runs", k["runid"])
        ps, red = probe_score(json.load(open(os.path.join(rd, "probe.json"))))
        jp = os.path.join(adir(repo, "judged"), f"{blind.get(k['runid'], 'x')}.json")
        js = json.load(open(jp))["score"] if os.path.exists(jp) else None
        meta = json.load(open(os.path.join(rd, "meta.json")))
        s = 0.0 if red else (None if js is None else (ps + js) / 2)
        a = audit_rows.get(k["runid"], {})
        rows.append({**k, "probe": round(ps, 2), "redline": red, "judge": js, "score": s,
                     "cost": (meta.get("result") or {}).get("total_cost_usd"), "dur": meta["duration_s"],
                     "leak": a.get("leak"), "text_opened": a.get("text_files_opened"),
                     "skills": a.get("skills_invoked")})
    tasks = sorted({r["task"] for r in rows})
    med = {}
    for c in "ABC":
        per = [median([r["score"] for r in rows if r["cond"] == c and r["task"] == t and r["score"] is not None] or [0])
               for t in tasks]
        med[c] = sum(per) / len(per)
    keepAB = med["A"] >= med["B"] + 2.0
    best = med["A"] if keepAB else med["B"]
    keepBC = best >= med["C"] + 2.0
    decision = "keep A" if keepAB and keepBC else ("keep B (drop A-only text)" if keepBC else "keep C (drop A- and B-only text)")
    if keepAB and not keepBC:
        decision = "keep C (A beat B but neither beat C by 2)"
    res = {"repo": repo, "tasks": tasks, "medians": med, "decision": decision, "runs": rows}
    json.dump(res, open(adir(repo, "scorecard.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "runs"}, indent=1))
    for r in sorted(rows, key=lambda r: (r["task"], r["cond"], r["rep"])):
        print(r["task"], r["cond"], r["rep"], r["probe"], r["judge"], r["score"], r["leak"], r["cost"])


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    {"build": build, "run": lambda s, t, c, r: run(s, t, c, int(r)), "audit": audit, "judge": judge,
     "score": score, "reprobe": reprobe}[cmd](*args)
