#!/usr/bin/env python3
"""Add background music that automatically ducks under the voice.

  python mix_music.py video.mp4 music.mp3 out.mp4 [--music-vol 0.25]
"""
import argparse
from _ff import run

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
ap.add_argument("video"); ap.add_argument("music"); ap.add_argument("out")
ap.add_argument("--music-vol", type=float, default=0.25)
a = ap.parse_args()
g = (f"[0:a]asplit=2[v1][v2];[1:a]volume={a.music_vol}[m];"
     f"[m][v2]sidechaincompress=threshold=0.04:ratio=10:attack=15:release=450[duck];"
     f"[v1][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]")
run(["ffmpeg", "-y", "-i", a.video, "-stream_loop", "-1", "-i", a.music, "-filter_complex", g,
     "-map", "0:v?", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out])
print("Saved", a.out)
