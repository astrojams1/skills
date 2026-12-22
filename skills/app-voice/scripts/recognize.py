#!/usr/bin/env python3
"""Transcribe finished, authorized app speech in groups. Never send a script to the recognizer."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import urllib.request
import uuid
import wave

import numpy as np

from audit import RATE, decode


def transcribe(samples, key, model='gpt-transcribe', language='en'):
    wav = io.BytesIO()
    with wave.open(wav, 'wb') as f:
        f.setparams((1, 2, RATE, 0, 'NONE', 'not compressed'))
        f.writeframes((np.clip(samples, -1, 1) * 32767).astype('<i2').tobytes())
    b = uuid.uuid4().hex
    body = b''.join([f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
                     for k, v in [('model', model), ('language', language)]])
    body += (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="lines.wav"\r\n'
             'Content-Type: audio/wav\r\n\r\n').encode() + wav.getvalue() + f'\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request('https://api.openai.com/v1/audio/transcriptions', data=body,
                                 headers={'Authorization': 'Bearer ' + key,
                                          'Content-Type': 'multipart/form-data; boundary=' + b})
    with urllib.request.urlopen(req, timeout=80) as response:
        return json.load(response)['text']


def check(paths, key, model='gpt-transcribe', language='en'):
    if not paths or len({p.stem for p in paths}) != len(paths):
        raise ValueError("provide distinct clip IDs")
    audio = []
    for p in paths:
        audio.extend([decode(p), np.zeros(int(.35*RATE))])
    return dict(model=model, language=language, clips={p.stem:hashlib.sha256(p.read_bytes()).hexdigest()
                                                     for p in paths},
                heard=transcribe(np.concatenate(audio), key, model, language))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--key-file', required=True, type=Path)
    p.add_argument('--model', default='gpt-transcribe')
    p.add_argument('--language', default='en')
    p.add_argument('clips', nargs='+', type=Path)
    args = p.parse_args()
    print(json.dumps(check(args.clips, args.key_file.read_text().strip(), args.model, args.language),
                     ensure_ascii=False))
