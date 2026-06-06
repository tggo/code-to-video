#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate per-scene voiceover with ONE consistent voice via ElevenLabs request stitching.

Each scene is its own mp3 (easy to sync to a Remotion scene), but every call references the
previous request ids so the whole narration keeps a single prosody — no "different narrators"
effect between scenes.

Usage:
    export ELEVENLABS_API_KEY=...
    python3 gen-voiceover.py            # writes public/voiceover/<comp>/<slug>.mp3

Then, in Remotion, size each scene to its clip:
    ffprobe -v error -show_entries format=duration -of csv=p=0 <slug>.mp3
    durationInFrames = ceil(seconds * fps) + ~20
"""
import json, os, time, urllib.request
from pathlib import Path

API_KEY = os.environ["ELEVENLABS_API_KEY"]

# A standard documentary narrator (premade). Swap for any voice id.
#   George  JBFqnCBsd6RMkjVDRZzb  (warm storyteller)
#   Brian   nPczCjzI2devNBz1zQrb  (deep, resonant)
#   Daniel  onwK4e9ZLuTAKqWW03F9  (steady broadcaster)
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"
MODEL = "eleven_turbo_v2_5"          # cheap + multilingual; not eleven_v3
COMP = "my-video"

OUT = Path(__file__).resolve().parent.parent / "public" / "voiceover" / COMP
OUT.mkdir(parents=True, exist_ok=True)

# ordered (scene_id, text) — keep ids matching your Remotion scenes
SEGMENTS = [
    ("01-intro", "Replace this with your narration for scene one."),
    ("02-body",  "Scene two. The voice will stay consistent across all of these."),
    ("03-outro", "Scene three. Thanks for watching."),
]

url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=mp3_44100_128"
voice_settings = {"stability": 0.5, "similarity_boost": 0.8, "style": 0.12, "use_speaker_boost": True}

prev_ids: list[str] = []
for slug, text in SEGMENTS:
    body = {"text": text, "model_id": MODEL, "voice_settings": voice_settings}
    if prev_ids:
        body["previous_request_ids"] = prev_ids[-3:]   # <-- request stitching
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"xi-api-key": API_KEY, "Content-Type": "application/json"},
    )
    print(f"=== {slug} ({len(text)} chars) ===", flush=True)
    try:
        with urllib.request.urlopen(req, timeout=240) as r:
            (OUT / f"{slug}.mp3").write_bytes(r.read())
            rid = r.headers.get("request-id") or r.headers.get("x-request-id")
            if rid:
                prev_ids.append(rid)
        print("  ok")
    except Exception as e:
        print(f"  FAIL: {e}")
    time.sleep(1.5)

print("--- done ---")
