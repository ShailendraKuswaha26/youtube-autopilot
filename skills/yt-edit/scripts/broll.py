#!/usr/bin/env python3
"""Fetch royalty-free stock video clips or photos from Pexels / Pixabay into assets/.
Uses stdlib only (no extra pip packages). Requires free PEXELS_API_KEY or PIXABAY_API_KEY.

  python broll.py "student studying, library, notebook" --out-dir assets/ --format shorts
  python broll.py --shots shots.json --out-dir assets/ --format shorts
"""
import argparse, json, os, sys, urllib.parse, urllib.request
from pathlib import Path


def _get_json(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "youtube-autopilot/0.1", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def _download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "youtube-autopilot/0.1"})
    with urllib.request.urlopen(req, timeout=60) as r:
        Path(dest).write_bytes(r.read())


def fetch_pexels(query, dest, fmt, key):
    ori = "portrait" if fmt == "shorts" else "landscape"
    u = f"https://api.pexels.com/videos/search?query={urllib.parse.quote(query)}&orientation={ori}&per_page=3"
    data = _get_json(u, {"Authorization": key})
    for v in data.get("videos", []):
        files = sorted(v.get("video_files", []), key=lambda f: abs((f.get("width") or 0) - (1080 if fmt == "shorts" else 1920)))
        if files:
            _download(files[0]["link"], str(dest) + ".mp4")
            return str(dest) + ".mp4"
    u_img = f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&orientation={ori}&per_page=3"
    photos = _get_json(u_img, {"Authorization": key}).get("photos", [])
    if photos:
        _download(photos[0]["src"]["large2x"], str(dest) + ".jpg")
        return str(dest) + ".jpg"
    return None


def fetch_pixabay(query, dest, fmt, key):
    u = f"https://pixabay.com/api/videos/?key={urllib.parse.quote(key)}&q={urllib.parse.quote(query)}&per_page=3"
    hits = _get_json(u).get("hits", [])
    if hits:
        v = hits[0].get("videos", {})
        pick = v.get("medium") or v.get("large") or v.get("small")
        if pick and pick.get("url"):
            _download(pick["url"], str(dest) + ".mp4")
            return str(dest) + ".mp4"
    u_img = f"https://pixabay.com/api/?key={urllib.parse.quote(key)}&q={urllib.parse.quote(query)}&image_type=photo&per_page=3"
    imgs = _get_json(u_img).get("hits", [])
    if imgs:
        _download(imgs[0]["largeImageURL"], str(dest) + ".jpg")
        return str(dest) + ".jpg"
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("queries", nargs="?", help="comma-separated search queries")
    ap.add_argument("--shots", help="shots.json with 'visual' search terms")
    ap.add_argument("--out-dir", default="assets")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    a = ap.parse_args()

    pkey, xkey = os.environ.get("PEXELS_API_KEY"), os.environ.get("PIXABAY_API_KEY")
    if not (pkey or xkey):
        sys.exit("Set PEXELS_API_KEY or PIXABAY_API_KEY (free at pexels.com/api or pixabay.com/api/docs).")

    if a.shots:
        shots = json.loads(Path(a.shots).read_text(encoding="utf-8"))
        qs = [s.get("visual") or s.get("file", "abstract") for s in shots]
    elif a.queries:
        qs = [q.strip() for q in a.queries.split(",") if q.strip()]
    else:
        ap.error("provide comma-separated queries or --shots shots.json")

    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    saved = []
    for i, q in enumerate(qs, 1):
        stem = out / f"broll_{i:02}"
        path = fetch_pexels(q, stem, a.format, pkey) if pkey else fetch_pixabay(q, stem, a.format, xkey)
        if path:
            saved.append(path)
            print(f"[{i}/{len(qs)}] {q} -> {path}")
    print(f"Downloaded {len(saved)} b-roll files into {out}/")


if __name__ == "__main__":
    main()
