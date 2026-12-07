#!/usr/bin/env python3
"""Apply an ablation decision to a repo: make its text match the winning condition's tree.

  apply_decision.py <repo> <B|C> <worktree> [--keep path ...]

Replays the A->winner text diff (text_paths only) onto the worktree (a fresh checkout of the default branch):
deletes files the winner dropped, writes files the winner changed or added. A file whose content on the branch no
longer matches A (it changed since the eval) is not touched and is reported. Prints, for every deleted path, the
references to it from other repos' default branches, so pointer targets can be exempted with --keep."""
import io, json, os, subprocess, sys, tarfile

HOME = "/Volumes/ssd/projects/agent-text-audit"
CODE = "/Volumes/ssd/code"


def load(tarpath):
    t = tarfile.open(tarpath)
    return {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}


def match(path, globs):
    import fnmatch
    return any(fnmatch.fnmatch(path, g) or path == g.rstrip("/") or path.startswith(g.rstrip("/") + "/") for g in globs)


_CACHE = {}


def _bodies(repo):
    """Every other repo's default-branch text files that name this repo, read once and cached."""
    if repo in _CACHE:
        return _CACHE[repo]
    out = []
    for r in sorted(os.listdir(CODE)):
        if r == repo or not os.path.isdir(os.path.join(CODE, r, ".git")) and not os.path.isfile(os.path.join(CODE, r, ".git")):
            continue
        ref = subprocess.run(["git", "-C", os.path.join(CODE, r), "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD"],
                             capture_output=True, text=True).stdout.strip() or "origin/main"
        names = subprocess.run(["git", "-C", os.path.join(CODE, r), "grep", "-l", "-I", "-F", f"{repo}", ref, "--", "."],
                               capture_output=True).stdout.decode("utf-8", "replace")
        for f in names.splitlines()[:400]:
            fname = f.split(":", 1)[1]
            body = subprocess.run(["git", "-C", os.path.join(CODE, r), "show", f"{ref}:{fname}"],
                                  capture_output=True).stdout.decode("utf-8", "replace")
            out.append((f"{r}:{fname}", body))
    _CACHE[repo] = out
    return out


def refs_elsewhere(repo, path):
    if "/" not in path:
        return []
    return [name for name, body in _bodies(repo) if path in body]


def main():
    repo, win, wt = sys.argv[1], sys.argv[2], sys.argv[3]
    keep = sys.argv[sys.argv.index("--keep") + 1:] if "--keep" in sys.argv else []
    spec = json.load(open(os.path.join(HOME, "ablation", repo, "design", "spec.json")))
    A = load(os.path.join(HOME, "ablation", repo, "conditions", "A.tar"))
    W = load(os.path.join(HOME, "ablation", repo, "conditions", f"{win}.tar"))
    tp = spec["text_paths"]
    report = {"deleted": [], "written": [], "skipped_changed_since_eval": [], "kept_by_request": [], "refs": {}}
    for path in sorted(set(A) | set(W)):
        if not match(path, tp) or A.get(path) == W.get(path):
            continue
        if match(path, keep):
            report["kept_by_request"].append(path)
            continue
        dest = os.path.join(wt, path)
        cur = open(dest, "rb").read() if os.path.exists(dest) else None
        if path in A and cur != A[path]:
            report["skipped_changed_since_eval"].append(path)
            continue
        if path not in W:
            os.remove(dest)
            report["deleted"].append(path)
            report["refs"][path] = refs_elsewhere(repo, path)
        else:
            os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
            open(dest, "wb").write(W[path])
            report["written"].append(path)
    # drop directories this run emptied (never a submodule folder, which is empty when not initialized)
    gitlinks = set(subprocess.run(["git", "-C", wt, "ls-files", "-s"], capture_output=True, text=True).stdout.split("\n"))
    gitlinks = {l.split("\t", 1)[1] for l in gitlinks if l.startswith("160000")}
    for path in report["deleted"]:
        d = os.path.dirname(os.path.join(wt, path))
        while d != wt and os.path.isdir(d) and not os.listdir(d) and os.path.relpath(d, wt) not in gitlinks:
            os.rmdir(d)
            d = os.path.dirname(d)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
