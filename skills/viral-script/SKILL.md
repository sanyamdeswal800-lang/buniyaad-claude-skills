---
name: viral-script
description: Sanyam's core script voice and rules (shared by shorts-script and longform-script, which handle new Shorts and new long videos). Write, rewrite or review scripts for Sanyam's Hinglish channel (Instagram Reels, YouTube Shorts, long YouTube videos) - psychology, sociology, history, society/politics explainers, science myth-busting, the story and psychology behind tech, and series like Buniyaad, Dimaag and Tech. Uses Sanyam's own rules (story with stakes, 3-second visual hook, suspense loops with a ~75% reveal, banned phrases, fact-check, political balance) and delivers spoken lines first, then a timed edit plan, fact check, captions/titles and extras. Use for any reel/short/video script, hook, new version (V2, V3...), shorter cut, edit plan or caption for this channel, even if the user just says "script likho", "next episode", "isko better karo" or names a topic.
---

# Viral Script (Sanyam's channel)

> Since 7 Dec 2026: a **new Short/Reel** → `shorts-script`; a **new long video** → `longform-script`.
> Both reuse this skill's references and checker. Use this skill directly for reviews, rewrites
> of existing scripts, captions/packaging, and the news follow-up format.

Virality here is contextual: a script is "viral" when it fits *this* audience (Indian, mostly
Gen Z), *this* creator (solo, real clips and memes, Hinglish) and *this* niche. So the rules below
come from Sanyam's own brief and playbooks, not from generic advice. Follow them over anything
generic you know.

## Sources of truth (newest wins when they conflict)

1. `references/brief.md` - Sanyam's standing brief (11 Nov 2026). **Highest priority.**
2. `references/structures.md`, `references/hooks.md`, `references/engagement.md`,
   `references/language.md` - distilled from the Shorts Playbook (10 Nov) and Script Book Ch 18/19.
3. `references/formats.md` - the viral video types for this niche, with past examples.
4. The live docs, if the Claude Docs tools are available (read only the tab you need):
   - The Explainer Script Book: https://claude.ai/artifact/Hyy1bRmeZTWhANHXmYCq3N
     (every script is a tab; Ch 18 = hooks/retention, Ch 19 = Sarthak/Udit style)
   - Shorts Playbook: https://claude.ai/artifact/7qSB6YE8JbcHVfdtdHxVZM
   For a new version of an existing script, or a series episode, read that script's tab first.

Known conflicts, already resolved: comment asks are allowed only as a natural one-word question,
never "comment mein likho/batao"; register is casual everyday Hinglish ("tum" to the viewer,
"usne"/"bhai" for public figures), not "aap/unhone", unless Sanyam asks; reel length is 45-80 s
(not the older "under 50 s"); use real news clips and real memes, never another creator's reel.

## Workflow

1. **Pin down the ask (only what you can't infer).** Topic, platform/length (reel 45-80 s; topic
   video 1.5-2.5 min; long video 8-15 min), series and episode number, and whether Sanyam gave his
   own flow. **If he gave a flow, follow his order exactly and just write the lines.** If a fact in
   it looks wrong, warn once, then do it his way if it's true.
2. **Pick the format** from `references/formats.md` (say which one in one line). Check
   `references/viral-study.md` (what big Hindi channels' top Shorts do) and borrow 2-3 mechanics.
   For a news topic, check what big channels already posted on it this week and take a different angle.
3. **Research and fact-check before writing.** Web-search and open real sources for every
   factual claim, number, date and quote. Quotes only from a primary/reliable source (many viral
   Osho, Gita, Buddha, Ambedkar quotes are fake). Political topics: follow the balance rules in
   `references/brief.md`. Note anything unverifiable and keep it out of the script.
4. **Find the secret.** Decide the key name/word/fact held back until ~75%, the twist at ~70%,
   and the ending that flips the hook. A script without a secret is a fact list - rethink.
5. **Write the hook first:** 6-8 hooks across 3+ formulas, each with spoken line + text on screen
   + frame-1 visual (`references/hooks.md` → "Hook workflow" and checklist). Keep the best 3; use
   1 in the script, give 2 as A/B options. If 3 credible hooks won't come, rethink the angle.
6. **Write the spoken lines** with `references/structures.md` (including "Retention mechanics":
   re-hook every ~20-30 s, a small payoff at ~35%, second-best first) + `references/language.md`
   (the "Wording" section: sound like Sanyam's real spoken lines, not captions).
   Count words: ~3.3 words/second (45 s ≈ 150 words, 60 s ≈ 200, 80 s ≈ 265, 2 min ≈ 400).
7. **Check it** - save the spoken lines to a .txt file and run:
   `python "<skill dir>/scripts/check_script.py" lines.txt --target 60 --reveal "<secret word>"`
   Fix every FAIL; fix WARNs unless there's a reason. Then read it aloud in your head once, in
   Sanyam's voice: any line that sounds like a textbook, a headline or a translation gets rewritten.
   Finally name the 3 retention risks (where people may leave) and fix them.
8. **Deliver in this exact order** (see "Delivery format").
9. **Save it** to the Script Book if the docs tools are available: a new topic gets a new tab
   ("<Series> Ep N · <Topic>" or "Reel · <Topic>"); a new version goes **on top** of the existing
   tab as `## V<n> (<date>)` - never edit or delete an old version.

## Delivery format (always this order)

1. **Spoken lines first** - one fenced code block with only what Sanyam says, one line per
   breath, `[CLIP: ...]`, `[MEME: ...]`, `[2 SEC PAUSE]` markers inline. Label it with the version
   (V1, V2...), the word count and the estimated length. ("script do jaldi, edit plan baad mein")
2. **Edit plan** - a table: time range, line/beat, visual (real clip/meme/B-roll/text on screen),
   cut speed, sound. 1080x1920. Fast in hype, slow at the twist and payoff. Frame 1 described
   exactly, with the on-screen text (6 words or fewer).
3. **Fact check** - each claim, the source link, and notes (sample sizes, replication, what's
   disputed, which clip is real and where it's from). Notes go here, never in the script.
4. **Packaging** - Instagram caption, YouTube Shorts title + description, optional pinned comment
   (formats in `references/engagement.md`).
5. **Extras, unasked** - cover text (2-4 words), 3 alternate hooks, and a shorter cut
   (for a 60-80 s reel, a ~45 s cut; for a long video, a 60 s Short cut from it).

## Quality bar (self-check before delivering)

- Mute test: frame 1 + on-screen text would stop a scroll without sound.
- The hook names the real topic, and it's something an Indian viewer lived or relates to.
- Could a viewer swipe away thinking they already know the answer? If yes, rewrite the hook.
- The viewer is inside the story ("tum") within 10 seconds.
- Beats are joined by "lekin/par" (but) or "toh/isliye" (so), never "aur phir".
- One everyday Indian example the viewer has lived, told with a punchline.
- The peak (laugh or reveal) is at a second you can point to; the reveal is at ~75%.
- No banned phrase (the checker catches most); no definition in the first 10 seconds.
- The ending flips the hook, the CTA is a specific task or comes from a relatable line, and
  the last line loops into the first.
- Every fact is in the fact-check section with a source.
