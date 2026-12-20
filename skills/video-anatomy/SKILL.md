---
name: video-anatomy
description: Watch a YouTube Short or video second-by-second without downloading it - measures cuts per minute and cut times, detects a wrong upload shape (16:9 with vertical content = not a Short), and builds contact sheets (one frame per second) to see face vs B-roll, split screens, text on screen, real footage, graphics; plus captions (transcript), most-replayed heatmap and comments. Use when Sanyam says "yeh video dekho", "kya chal raha hai", "viral video ka format", "mera video kyun nahi chala", "compare karo", or before writing a script/edit plan in a format that should match what works.
---

# Video anatomy (eyes + ears + nose)

YouTube bot-blocks downloads from his IP (and flags it after many yt-dlp/transcript calls - then a
CAPTCHA appears that **he** must solve; never solve or bypass it). What works:

| Sense | How | Tool |
|---|---|---|
| Eyes | Built-in browser on the normal watch page; paste `scripts/anatomy.js` with `javascript_tool`, run `window.__anat()` without awaiting, poll, `window.__show(0)`, screenshot at scale 0.5-0.6 | built-in browser |
| Ears | Captions: `../shorts-script/scripts/script_dna.py <id>` (youtube-transcript-api) - if IP-blocked, open "Show transcript" on the watch page and `get_page_text` | python / browser |
| Nose | Most-replayed: `python -m yt_dlp --skip-download -j` → `heatmap` (`script_dna.py --heat`); comments: scroll the watch page and `get_page_text` | python / browser |

## Rules
- Go easy on YouTube: a handful of videos per session, no batch of 20+ ids (that got the IP flagged on 7 Dec 2026).
- Headless/automated browsers and cookie tricks were denied by permissions - don't retry them.
- Screenshots are the token cost: one sheet per 60-80 s of video at scale 0.6 is enough.
- For each video write one line per stretch: seconds, face (full / split / PiP / none), what the
  visual is (real clip, screenshot, graphic, object, text card), on-screen text style, cut speed.
- Compare against `references/formats.md` (what top Hinglish Shorts do, measured) and say what
  differs, with numbers.

## Output
1. Table per video: views, length, shape, cuts/min, face share, visual types, hook frame.
2. "What they do that we don't" - 5-8 concrete differences, each with a frame time as proof.
3. Save notes to `C:\vedit\research\viral-study\anatomy-<date>.md`.
