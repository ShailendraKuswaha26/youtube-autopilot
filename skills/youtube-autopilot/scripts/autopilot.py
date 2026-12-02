#!/usr/bin/env python3
"""YouTube Autopilot - one-command pipeline runner (works in repo root and Claude Cowork).

  python skills/youtube-autopilot/scripts/autopilot.py doctor
  python skills/youtube-autopilot/scripts/autopilot.py new my-video --format shorts --lang en
  python skills/youtube-autopilot/scripts/autopilot.py build my-video [--from edit]
  python skills/youtube-autopilot/scripts/autopilot.py polish recording.mp4 --format shorts
"""
import argparse, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path

SK = Path(__file__).resolve().parents[2]
ROOT = SK.parent
PY = sys.executable
STAGES = ("voice", "edit", "captions", "thumbs", "qa")


def _skill_dir(name):
    for cand in (name, f"youtube-autopilot:{name}"):
        p = SK / cand
        if p.exists():
            return p
    return SK / name


def _fonts_dir():
    for cand in (ROOT / "assets/fonts", _skill_dir("youtube-autopilot") / "assets/fonts"):
        if cand.exists():
            return cand
    return None


def sh(*cmd):
    print("→", " ".join(str(c) for c in cmd))
    if subprocess.call([str(c) for c in cmd]):
        sys.exit(f"Step failed: {cmd[1] if len(cmd) > 1 else cmd[0]}")


def doctor(_):
    ok = True
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool)
        print(f"{'✓' if found else '✗'} {tool}" + ("" if found else "   → install: https://ffmpeg.org/download.html"))
        ok &= bool(found)
    for mod, pipname, need in [("PIL", "pillow", True), ("faster_whisper", "faster-whisper", True),
                               ("edge_tts", "edge-tts", True), ("kokoro_onnx", "kokoro-onnx", False),
                               ("googleapiclient", "google-api-python-client", False), ("rembg", "rembg", False)]:
        found = importlib.util.find_spec(mod) is not None
        print(f"{'✓' if found else ('✗' if need else '·')} {pipname}" + ("" if found else f"   → pip install {pipname}" + ("" if need else "  (optional)")))
        ok &= found or not need
    print("\nAll required pieces found." if ok else "\nInstall the ✗ items, then run doctor again.")


def new(a):
    p = Path(a.name)
    (p / "assets").mkdir(parents=True, exist_ok=True)
    (p / "script.txt").write_text("Paste your narration here. Plain text only, no stage directions.\n", encoding="utf-8")
    cfg = {"title": p.name.replace("-", " ").replace("_", " ").upper(), "format": a.format,
           "lang": a.lang, "caption_style": "pop" if a.format == "shorts" else "classic", "voice_engine": "auto",
           "voice": None, "accent": "FFE600", "ambient": True, "stages_done": []}
    bfile = next((b for b in (p / "brand.json", p.parent / "brand.json") if b.exists()), None)
    if bfile:
        brand = json.loads(bfile.read_text(encoding="utf-8"))
        for k in ("accent", "font", "caption_style", "voice_engine", "voice", "ambient"):
            if brand.get(k) is not None:
                cfg[k] = brand[k]
    (p / "project.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"Created {p}/  → write script.txt, drop images/clips into assets/, then: autopilot.py build {p}")


def build(a):
    p = Path(a.project); cfg_path = p / "project.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    bfile = next((b for b in (p / "brand.json", p.parent / "brand.json") if b.exists()), None)
    if bfile:
        brand = json.loads(bfile.read_text(encoding="utf-8"))
        for k in ("accent", "font", "caption_style", "voice_engine", "voice", "ambient"):
            cfg.setdefault(k, brand.get(k))
    out = p / "out"; out.mkdir(exist_ok=True)
    ready = p / "ready_to_upload"; ready.mkdir(exist_ok=True)
    start_idx = STAGES.index(a.from_stage) if a.from_stage else 0
    done = set(cfg.get("stages_done", []))
    voice = out / "voice.mp3"
    assets_dir = p / "assets"
    fonts = _fonts_dir()

    def mark(stage):
        if stage not in done:
            done.add(stage)
            cfg["stages_done"] = [s for s in STAGES if s in done]
            cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")

    if start_idx <= 0:
        cmd = [PY, _skill_dir("yt-voiceover") / "scripts/tts.py", p / "script.txt", voice,
               "--engine", cfg.get("voice_engine", "auto"), "--lang", cfg["lang"]]
        if cfg.get("voice"): cmd += ["--voice", cfg["voice"]]
        sh(*cmd); mark("voice")

    if start_idx <= 1:
        visuals = [f for f in assets_dir.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".mkv", ".webm"}] if assets_dir.exists() else []
        if not visuals and (os.environ.get("PEXELS_API_KEY") or os.environ.get("PIXABAY_API_KEY")) and (p / "shots.json").exists():
            sh(PY, _skill_dir("yt-stock-media") / "scripts/stock.py", "--shots", p / "shots.json", "--out-dir", assets_dir, "--format", cfg["format"])
        music = next((f for f in sorted(assets_dir.iterdir()) if f.suffix.lower() in {".mp3", ".wav", ".m4a"}), None) if assets_dir.exists() else None
        asm_cmd = [PY, _skill_dir("yt-edit") / "scripts/assemble.py", voice, out / "raw.mp4",
                   "--assets", assets_dir, "--script", p / "script.txt", "--format", cfg["format"]]
        if (p / "shots.json").exists() and visuals:
            asm_cmd += ["--shots", p / "shots.json"]
        if music:
            asm_cmd += ["--music", music]
        elif cfg.get("ambient", True):
            asm_cmd += ["--ambient"]
        sh(*asm_cmd); mark("edit")

    if start_idx <= 2:
        sh(PY, _skill_dir("yt-captions") / "scripts/captions.py", voice, "--out-dir", out / "captions", "--format", cfg["format"],
           "--style", cfg["caption_style"], "--lang", cfg["lang"], *(["--font", cfg["font"]] if cfg.get("font") else []))
        sh(PY, _skill_dir("yt-captions") / "scripts/burn.py", out / "raw.mp4", out / "captions/captions.ass", out / "final.mp4",
           *(["--fonts-dir", fonts] if fonts else []))
        shutil.copy(out / "final.mp4", ready / "video.mp4"); shutil.copy(out / "captions/captions.srt", ready / "captions.srt")
        mark("captions")

    if start_idx <= 3:
        bg_imgs = sorted(f for f in assets_dir.iterdir() if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}) if assets_dir.exists() else []
        sh(PY, _skill_dir("yt-thumbnail") / "scripts/thumbnail.py", "--title", cfg["title"], "--accent", cfg["accent"], "--out-dir", out / "thumbnails",
           *(["--image", str(bg_imgs[0])] if bg_imgs else []))
        for t in (out / "thumbnails").glob("*.jpg"): shutil.copy(t, ready / t.name)
        mark("thumbs")

    if start_idx <= 4:
        sh(PY, _skill_dir("yt-qa") / "scripts/qa.py", ready, "--format", cfg["format"]); mark("qa")

    print(f"\n✓ Done. Review {ready}/ — ask Claude for the SEO pack (title, description, tags, chapters), then upload.")


def polish(a):
    src = Path(a.video); out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    cut = out / "01_cut.mp4"
    sh(PY, _skill_dir("yt-edit") / "scripts/silence_cut.py", src, cut)
    cur = cut
    if a.format == "shorts":
        cur = out / "02_vertical.mp4"; sh(PY, _skill_dir("yt-edit") / "scripts/reframe.py", cut, cur, "--mode", a.reframe)
    sh(PY, _skill_dir("yt-captions") / "scripts/captions.py", cut, "--out-dir", out / "captions", "--format", a.format,
       "--style", a.style, "--lang", a.lang)
    fonts = _fonts_dir()
    sh(PY, _skill_dir("yt-captions") / "scripts/burn.py", cur, out / "captions/captions.ass", out / "final.mp4",
       *(["--fonts-dir", fonts] if fonts else []))
    sh(PY, _skill_dir("yt-qa") / "scripts/qa.py", out / "final.mp4", "--format", a.format)
    print(f"\n✓ {out}/final.mp4 (+ captions/captions.srt)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=doctor)
    n = sub.add_parser("new"); n.add_argument("name"); n.add_argument("--format", choices=["shorts", "long"], default="shorts")
    n.add_argument("--lang", default="en"); n.set_defaults(fn=new)
    b = sub.add_parser("build"); b.add_argument("project"); b.add_argument("--from", dest="from_stage", choices=STAGES); b.set_defaults(fn=build)
    s = sub.add_parser("polish"); s.add_argument("video"); s.add_argument("--out-dir", default="polished")
    s.add_argument("--format", choices=["shorts", "long"], default="shorts"); s.add_argument("--style", default="pop")
    s.add_argument("--lang", default="auto"); s.add_argument("--reframe", choices=["blur", "crop"], default="blur"); s.set_defaults(fn=polish)
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
