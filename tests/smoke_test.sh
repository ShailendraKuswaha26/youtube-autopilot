#!/usr/bin/env bash
# Offline smoke test: needs ffmpeg + pillow. No network, no models.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; S="$ROOT/skills"; T="$(mktemp -d)"; cd "$T"
for f in $(find "$S" -name '*.py'); do python3 -m py_compile "$f"; done
ffmpeg -y -loglevel error -f lavfi -i testsrc2=size=1920x1080:rate=30 -f lavfi -i "sine=frequency=440:duration=8" \
  -af "volume=enable='between(t,3,5)':volume=0" -t 8 -c:v libx264 -pix_fmt yuv420p -c:a aac in.mp4
python3 "$S/yt-edit/scripts/silence_cut.py" in.mp4 cut.mp4
python3 "$S/yt-edit/scripts/reframe.py" cut.mp4 vert.mp4 --mode blur
python3 - <<'PY'
import json
json.dump([{"word": w, "start": i*0.4, "end": i*0.4+0.35} for i, w in enumerate("this is a quick smoke test of the captions".split())], open("words.json","w"))
PY
python3 "$S/yt-captions/scripts/captions.py" --words-json words.json --out-dir cap --style pop
python3 "$S/yt-captions/scripts/burn.py" vert.mp4 cap/captions.ass final.mp4 >/dev/null 2>&1
python3 "$S/yt-thumbnail/scripts/thumbnail.py" --title "SMOKE TEST" --out-dir thumbs
python3 "$S/yt-shorts-clipper/scripts/candidates.py" words.json --out cand.json --min 1 --max 10
test -s final.mp4 && test -s thumbs/thumb_1_bold.jpg && echo "ALL SMOKE TESTS PASSED"
