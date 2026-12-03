<div align="center">

# 🎬 YouTube Autopilot

**Idea → script → voice → captions → edit → thumbnail → SEO → upload-ready. One plugin for Claude.**

Free by default · Runs on your computer · Shorts + long videos · Hindi, English & 90+ languages

[![CI](https://github.com/preetamvr1595/youtube-autopilot/actions/workflows/ci.yml/badge.svg)](https://github.com/preetamvr1595/youtube-autopilot/actions)
![License](https://img.shields.io/badge/license-MIT-green)
![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)

[🌐 हिंदी में पढ़ें (Hindi README)](README.hi.md)
[🌐 मराठीत वाचा (Marathi README)](README.mr.md)

![demo](docs/demo.gif)

</div>

## What it does

Tell Claude *"make a 40-second Short about X"* or hand it a raw recording. It runs the whole production line and leaves a `ready_to_upload/` folder.

| Stage | What you get |
|---|---|
| 📝 **Script** | Hook options, retention-tuned script, shot list |
| 🎙️ **Voiceover** | Free AI voice (`edge-tts`), offline neural (`kokoro`), OS fallback, `piper`, or ElevenLabs. Hindi, Kannada, Marathi, Tamil, Telugu, Bengali, Spanish, 70+ languages |
| 🎞️ **Stock Media** | Royalty-free B-roll from Pexels, Pixabay, or Wikimedia Commons (no key needed) + `licences.json` |
| 💬 **Captions** | Whisper word-level timing → bounce *pop* (with key-word highlight), *karaoke*, or *classic* + `.srt` |
| ✂️ **Editing** | Silence + filler cut, 16:9→9:16, auto-ducked music/ambient pad, `-16 LUFS` loudness, Ken Burns motion + `xfade` transitions, studio beat slides when `assets/` is empty |
| 🎨 **Brand & QA** | Reusable `brand.json` channel kit + pre-upload `yt-qa` checks (LUFS, black frames, resolution, safe thumbnails) |
| 🖼️ **Thumbnails** | 4 A/B variants, 1280×720, under 2 MB, bundled `Anton` bold font, optional subject cutout |
| 🔎 **SEO** | Titles, description, tags, chapters, pinned comment |
| 📱 **Shorts clipper** | Long video/podcast → best moments → captioned vertical Shorts |
| 🚀 **Upload** | Official YouTube API with scheduling, playlists & `--ai-content` disclosure (private by default) |

## Install

**Claude Code**
```
/plugin marketplace add preetamvr1595/youtube-autopilot
/plugin install youtube-autopilot@youtube-autopilot
```

**Claude desktop / Cowork:** download `youtube-autopilot.zip` from [Releases](../../releases), add it as a plugin, and open a local workspace folder (note: this runs FFmpeg & Python locally, so use **Claude Code** or **Cowork**, not plain `claude.ai` web chat).

**Then, once (anywhere on your computer):**
```bash
pip install pillow faster-whisper edge-tts   # + install FFmpeg: https://ffmpeg.org/download.html
```
*(Optional: run `python scripts/autopilot.py doctor` inside the plugin folder to verify all tools.)*

## Use it

Just talk to Claude:
- *"Make a 45-second Short in Hindi about 3 habits of rich people. Use the images in ./assets."*
- *"Here's my recording. Cut the silences, make it vertical, add pop captions."*
- *"Turn this 40-minute podcast into 5 Shorts."*
- *"Give me 4 thumbnails and 5 title options for this script."*

Or run the pipeline yourself:
```bash
python scripts/autopilot.py new my-video --format shorts --lang en
# write my-video/script.txt, drop images/clips in my-video/assets/
python scripts/autopilot.py build my-video          # → my-video/ready_to_upload/
python scripts/autopilot.py polish recording.mp4    # your own footage → cut + vertical + captions
```

Every script also works alone and has `--help`.

## Why this is different
- **Free and private by default.** No subscription needed to get a finished video.
- **Everything is a plain script + a skill file.** Read it, fork it, extend it.
- **Multilingual first.** Voice, captions, and fonts are built for non-English creators too.
- **Honest automation.** You approve the creative choices; it removes the grind. Nothing uploads without your confirmation.

## Roadmap
- [x] Auto b-roll from free stock APIs (Pexels/Pixabay)
- [x] Studio motion-graphic beat slides + `xfade` transitions + ambient pad when no assets supplied
- [ ] Face-tracking reframe for Shorts
- [ ] More caption styles + emoji pops
- [ ] Auto-translate + dub into other languages
- [ ] Batch mode / content calendar
- [ ] Analytics-driven title & thumbnail suggestions

Vote on or add ideas in [Issues](../../issues). See [CONTRIBUTING.md](CONTRIBUTING.md) - new caption styles and thumbnail templates are great first PRs.

## Responsible use
Only use footage, images, and music you have rights to. Disclose realistic AI-generated content per YouTube's policy. Don't clone voices without consent.

## License
MIT
