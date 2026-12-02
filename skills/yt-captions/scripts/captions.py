#!/usr/bin/env python3
"""Word-level captions: transcribe (faster-whisper) -> words.json + .srt + styled .ass

Usage:
  python captions.py INPUT_MEDIA --out-dir out/ --format shorts --style pop
  python captions.py --words-json out/words.json --out-dir out/ --style karaoke   # skip transcription
"""
import argparse, json, sys
from pathlib import Path

STYLES = ("pop", "karaoke", "classic")


def _run_transcribe(path, model_size, lang, device):
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device=device, compute_type="int8")
    segments, info = model.transcribe(
        str(path), word_timestamps=True, vad_filter=True,
        language=None if lang in (None, "auto") else lang)
    words = []
    for seg in segments:
        for w in seg.words or []:
            t = w.word.strip()
            if t:
                words.append({"word": t, "start": round(w.start, 3), "end": round(w.end, 3)})
    return words, info.language


def transcribe(path, model_size="small", lang=None, device="auto"):
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        sys.exit("Missing dependency: pip install faster-whisper")
    try:
        return _run_transcribe(path, model_size, lang, device)
    except RuntimeError as e:
        if device == "auto" and any(k in str(e).lower() for k in ("cublas", "cudnn", "cuda")):
            print("CUDA runtime libraries missing; falling back to CPU...", file=sys.stderr)
            return _run_transcribe(path, model_size, lang, "cpu")
        raise


def _srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def _ass_time(t):
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000); m, cs = divmod(cs, 6000); s, cs = divmod(cs, 100)
    return f"{h}:{m:02}:{s:02}.{cs:02}"


def group_words(words, per_line=4, max_gap=0.8):
    """Group words into caption lines; break on punctuation, long pauses, or size without 1-word orphans."""
    lines, cur = [], []
    for w in words:
        if cur and (w["start"] - cur[-1]["end"] > max_gap or len(cur) >= per_line):
            lines.append(cur); cur = []
        cur.append(w)
        if w["word"][-1] in ".?!,;:।":
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    # Rebalance 1-word orphan lines when preceded by a mid-sentence wrapped line
    for i in range(1, len(lines)):
        if len(lines[i]) == 1 and len(lines[i - 1]) >= 4 and lines[i - 1][-1]["word"][-1] not in ".?!,;:।":
            lines[i].insert(0, lines[i - 1].pop())
    return lines


def write_srt(words, path, per_line=7):
    out = []
    for i, line in enumerate(group_words(words, per_line=per_line), 1):
        out.append(f"{i}\n{_srt_time(line[0]['start'])} --> {_srt_time(line[-1]['end'])}\n"
                   f"{' '.join(w['word'] for w in line)}\n")
    Path(path).write_text("\n".join(out), encoding="utf-8")


def build_ass(words, fmt="shorts", style="pop", font="Arial", per_line=None,
              primary="FFFFFF", highlight="FFE600"):
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    size = 114 if fmt == "shorts" else 64
    margin_v = 500 if fmt == "shorts" else 80
    rtl = any("\u0600" <= ch <= "\u06ff" for w in words for ch in w["word"])
    enc = 178 if rtl else 1
    bgr = lambda rgb: f"&H00{rgb[4:6]}{rgb[2:4]}{rgb[0:2]}"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{font},{size},{bgr(highlight if style=='karaoke' else primary)},{bgr(primary)},&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,{8 if fmt=='shorts' else 4},{3 if fmt=='shorts' else 2},2,60,60,{margin_v},{enc}

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    if style == "pop":  # one word at a time, overshoot bounce + accent punch on key words
        hi_bgr = bgr(highlight)
        for i, w in enumerate(words):
            nxt = words[i + 1]["start"] if i + 1 < len(words) else None
            end = nxt if (nxt is not None and nxt - w["end"] < 0.3) else max(w["end"], w["start"] + 0.15)
            if nxt is not None:
                end = min(max(end, w["start"] + 0.08), nxt)
            txt = w["word"].upper() if fmt == "shorts" else w["word"]
            clean = txt.strip(".,?!:;।")
            punch = (clean.isdigit() or len(clean) >= 7 or i % 4 == 2)
            col_tag = f"\\c{hi_bgr}&" if punch else ""
            ev.append(f"Dialogue: 0,{_ass_time(w['start'])},{_ass_time(end)},Default,,0,0,0,,"
                      f"{{\\fscx72\\fscy72{col_tag}\\t(0,75,\\fscx108\\fscy108)\\t(75,150,\\fscx100\\fscy100)}}{txt}")
    else:
        n = per_line or (3 if fmt == "shorts" else 7)
        for line in group_words(words, per_line=n):
            start, end = line[0]["start"], line[-1]["end"]
            if style == "karaoke":
                parts = []
                for w in line:
                    dur = max(1, int(round((w["end"] - w["start"]) * 100)))
                    parts.append(f"{{\\k{dur}}}{w['word']}")
                text = " ".join(parts)
            else:
                text = " ".join(w["word"] for w in line)
            ev.append(f"Dialogue: 0,{_ass_time(start)},{_ass_time(end)},Default,,0,0,0,,{text}")
    return head + "\n".join(ev) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("media", nargs="?", help="audio/video file to transcribe")
    ap.add_argument("--words-json", help="reuse an existing words.json (skip transcription)")
    ap.add_argument("--out-dir", default="captions_out")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--style", choices=STYLES, default="pop")
    ap.add_argument("--model", default="small", help="whisper size: tiny/base/small/medium/large-v3")
    ap.add_argument("--lang", default="auto", help="language code (en, hi, es...) or auto")
    ap.add_argument("--font", default="Arial", help="font family; use 'Noto Sans Devanagari' for Hindi")
    ap.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    ap.add_argument("--per-line", type=int)
    a = ap.parse_args()

    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    if a.words_json:
        words = json.loads(Path(a.words_json).read_text(encoding="utf-8"))
    elif a.media:
        words, lang = transcribe(a.media, a.model, a.lang, a.device)
        print(f"Detected language: {lang}")
    else:
        ap.error("give a media file or --words-json")
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    write_srt(words, out / "captions.srt")
    (out / "captions.ass").write_text(build_ass(words, a.format, a.style, a.font, a.per_line), encoding="utf-8")
    print(f"{len(words)} words -> {out}/words.json, captions.srt, captions.ass")


if __name__ == "__main__":
    main()
