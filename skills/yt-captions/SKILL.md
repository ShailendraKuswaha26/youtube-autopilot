---
name: yt-captions
description: Create accurate word-by-word captions and subtitles (SRT plus animated burned-in styles like TikTok-style pop, karaoke highlight, classic) for YouTube videos and Shorts using Whisper. Use when the user wants captions, subtitles, a transcript, word-level timing, "caption pop" style text, or to burn subtitles into a video. Supports Hindi and 90+ languages.
---

# Captions

## 1. Transcribe + style
```bash
python skills/yt-captions/scripts/captions.py voice_or_video.mp4 --out-dir captions/ --format shorts --style pop
```
Produces `words.json` (word-level timestamps, reused by other skills), `captions.srt` (upload to YouTube as real captions), and `captions.ass` (animated burn-in).

Styles: `pop` (one big word at a time - Shorts), `karaoke` (line with moving highlight), `classic` (clean lower-third lines - long videos).
Options: `--model small|medium|large-v3` (bigger = more accurate and slower), `--lang hi` (force language), `--font "Noto Sans Devanagari"` for Hindi (put the .ttf in `assets/fonts/`).

## 2. Burn into video
```bash
python skills/yt-captions/scripts/burn.py video.mp4 captions/captions.ass final.mp4 --fonts-dir assets/fonts
```

## Rules
- Always verify: extract a frame while speech is happening and look at it (position, readability, no overlap with the platform UI).
- If the transcript has errors (names, jargon), fix `words.json` text, then rerun with `--words-json captions/words.json` - no need to re-transcribe.
- Shorts captions sit in the lower-middle, above the UI buttons; do not move them to the very bottom.
- Always ship the `.srt` too; real captions help accessibility and search.
