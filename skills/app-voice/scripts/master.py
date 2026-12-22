#!/usr/bin/env python3
"""Trim and level mono PCM narration. Export an Apple Lossless M4A or PCM WAV."""
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from audit import FRAME, RATE, decode, envelope, measure, runs


def cut_cue(samples):
    """Find the gap between a recording cue and the actual word. Reject ambiguous takes."""
    db = envelope(samples)
    gaps = [(a,b) for a,b in runs(db < max(-48, np.percentile(db, 95) - 30))
            if b-a >= 16 and np.count_nonzero(db[:a] > -38) >= 12
            and np.count_nonzero(db[b:] > -38) >= 8]
    if len(gaps) != 1:
        raise ValueError("need one clear gap after the cue")
    a, b = gaps[0]
    return samples[(a+b)//2 * FRAME:]


def trim(samples):
    """Keep room for quiet consonants. Only fade the outer edges."""
    db = envelope(samples)
    active = np.flatnonzero(db > max(-53, np.percentile(db, 95) - 33))
    a = max(0, (active[0]-6)*FRAME)
    b = min(len(samples), (active[-1]+11)*FRAME)
    y = samples[a:b].copy()
    y[:96] *= np.linspace(0, 1, 96)
    y[-240:] *= np.linspace(1, 0, 240)
    lead = max(0, 5*FRAME - (active[0]*FRAME - a))
    tail = max(0, 8*FRAME - (b-(active[-1]+1)*FRAME))
    return np.pad(y, (lead, tail+max(0, RATE//2-len(y)-lead-tail)))


def master(samples, dest, target=-19.0):
    """Use plain gain where possible. Limit only peaks that lack headroom."""
    codecs = {'.m4a': ['-c:a', 'alac', '-sample_fmt', 's16p'], '.wav': ['-c:a', 'pcm_s16le']}
    codec = codecs[dest.suffix.lower()]
    level, peak = measure(samples)
    gain = target-level
    ceiling = -2.2
    if abs(gain) > 24:
        raise ValueError("review extreme gain or a silent source")
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        candidate = Path(tmp) / ('voice' + dest.suffix)
        for _ in range(4):
            filters = f'volume={gain:.4f}dB'
            if peak + gain > ceiling:
                filters += (f',aresample=96000,alimiter=limit={10**(ceiling/20):.7f}:'
                            f'attack=4:release=60:level=0:latency=1,aresample={RATE}')
            subprocess.run([
                'ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le',
                '-ar', str(RATE), '-ac', '1', '-i', '-', '-af', filters,
                '-map_metadata', '-1', *codec, str(candidate)],
                input=samples.astype('<f4').tobytes(), check=True)
            decoded = decode(candidate)
            if len(decoded) != len(samples):
                raise ValueError("encoder moved the timing")
            actual, tp = measure(decoded)
            if abs(actual-target) <= .4 and tp <= -1.2:
                candidate.replace(dest)
                return dict(lufs=actual, peak=tp, seconds=round(len(samples)/RATE, 4))
            gain += target-actual
            if tp > -1.2:
                ceiling -= tp+1.8
        raise ValueError(f'level {actual}, peak {tp}. Review the source.')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('wav', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--target', type=float, default=-19)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--cut-cue', action='store_true')
    group.add_argument('--keep-timing', action='store_true')
    args = p.parse_args()
    if args.wav.suffix.lower() != '.wav' or args.output.suffix.lower() not in ('.m4a', '.wav'):
        p.error('use a PCM WAV input and a new M4A or WAV destination')
    if args.output.exists() or args.output.is_symlink():
        p.error('destination exists. Choose a new take path')
    with wave.open(str(args.wav), 'rb') as source:
        if source.getnchannels() != 1 or source.getframerate() != RATE:
            p.error('this preset expects mono 24 kHz PCM. Use a native preset for other masters')
    samples = decode(args.wav)
    if args.cut_cue:
        samples = cut_cue(samples)
    if not args.keep_timing:
        samples = trim(samples)
    print(json.dumps(master(samples, args.output, args.target)))


if __name__ == '__main__':
    main()
