# Buniyaad Claude Skills

Claude Code skills used to plan, script, edit and publish **Buniyaad by Sanyam** — Hinglish explainer
Reels, Shorts and YouTube videos (psychology, society, politics, history, the story behind tech).

Pipeline: **idea → research → script → shoot → edit → grade/sound → QC → package → publish → learn**

## Install
Copy any folder from `skills/` into your Claude Code skills folder:
- Windows: `%USERPROFILE%\.claude\skills\<skill-name>\`
- macOS / Linux: `~/.claude/skills/<skill-name>/`

Then start a new Claude Code session; the skill triggers on the phrases in its `SKILL.md` description.
Some skills expect local tools (ffmpeg, Python 3.10+, faster-whisper, yt-dlp, Blender) — see each `SKILL.md`.

## Skills

### Sanyam's own
| Skill | Stage | What it does |
|---|---|---|
| `video-brainstorm` | Ideas | Divergent brainstorming with a "depth bar" (thesis-first ideas), 10 idea engines, spark generator, idea bank |
| `viral-ideas` | Ideas | Trend scan, signal stacking, niche scoring rubric, performance log (`perf_log.py`) |
| `research-dossier` | Research | Verified claim ledger, story spine, then-vs-now numbers, both sides' best facts |
| `viral-script` | Script | Core voice + rules: hooks, structures, Hinglish wording/fluidity, viral-Shorts study, `check_script.py` linter |
| `shorts-script` | Script | 40–90 s Reels/Shorts scripts |
| `longform-script` | Script | 8–25 min YouTube explainer scripts |
| `video-anatomy` | Research | Watch a video second-by-second (cuts, layouts, text, heatmap) |
| `hinglish-video` | Edit | Hinglish captions/voiceover videos with ffmpeg |
| `blender-3d` | Edit | 3D numbers/charts and 2.5D photo moves with Blender |

### Third-party (credited, see CREDITS.md)
`brainstorming`, `ideation`, `color-grade`, `watch`, `story-structure`, `arc-check`, `logline`,
`fact-check-workflow`, `source-verification`, `yt-package`, `yt-retention`, `yt-viral`, `yt-chapters`,
and the reference collection in `skills/_library/`.

Local changes to third-party skills: `watch/scripts/download.py` calls `python -m yt_dlp` (Windows
Smart App Control blocks the `yt-dlp.exe` shim).

## Licences
Each third-party skill keeps its original licence (MIT or CC-BY-4.0) — see `CREDITS.md`.
`shorts-script`, `longform-script` and `research-dossier` are MIT (© 2026 Sanyam Deswal).
The other skills by Sanyam have no open licence yet: you may read them here, but ask before reusing.
