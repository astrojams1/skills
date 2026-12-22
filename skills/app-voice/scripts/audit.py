#!/usr/bin/env python3
"""Decode voice clips and flag outliers for listening. Measurements aren't a listening verdict."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import subprocess

import numpy as np

RATE = 24000
FRAME = RATE // 100


def decode(path):
    data = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '1', '-i', str(path),
        '-map', '0:a:0', '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-'])
    return np.frombuffer(data, dtype='<f4').astype(float)


def envelope(samples):
    """RMS in dB for successive 10 ms frames."""
    if len(samples) < FRAME or not np.isfinite(samples).all():
        raise ValueError("empty, short or nonfinite audio")
    x = np.pad(samples, (0, -len(samples) % FRAME)).reshape(-1, FRAME)
    levels = 10 * np.log10(np.mean(x ** 2, axis=1) + 1e-12)
    if levels.max() <= -54:
        raise ValueError("no audible speech")
    return levels


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False].astype(int)))
    return list(zip(edges[::2].tolist(), edges[1::2].tolist()))


def copied_audio(samples):
    """Look for 20 ms of audible PCM copied within the next two seconds.

    Normal pitch cycles vary slightly. A looped breath can repeat bit for bit
    even when the lead-in hides it in the score for the whole file.
    """
    size = RATE // 50
    pcm = np.rint(np.clip(samples * 32768, -32768, 32767)).astype("<i2").tobytes()
    for start in range(0, len(samples) - 2 * size + 1, size // 2):
        end = start + size
        if np.max(abs(samples[start:end])) <= .01:
            continue
        hit = pcm.find(pcm[2*start:2*end], 2*end, 2*(end + 2*RATE))
        if hit >= 0 and hit % 2 == 0:
            return True
    return False


def stats(samples):
    db = envelope(samples)
    ref = np.percentile(db, 95)
    active = db > max(ref - 34, -54)
    first, last = np.flatnonzero(active)[[0, -1]].tolist()
    gaps = runs(~active[first:last+1])
    gap = max((end-start for start, end in gaps), default=0)
    # Band ratios help spot dull, thin or overly bright takes of comparable lines.
    x = np.pad(samples, (0, -len(samples) % 600)).reshape(-1, 600)
    spec = np.sum(abs(np.fft.rfft(x * np.hanning(600))) ** 2, axis=0)
    freq = np.fft.rfftfreq(600, 1/RATE)
    def power(lo, hi):
        return 10*np.log10(spec[(freq >= lo) & (freq < hi)].sum() + 1e-12)
    mid = power(500, 3500)
    low, high = power(100, 500)-mid, power(3500, 10000)-mid
    # A long low-level decay or a repeated waveform may warrant a retake.
    # Plosives, fricatives and a held hum can also trigger these flags.
    strong = np.flatnonzero(db >= ref - 15)
    tail = max(0, last-int(strong[-1]))
    diff = np.diff(samples)
    size = 1 << (2*len(diff)-1).bit_length()
    ac = np.fft.irfft(abs(np.fft.rfft(diff, size))**2)
    repeat = np.max(np.abs(ac[int(.06*RATE):int(.32*RATE)]), initial=0) / max(ac[0], 1e-12)
    flags = [name for name, issue in [
        ("full-scale", np.max(np.abs(samples)) >= .999),
        ("abrupt-edge", max(abs(samples[0]),abs(samples[-1])) > .005),
        ("late-start", first > 25), ("long-gap", gap > 55),
        ("long-tail", tail > 24), ("repeat", repeat > .24),
        ("copied-audio", copied_audio(samples)),
        ("thin", low < -12), ("dull", high < -27), ("bright", high > 1),
    ] if issue]
    return dict(seconds=round(len(samples)/RATE, 4), lead_ms=10*first,
                trail_ms=10*(len(db)-last-1), gap_ms=10*gap, decay_ms=10*tail,
                low_db=round(float(low), 1), high_db=round(float(high), 1),
                repeat=round(float(repeat), 3), listen=flags)


def measure(samples):
    # EBU R128 integrated loudness and oversampled true peak. Silence
    # outside the speech gives short words one full measurement block.
    pcm = np.pad(samples, (0, max(0, RATE//2-len(samples)))).astype('<f4')
    report = subprocess.run([
        'ffmpeg', '-v', 'info', '-nostdin', '-hide_banner', '-nostats',
        '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', '-',
        '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        input=pcm.tobytes(), stderr=subprocess.PIPE, check=True).stderr.decode()
    data = json.loads(report[report.rfind('{'):report.rfind('}')+1])
    values = float(data['input_i']), float(data['input_tp'])
    if not all(math.isfinite(x) for x in values):
        raise ValueError("unmeasurable audio")
    return values


def inspect(path, target=None):
    try:
        samples = decode(path)
        result = dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(), **stats(samples))
        if target is not None:
            loudness, peak = measure(samples)
            result.update(lufs=loudness, peak=peak)
            if abs(loudness - target) > .4:
                result["listen"].append("level")
            if peak > -1.2:
                result["listen"].append("peak")
        return result
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        return dict(error=str(exc))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--lines', type=Path, help='JSON object keyed by clip ID')
    parser.add_argument('--ext', default='m4a')
    parser.add_argument('--target', type=float, help='also check mono 24 kHz speech against this LUFS target')
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if not args.ext.isalnum():
        parser.error("supply an extension without a dot")
    names = sorted(json.loads(args.lines.read_text())) if args.lines else sorted(
        p.stem for p in args.folder.glob('*.' + args.ext))
    if not names or any(Path(n).name != n or not n for n in names):
        parser.error("no clips or invalid IDs")
    with ThreadPoolExecutor(5) as pool:
        paths = [args.folder / (n + '.' + args.ext) for n in names]
        result = dict(zip(names, pool.map(lambda path: inspect(path, args.target), paths)))
    args.report.write_text(json.dumps(result, indent=2) + '\n')
    errors = [n for n in names if 'error' in result[n]]
    print(len(result), 'files,', len(errors), 'errors,', sum(bool(v.get('listen')) for v in result.values()), 'for review')
    if errors:
        raise SystemExit('Unusable recordings: ' + ', '.join(errors))


if __name__ == '__main__':
    main()
