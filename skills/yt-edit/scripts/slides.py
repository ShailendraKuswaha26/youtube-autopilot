#!/usr/bin/env python3
"""Generate clean gradient beat slides from a script when no visual assets are supplied.

  python slides.py --script script.txt --out-dir slides/ --format shorts
"""
import argparse, glob, os, re, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

PALETTES = [
    ((16, 26, 58), (42, 18, 72), (255, 230, 0)),
    ((14, 48, 56), (12, 22, 44), (80, 235, 195)),
    ((54, 20, 48), (20, 16, 42), (255, 130, 95)),
    ((22, 46, 28), (14, 22, 38), (145, 255, 105)),
]
FONTS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def _pick_font(user_font, size):
    bundled = sorted(glob.glob(str(Path(__file__).resolve().parents[3] / "assets/fonts/*.[to]tf")))
    for p in ([user_font] if user_font else []) + bundled + FONTS:
        if p and os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def split_beats(text, max_slides=8):
    """Split narration into short punchy visual beats."""
    parts = [s.strip() for s in re.split(r"(?<=[.?!।])\s+", text.strip()) if s.strip()]
    if not parts:
        return ["SCENE 1", "SCENE 2", "SCENE 3", "SCENE 4"]
    while len(parts) > max_slides:
        parts[-2] = f"{parts[-2]} {parts[-1]}"
        parts.pop()
    return parts


def render_slides(beats, out_dir, fmt="shorts", font_path=None):
    """Render numbered gradient beat cards in upper-safe area (leaves room for captions below)."""
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    f_badge = _pick_font(font_path, 44 if fmt == "shorts" else 36)
    f_body = _pick_font(font_path, 66 if fmt == "shorts" else 58)
    paths = []
    for idx, beat in enumerate(beats, 1):
        c1, c2, acc = PALETTES[(idx - 1) % len(PALETTES)]
        img = Image.new("RGB", (W, H))
        px = img.load()
        for y in range(H):
            t = y / H
            row = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
            for x in range(W):
                px[x, y] = row
        d = ImageDraw.Draw(img)
        pad = int(W * 0.09)
        top = int(H * 0.16)
        box_h = int(H * (0.44 if fmt == "shorts" else 0.54))
        d.rounded_rectangle((pad, top, W - pad, top + box_h), radius=36, fill=(14, 18, 30), outline=acc, width=6)
        d.text((pad + 50, top + 45), f"0{idx}" if idx < 10 else str(idx), font=f_badge, fill=acc)
        lines = textwrap.wrap(beat, width=20 if fmt == "shorts" else 34)[:5]
        y_txt = top + 125
        for line in lines:
            d.text((pad + 50, y_txt), line, font=f_body, fill=(242, 246, 255))
            y_txt += int((66 if fmt == "shorts" else 58) * 1.28)
        p = out / f"slide_{idx:02}.jpg"
        img.save(p, "JPEG", quality=92)
        paths.append(p)
    return paths


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--script", help="script.txt to turn into beat slides")
    ap.add_argument("--out-dir", default="slides")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--font")
    a = ap.parse_args()
    text = Path(a.script).read_text(encoding="utf-8") if a.script and Path(a.script).exists() else ""
    paths = render_slides(split_beats(text), a.out_dir, a.format, a.font)
    print(f"Generated {len(paths)} slides in {a.out_dir}/")


if __name__ == "__main__":
    main()
