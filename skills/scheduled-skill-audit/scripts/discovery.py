"""Find skill files without invoking them. Compare definitions, ignoring run history."""
import hashlib
import io
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from schedule_rules import hints

SALES = re.compile(r'marketing|outreach|lead[- ]?gen|growth|youtube|prospecting|sales|upwork|go.to.market|patreon|rfp.lead|bid summary|email counts|2026 Wrapped|clone scout|CS skill-improver', re.I)
ROOTS = ('.claude/skills', '.claude/commands', '.codex/skills', '.agents/skills')
SKIP = {'.git', '.trash', '.system', 'node_modules', '__pycache__', '.venv'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def walk(root, commands=False, parents=()):
    if not root.exists() and not root.is_symlink():
        return
    real = root.resolve(strict=True)
    if real in parents:
        return
    for child in sorted(root.iterdir()):
        if child.name in SKIP:
            continue
        if child.is_symlink():
            child.resolve(strict=True)
        if child.is_dir():
            yield from walk(child, commands, parents + (real,))
        elif child.name == 'SKILL.md' or (commands and child.suffix == '.md'):
            yield child


def project(repo, refresh):
    """Include untracked work and default-branch definitions missing from this checkout."""
    def git(*args, data=None):
        return subprocess.check_output(['git', '-C', str(repo), *args], stderr=subprocess.DEVNULL,
                                       input=data, timeout=120, env=dict(os.environ, GIT_TERMINAL_PROMPT='0'))

    paths = set()
    upstream = {}
    for root in (*ROOTS, 'skills'):
        paths.update(walk(repo / root, root.endswith('commands')))
    if not (repo / '.git').exists():
        return paths, upstream
    names = git('ls-files', '-z', '--cached', '--others', '--exclude-standard', '--',
                '*SKILL.md', '*/.claude/commands/*.md', '.claude/commands/*.md')
    for rel in names.decode().split('\0'):
        if rel and (repo/rel).exists():
            paths.add(repo/rel)
    remotes = git('remote').splitlines()
    if b'origin' not in remotes:
        return paths, upstream
    try:
        head = git('symbolic-ref', '--short', 'refs/remotes/origin/HEAD').decode().strip()
    except subprocess.CalledProcessError:
        branches = git('branch', '--remotes', '--format=%(refname:short)').decode().splitlines()
        head = next((r for r in ('origin/main', 'origin/master') if r in branches), None)
        if not head:
            raise
    if refresh:
        url = git('remote', 'get-url', 'origin').decode().strip()
        if re.fullmatch(r'(https://github.com/|git@github.com:)[\w.-]+/[\w.-]+', url, re.I):
            git('fetch', '--quiet', '--no-tags', '--no-write-fetch-head', 'origin', head[len('origin/'):])
    blobs = []
    for entry in git('ls-tree', '-rz', head).split(b'\0'):
        if not entry:
            continue
        meta, raw = entry.split(b'\t', 1)
        rel = raw.decode()
        if rel.endswith('/SKILL.md') or rel == 'SKILL.md' or (
                '/.claude/commands/' in '/' + rel and rel.endswith('.md')):
            blobs.append((repo/rel, meta.split()[-1]))
    if blobs:
        data = b''.join(oid+b'\n' for _, oid in blobs)
        stream = io.BytesIO(git('cat-file', '--batch', data=data))
        for path, oid in blobs:
            key, kind, size = stream.readline().split()
            if key != oid or kind != b'blob':
                raise ValueError('Expected a skill file')
            blob = stream.read(int(size))
            upstream[path] = (digest(blob), hints(blob.decode(errors='replace')))
            if stream.read(1) != b'\n':
                raise ValueError('Short read')
    return paths, upstream


def skills(home, code, issues, refresh=False):
    files, upstream = set(), {}
    for base in (home, code):
        for root in ROOTS:
            try:
                files.update(walk(base / root, root.endswith('commands')))
            except (RuntimeError, OSError) as exc:
                issues.append('Check skills in ' + str(base/root) + ' ' + type(exc).__name__)
    projects = sorted(p for p in code.iterdir() if p.is_dir() and not p.name.startswith('.'))
    if not projects:
        issues.append('No project roots found')
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs = {p: pool.submit(project, p, refresh) for p in projects}
        for repo, job in jobs.items():
            try:
                paths, refs = job.result()
                files.update(paths)
                upstream.update(refs)
            except (OSError, RuntimeError, ValueError, subprocess.SubprocessError) as exc:
                issues.append('Check project ' + repo.name + ' ' + type(exc).__name__)
    # A symlink above home or code (macOS /var) is not a second name for the skill.
    real = [(base, base.resolve()) for base in (code, home)]

    def direct(path):
        return next((to / path.relative_to(base) for base, to in real if path.is_relative_to(base)), path)

    rows = {}
    for path in sorted(files | upstream.keys()):
        try:
            target = path.resolve(strict=path in files)
            key = str(target)
            if key not in rows:
                content = target.read_bytes() if path in files else None
                sha = digest(content) if content is not None else None
                rows[key] = dict(key=key, name=path.parent.name if path.name == 'SKILL.md' else path.stem,
                                 sha=sha, aliases=[], review=hints((content or b'').decode(errors='replace')))
            if direct(path) != target:
                rows[key]['aliases'].append(str(path))
            if path in upstream:
                rows[key]['default_sha'], rows[key]['default_review'] = upstream[path]
        except (RuntimeError, OSError) as exc:
            issues.append('Check skill ' + str(path) + ' ' + type(exc).__name__)
    return list(rows.values())


def changes(before, after):
    """An incomplete read is never evidence of removal."""
    if before.get('issues') or after.get('issues'):
        return {'incomplete': True}
    result = {}
    for group in ('records', 'codex', 'skills', 'prompt_files_only'):
        def index(source):
            if group == 'prompt_files_only':
                return {name: {} for name in source[group]}
            return {r.get('key', r.get('name')): r for r in source[group]}
        if group not in before:
            result[group] = {'initial': len(after[group])}
            continue
        old, new = index(before), index(after)
        fields = {}
        for k in sorted(new.keys() & old.keys()):
            keys = (old[k].keys() | new[k].keys()) - {'last', 'last_at'}
            diff = sorted(f for f in keys if old[k].get(f) != new[k].get(f))
            if diff:
                fields[k] = diff
        result[group] = dict(added=sorted(new.keys()-old), removed=sorted(old.keys()-new), changed=fields)
    return result
