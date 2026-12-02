---
name: yt-stock-media
description: Fetch royalty-free B-roll video clips and photos from Pexels, Pixabay, or Wikimedia Commons (no API key needed for Wikimedia) using shots.json visual terms or search queries, and log attribution/licences into assets/licences.json. Use when the creator needs footage, background images, or B-roll for a script.
---

# Stock Media Fetcher

```bash
python skills/yt-stock-media/scripts/stock.py --shots shots.json --out-dir assets/ --format shorts
python skills/yt-stock-media/scripts/stock.py "student studying, notebook, timer" --out-dir assets/ --format shorts
```

- Uses **`PEXELS_API_KEY`** or **`PIXABAY_API_KEY`** when set for HD stock video clips.
- Falls back to **Wikimedia Commons** (free, zero API key required) for high-res images if no API key is set.
- Saves **`assets/licences.json`** with source, URL, author, and license for every downloaded file.
