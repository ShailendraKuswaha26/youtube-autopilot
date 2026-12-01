#!/usr/bin/env python3
"""Text -> voiceover. Engines: auto (edge with offline fallback), edge (free online), local (OS speech), piper (offline), elevenlabs.

  python tts.py script.txt out.mp3 --engine auto --lang en
  python tts.py --list-voices --lang hi
"""
import argparse, asyncio, os, platform, shutil, socket, subprocess, sys, tempfile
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


def local(text, out):
    """Built-in offline OS text-to-speech fallback (Windows SAPI, macOS say, Linux espeak)."""
    sysname = platform.system()
    with tempfile.TemporaryDirectory() as tmp:
        wav = out if str(out).lower().endswith(".wav") else os.path.join(tmp, "speech.wav")
        txt = os.path.join(tmp, "script.txt")
        Path(txt).write_text(text, encoding="utf-8")
        if sysname == "Windows":
            ps = (
                "$ErrorActionPreference = 'Stop'; "
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                f"$s.SetOutputToWaveFile('{wav.replace(chr(39), chr(39)*2)}'); "
                f"$s.Speak([IO.File]::ReadAllText('{txt.replace(chr(39), chr(39)*2)}', [Text.Encoding]::UTF8)); "
                "$s.Dispose()"
            )
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True)
            if r.returncode != 0 or not Path(wav).exists() or Path(wav).stat().st_size == 0:
                sys.exit(f"Offline Windows TTS failed: {r.stderr.strip() or 'no voice available'}. Connect to internet for free Edge TTS or use --engine piper.")
        elif sysname == "Darwin" and shutil.which("say"):
            aiff = os.path.join(tmp, "speech.aiff")
            subprocess.run(["say", "-f", txt, "-o", aiff], check=True)
            subprocess.run(["ffmpeg", "-y", "-i", aiff, wav], check=True, capture_output=True)
        else:
            cmd = shutil.which("espeak-ng") or shutil.which("espeak")
            if not cmd:
                sys.exit("No offline TTS found (install espeak-ng or piper)")
            subprocess.run([cmd, "-f", txt, "-w", wav], check=True)
        if wav != out:
            subprocess.run(["ffmpeg", "-y", "-i", wav, out], check=True, capture_output=True)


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
    ap.add_argument("--engine", choices=["auto", "edge", "local", "piper", "elevenlabs"], default="auto")
    ap.add_argument("--lang", default="en"); ap.add_argument("--voice")
    ap.add_argument("--rate", default="+0%", help="edge speed, e.g. +10%% or -5%%")
    ap.add_argument("--list-voices", action="store_true")
    a = ap.parse_args()
    if a.list_voices:
        return list_voices(a.lang)
    if not (a.script and a.out):
        ap.error("need script.txt and output path")
    text = Path(a.script).read_text(encoding="utf-8").strip()
    if a.engine == "auto":
        try:
            with socket.create_connection(("speech.platform.bing.com", 443), timeout=3):
                pass
            edge(text, a.out, a.voice or DEFAULT_VOICES.get(a.lang, DEFAULT_VOICES["en"]), a.rate)
        except Exception as exc:
            print(f"Edge TTS unavailable ({exc}); falling back to offline OS voice...", file=sys.stderr)
            local(text, a.out)
    elif a.engine == "edge":
        edge(text, a.out, a.voice or DEFAULT_VOICES.get(a.lang, DEFAULT_VOICES["en"]), a.rate)
    elif a.engine == "local":
        local(text, a.out)
    elif a.engine == "piper":
        piper(text, a.out, a.voice)
    else:
        elevenlabs(text, a.out, a.voice)
    print("Saved", a.out)


if __name__ == "__main__":
    main()
