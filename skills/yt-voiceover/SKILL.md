---
name: yt-voiceover
description: Generate natural text-to-speech voiceovers for YouTube videos and Shorts with a free voice (no API key), a fully offline voice, or ElevenLabs. Use when the user wants narration, an AI voice, a voiceover, TTS, a Hindi or other-language voice, or to convert script.txt to audio.
---

# Voiceover

```bash
python skills/yt-voiceover/scripts/tts.py script.txt voice.mp3 --engine edge --lang en
python skills/yt-voiceover/scripts/tts.py --list-voices --lang hi      # browse voices for a language
```

## Engines
| Engine | Cost | Needs | Notes |
|---|---|---|---|
| `auto` (default) | free | `edge-tts`, `kokoro-onnx`, or OS speech | Uses `edge` online; falls back to `kokoro` (GitHub Releases) or `local` OS speech if offline. |
| `edge` | free | `pip install edge-tts`, internet | 400+ voices, 70+ languages incl. Hindi, Tamil, Spanish. Best quality/effort. |
| `kokoro` | free | `pip install kokoro-onnx` | Natural offline neural voices (`af_heart`, Hindi `hf_alpha`); models download from GitHub Releases. |
| `local` | free | Built-in Windows/macOS `say` or Linux `espeak-ng` | Zero-internet fallback. |
| `piper` | free | piper binary + `.onnx` voice via `--voice` | Fully offline/private neural voices. |
| `elevenlabs` | paid | `ELEVENLABS_API_KEY` env var | Most expressive; use `--voice <voice_id>`. |

## Tips
- Pick the voice with the user: generate a 10-second sample with 2-3 voices (`--list-voices`) before the full read.
- Speed: `--rate +8%` suits Shorts; keep `+0%` for long explainers.
- Pronunciation: spell tricky names phonetically in script.txt ("Kubernetes" -> "koo-ber-NET-eez").
- Never clone or imitate a real person's voice without their permission.
- After generating, check duration with `ffprobe -v error -show_entries format=duration -of csv=p=0 voice.mp3`; for Shorts it must be under 60s (YouTube allows up to 3 minutes for Shorts now, but under 60s still performs best for most topics).
