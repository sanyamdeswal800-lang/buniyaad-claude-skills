---
name: video-brainstorm
description: Brainstorm lots of fresh video ideas and angles for Sanyam's Hinglish channel BEFORE picking or scripting one - divergent idea generation (obvious-list first, 10 idea engines, random sparks, collisions, axis rotation, worst-idea flips), then clustering down to the 8 most different, doable ideas, saved to an idea bank. Use when he says "brainstorm", "naye ideas", "ideas do", "kuch naya socho", "is topic pe angles", "series ke ideas", "kal kya banaun" (open-ended), or gives a seed word/news/feeling and wants many options. After this, hand the shortlist to viral-ideas (scoring/trends) and viral-script (writing).
---

# Video Brainstorm (Sanyam's channel)

Goal: **many, genuinely different** ideas first, judgement later. A good run beats what three other
creators would brainstorm on the same seed. Built on two installed skills - `brainstorming`
(jwynia: default enumeration, axis mapping, domain import, entropy, spread over volume) and
`ideation` (jacob-balslev: quantity first, worst-idea, criteria named before choosing) - adapted to
this channel. Pipeline: **video-brainstorm → viral-ideas (score + trend check) → viral-script.**

## 0. Read the room (cheap, 1 minute)
- Seed: a word, news item, feeling, series, or nothing ("open").
- Series in play: Buniyaad (big word / politics-society, 30 days 30 videos), Dimaag (psychology
  traps), Tech (story behind tech), standalone reels. Channel niche: psychology, sociology, history,
  society/politics explainers, science myth-busting.
- What's already done: memory `project-channel-series`, plus `~/.claude/creator-data/idea_bank.md`
  (ideas already proposed) and `python ../viral-ideas/scripts/perf_log.py stats` if it has data.
  Never re-propose a done topic unless with a clearly new angle.

## 1. Default enumeration (make the obvious visible)
Write the 8 ideas any Hindi explainer channel would make from this seed (Dhruv/Aevy/Abhi-Niyu
style). These are **not** output - they're the fence. Every final idea must beat one of them on
angle, story or format. ("You can't escape defaults you haven't made visible.")

## 2. Diverge: run at least 6 of the 10 engines → 40-60 raw ideas
Write fast, one line each, no judging. Details and prompts: `references/engines.md`.
1. **Lived moment × mechanism** - an everyday Indian moment + the psychology/history behind it.
2. **Big-word ladder** (Buniyaad) - word → where Indians meet it → the wrong belief → origin story.
3. **Axis rotation** - change WHO / WHEN / SCALE / PLACE of the seed (student→MP, 2020→1976, one
   person→whole country, Delhi→a village).
4. **SCAMPER a past winner** - take his best-performing episode and Substitute/Combine/Adapt/
   Modify/Put-to-other-use/Eliminate/Reverse.
5. **Viral mechanics** (`../viral-script/references/viral-study.md`) - then-vs-now numbers, quiz,
   "teen khabrein", myth kill, mystery person, before→after.
6. **Domain import** - explain it like a cricket commentator / magician / lawyer / doctor / chef.
7. **Worst idea → flip** - the most boring/cringe video on the seed, then invert each flaw.
8. **Question harvest** - real "kyun/kaise/sach" questions people ask (autocomplete, comments,
   Reddit; optional WebSearch).
9. **Collision** - two unrelated sparks forced together (`scripts/spark.py`).
10. **Calendar & news** - a date or story in the next 14 days that makes the idea urgent.

Random sparks (fast, no Deno needed): `python "<skill dir>/scripts/spark.py" 8` prints random
Indian moments, psychology effects, history events, big words, formats and domain lenses to
collide. (`../brainstorming/` also has `constraint-entropy.ts` if Deno is installed.)

## 2b. Depth bar (added 7 Dec 2026 - Sanyam: first batch felt like "bakwas", only some good)
The first batch was **topic-first** (trivia, myth-lite, "X ke 25 saal", EMI tips). Sanyam thinks at a
higher level; his best videos ("Kyu nahi badal raha India" 2,100, rat race 1,500, "character
assassination") argue a **thesis about society/power/human nature**. So every idea must be
**thesis-first**:
- **Thesis:** one arguable sentence that flips what a smart viewer believes ("Rat race race nahi,
  ek queue hai"). If it's just a topic ("No-cost EMI"), it fails.
- **Mechanism:** a named idea from psychology / economics / political science / history that
  explains it (Olson's collective action, framing effect, identity-protective cognition, zero-sum
  arms race, rosy retrospection, moral licensing...).
- **Evidence:** real data, a study, or a dated story that can carry the proof.
- **Uncomfortable for everyone:** it also points at the viewer (and both political sides), not only
  at a villain.
- **System over trivia:** facts/myths/anniversaries are only the doorway; the payoff is the system.
Run the "so what?" ladder 3 times on each raw idea (fact → why it happens → who benefits / what it
says about us). Keep only ideas that survive to the third rung.

## 3. Spread check (before judging)
- "Could three creators brainstorming separately have made this same list?" If yes, run 2 more
  engines (start with Collision and Axis rotation).
- The list must span **at least 5 different formats** and **3 lanes** (psychology / history /
  society-politics / tech / science). Measure spread, not volume.

## 4. Converge (criteria named FIRST, then choose)
1. Cluster similar ideas; keep **one representative per cluster** (10-15 left).
2. Write the criteria before picking (default): **Lived-it** (Indian viewer has felt it) · **Secret**
   (something to hold till ~75%) · **Real proof** (clips/articles exist, no AI visuals for facts) ·
   **Solo-doable** this week · **Fresh** (beats the default list) · **Share trigger** (a friend to
   send it to).
3. NUF quick pass: New / Useful / Feasible, 0-2 each; drop anything with a 0 or a hard no
   (no real proof, mocking a community, tragedy bait, claim without proof).
4. Keep the **8 most different** survivors - at least one bold/uncomfortable idea among them.

## 5. Output (keep it scannable)
Per idea: **thesis (one line)** · **mechanism** · **working title** · **hook** (frame-1 visual + first spoken line) · **the secret** · format ·
lane/series · *beats the obvious version by…* · proof/assets needed · effort (S/M/L).
Then: 1 line on which 2 to take to `viral-ideas` for trend scoring, and offer to script the winner.

## 6. Save
Append the 8 (date, seed, one line each, status `proposed`) to `~/.claude/creator-data/idea_bank.md`
(create it if missing). When he picks or posts one, update its status (`picked` / `posted`) so
future runs don't repeat it.

## Rules carried over
Roman Hinglish, his wording (`../viral-script/references/language.md`), politically neutral by
default (sarcasm only when he asks), facts only with sources, real clips for facts, ask before
downloads. Don't do extra steps he didn't ask for.
