---
name: viral-ideas
description: Find, score and pick video topics that can go viral for Sanyam's Hinglish channel (psychology, sociology, history, society/politics explainers, science myth-busting, story + psychology behind tech) - scans what's trending in India right now, maps it to the channel's proven video types, scores each idea with a niche-specific rubric, and learns from the channel's own results through a performance log. Use when the user asks "kya banaun", "next video idea", "trending topics", "what should I post", "is this idea good", wants topic options for a series (Buniyaad, Dimaag, Tech), wants to log a video's views/retention, or asks what's working on the channel.
---

# Viral Ideas (Sanyam's channel)

Virality is contextual: a topic goes viral for a specific audience, at a specific moment, from a
specific creator. This skill combines three things: **(1) what's happening in India now**,
**(2) the channel's proven formats** (`../viral-script/references/formats.md`), and **(3) the
channel's own results** (performance log). Generic "viral topic" lists are useless here.

Sanyam's standing rules (from `../viral-script/references/brief.md`) apply to every idea:
an Indian anchor, a real story with stakes, real clips/memes available, balance on politics,
no AI-generated visuals of his own.

## A. Find ideas ("kya banaun?")

For an open "brainstorm / naye ideas / is topic pe angles" ask, run `../video-brainstorm` FIRST
(divergent: 40-60 raw ideas → 8 different ones), then bring its shortlist here for trend checks and
scoring. Use this section directly when he wants what's trending now.

1. **Check the channel's own data first:**
   `python "<skill dir>/scripts/perf_log.py" stats`. Note which formats/hooks beat the median, and
   what's overdue in each series. If the log is empty, say so in one line and use the formats'
   default notes. Also check the series status (memory or ask): which Buniyaad episode is next,
   which Dimaag/Tech ideas are queued.
2. **Scan what's trending (last 7-14 days + next 14 days)** using WebSearch (send the searches
   together in one turn). Use `references/trend-sources.md` for where to look and the calendar.
   Collect 15-25 raw items: news, viral memes/controversies, exams/results, festivals, cricket,
   policy changes, tech launches/outages, viral myths and fact-checks, anniversaries.
3. **Turn items into angles** with `references/idea-engine.md`: lane first, then outlier mining
   (copy the mechanic, never the video), audience-language mining, and the fan-out matrix to get
   20-30 raw angles. For each ask: what's the story/psychology/history *behind* it that the coverage
   missed? Which format fits? What's the secret held to ~75%? Evergreen ideas are fine too.
4. **Count signals, then score.** Signal stacking (idea-engine §2): 3+ independent signals = Take,
   2 = Adapt, 1 = untested only. Then score with `references/scoring.md` (0-3 on 8 criteria, minus
   risk). Drop anything under 14 or with a hard "no". Run the gates (idea-engine §7: 3-hook test,
   Sanyam angle, proof, gut check) and give each slot a lead + backup.
5. **Check saturation:** search whether big Hindi explainer creators already covered this angle in
   the last few weeks. If yes, find a fresher angle or drop it.
6. **Deliver the top 5** as a table: score, signals (which ones), durability (idea-engine §6),
   format, working title, hook (frame-1 visual + first line), the secret, why now (peg + deadline),
   real clips needed, risk note, backup idea. Add an "untested" list for 1-signal ideas. Then 1-2 lines on
   which one to make first and why (fit with what's working in the log, timing). Offer to write the
   script (viral-script skill).

## B. Judge one idea ("yeh idea accha hai?")

Score it with the rubric, name the format, list what's weak (usually: no secret, foreign hook,
no Indian anchor, no clips, overdone), and give 2-3 sharper angles of the same topic.

## C. Log results and learn (makes "viral" specific to this channel)

After a video has been up 24 h and again at 7 days, log it:
```
python perf_log.py add --title "Memes ke peeche ka danger" --platform ig --format "News Decoder" \
  --hook "Accuse the viewer" --series "" --length 110 --views 1500 --likes 120 --comments 14 \
  --shares 40 --saves 22 --watch-pct 38 --skip-rate 45 --follows 6 --date 2026-11-11 --notes "V7"
```
(`--platform` ig | yt | both-ig | both-yt; log IG and YT as separate rows. Any metric can be left out.
Re-running `add` with the same title + platform + date updates that row.)

- `python perf_log.py list` - all rows; `python perf_log.py stats` - the channel baseline and what
  beats it by format, hook type, series, length band and platform (sends per 1k views and
  watch % matter more than raw views for reach).
- Every ~5 new rows, write the 2-3 clearest lessons in plain words for Sanyam (e.g. "Dimaag Traps
  get 2.3x your median sends; reels over 90 s lose watch %"). Treat fewer than 3 videos in a group
  as a hint, not a pattern.
- Ask Sanyam for screenshots of Instagram/YouTube analytics when numbers are missing; read the
  numbers off them and log them.

The log lives at `~/.claude/creator-data/performance.csv` (override with `--log path`), so every
Claude Code session sees the same history.
