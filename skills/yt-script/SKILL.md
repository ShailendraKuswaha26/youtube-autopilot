---
name: yt-script
description: Write retention-optimized YouTube scripts, hooks, and scene-by-scene shot lists for long videos and Shorts. Use when the user needs a video idea, topic research, script, hook, outline, storyboard, or narration text, in any language including Hindi and English.
---

# Script writer

## Process
1. **Angle**: pick a specific audience + promise ("how X does Y in Z minutes"), not a generic topic. Offer 3 angles if the topic is broad; use web search for what is currently working/trending if available.
2. **Hook (first 3 seconds / first 15 for long)**: open with a result, a surprising claim, or a question the viewer must see answered. Never start with "Hi guys, welcome to my channel". Offer 3 hook options.
3. **Structure**
   - Shorts (20-45s): hook -> one idea in 3-5 beats -> payoff -> loop back to the hook or a one-line CTA. About 2.5 words per second, so 45s is roughly 110 words.
   - Long (5-15m): hook -> promise/stakes -> 3-5 chapters, each ending with an open loop -> payoff -> CTA. About 150 words per minute.
4. **Write for the ear**: short sentences, plain words, contractions, one idea per sentence. Read it aloud mentally.
5. **Narration vs notes**: `script.txt` must contain *only spoken text* (no "[B-roll: ...]", no headings) because it is fed directly to text-to-speech.

## Outputs
- `script.txt` - spoken narration only.
- `shots.json` - for each ~3-6 second beat: `{"file": "<asset name>", "duration": <seconds>, "visual": "<what to show / search term>"}`. Durations should sum to about the voiceover length (measure the real voice.mp3 after TTS and rescale).
- A short list of image/stock-clip search terms so the creator can source assets (suggest free sources: Pexels, Pixabay, Wikimedia Commons; check licences).

## Quality bar
Cut every sentence that does not move the viewer forward. State the word count and estimated runtime at the end.
