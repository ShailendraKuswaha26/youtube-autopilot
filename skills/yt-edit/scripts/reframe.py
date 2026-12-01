#!/usr/bin/env python3
"""Convert 16:9 video to 9:16 (Shorts/Reels/TikTok).

  python reframe.py in.mp4 out.mp4 --mode blur     # full frame on blurred background (safe default)
  python reframe.py in.mp4 out.mp4 --mode crop --x 0.5   # center crop; --x 0..1 moves the crop left/right
"""
import argparse
from _ff import run

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--mode", choices=["blur", "crop"], default="blur")
ap.add_argument("--x", type=float, default=0.5, help="crop focus, 0=left 1=right")
ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
a = ap.parse_args()

if a.mode == "crop":
    vf = (f"crop=ih*{a.w}/{a.h}:ih:(iw-ih*{a.w}/{a.h})*{a.x}:0,scale={a.w}:{a.h},setsar=1")
    cmd = ["ffmpeg", "-y", "-i", a.inp, "-vf", vf]
else:
    g = (f"[0:v]split=2[bg][fg];"
         f"[bg]scale={a.w}:{a.h}:force_original_aspect_ratio=increase,crop={a.w}:{a.h},boxblur=30:5,eq=brightness=-0.08[b];"
         f"[fg]scale={a.w}:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2,setsar=1[v]")
    cmd = ["ffmpeg", "-y", "-i", a.inp, "-filter_complex", g, "-map", "[v]", "-map", "0:a?"]
run(cmd + ["-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out])
print("Saved", a.out)
