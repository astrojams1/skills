"""Read the finished film against an edit plan. Create a private, frame-indexed review, never a new cut."""
import argparse
import base64
import hashlib
import html
import json
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path


def layout(plan):
    """Use one zero-based, half-open timeline. Intervals may describe beats within a continuous take."""
    rate = Fraction(str(plan['fps']))
    if rate <= 0 or not all(type(plan[k]) is int and plan[k] > 0 for k in ('width', 'height', 'frames')):
        raise ValueError('Expected positive dimensions, frame count and fps')
    if 'audio' in plan and type(plan['audio']) is not bool:
        raise ValueError('Expected true or false for audio')
    shots, seen, next_frame = [], set(), 0
    for shot in plan['shots']:
        name, start, end = shot['id'], shot['start'], shot['end']
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError(f'Bad or repeated shot ID {name!r}')
        if type(start) is not int or type(end) is not int or end <= start or start != next_frame:
            raise ValueError(f'{name} must start at frame {next_frame} and have a later exclusive end')
        seen.add(name)
        shots.append((name, [start, (start + end - 1) // 2, end - 1]))
        next_frame = end
    if next_frame != plan['frames']:
        raise ValueError(f'Shots cover {next_frame} frames, expected {plan["frames"]}')
    rows = [(a + ' → ' + b, [left[-1], right[0]]) for (a, left), (b, right) in zip(shots, shots[1:])]
    for cue in plan.get('inspect', []):
        if type(cue) is not int or not 0 <= cue < next_frame:
            raise ValueError(f'Invalid inspection frame {cue}')
        rows.append((f'Cue {cue}', list(range(max(0, cue - 1), min(next_frame, cue + 2)))))
    return rate, rows + shots


def run(*args):
    done = subprocess.run(args, capture_output=True, text=True)
    if done.returncode or done.stderr.strip():
        raise ValueError(done.stderr.strip() or f'{args[0]} returned {done.returncode}')
    return done.stdout


def check_times(ticks, time_base, rate, count):
    if time_base <= 0:
        raise ValueError('Invalid video time base')
    if len(ticks) != count:
        raise ValueError(f'Decoded {len(ticks)} frames, expected {count}')
    worst, index = Fraction(0), 0
    for i, tick in enumerate(ticks):
        if i and tick <= ticks[i - 1]:
            raise ValueError(f'Repeated or reversed timestamp at frame {i}')
        # A timestamp at least halfway to the next slot no longer identifies this frame uniquely.
        offset = abs((tick - ticks[0]) * time_base * rate - i)
        if offset >= Fraction(1, 2):
            raise ValueError(f'Timing drift at frame {i}: {float(offset):.4f} frames')
        if offset > worst:
            worst, index = offset, i
    return dict(max_offset_frames=float(worst), at_frame=index)


def inspect(path, plan, rate):
    def probe(*args):
        return json.loads(run('ffprobe', '-v', 'error', *args, '-of', 'json', str(path)))
    fields = 'codec_type,codec_name,width,height,time_base,duration,start_time,channels,sample_rate,color_space'
    streams = probe('-show_entries', 'stream=' + fields)['streams']
    video = next((s for s in streams if s['codec_type'] == 'video'), None)
    if not video or any(video[k] != plan[k] for k in ('width', 'height')):
        raise ValueError('Missing picture or wrong dimensions')
    audio = [s for s in streams if s['codec_type'] == 'audio']
    if plan.get('audio') is True and not audio:
        raise ValueError('Missing planned audio')
    if plan.get('audio') is False and audio:
        raise ValueError('Unexpected audio track')
    frames = probe('-select_streams', 'v:0', '-show_entries', 'frame=best_effort_timestamp')['frames']
    ticks = [int(f['best_effort_timestamp']) for f in frames]
    timing = check_times(ticks, Fraction(video['time_base']), rate, plan['frames'])
    if 'duration' not in video:
        raise ValueError('No video duration to check against the plan')
    if abs(Fraction(video['duration']) * rate - len(ticks)) >= 1:
        raise ValueError('Duration differs from the edit by at least a frame')
    return streams, timing


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def extract(path, indexes, has_audio):
    with tempfile.TemporaryDirectory() as tmp:
        pattern = str(Path(tmp) / '%06d.jpg')
        select = '+'.join(f'eq(n,{i})' for i in indexes)
        # Frame numbers refer to decoded presentation order. Never seek to a rounded second.
        audio = ['-map', '0:a', '-f', 'null', '-'] if has_audio else []
        run('ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-noautorotate', '-i', str(path),
            '-map', '0:v:0', '-vf', f"select='{select}',scale=360:-2", '-fps_mode', 'passthrough',
            '-q:v', '2', '-start_number', '0', pattern, *audio)
        files = sorted(Path(tmp).glob('*.jpg'))
        if len(files) != len(indexes):
            raise ValueError('Could not extract all review frames')
        return {i: base64.b64encode(p.read_bytes()).decode() for i, p in zip(indexes, files)}


def page(rows, images, rate, source, fingerprint, timing):
    out = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
           '<title>Cut review</title><style>body{font:16px system-ui;background:#18212a;color:white;max-width:960px;margin:auto;padding:20px}section{display:flex;gap:10px}figure{flex:1;margin:0}img{width:100%}small{overflow-wrap:anywhere}h2{font-size:18px;margin-top:32px}</style>',
           f'<h1>{html.escape(source)}</h1><small>SHA-256 {fingerprint}</small>',
           f'<p>Largest timing offset: {timing["max_offset_frames"]:.4g} frames at frame {timing["at_frame"]}.</p>',
           '<p>Check both sides of each edit, then the cues and shot samples. Picture and sound still need review.</p>']
    for title, frames in rows:
        out.append(f'<h2>{html.escape(title)}</h2><section>')
        for i in dict.fromkeys(frames):
            out.append(f'<figure><img alt="Frame {i}" src="data:image/jpeg;base64,{images[i]}">'
                       f'<figcaption>Frame {i} · {float(i / rate):.3f} s</figcaption></figure>')
        out.append('</section>')
    return '\n'.join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video', type=Path)
    parser.add_argument('plan', type=Path)
    parser.add_argument('out', type=Path, help='New review directory')
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text())
        rate, rows = layout(plan)
        file = args.video.resolve(strict=True)
        fingerprint = digest(file)
        streams, timing = inspect(file, plan, rate)
        indexes = sorted({i for _, frames in rows for i in frames})
        images = extract(file, indexes, any(s['codec_type'] == 'audio' for s in streams))
        if digest(file) != fingerprint:
            raise ValueError('Master changed during review')
        report = dict(file=str(file), sha256=fingerprint, plan=plan, streams=streams, samples=rows,
                      decoding='pass', timeline='pass', timing=timing, continuity='unchecked', playback='unchecked')
        args.out.mkdir(mode=0o700, parents=True, exist_ok=False)
        (args.out / 'frames.html').write_text(page(rows, images, rate, file.name, fingerprint, timing))
        (args.out / 'review.json').write_text(json.dumps(report, indent=2) + '\n')
        print(args.out / 'frames.html')
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        sys.exit(f'Cut review incomplete: {exc}')


if __name__ == '__main__':
    main()
