
#!/usr/bin/env python3
"""Remove silences / dead air from a video or audio file.

  python silence_cut.py in.mp4 out.mp4 [--noise -35] [--min-silence 0.45] [--pad 0.08]
"""
import argparse, re, subprocess, tempfile, os
from _ff import run, duration, has_video


def detect(path, noise, min_sil):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}dB:d={min_sil}",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def keep_segments(silences, total, pad):
    keep, cursor = [], 0.0
    for s, e in silences:
        if s - cursor > 0.1:
            keep.append((max(0, cursor - pad if keep else cursor), min(total, s + pad)))
        cursor = e if e is not None else total
    if total - cursor > 0.1:
        keep.append((max(0, cursor - pad), total))
    return keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--noise", type=float, default=-35, help="dB threshold; raise toward -30 for noisy rooms")
    ap.add_argument("--min-silence", type=float, default=0.45)
    ap.add_argument("--pad", type=float, default=0.08, help="seconds of breathing room kept around speech")
    a = ap.parse_args()

    total = duration(a.inp)
    segs = keep_segments(detect(a.inp, a.noise, a.min_silence), total, a.pad)
    if not segs:
        raise SystemExit("No speech found; try a lower --noise (e.g. -45).")
    vid = has_video(a.inp)
    parts, labels = [], ""
    for i, (s, e) in enumerate(segs):
        if vid:
            parts.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{i}];")
            labels += f"[v{i}]"
        parts.append(f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS[a{i}];")
        labels += f"[a{i}]"
    n = len(segs)
    graph = "".join(parts) + f"{labels}concat=n={n}:v={1 if vid else 0}:a=1" + ("[v][a]" if vid else "[a]")
    with tempfile.TemporaryDirectory() as tmp:
        maps = ["-map", "[v]", "-map", "[a]"] if vid else ["-map", "[a]"]
        codec = ["-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p"] if vid else []
        if len(graph) < 8000:
            fg_args = ["-filter_complex", graph]
        else:
            script = os.path.join(tmp, "graph.txt")
            with open(script, "w", encoding="utf-8") as f:
                f.write(graph)
            has_legacy = "filter_complex_script" in subprocess.run(
                ["ffmpeg", "-h", "full"], capture_output=True, text=True
            ).stdout
            fg_args = ["-filter_complex_script" if has_legacy else "-/filter_complex", script]
        run(["ffmpeg", "-y", "-i", a.inp, *fg_args, *maps, *codec, a.out])
    new = duration(a.out)
    print(f"{total:.1f}s -> {new:.1f}s  (removed {total - new:.1f}s, {n} segments kept)")


if __name__ == "__main__":
    main()
