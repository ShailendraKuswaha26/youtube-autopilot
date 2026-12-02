#!/usr/bin/env python3
"""Cut one moment from a long video into a captioned 9:16 Short.

  python clip_short.py video.mp4 --start 132.4 --end 171.0 --words words.json --out short_01.mp4 \
         [--mode blur|crop] [--style pop|karaoke] [--font "Noto Sans Devanagari"]
"""
import argparse, json, subprocess, sys, tempfile, os
from pathlib import Path

_CAP_BASE = Path(__file__).resolve().parents[2]
for _cand in ("yt-captions", "youtube-autopilot:yt-captions"):
    _cp = _CAP_BASE / _cand / "scripts"
    if _cp.exists():
        sys.path.insert(0, str(_cp))
        break
from captions import build_ass  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("video"); ap.add_argument("--start", type=float, required=True)
    ap.add_argument("--end", type=float, required=True); ap.add_argument("--words", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--mode", default="blur", choices=["blur", "crop"])
    ap.add_argument("--style", default="pop", choices=["pop", "karaoke", "classic"])
    ap.add_argument("--font", default="Arial"); ap.add_argument("--fonts-dir")
    a = ap.parse_args()

    words = [{"word": w["word"], "start": round(w["start"] - a.start, 3), "end": round(w["end"] - a.start, 3)}
             for w in json.loads(Path(a.words).read_text(encoding="utf-8")) if a.start <= w["start"] < a.end]
    with tempfile.TemporaryDirectory() as tmp:
        ass = os.path.join(tmp, "c.ass")
        Path(ass).write_text(build_ass(words, "shorts", a.style, a.font), encoding="utf-8")
        esc = lambda p: p.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
        W, H = 1080, 1920
        if a.mode == "crop":
            vf = f"[0:v]crop=ih*{W}/{H}:ih,scale={W}:{H},setsar=1[v0]"
        else:
            vf = (f"[0:v]split=2[bg][fg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5[b];"
                  f"[fg]scale={W}:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2,setsar=1[v0]")
        sub = f"ass='{esc(ass)}'" + (f":fontsdir='{esc(a.fonts_dir)}'" if a.fonts_dir else "")
        g = f"{vf};[v0]{sub}[v]"
        cmd = ["ffmpeg", "-y", "-ss", str(a.start), "-to", str(a.end), "-i", a.video, "-filter_complex", g,
               "-map", "[v]", "-map", "0:a?", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-crf", "20",
               "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr[-1500:])
    print("Saved", a.out)


if __name__ == "__main__":
    main()
