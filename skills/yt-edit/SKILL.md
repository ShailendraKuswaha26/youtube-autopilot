---
name: yt-edit
description: Automated video editing with FFmpeg - remove silences and dead air, convert horizontal 16:9 to vertical 9:16 for Shorts/Reels/TikTok, add music that ducks under the voice, and assemble a video from images and clips with a voiceover and Ken Burns zoom. Use when the user wants to edit, cut, trim, reframe, resize, add background music, or build a video from assets.
---

# Editing toolkit (all FFmpeg, all free)

Scripts live in `skills/yt-edit/scripts/`. Run any with `--help`.

| Goal | Command |
|---|---|
| Remove silence / dead air | `silence_cut.py in.mp4 out.mp4 [--noise -35] [--min-silence 0.45]` |
| 16:9 -> 9:16 | `reframe.py in.mp4 out.mp4 --mode blur` (full frame over blurred bg) or `--mode crop --x 0.5` (face-centered crop; adjust `--x`) |
| Music that ducks under voice | `mix_music.py video.mp4 music.mp3 out.mp4 --music-vol 0.25` |
| Voiceover + images/clips -> video | `assemble.py voice.mp3 out.mp4 --assets folder/ --script script.txt --format shorts --ambient` (auto-slides if `assets/` empty, alternating motion, `xfade` transitions, ducked music/ambient pad) |
| Auto stock b-roll (Pexels/Pixabay) | `broll.py --shots shots.json --out-dir assets/ --format shorts` (uses `PEXELS_API_KEY` or `PIXABAY_API_KEY`) |
| Standalone motion-graphic cards | `slides.py --script script.txt --out-dir slides/ --format shorts` |

## Recommended order
silence_cut -> reframe (if Shorts) -> assemble/music -> **captions last** (so caption timing matches the final cut).

## Judgement
- `--noise -35` suits quiet rooms; use `-30` for noisy rooms, `-45` if it cuts real speech. Preview the result's length change printed by the script.
- Use `crop` for talking-head footage where the speaker is centered; use `blur` for screen recordings, wide shots, or anything with important edges.
- Music: only royalty-free or user-provided tracks (YouTube Audio Library, Pixabay Music). Never ship copyrighted songs.
- Check output: `ffprobe` the size/duration and view a frame before moving on.
- For fancier edits (b-roll timing, zooms on emphasis), write a one-off FFmpeg filtergraph and explain it; keep scripts reusable if the pattern repeats.
