#!/usr/bin/env python3
"""Build a cinematic video from voiceover + images/clips (or auto-generated motion slides).
Adds alternating Ken Burns motion, smooth xfade transitions, color vignette, and optional ambient pad.

  python assemble.py voice.mp3 out.mp4 --assets assets_folder/ --format shorts
  python assemble.py voice.mp3 out.mp4 --script script.txt --format shorts --ambient
  python assemble.py voice.mp3 out.mp4 --shots shots.json --format long
"""
import argparse, json, os, tempfile
from pathlib import Path
from _ff import run, duration
from slides import render_slides, split_beats

IMG = {".jpg", ".jpeg", ".png", ".webp"}
VID = {".mp4", ".mov", ".mkv", ".webm"}
XFADES = ("smoothleft", "fade", "wipeleft", "slideup", "circleopen")


def make_scene(src, dur, W, H, fps, out, idx):
    ext = Path(src).suffix.lower()
    frames = max(1, int(round(dur * fps)))
    if ext in IMG:
        mode = idx % 4
        if mode == 0:
            z, x, y = "min(zoom+0.0010,1.08)", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
        elif mode == 1:
            z, x, y = "if(eq(on,0),1.08,max(zoom-0.0010,1.0))", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
        elif mode == 2:
            z, x, y = "1.06", f"(iw-iw/zoom)*on/{max(1, frames)}", "ih/2-(ih/zoom/2)"
        else:
            z, x, y = "1.06", f"(iw-iw/zoom)*(1-on/{max(1, frames)})", "ih/2-(ih/zoom/2)"
        vf = (f"scale={2*W}:{2*H}:force_original_aspect_ratio=increase,crop={2*W}:{2*H},"
              f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={W}x{H}:fps={fps},"
              f"eq=contrast=1.04:saturation=1.10,vignette=PI/6,format=yuv420p,setsar=1")
        run(["ffmpeg", "-y", "-i", src, "-vf", vf, "-frames:v", str(frames), "-c:v", "libx264",
             "-crf", "19", "-preset", "veryfast", "-an", out])
    else:
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},"
              f"eq=contrast=1.04:saturation=1.10,vignette=PI/6,format=yuv420p,setsar=1")
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", src, "-t", f"{dur:.3f}", "-vf", vf,
             "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-an", out])


def join_scenes(scene_files, durs, tmp, fade=0.35):
    """Join scenes with smooth xfade transitions when appropriate, else concat."""
    out_v = os.path.join(tmp, "joined.mp4")
    if len(scene_files) < 2 or len(scene_files) > 15 or min(durs) < fade * 2.2:
        lst = [f"file '{Path(f).as_posix()}'" for f in scene_files]
        Path(tmp, "list.txt").write_text("\n".join(lst), encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(tmp, "list.txt"),
             "-c:v", "copy", out_v])
        return out_v

    cmd = ["ffmpeg", "-y"]
    for f in scene_files:
        cmd += ["-i", f]
    chains, prev, offset = [], "[0:v]", 0.0
    for i in range(1, len(scene_files)):
        offset += durs[i - 1]
        nxt = f"[v{i}]" if i < len(scene_files) - 1 else "[vout]"
        tr = XFADES[(i - 1) % len(XFADES)]
        chains.append(f"{prev}[{i}:v]xfade=transition={tr}:duration={fade:.2f}:offset={offset:.3f}{nxt}")
        prev = nxt
    run(cmd + ["-filter_complex", ";".join(chains), "-map", "[vout]",
               "-c:v", "libx264", "-crf", "19", "-preset", "veryfast", "-pix_fmt", "yuv420p", out_v])
    return out_v


def mix_audio(video_in, voice_in, total, out_mp4, music_path=None, ambient=False):
    norm = "loudnorm=I=-16:TP=-1.5:LRA=11"
    if music_path and Path(music_path).exists():
        g = (f"[1:a]asplit=2[v1][v2];[2:a]volume=0.22[m];"
             f"[m][v2]sidechaincompress=threshold=0.04:ratio=10:attack=15:release=450[duck];"
             f"[v1][duck]amix=inputs=2:duration=first:normalize=0,{norm},alimiter=limit=0.95[a]")
        run(["ffmpeg", "-y", "-i", video_in, "-i", voice_in, "-stream_loop", "-1", "-i", str(music_path),
             "-filter_complex", g, "-map", "0:v", "-map", "[a]", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4])
    elif ambient:
        # Warm soft A-minor9 ambient synth pad ducked smoothly under voice
        pad = (f"sine=frequency=110:duration={total:.2f}:sample_rate=44100[s1];"
               f"sine=frequency=164.81:duration={total:.2f}:sample_rate=44100[s2];"
               f"sine=frequency=220:duration={total:.2f}:sample_rate=44100[s3];"
               f"sine=frequency=261.63:duration={total:.2f}:sample_rate=44100[s4];"
               f"sine=frequency=329.63:duration={total:.2f}:sample_rate=44100[s5];"
               "[s1][s2][s3][s4][s5]amix=inputs=5:normalize=1,"
               "lowpass=f=520,tremolo=f=0.22:d=0.25,afade=t=in:d=1.0,volume=0.10[m];"
               "[1:a]asplit=2[v1][v2];"
               "[m][v2]sidechaincompress=threshold=0.04:ratio=8:attack=20:release=450[duck];"
               f"[v1][duck]amix=inputs=2:duration=first:normalize=0,{norm},alimiter=limit=0.95[a]")
        run(["ffmpeg", "-y", "-i", video_in, "-i", voice_in, "-filter_complex", pad,
             "-map", "0:v", "-map", "[a]", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4])
    else:
        run(["ffmpeg", "-y", "-i", video_in, "-i", voice_in,
             "-af", norm, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-shortest", "-movflags", "+faststart", out_mp4])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("audio"); ap.add_argument("out")
    ap.add_argument("--assets"); ap.add_argument("--shots"); ap.add_argument("--script")
    ap.add_argument("--music", help="optional background music track (auto-ducked)")
    ap.add_argument("--ambient", action="store_true", help="add soft synthesized ambient pad if no --music")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--fps", type=int, default=30)
    a = ap.parse_args()
    W, H = (1080, 1920) if a.format == "shorts" else (1920, 1080)
    total = duration(a.audio)

    with tempfile.TemporaryDirectory() as tmp:
        if a.shots:
            base = Path(a.shots).parent
            raw_shots = json.loads(Path(a.shots).read_text(encoding="utf-8"))
            sum_d = sum(float(s["duration"]) for s in raw_shots) or 1.0
            scale = (total / sum_d) if abs(sum_d - total) > 0.3 else 1.0
            shots = [(str(base / s["file"]), float(s["duration"]) * scale) for s in raw_shots]
        else:
            files = sorted(p for p in Path(a.assets).iterdir() if p.suffix.lower() in IMG | VID) if a.assets and Path(a.assets).exists() else []
            if not files:
                text = Path(a.script).read_text(encoding="utf-8") if a.script and Path(a.script).exists() else ""
                files = render_slides(split_beats(text), Path(tmp) / "auto_slides", a.format)
                print(f"No assets found; auto-generated {len(files)} cinematic beat slides")
            per = total / len(files)
            shots = [(str(f), per) for f in files]

        durs = [d for _, d in shots]
        use_xfade = len(shots) >= 2 and len(shots) <= 15 and min(durs) >= 0.8
        fade = 0.35
        scene_files = []
        for i, (src, dur) in enumerate(shots):
            render_dur = dur + (fade if (use_xfade and i < len(shots) - 1) else 0.0)
            o = os.path.join(tmp, f"s{i:03}.mp4")
            make_scene(src, render_dur, W, H, a.fps, o, i)
            scene_files.append(o)

        joined = join_scenes(scene_files, durs, tmp, fade=fade)
        mix_audio(joined, a.audio, total, a.out, music_path=a.music, ambient=a.ambient)
    print(f"Saved {a.out} ({len(shots)} scenes, {total:.1f}s)")


if __name__ == "__main__":
    main()
