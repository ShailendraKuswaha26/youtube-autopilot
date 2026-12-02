#!/usr/bin/env python3
"""Cross-platform offline smoke test: needs ffmpeg + pillow. No network, no models."""
import json
import py_compile
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
SCRIPTS = ROOT / "scripts"


def run(cmd, cwd):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        if r.stdout:
            print(r.stdout)
        if r.stderr:
            print(r.stderr, file=sys.stderr)
        sys.exit(r.returncode)


def main():
    for f in list(SKILLS.rglob("*.py")) + list(SCRIPTS.rglob("*.py")):
        py_compile.compile(str(f), doraise=True)

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "testsrc2=size=1920x1080:rate=30",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=8",
            "-af", "volume=enable='between(t,3,5)':volume=0",
            "-t", "8", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "in.mp4"
        ], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/silence_cut.py", "in.mp4", "cut.mp4"], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/reframe.py", "cut.mp4", "vert.mp4", "--mode", "blur"], tmp)

        words = [{"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35}
                 for i, w in enumerate("this is a quick smoke test of the captions".split())]
        (tmp / "words.json").write_text(json.dumps(words), encoding="utf-8")

        run([sys.executable, SCRIPTS / "autopilot.py", "--help"], tmp)
        run([sys.executable, SKILLS / "youtube-autopilot/scripts/autopilot.py", "--help"], tmp)
        run([sys.executable, SKILLS / "yt-voiceover/scripts/tts.py", "--help"], tmp)
        run([sys.executable, SKILLS / "yt-qa/scripts/qa.py", "--help"], tmp)
        run([sys.executable, SKILLS / "yt-stock-media/scripts/stock.py", "--help"], tmp)
        run([sys.executable, SKILLS / "yt-brand/scripts/brand.py", "--help"], tmp)
        run([sys.executable, SKILLS / "yt-captions/scripts/captions.py", "--words-json", "words.json", "--out-dir", "cap", "--style", "pop"], tmp)
        srt_lines = [l.strip() for l in (tmp / "cap/captions.srt").read_text(encoding="utf-8").splitlines() if l.strip() and "-->" not in l and not l.isdigit()]
        assert all(len(l.split()) >= 2 for l in srt_lines), f"Orphan SRT line: {srt_lines}"
        run([sys.executable, SKILLS / "yt-edit/scripts/silence_cut.py", "in.mp4", "cut_filler.mp4", "--words", "words.json"], tmp)
        run([sys.executable, SKILLS / "yt-captions/scripts/burn.py", "vert.mp4", "cap/captions.ass", "final.mp4"], tmp)
        run([sys.executable, SKILLS / "yt-thumbnail/scripts/thumbnail.py", "--title", "SMOKE TEST", "--out-dir", "thumbs"], tmp)
        run([sys.executable, SKILLS / "yt-shorts-clipper/scripts/candidates.py", "words.json", "--out", "cand.json", "--min", "1", "--max", "10"], tmp)

        # Auto-slides fallback when assets/ is empty
        (tmp / "script.txt").write_text("First tip. Second tip. Third tip.", encoding="utf-8")
        run([
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=3", "-c:a", "libmp3lame", "a.mp3"
        ], tmp)
        run([sys.executable, SKILLS / "yt-edit/scripts/assemble.py", "a.mp3", "auto.mp4", "--script", "script.txt", "--format", "shorts"], tmp)
        run([sys.executable, SKILLS / "yt-qa/scripts/qa.py", "final.mp4", "--format", "shorts"], tmp)

        assert (tmp / "final.mp4").stat().st_size > 0
        assert (tmp / "auto.mp4").stat().st_size > 0
        assert (tmp / "cut_filler.mp4").stat().st_size > 0
        assert (tmp / "thumbs/thumb_1_bold.jpg").stat().st_size > 0

    print("ALL SMOKE TESTS PASSED")


if __name__ == "__main__":
    main()
