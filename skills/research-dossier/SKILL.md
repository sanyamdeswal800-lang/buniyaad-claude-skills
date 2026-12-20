---
name: research-dossier
description: Research-first fact dossier for Sanyam's Hinglish explainer channel (Buniyaad, Dimaag, Tech) - turns a topic, news item or idea into a verified claim ledger (every number, date and quote with tiered sources), finds the real story spine, then-vs-now numbers, the "secret" for the ~75% reveal, both sides' best facts, viral myths to kill, and screenshot-ready visual sources, then hands a clean brief to viral-script. Also checks a finished script so no number goes out unbacked. Use when he says "research karo", "fact check karo", "sach kya hai", "is topic pe kya mila", "sources do", sends a news item or a viral claim, before writing any political/history/society script, or when a script needs its numbers checked.
---

# Research Dossier (Sanyam's channel)

Pipeline: `video-brainstorm` → `viral-ideas` → **`research-dossier`** → `viral-script`.
The script is only as strong as its proof, and a wrong number on a political video costs more
than a weak hook. This skill does the research **before** the writing, and keeps a ledger the
script is checked against at the end.

## 0. Frame the question (2 minutes, before any search)
- Write the **thesis** in one line (from the idea) and the **claims the video will need** - a
  numbered list of exact sentences, each tagged number / date / quote / event / causal.
- Write **what would kill the thesis** (one line). Search for that too.
- Note his starting belief if he gave one ("90% women had no name") - it is claim C1, to be
  checked, not assumed. Political topics: neutral by default; sarcasm only when he asks.

## Two modes
- **Story mode** (news, history, politics, society): full workflow, the Story section in step 3.
- **Craft mode** (how platforms work, how scripts are written, tools/repos): same ledger, but
  step 3 becomes **Rules** (each tied to claim IDs) and an optional **Ready-made tools** table;
  secret/mirror/then-vs-now are skipped. Tiering for craft sources is in `references/sources.md`.

## 1. Gather (cheap and parallel)
- **Date check first:** note today's date; a source dated after your training is fine if the page
  shows it, but write the date in the note.
- Split claims into 2-4 groups; give each to a **Sonnet/Haiku subagent** (his rule: save tokens).
  Each returns **ledger rows only** (format below), with short quotes under 15 words, never pages.
  **If you are the subagent** (no spawn tool), search yourself and skip this split.
- Reading pages: built-in browser `get_page_text`, or WebFetch; screenshots only when a visual
  must be judged. If a site blocks bots, use his logged-in Chrome (Claude in Chrome or
  agent-browser `--auto-connect`, if installed) - never solve CAPTCHAs.
- Source tiers and where Indian primary sources live: `references/sources.md`.
- **Counter-search every key claim:** "<claim> fact check / false / debunk", and the other
  side's best facts. One search for the strongest argument *against* the thesis.
- Viral number? Find **who said it first** (search the exact number in quotes) and check the
  denominator (28 lakh *of what*?).
- Viral clip or photo? **SIFT**: Stop, Investigate the source, Find better coverage, Trace to the
  original (earliest upload, original outlet, date, place).
- **Model memory is not evidence.** Every verified/partly row needs a URL opened in this run.
- **How you saw it matters:** write `[snippet]` in the note when you only saw a search snippet,
  `[summary]` when the fetch tool returned a summary. Snippet-only rows stay `unverified`.
- **Blocked page (403, login wall, PDF that won't open):** try the publisher's other copy, the
  Crossref/DOI page, archive.org, or a second outlet quoting it. Don't try to beat bot-blocks or
  CAPTCHAs; if nothing works, the row stays unverified with "next step: open in his browser".
- **Searched and found nothing** is a result: status `unverified`, Sources `none (searched: "<query>")`.
  Absence goes in "Do not claim", e.g. "no 30-second rule exists in the guide".
- Long topic? Write a checkpoint (`dossier.md` as it stands) after each round so work survives a
  context reset; resume from it.

## 2. Ledger (the core output)
One row per claim. Save to `C:\vedit\research\<slug>\dossier.md` (template: `templates/dossier.md`).

| ID | Claim | Type | Status | Tier | Sources | Safe wording | Note |
|---|---|---|---|---|---|---|---|

- **Status:** verified · partly · disputed · unverified · false.
- **Verified** needs a T1 source, or 2 independent T2 sources (not the same wire copy). For
  numbers and dates, this is enforced by the checker.
- **Safe wording:** how the line can be said on camera in Hinglish ("lagbhag 28 lakh", "report
  ke mutabik", "aarop hai... unhone inkaar kiya").
- **Note:** sample size + period, year, who disputes it, outlet's leaning, **scope** ("Facebook
  data, not Reels"; "written for challenge videos, not explainers"). An **unverified** row names
  the one step that would settle it ("open ECI report Vol I p.69").
- Don't use `|` inside cells (it breaks the table); use `/`.
- WARNs are fine when the single source is T1 (an official page, the repo itself, the paper).
- **Chain of verification** for the 3-5 claims the video stands on: write 2-3 questions that could
  overturn the verdict, answer each from a *different* source, then keep or downgrade the status.
- **Steelman pass** (political or contested topics): a separate subagent argues the strongest case
  against the thesis from the ledger; a second lists each side's best fact. Separate contexts,
  because one context anchors on its own view. Their result goes into "Both sides" below.
- Run: `python "<skill dir>/scripts/ledger_check.py" dossier.md` - fix every FAIL.

## 3. Find the story inside the facts (story mode; craft mode writes Rules instead)
From verified rows only, write:
1. **Story spine** - 5-7 beats in time order (what happened, to whom, what changed).
2. **Then-vs-now** - 1-2 number pairs that make the viewer ask "kyun?".
3. **The secret** - the most surprising *verified* fact, held for the ~75% reveal.
4. **Myth to kill** - a false/partly row that viewers believe (the "TV pe aapko bataya jayega" beat).
5. **Uncomfortable mirror** - the fact that points back at the viewer / both sides, not only a villain.
6. **Both sides** - each side's strongest fact, in one line each.

## 4. Visual sources (no downloads unless he says yes)
For each beat: a screenshot-ready URL (headline or report page, with the line to highlight), an
archive photo page (with license), or a Firefly/mood note when no real proof is needed. Real
clips/images for facts; Firefly only for mood. Headless Edge `--screenshot` works for news pages.

## 5. Hand-off
Deliver in this order, short:
1. **Verdict on his framing** (2-3 lines): what's right, what to correct, and how.
2. **Safe claims** (5-8 lines he can say as fact) and **Do-not-claim** list.
3. Story spine + then-vs-now + secret + myth + mirror + both sides.
4. Ledger summary (counts) with a link to the dossier file; visuals list.
Then offer to write it with `viral-script`, passing the dossier path.

## 6. Script check (after viral-script)
`python "<skill dir>/scripts/ledger_check.py" dossier.md --script lines.txt`
flags every number/year in the spoken lines that no verified/partly row backs, and any line that
repeats a false claim. Fix the script or add a sourced row; never loosen the ledger to pass.

## 7. After posting
If a viewer or he finds an error, add it to the dossier's **Correction log** (date, what was wrong,
the fix) and draft a pinned-comment correction. Never edit the old row away: mark it `false`.

## Credits
Techniques adapted (ideas, not text) from: jamditis/claude-skills-journalism (fact-check-workflow,
source-verification: evidence tiers, SIFT, correction log; MIT), Anjos2/recursive-research (tiered
sources, checkpoints; MIT), the Chain-of-Verification method, and the separate critic/defender
idea from critical-thinking skills.

## Rules
- Facts only with sources; unverified stays out of the script (or is said as "report kehti hai").
- Allegations stay "aarop" with the denial; no crime claimed as fact; no slurs.
- Quotes: earliest dated source wins; most viral Osho/Ambedkar/Gandhi quotes are fake.
- Talk to him in short Hinglish; don't do steps he didn't ask for.
