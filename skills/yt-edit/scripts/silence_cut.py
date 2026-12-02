#!/usr/bin/env python3
"""Remove silences / dead air (and optional filler words) from a video or audio file.

  python silence_cut.py in.mp4 out.mp4 [--noise -35] [--min-silence 0.45] [--pad 0.08] [--words words.json]
"""
import argparse, json, os, re, subprocess, tempfile
from pathlib import Path
from _ff import run, duration, has_video

FILLERS = {"um", "uh", "umm", "uhh", "erm", "hmm", "ah"}


def detect(path, noise, min_sil):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}dB:d={min_sil}",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return list(zip(starts, ends + [None] * (len(starts) - len(ends))))


def merge_cuts(cuts, total):
    """Sort and merge overlapping cut intervals [(start, end)]."""
    norm = sorted((max(0.0, s), total if e is None else min(total, e)) for s, e in cuts)
    merged = []
    for s, e in norm:
        if e - s <= 0.05:
            continue
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    return merged


def keep_segments(cuts, total, pad):
    keep, cursor = [], 0.0
    for s, e in merge_cuts(cuts, total):
        if s - cursor > 0.1:
            keep.append((max(0, cursor - pad if keep else cursor), min(total, s + pad)))
        cursor = e
    if total - cursor > 0.1:
        keep.append((max(0, cursor - pad), total))
    return keep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--noise", type=float, default=-35, help="dB threshold; raise toward -30 for noisy rooms")
    ap.add_argument("--min-silence", type=float, default=0.45)
    ap.add_argument("--pad", type=float, default=0.08, help="seconds of breathing room kept around speech")
    ap.add_argument("--words", help="optional words.json from yt-captions to also remove hesitation fillers (um/uh)")
    a = ap.parse_args()

    total = duration(a.inp)
    cuts = detect(a.inp, a.noise, a.min_silence)
    if a.words and Path(a.words).exists():
        for w in json.loads(Path(a.words).read_text(encoding="utf-8")):
            if w["word"].lower().strip(".,?!;:") in FILLERS:
                cuts.append((w["start"], w["end"]))
    segs = keep_segments(cuts, total, a.pad)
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
