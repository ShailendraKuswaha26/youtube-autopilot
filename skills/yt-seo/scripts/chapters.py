#!/usr/bin/env python3
"""Validate and format YouTube chapters. Input JSON: [{"time": 0, "title": "Intro"}, ...] (seconds)

  python chapters.py chapters.json   -> prints a description-ready block, warns about YouTube's rules
"""
import json, sys

items = json.loads(open(sys.argv[1], encoding="utf-8").read())
items.sort(key=lambda c: c["time"])
fmt = lambda s: f"{int(s)//3600}:{int(s)%3600//60:02}:{int(s)%60:02}" if s >= 3600 else f"{int(s)//60}:{int(s)%60:02}"
if items[0]["time"] != 0: print("WARNING: first chapter must start at 0:00", file=sys.stderr)
if len(items) < 3: print("WARNING: YouTube needs at least 3 chapters", file=sys.stderr)
for a, b in zip(items, items[1:]):
    if b["time"] - a["time"] < 10: print(f"WARNING: '{a['title']}' is shorter than 10s", file=sys.stderr)
print("\n".join(f"{fmt(c['time'])} {c['title']}" for c in items))
