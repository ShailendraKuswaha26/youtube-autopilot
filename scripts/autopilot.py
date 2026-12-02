#!/usr/bin/env python3
"""Launcher for YouTube Autopilot (canonical script lives inside skills/youtube-autopilot/scripts/)."""
import runpy
from pathlib import Path

runpy.run_path(str(Path(__file__).resolve().parents[1] / "skills/youtube-autopilot/scripts/autopilot.py"), run_name="__main__")
