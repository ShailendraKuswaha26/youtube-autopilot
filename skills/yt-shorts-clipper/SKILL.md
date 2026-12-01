---
name: yt-shorts-clipper
description: Turn a long YouTube video, podcast, or stream into multiple captioned vertical Shorts by finding the best moments. Use when the user wants to repurpose, clip, cut highlights, make Shorts/Reels/TikToks from a long video, or get more content from one recording.
---

# Long video -> Shorts

1. **Transcribe**: `python skills/yt-captions/scripts/captions.py long.mp4 --out-dir cap/ --format long`
2. **Find candidates**: `python skills/yt-shorts-clipper/scripts/candidates.py cap/words.json --out candidates.json`
   (gives the full sentence-timestamped transcript and ~15 heuristic-scored windows of 20-55s).
3. **Pick with judgement (this is your job, not the script's)**: read the transcript. Choose 3-8 moments that are self-contained (make sense with no context), start on a strong line (adjust `start` to a sentence start; trim weak lead-in), have a clear payoff, and end cleanly. Show the user a table: #, timestamps, hook line, why it works. Let them veto.
4. **Render each**:
   `python skills/yt-shorts-clipper/scripts/clip_short.py long.mp4 --start 132.4 --end 171.0 --words cap/words.json --out short_01.mp4 --mode blur --style pop`
   (cuts, reframes to 9:16, burns word-synced captions, and normalises loudness).
5. For each Short, write a title + description via `yt-seo`, and make a cover frame if wanted.

Notes: use `--mode crop` for one centered speaker, `blur` otherwise. Hindi/other scripts need `--font` and `--fonts-dir`. Credit guests properly and only clip footage the creator has rights to.
