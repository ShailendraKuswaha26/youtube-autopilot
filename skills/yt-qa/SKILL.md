---
name: yt-qa
description: Pre-upload quality assurance checks for YouTube videos and Shorts — verifies resolution, aspect ratio, duration, audio presence, LUFS loudness, black frames, SRT captions, and thumbnail file sizes under 2 MB. Use before uploading or when the user wants to check/verify an exported video.
---

# Pre-upload Quality Assurance

Run before uploading any video:
```bash
python skills/yt-qa/scripts/qa.py my-video/ready_to_upload --format shorts
```
Checks:
- Video resolution (`1080x1920` for Shorts, `1920x1080` for long), FPS, and audio stream presence
- Shorts duration check (`<= 60s` recommended)
- Integrated loudness (`LUFS` via FFmpeg `ebur128`, warns if outside `-24` to `-10 LUFS`)
- Black-frame detection (`>= 0.5s` dead black)
- `captions.srt` non-empty and thumbnails `< 2 MB`
