---
name: yt-brand
description: Manage a reusable channel brand profile (brand.json) with accent color, font, caption style, default voice/language, and watermark settings, and apply it consistently across new or existing video projects. Use when the creator wants consistent channel styling, branding, colors, or fonts across videos.
---

# Channel Brand Kit

Create a reusable `brand.json` in your channel workspace:
```bash
python skills/yt-brand/scripts/brand.py init --channel "My Channel" --accent FFE600 --lang en --style pop
python skills/yt-brand/scripts/brand.py apply my-video --brand brand.json
```
When `brand.json` sits in a project folder (or its parent workspace), `autopilot.py build` picks up its styling automatically.
