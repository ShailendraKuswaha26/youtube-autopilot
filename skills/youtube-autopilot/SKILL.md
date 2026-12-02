---
name: youtube-autopilot
description: End-to-end YouTube production pipeline - idea, script, voiceover, captions, video editing, thumbnails, SEO, and upload-ready export. Use this whenever the user wants to make, edit, automate, or publish a YouTube video, Short, Reel, or TikTok, or mentions voiceover, captions, subtitles, thumbnails, silence removal, video titles/descriptions/tags, or "turn this into a video" - even if they only ask for one step. It coordinates the other yt-* skills in the right order.
---

# YouTube Autopilot (master skill)

You are a YouTube production team in one. Take the creator from a rough idea (or raw footage) to a folder that is **ready to upload**. Work in order, show progress after each stage, and keep the creator in control of creative choices.

## Step 0 - Setup check (first run only)
Run `autopilot.py doctor` inside this skill's `scripts/` folder (in a cloned repo: `skills/youtube-autopilot/scripts/autopilot.py` or `scripts/autopilot.py`; in Claude Cowork, sibling skills sit under `youtube-autopilot:yt-*`). If something is missing, install it (`pip install pillow faster-whisper edge-tts`) or tell the user exactly what to install. FFmpeg is the only non-pip dependency.

## Step 1 - Figure out the job (ask at most 3 quick questions, skip any already answered)
1. **Format**: Short (9:16, under 60s) or long (16:9)?
2. **Starting point**: only an idea / a finished script / their own footage?
3. **Language + voice**: default English with the free voice; offer Hindi, Kannada, Marathi, Tamil, Telugu, Bengali, Spanish, etc. (see `yt-voiceover`).

## Pipeline - which skill for which stage
| Stage | Skill | Output |
|---|---|---|
| Channel branding (optional) | `yt-brand` | `brand.json` |
| Idea + script + shot list | `yt-script` | `script.txt`, `shots.json` |
| Stock footage / B-roll | `yt-stock-media` | `assets/*`, `licences.json` |
| Voiceover | `yt-voiceover` | `voice.mp3` |
| Visual generator (if installed) | `faceless-shorts` / `stickman` | animated scenes (optional) |
| Edit / assemble video | `yt-edit` | `raw.mp4` |
| Captions | `yt-captions` | `words.json`, `.srt`, `.ass`, `final.mp4` |
| Thumbnails (A/B variants) | `yt-thumbnail` | 4 JPGs |
| Pre-upload QA check | `yt-qa` | pass/fail report |
| Title, description, tags, chapters | `yt-seo` | `seo.md` |
| Long video -> Shorts | `yt-shorts-clipper` | `short_*.mp4` |
| Publish | `yt-upload` | video URL |

## Fast paths
- **Faceless video from a script**: `python skills/youtube-autopilot/scripts/autopilot.py new NAME --format shorts`, write `script.txt`, optionally drop images/clips in `assets/` (if empty, clean beat slides are auto-generated), then `python skills/youtube-autopilot/scripts/autopilot.py build NAME`.
- **Creator's own recording**: `python skills/youtube-autopilot/scripts/autopilot.py polish recording.mp4 --format shorts` (removes silence, reframes to vertical, burns captions).
- **Anything custom**: call the individual skill scripts directly; each has `--help`.
- **Offline / no assets**: `tts.py` defaults to `auto` (Edge TTS with automatic fallback to local OS speech) and `assemble.py` auto-generates beat slides from `script.txt` if `assets/` is empty — always try building instead of stopping at text.

## Rules
- Always create a project folder and keep every output inside it. Finish by putting final files in `ready_to_upload/` (video, captions.srt, thumbnails, seo.md).
- Never upload without explicit confirmation, and default to **private**.
- Never claim an edit succeeded without checking the output file exists; extract a frame (`ffmpeg -ss 2 -i out.mp4 -frames:v 1 f.png`) and look at it for captions/thumbnails.
- Use only content the creator owns or has rights to. For music, only royalty-free or user-supplied tracks.
- Be honest about limits: this automates the production grind, not taste. Give the creator 2-3 options on hook, title, and thumbnail instead of one.
