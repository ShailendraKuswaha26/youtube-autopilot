---
name: yt-thumbnail
description: Generate high-click-through YouTube thumbnails - 4 A/B-test variants at 1280x720 under 2MB with bold outlined text, contrast boosting, and optional subject cutout. Use when the user wants a thumbnail, cover image, video title card, or CTR improvement.
---

# Thumbnails

```bash
python skills/yt-thumbnail/scripts/thumbnail.py --title "I QUIT MY JOB" --image bg.jpg --out-dir thumbs/
python skills/yt-thumbnail/scripts/thumbnail.py --title "5 AI TOOLS" --subject person_cutout.png --accent FFE600
python skills/yt-thumbnail/scripts/thumbnail.py --title "..." --image face.jpg --remove-bg   # needs: pip install rembg
```
Variants: `1_bold` (accent text, dark gradient), `2_band` (bottom caption band), `3_urgent` (red/white), `4_block` (color block, dark text).

## Craft rules (apply when choosing title text and image)
- **3-5 words max**, ideally different from the video title (curiosity gap, not repetition).
- One focal point: a face with a clear emotion, or one object. Big, high contrast, readable at phone size - test by viewing at 320px wide.
- Avoid text in the bottom-right corner (the duration badge covers it).
- Do not mislead: the thumbnail must be honest about the video. Misleading ones hurt retention and risk strikes.
- Generate the variants, then **view them** and tell the creator which you recommend and why. Suggest uploading 2-3 and using YouTube's built-in "Test & compare".
- Custom fonts: put a bold .ttf/.otf in `assets/fonts/` (e.g. Anton, Bebas Neue - both free) and it is picked up automatically. For Hindi titles use a Devanagari bold font.
