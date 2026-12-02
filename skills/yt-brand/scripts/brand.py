#!/usr/bin/env python3
"""Create or apply a channel brand.json profile to a YouTube Autopilot project.

  python brand.py init [--out brand.json] [--channel "Tech Tips"] [--accent FFE600]
  python brand.py apply my-video [--brand brand.json]
"""
import argparse, json
from pathlib import Path


def init_brand(a):
    data = {
        "channel": a.channel,
        "accent": a.accent,
        "font": a.font,
        "caption_style": a.style,
        "lang": a.lang,
        "voice_engine": a.engine,
        "voice": a.voice,
        "ambient": True,
    }
    Path(a.out).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Saved brand kit -> {a.out}")


def apply_brand(a):
    proj = Path(a.project)
    bfile = Path(a.brand) if a.brand else next((p for p in (proj / "brand.json", proj.parent / "brand.json") if p.exists()), None)
    if not bfile or not bfile.exists():
        raise SystemExit("brand.json not found; run brand.py init first.")
    brand = json.loads(bfile.read_text(encoding="utf-8"))
    cfg_path = proj / "project.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    for k in ("accent", "font", "caption_style", "lang", "voice_engine", "voice", "ambient"):
        if brand.get(k) is not None:
            cfg[k] = brand[k]
    cfg_path.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"Applied {bfile} -> {cfg_path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--out", default="brand.json"); i.add_argument("--channel", default="My Channel")
    i.add_argument("--accent", default="FFE600"); i.add_argument("--font")
    i.add_argument("--style", choices=["pop", "karaoke", "classic"], default="pop")
    i.add_argument("--lang", default="en"); i.add_argument("--engine", default="auto"); i.add_argument("--voice")
    i.set_defaults(fn=init_brand)

    ap_p = sub.add_parser("apply")
    ap_p.add_argument("project"); ap_p.add_argument("--brand")
    ap_p.set_defaults(fn=apply_brand)
    a = ap.parse_args(); a.fn(a)


if __name__ == "__main__":
    main()
