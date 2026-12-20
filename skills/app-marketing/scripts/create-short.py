"""Run the local, creation-only Shorts step. The caller holds the Mac lease and handles review."""
import argparse
import fcntl
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
from pathlib import Path

MODEL = 'gpt-6.3-astra'
CLI = '/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex'
ROOT = Path('/Volumes/ssd/projects/app-shorts/work/astra')
SKILLS = Path(__file__).resolve().parents[2]
# Vision's box height for a caption word. On 2026-12-19 captions shrunk to 53 and 59 px failed the panel; 65 px passed.
MIN_CAPTION_PX = 60


def command(folder, reply):
    return [CLI, '-c', 'model_provider="openai"', '-c', 'forced_login_method="chatgpt"',
            '-c', 'model_reasoning_effort="high"', 'exec', '--model', MODEL, '--ephemeral',
            '--sandbox', 'workspace-write', '--skip-git-repo-check', '--cd', str(folder),
            '--add-dir', '/Users/astro/Library/Application Support/AgentActivityLedger',
            '--add-dir', '/Volumes/ssd/projects/codex/health',
            '--output-last-message', str(reply), '-']


def development(folder):
    """Check the actual board and timed draft before handing them to the reviewer."""
    files = {}
    for name in ('board.png', 'rough.mp4'):
        path = folder / name
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            raise ValueError(f'Missing {name}. Resume story development with --revise')
        result = subprocess.check_output([
            'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
            'stream=codec_name,width,height:format=duration', '-of', 'json', str(path)], text=True)
        info = json.loads(result)
        tracks = info.get('streams', [])
        if not tracks or not tracks[0].get('width') or not tracks[0].get('height'):
            raise ValueError(f'No picture in {name}')
        if name == 'board.png' and tracks[0].get('codec_name') != 'png':
            raise ValueError('Expected a PNG picture board')
        if name == 'rough.mp4' and not float(info['format'].get('duration', 0)) > 0:
            raise ValueError('Expected a timed rough cut')
        files[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return files


def check(folder):
    paths = [folder / n for n in ('cut.mp4', 'script.md', 'script-review.json', 'checklist.md', 'evidence.md')]
    for p in paths:
        if p.is_symlink() or not p.is_file() or not p.stat().st_size:
            raise ValueError('Missing local ' + p.name)
    video = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0',
                                     '-show_entries', 'stream=width,height:format=duration',
                                     '-of', 'json', str(paths[0])], text=True)
    props = json.loads(video)
    if (props['streams'] != [{'width': 1080, 'height': 1920}]
            or float(props['format']['duration']) <= 0):
        raise ValueError('Check vertical master')
    return hashlib.sha256(paths[0].read_bytes()).hexdigest()


DESIGN_KEYS = ('typography', 'composition', 'colour', 'motion', 'polish', 'iphone')


def confirm_voice(folder):
    """A saved candidate may predate either listen or contain a different mix."""
    proof = subprocess.run(['node', str(SKILLS / 'youtube-shorts/scripts/voice-review.mjs'),
                            'check', str(folder)], capture_output=True, text=True)
    if proof.returncode:
        sys.exit(f'Voice review failed. {proof.stderr.strip()} Resume with --revise.')


def review_problem(review):
    """What keeps one designer's answer from passing, or None."""
    try:
        scores = review['scores']
        low = [k for k in DESIGN_KEYS if not isinstance(scores.get(k), (int, float)) or scores[k] < 8]
    except (KeyError, TypeError, AttributeError):
        return 'Unreadable design-review.json'
    if review.get('verdict') != 'pass' or review.get('serif') is not False or low:
        return 'Designer has not passed the cut' + (': ' + ', '.join(low) + ' under 8' if low else '')
    if review.get('device') is not False:
        return ('Designer must answer "device": false: no frame shows the app inside a phone, bezel, notch, window '
                'or other surround (app-shorts guideline 4); run the game or app full bleed')
    return None


def design_problem(folder):
    """What keeps the maker's own designer verdicts (design-review.json) from passing, or None.

    Two fresh designers must pass the same file. On 2026-12-20 one cut missed five times, passed the sixth designer
    and then failed the Mac pass's: asking until someone says yes is not a pass.
    """
    path = folder / 'design-review.json'
    if path.is_symlink() or not path.is_file():
        return 'Missing design-review.json: get two fresh designer verdicts before handoff'
    try:
        review = json.loads(path.read_text())
    except ValueError:
        return 'Unreadable design-review.json'
    problem = review_problem(review)
    if problem:
        return problem
    if 'second' not in review:
        return 'One designer passed the cut: ask a second fresh designer about the same file and save it under "second"'
    problem = review_problem(review['second'])
    return 'Second: ' + problem if problem else None


def caption_lines(folder):
    """Each caption's words from captions.srt, or [] when the maker left none."""
    path = folder / 'captions.srt'
    if path.is_symlink() or not path.is_file():
        return []
    lines = [re.findall(r'\w+', l.lower()) for l in path.read_text().splitlines()
             if l.strip() and '-->' not in l and not l.strip().isdigit()]
    return [l for l in lines if l]


def caption_problem(words, lines):
    """What fails in Vision's readings, or None. The contrast rule covers captions; without a caption file, every word.

    Vision also reads game art and an app's own dimmed controls as text, so those never fail a cut. A caption it
    cannot read at all does.
    """
    if not words:
        return 'Vision read no text'
    spoken = {w for line in lines for w in line}
    seen, low = set(), []
    for word in words:
        parts = set(re.findall(r'\w+', word.get('text', '').lower()))
        if lines and not parts & spoken:
            continue
        seen |= parts
        if word.get('ratio', 0) < 4.5:
            low.append(f"{word.get('text')} {word.get('ratio')}:1 at {word.get('at')} s")
    if low:
        return 'Low contrast: ' + '; '.join(low[:5])
    unread = [' '.join(line) for line in lines if 2 * len(set(line) & seen) < len(set(line))]
    return 'Vision cannot read: ' + '; '.join(unread) if unread else None


def small_caption(words, lines):
    """The first caption set too small to match the rest, or None.

    Each caption counts at its largest reading, so a word the app also shows in small type never fails a cut.
    """
    times = {}
    for word in words:
        if word.get('box'):
            times.setdefault(word.get('at'), []).append(word)
    for line in lines:
        sizes = []
        for seen in times.values():
            mine = [w for w in seen if set(re.findall(r'\w+', w.get('text', '').lower())) & set(line)]
            found = {p for w in mine for p in re.findall(r'\w+', w['text'].lower())} & set(line)
            if 2 * len(found) >= len(set(line)):
                sizes.append(statistics.median(w['box'][3] - w['box'][1] for w in mine))
        if sizes and max(sizes) < MIN_CAPTION_PX:
            return (f'Caption too small: {" ".join(line)} is {max(sizes):.0f} px tall, under {MIN_CAPTION_PX} px. '
                    'Keep every caption one size (app-shorts guideline 11)')
    return None


def caption_readings(folder, words):
    """Match each SRT line to its own time and row before testing ink or size.

    A journal can repeat every caption word on screen at once. Favor the row
    shared across cues, regardless of its size or contrast. Untimed cuts use
    the original whole-frame check.
    """
    lines = caption_lines(folder)
    path = folder / 'captions.srt'
    if not lines or not all(w.get('box') and 'at' in w for w in words):
        return words, lines
    cues = []
    for part in re.split(r'\n\s*\n', path.read_text().strip()):
        stamps = re.findall(r'(\d+):(\d+):(\d+)[,.](\d{3})', part)
        if len(stamps) != 2 or '-->' not in part:
            return words, lines
        start, end = [int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000 for h, m, s, ms in stamps]
        for line in part.split('-->', 1)[1].splitlines()[1:]:
            tokens = re.findall(r'\w+', line.lower())
            if tokens and not line.strip().isdigit():
                cues.append((start, end, tokens))
    if [c[2] for c in cues] != lines:
        return words, lines
    def mid(w):
        return (w['box'][1] + w['box'][3]) / 2

    frames = {}
    for w in sorted(words, key=mid):
        rows = frames.setdefault(w['at'], [])
        # Vision boxes in one printed row overlap at the centre of the line.
        if not rows or not w['box'][1] <= mid(rows[-1][0]) <= w['box'][3]:
            rows.append([])
        rows[-1].append(w)

    choices = []
    for start, end, line in cues:
        rows = []
        for at, groups in frames.items():
            if start <= at < end:
                for group in groups:
                    seen = set(re.findall(r'\w+', ' '.join(w['text'].lower() for w in group)))
                    if 2 * len(seen.intersection(line)) >= len(set(line)):
                        rows.append(group)
        choices.append(rows)
    # Use the typical caption position to resolve duplicate lines. Never
    # discard a reading because it is faint or small.
    centres = [mid(row[0]) for rows in choices for row in rows]
    matched = []
    for line, rows in zip(lines, choices):
        by_time = {}
        for row in rows:
            by_time.setdefault(row[0]['at'], []).append(row)
        def support(row):
            return sum(row[0]['box'][1] <= y <= row[0]['box'][3] for y in centres)
        active = [w for groups in by_time.values() for w in max(groups, key=support)]
        problem = caption_problem(active, [line]) or small_caption(active, [line])
        if problem:
            raise ValueError(f'Caption {" ".join(line)}: {problem}')
        matched.extend(active)
    return matched, lines


def confirm_captions(folder, digest):
    # Vision can return success with zero words in the restricted maker process.
    path = folder / 'parent-legibility.json'
    path.unlink(missing_ok=True)
    # Exit 1 means some word read low; caption_problem decides whether it is a caption.
    done = subprocess.run(['swift', str(SKILLS / 'youtube-shorts/scripts/legibility.swift'),
                           str(folder / 'cut.mp4'), '--every', '0.5', '--json', str(path)])
    if done.returncode not in (0, 1) or not path.is_file():
        raise ValueError('The caption check did not run')
    words, lines = caption_readings(folder, json.loads(path.read_text()))
    problem = caption_problem(words, lines) or small_caption(words, lines)
    if problem:
        raise ValueError(problem + '. Check captions on the master.')
    if check(folder) != digest:
        raise ValueError('Master changed during the caption check')
    spoken = {w for line in lines for w in line}
    ratios = [w['ratio'] for w in words if not lines or set(re.findall(r'\w+', w['text'].lower())) & spoken]
    return dict(readings=len(ratios), minimum=min(ratios))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app')
    parser.add_argument('episode')
    parser.add_argument('--profiles', required=True, type=Path)
    parser.add_argument('--revise', action='store_true', help='Read reviewer notes from feedback.md')
    args = parser.parse_args()
    if not all(re.fullmatch('[a-z0-9][a-z0-9-]*', s) for s in (args.app, args.episode)):
        parser.error('Use the app slug and stable episode ID')
    os.umask(0o077)
    folder = ROOT / args.app / args.episode
    folder.mkdir(parents=True, exist_ok=True)
    with (ROOT / 'maker.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        receipt = folder / 'candidate.json'
        if args.revise:
            if not (folder / 'feedback.md').is_file():
                parser.error('Give the maker feedback.md')
            receipt.unlink(missing_ok=True)
        if receipt.exists():
            data = json.loads(receipt.read_text())
            if data['sha256'] != check(folder) or data['model'] != MODEL:
                raise ValueError('Changed master or model. Recheck this cut before review.')
        else:
            brief = SKILLS / 'app-marketing/references/create-short.md'
            prompt = (f'Read /Users/astro/AGENTS.md and follow {brief} for creation only. '
                      f'App {args.app}, episode {args.episode}. Skills root {SKILLS}. '
                      f'Profiles folder {args.profiles.resolve(strict=True)}. Use the current folder for all work.')
            env = {k: os.environ[k] for k in ('HOME', 'USER', 'LOGNAME', 'LANG', 'TMPDIR') if k in os.environ}
            env.update(CODEX_HOME='/Volumes/ssd/.codex',
                       PATH='/opt/homebrew/opt/node@22/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin')
            reply = folder / 'result.txt'
            reply.unlink(missing_ok=True)
            print(folder, flush=True)
            with (folder / 'maker.log').open('w') as log:
                proc = subprocess.run(command(folder, reply), input=prompt, env=env, cwd=folder,
                                      text=True, stderr=log, stdout=subprocess.DEVNULL)
            if proc.returncode or not reply.exists() or reply.read_text().strip() != 'READY_FOR_REVIEW':
                sys.exit('No handoff. Read result.txt or maker.log in the episode folder. Resume the same ID.')
            data = dict(model=MODEL, app=args.app, episode=args.episode, sha256=check(folder), status='needs-review')
        # A saved master can predate the current designer questions.
        problem = design_problem(folder)
        if problem:
            sys.exit(problem + '. Revise with --revise and the designer notes in feedback.md.')
        pictures = development(folder)
        if pictures['rough.mp4'] == data['sha256']:
            sys.exit('The master is the rough cut. Finish the film and check the handoff.')
        if data.get('development') and data['development'] != pictures:
            sys.exit('The board or rough cut changed. Review this revision with --revise.')
        confirm_voice(folder)
        captions = data.get('captions') or {}
        if captions.get('readings', 0) > 0 and captions.get('minimum', 0) >= 4.5:
            if data.get('development') == pictures:
                print(receipt)
                return
        else:
            data['captions'] = confirm_captions(folder, data['sha256'])
        data['development'] = pictures
        tmp = receipt.with_suffix('.tmp')
        tmp.write_text(json.dumps(data, indent=2)+'\n')
        tmp.replace(receipt)
        print(receipt)


if __name__ == '__main__':
    main()
