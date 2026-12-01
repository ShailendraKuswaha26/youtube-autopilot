#!/usr/bin/env python3
"""Burn an .ass subtitle file into a video.  python burn.py in.mp4 captions.ass out.mp4 [--fonts-dir DIR]"""
import argparse, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("ass"); ap.add_argument("out")
ap.add_argument("--fonts-dir", help="folder with custom .ttf fonts (e.g. assets/fonts)")
ap.add_argument("--crf", default="20")
a = ap.parse_args()
esc = lambda p: p.replace("\\", "/").replace(":", r"\:").replace("'", r"\'")
vf = f"ass='{esc(a.ass)}'" + (f":fontsdir='{esc(a.fonts_dir)}'" if a.fonts_dir else "")
cmd = ["ffmpeg", "-y", "-i", a.video, "-vf", vf, "-c:v", "libx264", "-crf", a.crf,
       "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", a.out]
sys.exit(subprocess.call(cmd))
