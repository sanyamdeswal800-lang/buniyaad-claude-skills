---
name: shorts-script
description: Write a viral YouTube Short / Instagram Reel script (40-90 s) in spoken Hinglish for Sanyam's explainer channel (Buniyaad, Dimaag, Tech) - research-backed hook in the first second, numbers turned into lived objects, a pause-predict or worked-example beat, a loop ending, and a measured pace check against real viral Hinglish Shorts. Use when he asks for a reel, short, "short script", "reel likho", "60 second wala", a Shorts cut of a topic, or a new version (V2, V3) of a Short. For long YouTube videos use longform-script instead.
---

# Shorts Script (Sanyam's channel)

Flow: idea (`video-brainstorm` / `viral-ideas`) → facts (`research-dossier`) → **this** → edit.
This skill is the Shorts-specific playbook. Sanyam's voice, banned phrases, Hinglish spelling and
the line checker live in `../viral-script/` and are **reused, not repeated** here:
- `../viral-script/references/brief.md` (his standing brief, highest priority)
- `../viral-script/references/language.md` (wording, flow, Hinglish mix, spelling)
- `../viral-script/references/hooks.md` (hook formulas + checklist)
- `../viral-script/scripts/check_script.py` (line checker)

## What the platforms actually reward (sourced; dossier: C:\vedit\research\script-shorts\dossier.md)
- YouTube shows **"viewed vs swiped away"** per Short; no official good/bad threshold exists.
- **No ideal length** (YouTube, 2023); Shorts can be up to **3 min** since 15 Oct 2024. "Must be
  under 60 s" is a myth. Buffer's 2.7M-Reel study: 90-179 s got slightly more reach, under 30 s
  slightly less; differences under 90 s are small. → Length follows the story, target 55-80 s.
- Instagram ranks Reels strongly on **sends per reach** (Mosseri, 2024): the Short must give a
  reason to send it to one specific friend.
- Since Mar 2025 replays count as views, but **engaged views exclude loops**: a loop ending helps
  reach a little, it is not a hack.
- Trending sounds are **not required** (YouTube, May 2025). Reposted/copied clips are down-ranked
  on Instagram, so his own face and his own framing matter.

## What real viral Hinglish Shorts do (measured, `references/benchmarks.md`)
- Pace **3.3-3.9 words/s**; length 55-80 s for most top views.
- Line 1 = news-as-conclusion, a shock number, a quiz the viewer gets wrong, or "yeh dekhiye" over
  a strange visual. Never a definition, never "namaskar".
- A number becomes a **lived object** inside 10 s ("₹3 lakh = ghar mein 3 AC").
- One narrator question ("kyun?") every 10-20 s.

## Story craft (read before writing: `references/story-craft.md`)
Rules taken from the talks themselves (Stanton, Stone & Parker, Pixar, Sanderson, Kallaway, Jenny
Hoyos, MrBeast, Galloway, Johnny Harris), each with its timestamp: promise → progress → payoff,
but/therefore, 2+2 not 4, two tensions at once, a person with a want, one narrator stance.
Optional extra tools in `../_library/` (MIT, reference only): `yt-script` (21 hook formulas +
`hookscore.py`), `video-scriptwriter` (read-aloud timing `measure.py`), `youtube-scriptwriting`.

## Visual format that actually works (measured frame by frame: `../video-anatomy/references/formats.md`)
Write the edit plan for THIS, not for his old static-selfie + black-text-card style (63 views):
- Something informative changes every 1-3 s; a jump cut of the same face is not a change.
- Face stays while proof plays: split screen (top proof / bottom face) or round PiP over clips.
- Proof is real and big (news clip, viral phone footage, screenshot with one highlighted line).
- Numbers become stacking objects that escalate to a laugh ("x3" ACs → cows).
- 9:16 1080x1920 upload, under 3 min, persistent title bar for explainers, word captions.
Every `[CLIP]/[SCREENSHOT]` marker in the lines should name the real asset and its layout
(`[SPLIT top: Deccan Herald headline]`, `[PIP over: 1951 polling footage]`).

## The anticipation ladder (Sanyam, 7 Dec 2026: "har 10-15 second mein")
A Short is a chain of small loops, not one big reveal. Every 10-15 s:
**open a question → build anticipation → give a partial answer → before it settles, throw the next
question.** The viewer always feels the result is one step away. (Mechanism: an open question
nags until closed, and expecting a reward pulls harder than getting it.)
- Plan it as a **loop map** before writing lines: one row per loop with its second, the question
  opened, and where it closes. No gap over 15 s without a new open question.
- Each payoff hands over with "lekin / kyunki / toh" into the next loop: "28 lakh naam kaat diye
  gaye." → "Ab aap sochoge yeh zulm ho gaya. Lekin yahan kahani palat-ti hai..."
- The hook's promise ("hamari kahani ka ending alag hai") closes last (~75-80%); smaller loops
  close on the way.

## Immersion: break the fourth wall only at the doors (Sanyam, 7 Dec 2026)
Once the viewer is inside a story ("socho aap 1951 mein Bihar ki aurat ho"), stay inside it:
present tense, the same "aap" as the character, and the loops come from **the character's stakes**
("Ab aapka vote bachega ya jaayega?"), never narrator asides ("Ab aap sochoge...", "Lekin yahan
kahani palat-ti hai", "dekho twist"). Talking straight to the viewer is allowed only at the two
doors: **before** entering (hook, series line) and **after** leaving (present-day payoff, mirror
question, share line). Pick one mode per stretch; don't flip back and forth.

## Peg vs focus (Sanyam, 7 Dec 2026: "focus Taliban nahi tha, focus India tha")
A news item from elsewhere is the **door**, not the room. One line for the peg, then the story
is about India and the Indian viewer. Line 1 should already be about the focus (India), with the
peg as the contrast in line 2 at most.

## Workflow
1. **Ask only what you can't infer:** topic, series + episode, target length, his own flow (if he
   gave one, follow his order exactly).
2. **Facts first.** If there is no dossier for the topic, run `research-dossier` (short mode:
   6-10 claims). Every number in the script must come from a verified/partly row.
3. **Pick one shape** (`references/shapes.md`) and say which in one line.
4. **Hooks:** write 6 across 3 formulas (`../viral-script/references/hooks.md`), each = frame-1
   visual (his face mid-sentence, already speaking) + first spoken line + ≤6 words on screen.
   Keep 3; use 1, give 2 as A/B.
5. **Find the secret** (held to ~70-75%) and the **send trigger** (who will he send it to, and why).
   Then draw the **loop map** (anticipation ladder above): 5-7 loops, one every 10-15 s.
6. **Write the spoken lines** (his wording rules). Add **one** signature move
   (`references/shapes.md` → "Signature moves"), not more.
7. **Check, in this order:**
   - `python ../viral-script/scripts/check_script.py lines.txt --target <sec> --reveal "<secret>"`
   - `python scripts/script_dna.py --text lines.txt --dur <sec>` → words/s 3.2-3.9, a question
     every 10-20 s, the hook text is the line you meant.
   - `python ../research-dossier/scripts/ledger_check.py <dossier.md> --script lines.txt` → no number without a source.
   Fix every FAIL. Then read it once in his voice; any textbook/headline line gets rewritten.
   - **Viewer read-through (mandatory, the scripts can't catch this):** read the whole script top
     to bottom as a viewer who knows nothing, and answer in writing before delivering:
     1. Focus kiska hai, aur kya line 1 se wahi hai? (a foreign peg gets one line at most)
     2. Kahani ke andar "aap" ek hi insaan hai, ya beech mein badal jaata hai?
     3. Koi narrator line kahani ke andar ghus rahi hai? (fourth wall only at the doors)
     4. Koi line fact ko bada toh nahi kar rahi? ("har taraf", "poore India mein", "sab") - match
        the dossier's scope word for word.
     Any "no" → rewrite, then read again.
8. **Deliver** (format below) and save to the Script Book tab if the docs tools are available
   (new version on top as `## V<n> (<date>)`, never edit an old one).

## Delivery format
1. **Spoken lines** in one code block: version, word count, estimated seconds; `[CLIP: ...]`,
   `[SCREENSHOT: source]`, `[PAUSE 2s]` markers inline.
2. **Loop map** table: second, question opened, partial answer, next question thrown.
3. **Edit plan** table: time, line, visual (real clip/screenshot/his face/PiP), on-screen text,
   sound. Frame 1 described exactly. Something changes every 1-2 s; shots hold 3-6 s.
4. **Fact check:** claim → dossier row ID → source link.
5. **Packaging:** IG caption, YT title + description, pinned comment (formats in
   `../viral-script/references/engagement.md`).
6. **Extras:** cover text (2-4 words), 2 alternate hooks, the send trigger in one line.

## Rules (his, always)
- Captions = exactly what he says; never cut his words.
- Political tone neutral unless he asks; allegations stay "aarop" with the denial.
- No "comment mein likho"; a natural one-word question at most.
- Real clips/screenshots for facts; Firefly only for mood. No YouTube rips.
- No end card, no outro: the last line flips or loops to the first.
