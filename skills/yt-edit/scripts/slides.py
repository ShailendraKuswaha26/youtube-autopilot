#!/usr/bin/env python3
"""Generate studio-style cinematic beat slides from a script when no visual assets are supplied.

  python slides.py --script script.txt --out-dir slides/ --format shorts
"""
import argparse, glob, os, re, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# (top_bg, bottom_bg, accent_rgb, pill_rgb)
THEMES = [
    ((14, 10, 34), (36, 14, 58), (255, 224, 51), (235, 64, 82)),
    ((9, 26, 46), (14, 56, 72), (64, 240, 200), (24, 144, 255)),
    ((34, 12, 32), (16, 16, 44), (255, 138, 76), (225, 75, 130)),
    ((12, 32, 24), (10, 18, 36), (130, 255, 115), (42, 180, 110)),
    ((28, 20, 10), (16, 14, 34), (255, 210, 60), (230, 115, 35)),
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
        return ["3 TIPS THAT WORK", "TEST YOURSELF", "SPACE IT OUT", "WORK IN BURSTS", "SAVE THIS NOW"]
    while len(parts) > max_slides:
        parts[-2] = f"{parts[-2]} {parts[-1]}"
        parts.pop()
    return parts


def _gradient_bg(W, H, top_col, bot_col, glow_col):
    strip = Image.new("RGB", (1, 256))
    px = strip.load()
    for y in range(256):
        t = y / 255.0
        px[0, y] = tuple(int(top_col[i] * (1 - t) + bot_col[i] * t) for i in range(3))
    bg = strip.resize((W, H), Image.BICUBIC).convert("RGBA")

    # Atmospheric radial glow behind center-top
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    cx, cy = W // 2, int(H * 0.36)
    r = int(min(W, H) * 0.55)
    gd.ellipse((cx - r, cy - r, cx + r, cy + r), fill=glow_col + (70,))
    glow = glow.filter(ImageFilter.GaussianBlur(140))
    bg = Image.alpha_composite(bg, glow)

    # Subtle dot matrix texture for visual depth
    dots = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 48
    for gx in range(step // 2, W, step):
        for gy in range(step // 2, H, step):
            dd.ellipse((gx - 1, gy - 1, gx + 1, gy + 1), fill=(255, 255, 255, 16))
    return Image.alpha_composite(bg, dots)


def _fit_centered(draw, text, font_path, max_w, max_h, start_size, max_lines=4):
    for size in range(start_size, 36, -4):
        f = _pick_font(font_path, size)
        for chars in range(12, 42):
            lines = textwrap.wrap(text, width=chars) or [text]
            if len(lines) > max_lines:
                continue
            if max(draw.textlength(l, font=f) for l in lines) <= max_w and len(lines) * size * 1.25 <= max_h:
                return f, lines, size
    f = _pick_font(font_path, 36)
    return f, textwrap.wrap(text, width=28)[:max_lines] or [text], 36


def _pill_label(idx, total):
    if idx == 1:
        return "WATCH THIS"
    if idx == total and total >= 3:
        return "KEY TAKEAWAY"
    return f"STEP 0{idx - 1}" if total >= 3 else f"0{idx} / 0{total}"


def render_slides(beats, out_dir, fmt="shorts", font_path=None):
    """Render studio-grade motion-graphic beat slides with story bar, glow, and pill badge."""
    W, H = (1080, 1920) if fmt == "shorts" else (1920, 1080)
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    f_pill = _pick_font(font_path, 34 if fmt == "shorts" else 28)
    f_sub = _pick_font(font_path, 30 if fmt == "shorts" else 26)
    total = len(beats)
    paths = []

    for idx, beat in enumerate(beats, 1):
        c1, c2, acc, pill_col = THEMES[(idx - 1) % len(THEMES)]
        img = _gradient_bg(W, H, c1, c2, acc)
        d = ImageDraw.Draw(img)

        # 1. Story-style progress bar across top (kept inside zoom-safe zone)
        margin_x = int(W * 0.11)
        bar_y = int(H * (0.105 if fmt == "shorts" else 0.10))
        gap = 10
        seg_w = (W - 2 * margin_x - gap * max(0, total - 1)) / max(1, total)
        bar_h = 8 if fmt == "shorts" else 7
        for s in range(1, total + 1):
            x0 = margin_x + (s - 1) * (seg_w + gap)
            fill = acc + (255,) if s < idx else ((255, 255, 255, 245) if s == idx else (255, 255, 255, 55))
            d.rounded_rectangle((x0, bar_y, x0 + seg_w, bar_y + bar_h), radius=4, fill=fill)

        # 2. Pill badge
        label = _pill_label(idx, total)
        pw = d.textlength(label, font=f_pill) + 56
        ph = 58 if fmt == "shorts" else 48
        px0 = (W - pw) / 2
        py0 = int(H * (0.185 if fmt == "shorts" else 0.175))
        d.rounded_rectangle((px0, py0, px0 + pw, py0 + ph), radius=ph // 2, fill=pill_col + (245,))
        d.text(((W - d.textlength(label, font=f_pill)) / 2, py0 + (ph - (34 if fmt == "shorts" else 28)) / 2 - 2),
               label, font=f_pill, fill=(255, 255, 255))

        # 3. Centered big headline in upper-middle safe zone (leaves lower area clean for captions)
        box_w = int(W * 0.82)
        box_h = int(H * (0.30 if fmt == "shorts" else 0.44))
        f_head, lines, sz = _fit_centered(d, beat, font_path, box_w, box_h, 88 if fmt == "shorts" else 78)
        line_h = sz * 1.24
        y_txt = py0 + ph + int(H * 0.04)
        for li, line in enumerate(lines):
            lw = d.textlength(line, font=f_head)
            tx = (W - lw) / 2
            col = acc if (len(lines) > 1 and li == len(lines) - 1) else (248, 250, 255)
            d.text((tx + 3, y_txt + 5), line, font=f_head, fill=(0, 0, 0, 170))
            d.text((tx, y_txt), line, font=f_head, fill=col + (255,))
            y_txt += line_h

        # 4. Subtle beat counter above caption zone
        footer = f"{idx:02d} / {total:02d}"
        d.text(((W - d.textlength(footer, font=f_sub)) / 2, int(H * (0.56 if fmt == "shorts" else 0.80))),
               footer, font=f_sub, fill=(255, 255, 255, 110))

        p = out / f"slide_{idx:02}.jpg"
        img.convert("RGB").save(p, "JPEG", quality=93)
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
