# longform-script

A Claude Code skill for writing long (8-25 min) YouTube explainer scripts in spoken **Hinglish**.
Packaging first, a scene cold open, chapters that each carry a rewatch-worthy beat, a steelman
chapter, no early sponsor, no outro, and the Shorts to cut from the video.

Built from YouTube's own guidance (satisfaction, Intro metric, chapters, title accuracy) and the
most-replayed heatmaps of top Hinglish long videos (`references/benchmarks.md`).

## Files
- `SKILL.md`: workflow and delivery format
- `references/structure.md`: chapter template with timings, re-hook lines, checklist
- `references/benchmarks.md`: measured cold opens, replay peaks and dead zones

Uses `../shorts-script/scripts/script_dna.py` for measurement and the sibling skills
`viral-script` and `research-dossier`.

## License
MIT
