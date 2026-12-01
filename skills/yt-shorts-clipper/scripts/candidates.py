#!/usr/bin/env python3
"""Turn words.json (from yt-captions) into a timestamped transcript + heuristic clip candidates.
Claude then reads candidates.json and picks the best 3-8 moments (see SKILL.md).

  python candidates.py words.json --out candidates.json [--min 20] [--max 55]
"""
import argparse, json, re
from pathlib import Path

HOOK = re.compile(r"\b(secret|mistake|never|always|biggest|nobody|everyone|truth|actually|why|how|stop|"
                  r"worst|best|crazy|insane|free|money|first|only|wrong|\d+)\b", re.I)


def sentences(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if w["word"][-1] in ".?!।" or (len(cur) > 3 and w is not words[-1] and words[words.index(w) + 1]["start"] - w["end"] > 0.9):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [{"start": s[0]["start"], "end": s[-1]["end"], "text": " ".join(x["word"] for x in s)} for s in out]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("--out", default="candidates.json")
    ap.add_argument("--min", type=float, default=20); ap.add_argument("--max", type=float, default=55)
    ap.add_argument("--top", type=int, default=15)
    a = ap.parse_args()
    sents = sentences(json.loads(Path(a.words).read_text(encoding="utf-8")))
    cands = []
    for i in range(len(sents)):
        for j in range(i, len(sents)):
            dur = sents[j]["end"] - sents[i]["start"]
            if dur > a.max: break
            if dur < a.min: continue
            text = " ".join(s["text"] for s in sents[i:j + 1])
            first = sents[i]["text"]
            score = len(HOOK.findall(first)) * 3 + len(HOOK.findall(text)) + ("?" in first) * 3 + text.count("?")
            score += 2 if 25 <= dur <= 45 else 0
            cands.append({"start": round(sents[i]["start"], 2), "end": round(sents[j]["end"], 2),
                          "duration": round(dur, 1), "score": score, "hook": first[:140], "text": text[:600]})
    cands.sort(key=lambda c: -c["score"])
    picked = []
    for c in cands:  # drop overlapping windows
        if all(c["end"] <= p["start"] or c["start"] >= p["end"] for p in picked):
            picked.append(c)
        if len(picked) >= a.top: break
    Path(a.out).write_text(json.dumps({"transcript": sents, "candidates": picked}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(sents)} sentences, {len(picked)} candidates -> {a.out}")


if __name__ == "__main__":
    main()
