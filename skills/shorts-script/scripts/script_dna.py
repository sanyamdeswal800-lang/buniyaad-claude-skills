#!/usr/bin/env python3
"""Script DNA: pull a YouTube video's captions (no video download) and measure how it is written.

Usage:
  python script_dna.py VIDEO_ID [VIDEO_ID ...] --out DIR [--hook 15]
  python script_dna.py --text lines.txt --dur 60          # measure your own script

Per video it saves DIR/<id>.txt (timed captions) and prints:
  length, words/sec, hook text (first --hook seconds), question rate, "aap/tum/you" rate,
  numbers per minute, contrast words (lekin/but/par) per minute, Latin vs Devanagari share,
  and for long videos the words-per-minute curve (pace changes) by minute.
Needs: pip install youtube-transcript-api  (works from a home IP; raises RequestBlocked if not).
"""
import argparse
import json
import os
import re
import sys

LATIN = re.compile(r"[A-Za-z]+")
DEVA = re.compile(r"[ऀ-ॿ]+")
QWORDS = re.compile(r"\?|\b(kya|kyun|kyu|kaise|kaun|kab|kahan|kitna|kitne|why|how|what|who)\b|"
                    r"(क्या|क्यों|कैसे|कौन|कब|कहाँ|कितन)", re.I)
YOU = re.compile(r"\b(aap|aapko|aapke|aapki|tum|tumhe|tumhara|you|your)\b|(आप|आपको|आपके|आपकी|तुम|तुम्हें)", re.I)
CONTRAST = re.compile(r"\b(lekin|par|magar|but|however|phir bhi)\b|(लेकिन|पर |मगर|बट )", re.I)
NUM = re.compile(r"\d[\d,.]*\s?(%|crore|lakh|million|billion|करोड़|लाख)?", re.I)


def fetch(vid):
    from youtube_transcript_api import YouTubeTranscriptApi
    api = YouTubeTranscriptApi()
    tl = api.list(vid)
    for langs in (["hi"], ["en-IN", "en"], None):
        try:
            t = tl.find_transcript(langs) if langs else next(iter(tl))
            fx = t.fetch()
            return t.language_code, t.is_generated, [(s.start, s.duration, s.text) for s in fx.snippets]
        except Exception:
            continue
    raise RuntimeError("no transcript")


def heatmap(vid):
    """YouTube 'most replayed' curve via yt-dlp metadata (no video download). [] if unavailable."""
    import subprocess
    try:
        r = subprocess.run([sys.executable, "-m", "yt_dlp", "--skip-download", "-j",
                            f"https://www.youtube.com/watch?v={vid}"],
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        return json.loads(r.stdout).get("heatmap") or []
    except Exception:
        return []


def text_at(snips, t0, t1):
    return " ".join(s[2] for s in snips if t0 - 2 <= s[0] < t1).replace("\n", " ")


def measure(snips, hook_s=15):
    text = " ".join(s[2] for s in snips).replace("\n", " ")
    words = text.split()
    dur = max((s[0] + s[1]) for s in snips) if snips else 0.0
    mins = max(dur / 60, 1e-6)
    latin = sum(len(LATIN.findall(w)) > 0 for w in words)
    deva = sum(len(DEVA.findall(w)) > 0 for w in words)
    hook = " ".join(s[2] for s in snips if s[0] < hook_s).replace("\n", " ")
    curve = []
    if dur > 180:
        for m in range(int(dur // 60) + 1):
            w = sum(len(s[2].split()) for s in snips if m * 60 <= s[0] < (m + 1) * 60)
            curve.append(w)
    return {
        "dur_s": round(dur, 1),
        "words": len(words),
        "wps": round(len(words) / dur, 2) if dur else 0,
        "hook": hook,
        "questions_per_min": round(len(QWORDS.findall(text)) / mins, 1),
        "you_per_min": round(len(YOU.findall(text)) / mins, 1),
        "numbers_per_min": round(len(NUM.findall(text)) / mins, 1),
        "contrast_per_min": round(len(CONTRAST.findall(text)) / mins, 1),
        "latin_share": round(latin / max(latin + deva, 1), 2),
        "wpm_curve": curve,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--out", default=".")
    ap.add_argument("--hook", type=float, default=15)
    ap.add_argument("--heat", action="store_true", help="also read YouTube's most-replayed heatmap via yt-dlp")
    ap.add_argument("--text", help="measure a local script instead (one line per breath)")
    ap.add_argument("--dur", type=float, help="target seconds for --text")
    a = ap.parse_args()

    if a.text:
        raw = open(a.text, encoding="utf-8-sig").read().splitlines()
        lines = [re.sub(r"\[[^\]]*\]", "", l).strip() for l in raw]  # drop [CLIP: ...] markers
        lines = [l for l in lines if l]
        dur = a.dur or len(" ".join(lines).split()) / 3.3
        step = dur / max(len(lines), 1)
        snips = [(i * step, step, l) for i, l in enumerate(lines)]
        print(json.dumps(measure(snips, a.hook), ensure_ascii=False, indent=1))
        return 0

    os.makedirs(a.out, exist_ok=True)
    results = {}
    for vid in a.ids:
        try:
            lang, gen, snips = fetch(vid)
        except Exception as e:
            print(f"{vid}: FAILED {type(e).__name__}: {str(e)[:120]}")
            continue
        with open(os.path.join(a.out, f"{vid}.txt"), "w", encoding="utf-8") as f:
            for s in snips:
                f.write(f"{s[0]:7.1f}  {s[2]}\n")
        m = measure(snips, a.hook)
        m.update(lang=lang, auto=gen)
        results[vid] = m
        print(f"\n== {vid} [{lang}{' auto' if gen else ''}] {m['dur_s']}s, {m['words']} words, {m['wps']} w/s, "
              f"Q/min {m['questions_per_min']}, you/min {m['you_per_min']}, num/min {m['numbers_per_min']}, "
              f"contrast/min {m['contrast_per_min']}, latin {m['latin_share']}")
        print("   HOOK:", m["hook"][:400])
        if m["wpm_curve"]:
            print("   WPM by minute:", m["wpm_curve"])
        if a.heat:
            hm = heatmap(vid)
            m["heatmap"] = hm
            if hm:
                body = [h for h in hm if h["start_time"] > 30]  # skip the intro, it is always high
                for h in sorted(body, key=lambda h: -h["value"])[:3]:
                    print(f"   REPLAY PEAK {h['start_time']:.0f}-{h['end_time']:.0f}s ({h['value']:.2f}):",
                          text_at(snips, h["start_time"], h["end_time"])[:220])
                low = min(body, key=lambda h: h["value"]) if body else None
                if low:
                    print(f"   LOWEST {low['start_time']:.0f}-{low['end_time']:.0f}s ({low['value']:.2f}):",
                          text_at(snips, low["start_time"], low["end_time"])[:160])
            else:
                print("   (no heatmap: too few views, or blocked)")
    with open(os.path.join(a.out, "dna.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
