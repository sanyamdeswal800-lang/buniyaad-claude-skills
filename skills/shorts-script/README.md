# shorts-script

A Claude Code skill for writing viral YouTube Shorts / Instagram Reels scripts in spoken
**Hinglish** (Hindi + English, Roman script). Very few scripting tools exist for Hinglish; this one
is built from official platform guidance plus measurements of real viral Hinglish Shorts.

## What's inside
- `SKILL.md`: workflow (facts first → hook → shape → one signature move → checks → delivery)
- `references/benchmarks.md`: pace, length, hook types of top Hinglish Shorts (measured)
- `references/shapes.md`: 5 Short shapes + 5 signature moves + loop endings
- `scripts/script_dna.py`: pulls a YouTube video's captions (no video download) and measures
  words/s, questions/min, hook text, numbers/min, and YouTube's **most-replayed heatmap** peaks;
  `--text` measures your own script.

```
pip install youtube-transcript-api yt-dlp
python scripts/script_dna.py VIDEO_ID --out out --hook 12 --heat
python scripts/script_dna.py --text lines.txt --dur 60
```

Works with sibling skills `viral-script` (voice + line checker) and `research-dossier` (claim
ledger). Built for one creator's channel; adapt `references/` to your own voice.

## License
MIT
