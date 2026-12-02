#!/usr/bin/env python3
"""Generate 4 high-contrast YouTube thumbnail variants (1280x720 JPG < 2 MB) for A/B testing.

  python thumbnail.py --title "I QUIT MY JOB" --image bg.jpg --out-dir thumbs/
  python thumbnail.py --title "5 AI TOOLS" --subject person.png --accent FFE600   # transparent PNG cutout on the right
  python thumbnail.py --title "..." --remove-bg --image me.jpg                    # needs: pip install rembg
"""
import argparse, glob, os, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1280, 720
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/impact.ttf", "C:/Windows/Fonts/arialbd.ttf",
]


def find_font(user_font):
    base = Path(__file__).resolve().parents[2]
    dirs = [
        Path(__file__).resolve().parents[3] / "assets" / "fonts",
        base / "youtube-autopilot" / "assets" / "fonts",
        base / "youtube-autopilot:youtube-autopilot" / "assets" / "fonts",
    ]
    bundled = [f for d in dirs if d.exists() for f in sorted(glob.glob(str(d / "*.[to]tf")))]
    for p in ([user_font] if user_font else []) + bundled + FONT_CANDIDATES:
        if p and os.path.exists(p):
            return p
    return None


def font(path, size):
    return ImageFont.truetype(path, size) if path else ImageFont.load_default(size)


def background(path, accent):
    if path:
        img = ImageOps.fit(Image.open(path).convert("RGB"), (W, H), Image.LANCZOS)
        img = ImageEnhance.Contrast(img).enhance(1.25)
        img = ImageEnhance.Color(img).enhance(1.35)
        return ImageEnhance.Brightness(img).enhance(1.05)
    img = Image.new("RGB", (W, H))
    px = img.load()
    c1, c2 = (20, 20, 40), tuple(int(accent[i:i + 2], 16) // 2 for i in (0, 2, 4))
    for x in range(W):
        for y in range(H):
            t = (x / W + y / H) / 2
            px[x, y] = tuple(int(c1[i] * (1 - t) + c2[i] * t) for i in range(3))
    return img


def darken_left(img, strength=0.75):
    mask = Image.new("L", (W, H))
    d = ImageDraw.Draw(mask)
    for x in range(W):
        d.line([(x, 0), (x, H)], fill=int(255 * strength * max(0, 1 - x / (W * 0.8))))
    return Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, mask)


def vignette(img):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((-W * .25, -H * .35, W * 1.25, H * 1.35), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(img, Image.new("RGB", (W, H), (0, 0, 0)), mask)


def fit_text(draw, text, fpath, box_w, box_h, max_lines=3, start=190):
    for size in range(start, 40, -6):
        f = font(fpath, size)
        for width in range(8, 30):
            lines = textwrap.wrap(text, width=width) or [text]
            if len(lines) > max_lines:
                continue
            ws = [draw.textlength(l, font=f) for l in lines]
            if max(ws) <= box_w and len(lines) * size * 1.05 <= box_h:
                return f, lines, size
    f = font(fpath, 40)
    lines = textwrap.wrap(text, width=max(8, int(box_w / 24)))[:max_lines] or [text]
    return f, lines, 40


def draw_text(img, text, fpath, anchor, box, colors, stroke=10, shadow=True):
    d = ImageDraw.Draw(img)
    x0, y0, bw, bh = box
    f, lines, size = fit_text(d, text.upper(), fpath, bw, bh)
    total = len(lines) * size * 1.05
    y = y0 + (bh - total) / 2
    for i, line in enumerate(lines):
        w = d.textlength(line, font=f)
        x = x0 if anchor == "left" else x0 + (bw - w) / 2
        col = colors[i % len(colors)]
        if shadow:
            d.text((x + 6, y + 8), line, font=f, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))
        d.text((x, y), line, font=f, fill=col, stroke_width=stroke, stroke_fill=(0, 0, 0))
        y += size * 1.05


def place_subject(img, subject_path, remove_bg):
    s = Image.open(subject_path).convert("RGBA")
    if remove_bg:
        from rembg import remove
        s = remove(s)
    s.thumbnail((int(W * 0.5), int(H * 1.05)), Image.LANCZOS)
    glow = Image.new("RGBA", s.size, (255, 255, 255, 0))
    glow.putalpha(s.split()[-1].filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(6)))
    out = img.convert("RGBA")
    pos = (W - s.width + 20, H - s.height)
    out.alpha_composite(glow, pos); out.alpha_composite(s, pos)
    return out.convert("RGB")


def save(img, path):
    for q in (95, 88, 80, 70):
        img.save(path, "JPEG", quality=q, optimize=True)
        if os.path.getsize(path) < 2_000_000:
            break


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--title", required=True, help="3-5 big words works best")
    ap.add_argument("--image", help="background image"); ap.add_argument("--subject", help="transparent PNG cutout")
    ap.add_argument("--remove-bg", action="store_true"); ap.add_argument("--font")
    ap.add_argument("--accent", default="FFE600", help="hex color, e.g. FFE600")
    ap.add_argument("--out-dir", default="thumbnails")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    fpath = find_font(a.font)
    acc = tuple(int(a.accent[i:i + 2], 16) for i in (0, 2, 4))
    white, red = (255, 255, 255), (255, 40, 40)
    subj_src = a.subject or (a.image if a.remove_bg else None)
    right_free = not subj_src
    text_w = int(W * (0.9 if right_free else 0.55))

    # v1: bold accent text, dark left gradient
    bg = vignette(darken_left(background(a.image, a.accent)))
    if subj_src: bg = place_subject(bg, subj_src, a.remove_bg)
    draw_text(bg, a.title, fpath, "left", (50, 60, text_w, H - 120), [acc, white]); save(bg, f"{a.out_dir}/thumb_1_bold.jpg")

    # v2: white text on bottom band
    bg = vignette(background(a.image, a.accent))
    if subj_src: bg = place_subject(bg, subj_src, a.remove_bg)
    band = Image.new("RGBA", (W, 250), (0, 0, 0, 200)); bg = bg.convert("RGBA"); bg.alpha_composite(band, (0, H - 250))
    bg = bg.convert("RGB")
    draw_text(bg, a.title, fpath, "center", (40, H - 240, W - 80, 230), [white, acc], stroke=8, shadow=False)
    save(bg, f"{a.out_dir}/thumb_2_band.jpg")

    # v3: alternating red/white, high-urgency
    bg = vignette(darken_left(background(a.image, a.accent), 0.6))
    if subj_src: bg = place_subject(bg, subj_src, a.remove_bg)
    draw_text(bg, a.title, fpath, "left", (50, 60, text_w, H - 120), [white, red]); save(bg, f"{a.out_dir}/thumb_3_urgent.jpg")

    # v4: accent color block with dark text (stands out in a grey feed)
    bg = background(a.image, a.accent)
    if subj_src: bg = place_subject(bg, subj_src, a.remove_bg)
    block = Image.new("RGBA", (int(W * (0.62 if subj_src else 0.9)), 300), acc + (245,))
    bg = bg.convert("RGBA"); bg.alpha_composite(block, (30, 40)); bg = bg.convert("RGB")
    draw_text(bg, a.title, fpath, "left", (60, 50, block.width - 60, 280), [(15, 15, 15)], stroke=0, shadow=False)
    save(bg, f"{a.out_dir}/thumb_4_block.jpg")
    print(f"4 variants saved in {a.out_dir}/ (font: {fpath or 'Pillow default'})")


if __name__ == "__main__":
    main()
