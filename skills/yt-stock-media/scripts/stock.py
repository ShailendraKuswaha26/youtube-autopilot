#!/usr/bin/env python3
"""Fetch royalty-free B-roll from Pexels, Pixabay, or Wikimedia Commons and log licences.

  python stock.py "student studying, notebook" --out-dir assets/ --format shorts
  python stock.py --shots shots.json --out-dir assets/ --format shorts
"""
import argparse, json, os, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "youtube-autopilot/0.1 (https://github.com/preetamvr1595/youtube-autopilot)"}


def _get_json(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def _download(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        Path(dest).write_bytes(r.read())


def _pexels(query, stem, fmt, key):
    ori = "portrait" if fmt == "shorts" else "landscape"
    data = _get_json(f"https://api.pexels.com/videos/search?query={urllib.parse.quote(query)}&orientation={ori}&per_page=3", {"Authorization": key})
    for v in data.get("videos", []):
        files = sorted(v.get("video_files", []), key=lambda f: abs((f.get("width") or 0) - (1080 if fmt == "shorts" else 1920)))
        if files:
            out = f"{stem}.mp4"
            _download(files[0]["link"], out)
            return {"file": Path(out).name, "source": "Pexels", "license": "Pexels License (Free)", "author": v.get("user", {}).get("name", ""), "url": v.get("url", "")}
    photos = _get_json(f"https://api.pexels.com/v1/search?query={urllib.parse.quote(query)}&orientation={ori}&per_page=3", {"Authorization": key}).get("photos", [])
    if photos:
        out = f"{stem}.jpg"
        _download(photos[0]["src"]["large2x"], out)
        return {"file": Path(out).name, "source": "Pexels", "license": "Pexels License (Free)", "author": photos[0].get("photographer", ""), "url": photos[0].get("url", "")}
    return None


def _pixabay(query, stem, key):
    hits = _get_json(f"https://pixabay.com/api/videos/?key={urllib.parse.quote(key)}&q={urllib.parse.quote(query)}&per_page=3").get("hits", [])
    if hits:
        v = hits[0].get("videos", {})
        pick = v.get("medium") or v.get("large") or v.get("small")
        if pick and pick.get("url"):
            out = f"{stem}.mp4"
            _download(pick["url"], out)
            return {"file": Path(out).name, "source": "Pixabay", "license": "Pixabay Content License", "author": hits[0].get("user", ""), "url": hits[0].get("pageURL", "")}
    imgs = _get_json(f"https://pixabay.com/api/?key={urllib.parse.quote(key)}&q={urllib.parse.quote(query)}&image_type=photo&per_page=3").get("hits", [])
    if imgs:
        out = f"{stem}.jpg"
        _download(imgs[0]["largeImageURL"], out)
        return {"file": Path(out).name, "source": "Pixabay", "license": "Pixabay Content License", "author": imgs[0].get("user", ""), "url": imgs[0].get("pageURL", "")}
    return None


def _wikimedia(query, stem):
    u = (f"https://commons.wikimedia.org/w/api.php?action=query&generator=search&gsrnamespace=6"
         f"&gsrsearch={urllib.parse.quote(query + ' filetype:bitmap')}&gsrlimit=5&prop=imageinfo"
         f"&iiprop=url|extmetadata&iiurlwidth=1280&format=json")
    pages = _get_json(u).get("query", {}).get("pages", {})
    for p in pages.values():
        info = (p.get("imageinfo") or [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if url and url.lower().endswith((".jpg", ".jpeg", ".png")):
            ext = ".png" if url.lower().endswith(".png") else ".jpg"
            out = f"{stem}{ext}"
            _download(url, out)
            meta = info.get("extmetadata", {})
            lic = meta.get("LicenseShortName", {}).get("value", "Wikimedia Commons")
            return {"file": Path(out).name, "source": "Wikimedia Commons", "license": lic, "url": info.get("descriptionurl", url)}
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("queries", nargs="?", help="comma-separated search terms")
    ap.add_argument("--shots", help="shots.json with 'visual' descriptions")
    ap.add_argument("--out-dir", default="assets"); ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    a = ap.parse_args()

    if a.shots:
        qs = [s.get("visual") or s.get("file", "abstract") for s in json.loads(Path(a.shots).read_text(encoding="utf-8"))]
    elif a.queries:
        qs = [q.strip() for q in a.queries.split(",") if q.strip()]
    else:
        ap.error("provide comma-separated queries or --shots shots.json")

    pkey, xkey = os.environ.get("PEXELS_API_KEY"), os.environ.get("PIXABAY_API_KEY")
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    log = []
    for i, q in enumerate(qs, 1):
        stem = out / f"stock_{i:02}"
        item = _pexels(q, stem, a.format, pkey) if pkey else (_pixabay(q, stem, xkey) if xkey else _wikimedia(q, stem))
        if item:
            item["query"] = q
            log.append(item)
            print(f"[{i}/{len(qs)}] {q} -> {item['file']} ({item['source']})")
    (out / "licences.json").write_text(json.dumps(log, indent=2), encoding="utf-8")
    print(f"Saved {len(log)} files + {out / 'licences.json'}")


if __name__ == "__main__":
    main()
