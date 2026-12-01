#!/usr/bin/env python3
"""Build dist/youtube-autopilot.zip - the file people drop into Claude (Cowork / plugin upload)."""
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
dist = root / "dist"; dist.mkdir(exist_ok=True)
skip = {"dist", ".git", "__pycache__"}
with zipfile.ZipFile(dist / "youtube-autopilot.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root)
        if p.is_file() and not (set(rel.parts) & skip) and p.suffix != ".pyc":
            z.write(p, Path("youtube-autopilot") / rel)
print("Built", dist / "youtube-autopilot.zip")
