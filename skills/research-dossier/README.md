# research-dossier

A Claude Code skill for research-first explainer videos (built for a Hinglish YouTube/Reels channel).
It turns a topic or a viral claim into a **claim ledger**: every number, date and quote with tiered
sources, a status, and a line that is safe to say on camera. It then pulls the story out of the
verified facts (spine, then-vs-now, the reveal, the myth to kill, both sides) and, after the script
is written, checks that no number in the script is missing from the ledger.

## Files
- `SKILL.md`: the workflow
- `references/sources.md`: source tiers (T1-T4) and where Indian primary sources live
- `templates/dossier.md`: the dossier format
- `scripts/ledger_check.py`: checks the ledger, and with `--script lines.txt` the script

```
python scripts/ledger_check.py dossier.md
python scripts/ledger_check.py dossier.md --script lines.txt
```

## Install
Copy this folder to `~/.claude/skills/research-dossier/`.

## Credits
Ideas (not text) adapted from jamditis/claude-skills-journalism (MIT), Anjos2/recursive-research
(MIT), and the Chain-of-Verification method.

## License
MIT
