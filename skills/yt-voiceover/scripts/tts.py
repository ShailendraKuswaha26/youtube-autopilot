#!/usr/bin/env python3
"""Text -> voiceover. Engines: edge (free, no key), piper (fully offline), elevenlabs (API key).

  python tts.py script.txt out.mp3 --engine edge --lang hi
  python tts.py --list-voices --lang hi
"""
import argparse, asyncio, os, subprocess, sys
from pathlib import Path

DEFAULT_VOICES = {"en": "en-US-AndrewNeural", "hi": "hi-IN-MadhurNeural", "es": "es-ES-AlvaroNeural",
                  "fr": "fr-FR-HenriNeural", "de": "de-DE-ConradNeural", "pt": "pt-BR-AntonioNeural",
                  "ta": "ta-IN-ValluvarNeural", "te": "te-IN-MohanNeural", "ar": "ar-SA-HamedNeural",
                  "ja": "ja-JP-KeitaNeural", "ko": "ko-KR-InJoonNeural", "id": "id-ID-ArdiNeural"}


def edge(text, out, voice, rate):
    try:
        import edge_tts
    except ImportError:
        sys.exit("Missing dependency: pip install edge-tts")
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(out))


def list_voices(lang):
    import edge_tts
    for v in asyncio.run(edge_tts.list_voices()):
        if not lang or v["Locale"].lower().startswith(lang.lower()):
            print(f"{v['ShortName']:32} {v['Gender']:7} {v['Locale']}")


def piper(text, out, model):
    if not model:
        sys.exit("piper needs --voice /path/to/model.onnx (download from github.com/rhasspy/piper)")
    wav = str(Path(out).with_suffix(".wav"))
    subprocess.run(["piper", "--model", model, "--output_file", wav], input=text.encode(), check=True)
    if not out.endswith(".wav"):
        subprocess.run(["ffmpeg", "-y", "-i", wav, out], check=True, capture_output=True)


def elevenlabs(text, out, voice_id):
    import requests
    key = os.environ.get("ELEVENLABS_API_KEY") or sys.exit("Set ELEVENLABS_API_KEY")
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id or '21m00Tcm4TlvDq8ikWAM'}",
                      headers={"xi-api-key": key}, timeout=300,
                      json={"text": text, "model_id": "eleven_multilingual_v2"})
    r.raise_for_status()
    Path(out).write_bytes(r.content)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("script", nargs="?"); ap.add_argument("out", nargs="?")
    ap.add_argument("--engine", choices=["edge", "piper", "elevenlabs"], default="edge")
    ap.add_argument("--lang", default="en"); ap.add_argument("--voice")
    ap.add_argument("--rate", default="+0%", help="edge speed, e.g. +10%% or -5%%")
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()
    if a.list_voices:
        return list_voices(a.lang)
    if not (a.script and a.out):
        ap.error("need script.txt and output path")
    text = Path(a.script).read_text(encoding="utf-8").strip()
    if a.engine == "edge":
        edge(text, a.out, a.voice or DEFAULT_VOICES.get(a.lang, DEFAULT_VOICES["en"]), a.rate)
    elif a.engine == "piper":
        piper(text, a.out, a.voice)
    else:
        elevenlabs(text, a.out, a.voice)
    print("Saved", a.out)


if __name__ == "__main__":
    main()
