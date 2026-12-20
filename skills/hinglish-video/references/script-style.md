# Writing scripts for this skill

**For Sanyam's channel, the script comes from the `viral-script` skill** (his brief, hooks,
structures, banned phrases, fact-check and delivery format). Write or fix the script there first;
this file only covers what changes when a script is fed into `hv.py`.

## Converting a script into project.json (voiceover mode)

- One scene = one beat of the script (hook, drop-in, peak, examples, twist, proof, share line, loop).
  Scene length follows the edit plan: fast beats 2-4 s, the twist and payoff slower.
- `say` must be **Devanagari for Hindi words + Latin for English words**, because the Hindi voices
  mispronounce Roman Hindi. Sanyam writes scripts in Roman Hinglish, so convert each line:
  `"Tum yeh roz karte ho"` -> `"तुम यह रोज़ करते हो"`; keep English words as they are
  (`"survivorship bias"`, `"ChatGPT"`). Put the original Roman line in `caption` so the captions
  match his script exactly.
- `title` = the on-screen text from the edit plan (frame 1: 6 words or fewer, works on mute).
- `[2 SEC TIMER]` / `[PAUSE]` -> a scene with `"say": ""` and `"duration": 2`.
- `[CLIP: ...]` / `[MEME: ...]` -> a `video` visual with the real clip file Sanyam provides
  (never invent or AI-generate it). If the clip isn't available yet, use a `color` placeholder
  scene and list the missing clips.
- Keep pacing tight: shorts use `"rate": "+5%"` to `"+12%"`.

## Captioning Sanyam's own footage (the main use)

Sanyam shoots himself, so the usual path is SKILL.md mode B: transcribe -> retext -> burn.
- When the script exists, use its lines (Roman Hinglish, as he wrote them) to build `fixed.txt`
  - map each Whisper segment to the matching script words, keeping one line per segment, and
  follow what he actually said if he improvised.
- Caption script defaults to Roman Hinglish (how he writes). Use Devanagari only if he asks.
- Captions stay out of the bottom fifth and the right edge (UI overlap) - the defaults already do.
- Highlight colour and style should stay the same across a series (content buckets).

## General rules (any creator)

- Hook in the first 3 seconds, visual first; never a greeting or definition first.
- No generic CTAs ("like share subscribe", "follow karo") - end on a callback, a real question or
  a specific share line ("jo dost ... usse bhej do").
- Punctuation controls TTS pauses and caption breaks: `।` / `.` end a sentence, `,` a short pause.
- Numbers as digits (`₹500`, `2026`); brand names in their real spelling.
- Hinglish mix and Roman spelling (Hindi frame + English concept nouns, English verbs via "karna",
  switch at phrase boundaries, no translated drafts, cringe list, spelling standard yeh/woh/nahi/
  zyada/kyunki): follow `../../viral-script/references/language.md` → "Hinglish mix rules".
  Captions of Sanyam's footage use the same Roman spellings.
- TTS pacing: engines tend to rush English words and stretch Hindi ones - add a comma before a
  key English term, and split long mixed lines, rather than respelling words.
