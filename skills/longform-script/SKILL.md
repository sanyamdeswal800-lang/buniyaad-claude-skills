---
name: longform-script
description: Write a long YouTube explainer script (8-25 min) in spoken Hinglish for Sanyam's channel (Buniyaad, Dimaag, Tech) - packaging first (title + thumbnail promise), a scene cold open, chapters that each carry a rewatch-worthy beat (worked example, map, origin moment, "aap kya kar sakte ho"), re-hooks, a steelman, sponsor placement, no outro, plus the Shorts to cut from it. Built from YouTube's own guidance and the most-replayed heatmaps of top Hinglish long videos. Use when he asks for a long video, "lamba video", "YouTube video script", "10 minute wala", a documentary-style explainer, or turning a Short/series into a full video. For Reels/Shorts use shorts-script.
---

# Long-form Script (Sanyam's channel)

Flow: idea → facts (`research-dossier`, full mode) → **this** → edit → Shorts cut from it.
His voice, spelling, banned phrases and checker are reused from `../viral-script/`
(`references/brief.md`, `references/language.md`, `references/structures.md` → "Long video",
`scripts/check_script.py`). This skill adds what is different about long videos.

## Story craft and visuals
Read `../shorts-script/references/story-craft.md` (rules from Stanton, Sanderson, Pixar, Johnny
Harris, MrBeast, Galloway, with timestamps) and `../video-anatomy/references/formats.md` (what top
Hinglish videos look like frame by frame). Write the script in two columns (words | visual).
Packaging help: `yt-package`; chapters: `yt-chapters`; after upload: `yt-retention`.

## What YouTube actually rewards (sourced; dossier: C:\vedit\research\script-longform\dossier.md)
- Recommendations use **viewer satisfaction (surveys), not just watch time**; no single metric
  decides. Clickbait that the video doesn't deliver hurts.
- The title must **accurately represent** the video; packaging sets the viewer's expectation.
  MrBeast's guide: every video starts from title + thumbnail.
- The **Intro metric** = share still watching at 30 s. YouTube's advice: move compelling content
  earlier. MrBeast's guide: first minute matters most, re-engage around minutes 1-3 and ~6, weaker
  material in the back half, never signal the end.
- **Misconception-first** explaining (state the wrong belief, then refute it) beat plain
  explaining in a randomised study (Muller et al. 2008, 364 students).
- **"But/therefore", not "and then"** between beats (Parker & Stone).
- Chapters: 3+ timestamps, first at 00:00, each ≥10 s. Mid-roll ads need 8+ min.
- Shorts cut from the long video link back to it automatically; reuse is not penalised.

## What top Hinglish long videos do (measured, `references/benchmarks.md`)
- Cold open is a **scene**: case story with date+place, then-vs-now image, present-tense
  thriller, or a live clip of the fight. "Namaskar dosto" only after the hook (~2-3 min in).
- **Rewatch peaks** come from: the worked example with small real numbers, the practical
  takeaway ("aam parivar kya kar sakta hai"), a map/visual, and the origin moment.
- A plain "quick recap" chapter is sought by viewers (0.99), not skipped.
- **Dead zones:** a sponsor in the first 3 min (heatmap 0.00) and the outro.

## Workflow
1. **Packaging first.** Write 5 titles and 3 thumbnail ideas (one face + ≤4 words). Pick one pair;
   the script must pay off exactly that promise. If no honest title excites, rethink the angle.
2. **Facts.** Full `research-dossier` (15-30 claims, steelman pass). No script before the ledger
   passes `ledger_check.py`.
3. **Thesis + misconception.** One arguable line, and the wrong belief the viewer walks in with.
4. **Outline with `references/structure.md`:** cold open → promise → chapters → steelman →
   payoff → punch ending. Mark in each chapter its **rewatch beat** and the **re-hook line** that
   opens the next chapter. Show him the outline (10-15 lines) before writing the full script.
5. **Write** in his voice (`../viral-script/references/language.md`). Target 2.7-3.0 words/s
   (160-180 wpm); 10 min ≈ 1,700 words. Speed up hype stretches, slow down at worked examples.
6. **Check:**
   - `python ../viral-script/scripts/check_script.py lines.txt --target <sec>`
   - `python ../shorts-script/scripts/script_dna.py --text lines.txt --dur <sec>` → pace, question
     rate, and that minute 1 contains the scene, not background.
   - `python ../research-dossier/scripts/ledger_check.py <dossier.md> --script lines.txt`
   Fix every FAIL. Read the first 60 s aloud in his voice; any lecture line goes.
   - **Viewer read-through (mandatory):** read it top to bottom as a viewer and answer in
     writing: (1) is the focus right from line 1? (2) inside each story stretch, is "aap" one
     person throughout? (3) does any narrator aside break the fourth wall inside a story?
     (4) does any line widen a fact beyond the dossier's scope ("har taraf", "poore India")?
     Any "no" → rewrite and read again.
7. **Deliver** (below); save to the Script Book (new tab, or `## V<n>` on top of the old one).

## Delivery format
1. **Title + thumbnail** (chosen pair + 2 alternates).
2. **Outline** with chapter timestamps (YouTube chapter format).
3. **Spoken lines** per chapter in code blocks, with `[CLIP]`, `[SCREENSHOT: source]`, `[MAP]`,
   `[B-ROLL]`, `[PAUSE]` markers; word count and minutes per chapter.
4. **Edit plan** per chapter: rewatch beat visual, re-hook moment, music change, PiP/face rules.
5. **Fact check:** claim → dossier row → link.
6. **Shorts to cut:** 3 self-contained 45-75 s pieces with their own first line (use
   `shorts-script` rules), and which long-video timestamp each comes from.
7. **Packaging:** description with chapters + sources, pinned comment.

## Rules (his, always)
- Captions = exactly what he says; never cut his words.
- Neutral by default; sarcasm only when he asks; allegations as "aarop" with the denial.
- Real clips/screenshots for facts; Firefly only for mood; no YouTube rips.
- No sponsor before the first payoff (~30-40%); no outro, no "bye bye"; end on the punch line.
