---
name: yt-seo
description: Create YouTube SEO packages - click-worthy titles, descriptions, tags, chapters/timestamps, pinned comment, and hashtags from a script or transcript. Use when the user asks for a title, description, tags, keywords, chapters, hashtags, or help ranking/getting more views.
---

# SEO pack

Input: `script.txt` or `captions/words.json` (for chapters), the target viewer, and the main keyword. Use web search (if available) to check what the target audience actually searches.

## Deliver `seo.md` containing
1. **5 title options** (<= 60 chars so nothing truncates). Mix: curiosity, benefit, number/specific, and one plain keyword-first. Put the main keyword near the start. No clickbait the video can't deliver. Recommend one.
2. **Description**: first 2 lines (shown before "more") carry the hook + keyword; then a short summary, chapters, relevant links, and 3-5 hashtags. Under 5000 chars.
3. **Tags**: 10-15, mixing broad + specific; tags matter little, do not obsess.
4. **Chapters** (long videos): build `chapters.json` as `[{"time": seconds, "title": "..."}]` from the transcript's topic shifts, then validate/format:
   `python skills/yt-seo/scripts/chapters.py chapters.json` (first at 0:00, at least 3, each at least 10s).
5. **Pinned comment**: a question that invites replies.
6. **Shorts**: a 40-char title with 1-2 hashtags; description can be a single line.

## Rules
- Write in the video's language (and offer a bilingual description for Hindi/English audiences).
- Never invent stats, quotes, or sponsor claims. Never stuff keywords.
