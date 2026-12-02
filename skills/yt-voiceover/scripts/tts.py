#!/usr/bin/env python3
"""Text -> voiceover. Engines: auto (edge -> kokoro -> local), edge, kokoro (offline neural), local (OS), piper, elevenlabs.

  python tts.py script.txt out.mp3 --engine auto --lang en
  python tts.py script.txt out.mp3 --engine kokoro --voice af_heart
  python tts.py --list-voices --lang hi
"""
import argparse, asyncio, os, platform, shutil, socket, subprocess, sys, tempfile, urllib.request, wave
from pathlib import Path

DEFAULT_VOICES = {"en": "en-US-AndrewNeural", "hi": "hi-IN-MadhurNeural", "kn": "kn-IN-GaganNeural",
                  "mr": "mr-IN-ManoharNeural", "bn": "bn-IN-BashkarNeural", "ml": "ml-IN-MidhunNeural",
                  "gu": "gu-IN-NiranjanNeural", "ur": "ur-IN-SalmanNeural", "es": "es-ES-AlvaroNeural",
                  "fr": "fr-FR-HenriNeural", "de": "de-DE-ConradNeural", "pt": "pt-BR-AntonioNeural",
                  "ta": "ta-IN-ValluvarNeural", "te": "te-IN-MohanNeural", "ar": "ar-SA-HamedNeural",
                  "ja": "ja-JP-KeitaNeural", "ko": "ko-KR-InJoonNeural", "id": "id-ID-ArdiNeural"}
KOKORO_BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
KOKORO_VOICES = {"en": "af_heart", "hi": "hf_alpha", "es": "ef_dora", "fr": "ff_siwis", "pt": "pf_dora", "ja": "jf_alpha"}
KOKORO_LANGS = {"en": "en-us", "hi": "hi", "es": "es", "fr": "fr-fr", "pt": "pt-br", "ja": "ja"}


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


def kokoro(text, out, voice, lang):
    """Free neural offline TTS via kokoro-onnx (models cached from GitHub Releases)."""
    try:
        import numpy as np
        from kokoro_onnx import Kokoro
    except ImportError:
        sys.exit("Missing dependency: pip install kokoro-onnx")
    cache = Path.home() / ".cache" / "youtube-autopilot" / "kokoro"
    cache.mkdir(parents=True, exist_ok=True)
    model_p, voices_p = cache / "kokoro-v1.0.onnx", cache / "voices-v1.0.bin"
    for fp in (model_p, voices_p):
        if not fp.exists():
            print(f"Downloading {fp.name} from GitHub Releases...", file=sys.stderr)
            req = urllib.request.Request(f"{KOKORO_BASE}/{fp.name}", headers={"User-Agent": "youtube-autopilot/0.1"})
            with urllib.request.urlopen(req, timeout=180) as r:
                fp.write_bytes(r.read())
    samples, sr = Kokoro(str(model_p), str(voices_p)).create(
        text, voice=voice or KOKORO_VOICES.get(lang, "af_heart"),
        speed=1.0, lang=KOKORO_LANGS.get(lang, "en-us")
    )
    pcm = (np.asarray(samples) * 32767).clip(-32768, 32767).astype("<i2").tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        wav = out if str(out).lower().endswith(".wav") else os.path.join(tmp, "kokoro.wav")
        with wave.open(wav, "wb") as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(int(sr)); wf.writeframes(pcm)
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
    ap.add_argument("--engine", choices=["auto", "edge", "kokoro", "local", "piper", "elevenlabs"], default="auto")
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
            print(f"Edge TTS unavailable ({exc}); trying offline fallback...", file=sys.stderr)
            try:
                import kokoro_onnx  # noqa: F401
                kokoro(text, a.out, a.voice, a.lang)
            except Exception:
                local(text, a.out)
    elif a.engine == "edge":
        edge(text, a.out, a.voice or DEFAULT_VOICES.get(a.lang, DEFAULT_VOICES["en"]), a.rate)
    elif a.engine == "kokoro":
        kokoro(text, a.out, a.voice, a.lang)
    elif a.engine == "local":
        local(text, a.out)
    elif a.engine == "piper":
        piper(text, a.out, a.voice)
    else:
        elevenlabs(text, a.out, a.voice)
    print("Saved", a.out)


if __name__ == "__main__":
    main()
