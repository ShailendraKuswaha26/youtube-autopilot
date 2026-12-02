#!/usr/bin/env python3
"""Pre-upload QA checker for ready_to_upload/ folders or standalone MP4 files.

  python qa.py ready_to_upload/ --format shorts
  python qa.py video.mp4 --format long
"""
import argparse, json, re, subprocess, sys
from pathlib import Path


def _ffprobe(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True
    )
    return json.loads(r.stdout) if r.returncode == 0 else None


def _lufs(path):
    r = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af", "ebur128=framelog=quiet", "-f", "null", "-"],
        capture_output=True, text=True
    )
    m = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", r.stderr)
    return float(m[-1]) if m else None


def _black_frames(path):
    r = subprocess.run(
        ["ffmpeg", "-i", str(path), "-vf", "blackdetect=d=0.5:pix_th=0.10", "-an", "-f", "null", "-"],
        capture_output=True, text=True
    )
    return len(re.findall(r"black_start:", r.stderr))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("target", help="ready_to_upload/ directory or video.mp4")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    a = ap.parse_args()

    t = Path(a.target)
    vid = t / "video.mp4" if t.is_dir() else t
    if not vid.exists() or vid.stat().st_size == 0:
        sys.exit(f"✗ Missing or empty video: {vid}")

    info = _ffprobe(vid)
    if not info:
        sys.exit(f"✗ ffprobe failed on {vid}")

    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    aud = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0))
    ok = True

    exp = (1080, 1920) if a.format == "shorts" else (1920, 1080)
    dims = (v.get("width"), v.get("height")) if v else (0, 0)
    dim_ok = dims == exp
    print(f"{'✓' if dim_ok else '!'} Resolution: {dims[0]}x{dims[1]} (expected {exp[0]}x{exp[1]})")
    print(f"{'✓' if dur > 0 else '✗'} Duration: {dur:.1f}s" + ("  (! Shorts > 60s)" if a.format == "shorts" and dur > 60 else ""))
    print(f"{'✓' if aud else '✗'} Audio stream: {'present' if aud else 'MISSING'}")
    ok &= bool(v and aud and dur > 0)

    if aud:
        lufs = _lufs(vid)
        if lufs is not None:
            lok = -24.0 <= lufs <= -10.0
            print(f"{'✓' if lok else '!'} Loudness: {lufs:.1f} LUFS (target -16 LUFS)")
    blacks = _black_frames(vid)
    print(f"{'✓' if blacks == 0 else '!'} Black segments (>=0.5s): {blacks}")

    if t.is_dir():
        srt = t / "captions.srt"
        srt_ok = srt.exists() and srt.stat().st_size > 0
        print(f"{'✓' if srt_ok else '!'} Captions SRT: {'present' if srt_ok else 'missing'}")
        thumbs = sorted(t.glob("thumb_*.jpg"))
        bad_t = [p.name for p in thumbs if p.stat().st_size >= 2_000_000]
        print(f"{'✓' if thumbs and not bad_t else '!'} Thumbnails: {len(thumbs)} found" + (f" (over 2MB: {bad_t})" if bad_t else ""))

    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
