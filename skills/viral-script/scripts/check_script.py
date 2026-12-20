#!/usr/bin/env python3
"""check_script.py - lint a Hinglish spoken script against Sanyam's rules.

Usage:
  python check_script.py lines.txt [--target SECONDS] [--reveal WORD] [--wps 3.3] [--json]

Input: the spoken lines only, one line per breath. Text in [square brackets] (e.g. [CLIP: ...],
[2 SEC TIMER]) is treated as a stage direction: not counted as words, but [N SEC ...] adds N seconds.
Exit code 1 if any FAIL.
"""
import argparse
import json
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

BANNED = [  # (regex, why)
    (r"\bkehte\s+hai[n]?\b", "hedge word 'kehte hain' - state it with a source or cut it"),
    (r"\bsunte\s+hai[n]?\b", "hedge word 'sunte hain'"),
    (r"\bmaana\s+jaata\s+hai\b", "hedge 'maana jaata hai'"),
    (r"\b(bola|kaha)\s+jaata\s+hai\b", "hedge 'bola/kaha jaata hai'"),
    (r"\bcomments?\s+(mein|me|mai|section\s+mein)\b.{0,25}\b(likh|bata|bol)", "childish ask 'comment mein likho/batao'"),
    (r"\blike\b.{0,15}\bshare\b.{0,15}\bsubscribe\b", "generic CTA 'like share subscribe'"),
    (r"\bfollow\s+(karo|kar\s+lo|kijiye|karna)\b", "generic CTA 'follow karo'"),
    (r"\baaj\s+hum\s+baat\s+karenge\b", "lecture opener 'aaj hum baat karenge'"),
    (r"\btoh\s+doston\b|\bnamaskar\s+dosto", "lecture opener/outro 'toh doston'"),
    (r"\bkya\s+(aapko|tumhe|tumko)\s+pata\s+hai\b", "weak opener 'kya aapko pata hai'"),
    (r"\binteresting\s+baat\s+(yeh|ye)\s+hai\b", "filler 'interesting baat yeh hai'"),
    (r"\bgattha\b|\bgatha\b", "say 'gathda', never 'gattha'"),
    (r"\bstep\s+(one|two|three|1|2|3|ek|do|teen)\b", "no 'step one/two/three' - make each a mini-story"),
]
WARN_PATTERNS = [
    (r"\baur\s+phir\b", "'aur phir' joins beats - use 'lekin' (but) or 'toh' (so), or cut the filler"),
    # textbook / formal Hindi that Sanyam doesn't speak (language.md "Wording", 1 Dec 2026)
    (r"\bdo-?tihai\b|\bseemay?e[iy]?n\b|\bsabhay?e[iy]?n\b|\banusaar\b|\bdwara\b|\buprant\b|\btatha\b|"
     r"\barthat\b|\bevam\b|\bhetu\b|\babaadi\s+wal[ae]\s+formula\b|\bkanoon\s+mein\s+likh",
     "textbook Hindi - say it the way he'd say it to a friend (e.g. 'har teen mein se do vote', 'area')"),
    # his Roman spelling standard (language.md)
    (r"\bye\b|\bwo\b|\bnahin\b|\bzyaada\b|\bjyada\b|\bkyuki\b|\bkyon\b|\bmtlb\b|\bpahle\b|\bdimag\b",
     "spelling - use his standard: yeh, woh, nahi, zyada, kyunki, kyun, matlab, pehle, dimaag"),
    # cringe / TV-news / translated-slang openers (Hinglish guides)
    (r"\bhello\s+friends\b|\bnamaste\s+dosto\b|\bamazing\s+tips\b|\byou\s+won'?t\s+believe\b|"
     r"\baaj\s+hum\s+aapko\s+batane\b|\b(lit|dope)\b",
     "cringe/TV-news phrase - cut it, start at the tension"),
]
# a line with numbers but no verb usually reads like a headline/caption, not speech
VERBS = (r"\b(hai|hain|tha|thi|the|ho|hua|hui|hue|gaya|gayi|gaye|raha|rahi|rahe|hoga|hogi|honge|kiya|kiye|"
         r"kar|karo|karte|karta|karti|karna|mila|mili|mile|milta|milti|milega|bola|boli|bole|kaha|chahiye|"
         r"sakta|sakti|sakte|lagta|lagti|aaya|aayi|aaye|aata|aati|jao|jaata|jaati|samjho|suno|dekho|socho|"
         r"badla|badli|badlega|banega|banenge|banengi|bana|bani|bhejo|padh|pad|gira|giri|diya|di|liya|li|rakhi|rakha|poocha|poochha|pucha|poochta)\b|\b\w+(ega|egi|enge|engi|oge|ogi|unga|ungi)\b")
TUM = r"\b(tum|tumhe|tumhara|tumhari|tumhare|tumko|tune|tumne)\b"
AAP = r"\b(aap|aapka|aapki|aapke|aapko|aapne)\b"
REHOOK = r"\?|\b(lekin|par|but|magar|twist|catch|kyun|kyunki)\b"
DEFINITION_OPENERS = r"\b(ka|ki|ke)\s+matlab\s+(hai|hota|hoti)\b|\bmeaning\s+(hai|is)\b|\bdefinition\b"
TWIST_MARKERS = r"\b(twist|catch|lekin\s+asli|asli\s+twist|ab\s+suno|ab\s+yahan|par\s+asli|but\s+asli|sach\s+yeh|kahani\s+palat\w*|ulta\s+ho|palat\s+gay\w*)\b"
SHARE_MARKERS = r"\b(bhej|bhejo|bhejna|send\s+kar|forward\s+kar)\w*"
LOOP_ENDINGS = r"(\.\.\.|…|\bkyunki|\bkyuki|\bjab|\bagar|\btoh|\baur)\s*[\"']?\s*$"


def words_of(s):
    return re.findall(r"[\w'’₹%]+", s, flags=re.UNICODE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--target", type=float, help="target length in seconds")
    ap.add_argument("--reveal", help="the secret word/name; checks it first appears at ~65-85%%")
    ap.add_argument("--wps", type=float, default=3.3, help="speaking pace, words per second (default 3.3)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    raw = open(a.file, encoding="utf-8-sig").read()
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    extra_sec = 0.0
    spoken = []
    for ln in lines:
        for m in re.finditer(r"\[(\d+(?:\.\d+)?)\s*(sec|s|second)", ln, flags=re.I):
            extra_sec += float(m.group(1))
        clip = re.search(r"\[(clip|meme)[^\]]*\]", ln, flags=re.I)
        if clip and not re.search(r"\[(\d+(?:\.\d+)?)\s*(sec|s)", ln, flags=re.I):
            extra_sec += 3.0  # assume ~3 s per unlabelled clip/meme
        text = re.sub(r"\[[^\]]*\]", " ", ln).strip()
        if text:
            spoken.append(text)
    all_text = " ".join(spoken)
    wl = words_of(all_text)
    n = len(wl)
    secs = n / a.wps + extra_sec
    res = {"words": n, "lines": len(spoken), "est_seconds": round(secs, 1), "fail": [], "warn": [], "info": []}

    def fail(msg):
        res["fail"].append(msg)

    def warn(msg):
        res["warn"].append(msg)

    # length
    if a.target:
        lo, hi = a.target * 0.9, a.target * 1.1
        if not (lo <= secs <= hi):
            need = round(a.target * a.wps - extra_sec * a.wps)
            (fail if abs(secs - a.target) > a.target * 0.2 else warn)(
                f"length ~{secs:.0f}s vs target {a.target:.0f}s (aim ~{need} spoken words at {a.wps} w/s)")
    res["info"].append(f"{n} words, {len(spoken)} lines, ~{secs:.0f}s at {a.wps} w/s"
                       + (f" (+{extra_sec:.0f}s clips/pauses)" if extra_sec else ""))

    # banned / warn phrases
    for i, ln in enumerate(spoken, 1):
        low = ln.lower()
        for pat, why in BANNED:
            if re.search(pat, low):
                fail(f"line {i}: {why}  ->  \"{ln[:70]}\"")
        for pat, why in WARN_PATTERNS:
            m = re.search(pat, low)
            if m and not re.search(r"[\"“”]", ln):  # quotes may use other registers
                warn(f"line {i}: {why}  ->  \"{ln[:70]}\"")

    # wording: headline fragments, number pile-ups, register mixing (outside quotes)
    unq = [re.sub(r"[\"“][^\"”]*[\"”]", " ", s) for s in spoken]
    # lines are breaths; a sentence may run over several lines, so judge wording per sentence
    sents = [s.strip() for s in re.split(r"(?<=[.?!])\s+", " ".join(unq)) if s.strip()]
    for i, sn in enumerate(sents, 1):
        low = sn.lower()
        if "welcome to" in low:
            continue  # the fixed series intro line
        nums = re.findall(r"\d[\d,.]*%?", low)
        if nums and not re.search(VERBS, low) and i != len(sents):  # last one may be a loop half-sentence
            warn(f"numbers but no verb - sounds like a headline, say it as a sentence  ->  \"{sn[:70]}\"")
        if len(nums) > 2:
            warn(f"{len(nums)} numbers in one sentence - hard to follow by ear, cut or split  ->  \"{sn[:50]}\"")
    body = " ".join(unq).lower()
    if re.search(TUM, body) and re.search(AAP, body):
        warn("mixes 'tum' and 'aap' for the viewer - pick one (outside quotes)")
    # re-hook gaps: a long stretch with no question / but / twist loses people
    gap, worst, wpl = 0, 0, []
    for s in spoken:
        w = len(words_of(s))
        gap = 0 if re.search(REHOOK, s.lower()) else gap + w
        worst = max(worst, gap)
    if worst / a.wps > 25:
        warn(f"~{worst / a.wps:.0f}s stretch with no question/'lekin'/twist - add a re-hook every ~20-30 s")

    if spoken:
        first = spoken[0]
        fw = len(words_of(first))
        if fw > 12:
            warn(f"hook line has {fw} words - keep the first spoken line under 12")
        if first.rstrip().endswith("?") and fw <= 8:
            warn("hook is a short question - claim first, question second (can they answer it in 1 s?)")
        head = " ".join(spoken[:3]).lower()
        if re.search(DEFINITION_OPENERS, head):
            fail("definition in the opening lines - open with a story/stake, never a definition")

    # rhythm
    # rhythm + flow, per sentence (fluidity rule, 1 Dec 2026: Sanyam said "achhi fluidity nahi hai"
    # about a script of one-fact-per-line fragments; punches go at beats, the rest flows)
    lens = [len(words_of(s)) for s in sents if "welcome to" not in s.lower()]
    if lens:
        short = sum(1 for x in lens if x < 8) / len(lens)
        res["info"].append(f"short sentences (<8 words): {short:.0%}; longest sentence {max(lens)} words")
        if short < 0.20:
            warn(f"only {short:.0%} short sentences - add a short punch at the hook, twist, reveal and ending")
        if short > 0.40:
            warn(f"{short:.0%} of sentences are under 8 words - choppy; join facts into flowing sentences "
                 "with toh/lekin/kyunki/jab/isliye, keep short lines only for punches")
        runs, run = 0, 1
        for x, y in zip(lens, lens[1:]):
            run = run + 1 if (x >= 20 and y >= 20) else 1
            runs = max(runs, run)
        if runs >= 3:
            warn("3+ very long sentences in a row - break the rhythm with a short punch")
        chop, run = 0, 0
        for x in lens:
            run = run + 1 if x <= 5 else 0
            chop = max(chop, run)
        if chop >= 4:
            warn("4+ tiny sentences in a row - sounds like bullet points, join them into one spoken thought")

    # twist / reveal positions
    def pos_of(pattern):
        m = re.search(pattern, all_text, flags=re.I)
        if not m:
            return None
        return len(words_of(all_text[: m.start()])) / max(n, 1)

    tw = pos_of(TWIST_MARKERS)
    if tw is None:
        warn("no announced twist found ('ab twist suno', 'yahan ek catch hai'...) - aim ~70%; "
             "ignore if the twist happens inside an immersive story (no 4th-wall aside there)")
    else:
        res["info"].append(f"first twist marker at {tw:.0%}")
        if tw < 0.45:
            warn(f"twist marker appears early ({tw:.0%}) - the main twist belongs at ~70%")
    if a.reveal:
        rp = pos_of(re.escape(a.reveal))
        if rp is None:
            fail(f"reveal word '{a.reveal}' never appears")
        else:
            res["info"].append(f"reveal '{a.reveal}' first at {rp:.0%}")
            if rp < 0.60:
                fail(f"reveal '{a.reveal}' appears at {rp:.0%} - hold it to ~75%")
            elif rp > 0.90:
                warn(f"reveal at {rp:.0%} - very late, leave room for meaning + share line")

    # ending
    if spoken:
        if not re.search(SHARE_MARKERS, " ".join(spoken[-5:]).lower()):
            warn("no share line in the last lines - name a type of friend to send it to")
        if not re.search(LOOP_ENDINGS, spoken[-1].lower()):
            warn("last line doesn't look like a loop line (half-sentence into line 1) - optional but helps rewatches")
        if len(words_of(spoken[-1])) > 14:
            warn("last line is long - end short and sharp")
        tail = " ".join(spoken[-3:]).lower()
        if re.search(r"\b(subscribe|follow|like)\b", tail):
            warn("ending asks for like/follow/subscribe - use a specific task or a relatable line instead")

    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        for i in res["info"]:
            print(f"INFO  {i}")
        for w in res["warn"]:
            print(f"WARN  {w}")
        for f in res["fail"]:
            print(f"FAIL  {f}")
        print(f"\n{'PASS' if not res['fail'] else 'NEEDS FIXES'}: {len(res['fail'])} fail, {len(res['warn'])} warn")
    sys.exit(1 if res["fail"] else 0)


if __name__ == "__main__":
    main()
