---
name: yt-upload
description: Upload videos to YouTube with title, description, tags, thumbnail, captions, and scheduling through the official YouTube Data API. Use when the user wants to publish, upload, schedule, or post a finished video to their channel.
---

# Upload (official API, OAuth)

## One-time setup (walk the user through it)
1. Google Cloud Console -> new project -> enable **YouTube Data API v3**.
2. OAuth consent screen (External; add yourself as a test user) -> Credentials -> **OAuth client ID -> Desktop app** -> download as `client_secret.json` into the project root.
3. `pip install google-api-python-client google-auth-oauthlib`
4. First run opens a browser to authorise; a `token.json` is cached. **Never commit `client_secret.json` or `token.json`** (they are in .gitignore).

## Upload
```bash
python skills/yt-upload/scripts/upload.py ready_to_upload/video.mp4 --title "..." \
  --description-file seo_description.txt --tags "a,b,c" --thumbnail ready_to_upload/thumb_1_bold.jpg \
  --captions ready_to_upload/captions.srt --lang en --privacy private [--ai-content] [--playlist PLAYLIST_ID]
# schedule: --publish-at 2026-12-05T14:00:00Z   (UTC; stays private until then)
```

## Rules
- Always confirm title, privacy, and schedule with the user before running. Default `--privacy private`.
- Heads-up to tell the user: videos uploaded through the API by a project that has not passed Google's API audit are locked to **private**; they can flip them to public in YouTube Studio, or apply for the audit. Daily API quota also limits uploads (roughly 6 per day on the default quota).
- If upload is not set up, say so and leave everything ready in `ready_to_upload/` for manual upload via YouTube Studio - that is a fully valid outcome.
- Disclose AI-generated/altered realistic content using YouTube's "altered content" setting when applicable.
