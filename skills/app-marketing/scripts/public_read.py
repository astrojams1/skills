"""Share one plain public HTTPS response across the Mac pass, including its helpers."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import urlsplit


def download(url, dest):
    result = subprocess.run(['curl', '-q', '--silent', '--show-error', '--fail',
                             '--proto', '=https', '--output', str(dest),
                             '--write-out', '%{http_code}', '--', url],
                            check=True, text=True, capture_output=True)
    if result.stdout != '200':
        raise ValueError(f'HTTP {result.stdout}. Check the response separately before using it.')


def read_once(folder, url, refresh=False, fetch=download):
    parsed = urlsplit(url)
    if parsed.scheme != 'https' or not parsed.hostname or parsed.username is not None:
        raise ValueError('Use a public HTTPS address without credentials')
    target = url.split('#', 1)[0]
    key = hashlib.sha256(target.encode()).hexdigest()
    saved = folder / ('public-' + key)
    with (folder / ('.' + key + '.lock')).open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        kind = 'reuse'
        if refresh or not saved.exists():
            kind = 'refresh' if saved.exists() else 'read'
            with tempfile.NamedTemporaryFile(dir=folder, delete=False) as tmp:
                path = Path(tmp.name)
            try:
                fetch(target, path)
                if not path.stat().st_size:
                    raise ValueError('Empty public response')
                path.replace(saved)
            finally:
                path.unlink(missing_ok=True)
        with (folder / 'public-reads.jsonl').open('a') as log:
            print(json.dumps(dict(kind=kind, key=key)), file=log)
        return saved


if __name__ == '__main__':
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument('url')
    parser.add_argument('--refresh', action='store_true')
    args = parser.parse_args()
    folder = Path(__file__).resolve().parents[3]
    if folder.parent != Path('/Volumes/ssd/projects/app-marketing/run') or not folder.name.startswith('run.'):
        parser.error('Run from the private Mac pass export')
    print(read_once(folder, args.url, args.refresh))
