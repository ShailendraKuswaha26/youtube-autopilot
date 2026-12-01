#!/usr/bin/env python3
"""Build a video from a voiceover + a folder (or shot list) of images / video clips.
Images get a slow Ken Burns zoom; clips are trimmed/looped to fit. Timing is split evenly across the
voiceover unless a shot list JSON gives durations.

  python assemble.py voice.mp3 out.mp4 --assets assets_folder/ --format shorts
  python assemble.py voice.mp3 out.mp4 --shots shots.json --format long

shots.json: [{"file": "img1.jpg", "duration": 4.0}, {"file": "clip.mp4", "duration": 6.5}, ...]
"""
import argparse, json, os, tempfile
from pathlib import Path
from _ff import run, duration
from slides import render_slides, split_beats

IMG = {".jpg", ".jpeg", ".png", ".webp"}
VID = {".mp4", ".mov", ".mkv", ".webm"}


def make_scene(src, dur, W, H, fps, out, idx):
    ext = Path(src).suffix.lower()
    frames = max(1, int(dur * fps))
    if ext in IMG:
        zoom_in = idx % 2 == 0
        z = "min(zoom+0.0012,1.25)" if zoom_in else "if(eq(on,0),1.25,max(zoom-0.0012,1.0))"
        vf = (f"scale={2*W}:{2*H}:force_original_aspect_ratio=increase,crop={2*W}:{2*H},"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={W}x{H}:fps={fps},"
              f"format=yuv420p,setsar=1")
        run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264",
             "-crf", "20", "-preset", "veryfast", "-an", out])
    else:
        vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},format=yuv420p,setsar=1"
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", src, "-t", f"{dur:.3f}", "-vf", vf,
             "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-an", out])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--assets"); ap.add_argument("--shots"); ap.add_argument("--script")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    W, H = (1080, 1920) if a.format == "shorts" else (1920, 1080)
    total = duration(a.audio)

    with tempfile.TemporaryDirectory() as tmp:
        if a.shots:
            base = Path(a.shots).parent
            shots = [(str(base / s["file"]), float(s["duration"])) for s in json.loads(Path(a.shots).read_text(encoding="utf-8"))]
        else:
            files = sorted(p for p in Path(a.assets).iterdir() if p.suffix.lower() in IMG | VID) if a.assets and Path(a.assets).exists() else []
            if not files:
                text = Path(a.script).read_text(encoding="utf-8") if a.script and Path(a.script).exists() else ""
                files = render_slides(split_beats(text), Path(tmp) / "auto_slides", a.format)
                print(f"No assets found; auto-generated {len(files)} beat slides")
            per = total / len(files)
            shots = [(str(f), per) for f in files]

        lst = []
        for i, (src, dur) in enumerate(shots):
            o = os.path.join(tmp, f"s{i:03}.mp4")
            make_scene(src, dur, W, H, a.fps, o, i)
            lst.append(f"file '{Path(o).as_posix()}'")
        Path(tmp, "list.txt").write_text("\n".join(lst), encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"), "-i", a.audio,
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", a.out])
    print(f"Saved {a.out} ({len(shots)} scenes, {total:.1f}s)")


if __name__ == "__main__":
    main()
