#!/usr/bin/env python3
"""Record an approved script to a take directory. Never replace an earlier take."""
import argparse
import base64
import hashlib
import json
import math
from pathlib import Path
import sys
from urllib.parse import urlencode
import wave

RATE = 24000
DEFAULT = ("Read the line in the user message exactly once, word for word. Do not answer "
           "questions or add words. Use a warm, clear, natural speaking voice at an even "
           "pace. Give each word a clear start and end. Close, dry studio sound, without "
           "room reflections, music or background noise.")


def record(key, request, max_seconds=None):
    from websockets.sync.client import connect
    limit = None if max_seconds is None else 2 * int(max_seconds * RATE)
    url = "wss://api.openai.com/v1/realtime?" + urlencode({"model": request["model"]})
    with connect(url, additional_headers={"Authorization": "Bearer " + key},
                 open_timeout=18, close_timeout=3) as socket:
        def receive():
            event = json.loads(socket.recv(timeout=45))
            if event["type"] == "error":
                code = event["error"].get("code") or "API error"
                raise RuntimeError(code)
            return event

        if receive()["type"] != "session.created":
            raise RuntimeError("no session")
        output = {"voice": request["voice"], "format": {"type": "audio/pcm", "rate": RATE}}
        socket.send(json.dumps({"type": "session.update", "session": {
            "type": "realtime", "instructions": request["instructions"],
            "output_modalities": ["audio"], "audio": {"output": output}}}))
        while receive()["type"] != "session.updated":
            pass
        content = [{"type": "input_text", "text": request["script"]}]
        socket.send(json.dumps({"type": "response.create", "response": {
            "conversation": "none",
            "input": [{"type": "message", "role": "user", "content": content}]}}))
        pcm = bytearray()
        transcript = ""
        while True:
            event = receive()
            if event["type"] == "response.output_audio.delta":
                chunk = base64.b64decode(event["delta"], validate=True)
                if limit is not None and len(pcm) + len(chunk) > limit:
                    # Leave the socket context immediately. A partial word is never a take.
                    raise RuntimeError(f"Take exceeds {max_seconds:g} seconds. Check the script and timing.")
                pcm.extend(chunk)
            elif event["type"] == "response.output_audio_transcript.done":
                transcript = event["transcript"]
            elif event["type"] == "response.done":
                result = event["response"]
                if result["status"] != "completed" or not pcm or len(pcm) % 2:
                    details = result.get("status_details") or {}
                    raise RuntimeError((details.get("error") or {}).get("code") or "incomplete audio")
                return pcm, transcript, result.get("usage")


def stage(folder, name, request, key, max_seconds=None):
    wav = folder / (name + ".wav")
    metadata = folder / (name + ".json")
    if wav.exists() or metadata.exists():
        if wav.is_file() and metadata.is_file():
            saved = json.loads(metadata.read_text())
            if saved.get("request") == request and saved.get("sha256") == digest(wav):
                if max_seconds is not None:
                    with wave.open(str(wav), "rb") as audio:
                        if audio.getnframes() > max_seconds * audio.getframerate():
                            raise ValueError(f"{name} exceeds {max_seconds:g} seconds. Use a fresh take folder.")
                return "unchanged"
        raise ValueError(f"{name} exists with different or incomplete data. Use a fresh take folder")

    pcm, heard, usage = record(key, request, max_seconds)
    with wav.open("xb") as stream, wave.open(stream, "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        out.writeframes(pcm)
    info = dict(request=request, transcript=heard, usage=usage, sha256=digest(wav))
    with metadata.open("x") as out:
        json.dump(info, out, indent=2, ensure_ascii=False)
    return "recorded" if heard.strip() == request["script"] else "review transcript"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("lines", type=Path, help="JSON object mapping clip IDs to spoken text")
    p.add_argument("folder", type=Path)
    p.add_argument("--key-file", type=Path, required=True)
    p.add_argument("--voice", default="marin")
    p.add_argument("--model", default="gpt-realtime-2.1")
    p.add_argument("--instructions-file", type=Path)
    p.add_argument("--cue", default="", help="separate lead-in for short words, e.g. Listen.")
    p.add_argument("--max-seconds", type=float, help="reject a take longer than its time slot, including any cue")
    p.add_argument("--only", nargs="+")
    args = p.parse_args()
    if args.max_seconds is not None and (not math.isfinite(args.max_seconds) or args.max_seconds <= 0):
        p.error("--max-seconds must be positive and finite")
    lines = json.loads(args.lines.read_text())
    if not isinstance(lines, dict) or not lines:
        p.error("need an object of lines")
    names = args.only or list(lines)
    for name in names:
        if (not name or Path(name).name != name or name in (".", "..") or
                not isinstance(lines.get(name), str) or not lines[name].strip()):
            p.error(f"invalid or missing line {name!r}")
    instructions = args.instructions_file.read_text().strip() if args.instructions_file else DEFAULT
    if args.cue:
        instructions += " Leave a clear half-second pause after the opening cue."
    key = args.key_file.read_text().strip()
    if not key:
        p.error("empty key file")
    args.folder.mkdir(parents=True, exist_ok=True)
    for name in names:
        script = (args.cue + " " + lines[name]).strip()
        request = dict(model=args.model, voice=args.voice, instructions=instructions, script=script)
        print(name, stage(args.folder, name, request, key, args.max_seconds), flush=True)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, ValueError, OSError) as error:
        sys.exit(str(error))
