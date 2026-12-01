# Contributing

Thanks for helping make YouTube production faster for everyone.

**Good first issues:** new caption styles, new thumbnail templates, new languages/voices, more FFmpeg recipes,
translations of the README, bug reports with a sample file.

## Adding a skill
1. Create `skills/yt-yourskill/SKILL.md` with `name` and a descriptive, slightly "pushy" `description` (this is how Claude decides to use it).
2. Put scripts in `skills/yt-yourskill/scripts/`. Scripts must have `--help`, avoid paid services by default, and work on Windows/macOS/Linux.
3. Test on a real file and include the command in the SKILL.md.
4. Open a PR describing what you tested.

## Ground rules
No copyrighted music/assets in the repo. No secrets. Keep dependencies small and optional where possible.
