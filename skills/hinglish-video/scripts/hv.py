#!/usr/bin/env python3
"""hv.py - Hinglish / Hindi / English video maker (short 9:16, long 16:9, square).

Pure Python + ffmpeg (libass for Devanagari captions). No Node needed.

Subcommands
  make <project.json>              full pipeline: tts -> captions -> render
  tts <project.json>               voiceover + word timings  -> build/timeline.json
  captions <project.json>          build/captions.ass + <output>.srt (+ chapters)
  render <project.json>            final mp4 (needs tts + captions first)
  transcribe <media> [--lang hi] [--model medium] [--out words.json] [--vad] [--device auto|cuda|cpu]
  retext <words.json> <fixed.txt> [--out ...]   corrected text, original timings
  burn <video> <words.json> [--format keep|short|long|square] [--style pop|clean] [--out out.mp4]
  voices                           list Hindi / Indian-English Edge voices
  assemble <edl.json>              cut best takes from recordings, join, punch-ins, captions, titles

See ../SKILL.md for the project.json format.
"""
import argparse
import asyncio
import base64
import json
import math
import os
import re
import shutil
import subprocess
import sys
import wave

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

FPS = 30
SR = 48000
FORMATS = {"short": (1080, 1920), "long": (1920, 1080), "square": (1080, 1080)}
DEFAULTS = {
    "format": "short",
    "engine": "edge",
    "voice": "hi-IN-MadhurNeural",
    "rate": "+0%",
    "pitch": "+0Hz",
    "caption_style": None,          # None -> pop for short/square, clean for long
    "caption_font": "Nirmala UI",
    "caption_color": "#FFFFFF",
    "highlight_color": "#FFD400",
    "title_color": "#FFFFFF",
    "music": None,
    "music_volume": 0.14,
    "gap": 0.25,
    "tail": 0.6,
    "dim": 0.35,
    "loudness": -14,
    "output": "output.mp4",
}


# ----------------------------------------------------------------- helpers
def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        tail = "\n".join(r.stderr.strip().splitlines()[-25:])
        die(f"command failed: {' '.join(map(str, cmd[:6]))} ...\n{tail}")
    return r


def need(tool):
    if not shutil.which(tool):
        die(f"'{tool}' not found on PATH. Install ffmpeg (includes ffprobe).")


def probe_duration(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(r.stdout.strip())


def load_project(path):
    path = os.path.abspath(path)
    try:
        with open(path, encoding="utf-8-sig") as f:
            p = json.load(f)
    except json.JSONDecodeError as e:
        die(f"{path} is not valid JSON ({e}). Remove any // comments and trailing commas.")
    cfg = dict(DEFAULTS)
    cfg.update(p)
    if cfg["format"] not in FORMATS:
        die(f"format must be one of {list(FORMATS)}")
    if not cfg.get("scenes"):
        die("project has no scenes")
    if cfg["caption_style"] is None:
        cfg["caption_style"] = "clean" if cfg["format"] == "long" else "pop"
    cfg["_dir"] = os.path.dirname(path)
    cfg["_build"] = os.path.join(cfg["_dir"], "build")
    os.makedirs(cfg["_build"], exist_ok=True)
    return cfg


def rel(cfg, p):
    return p if os.path.isabs(p) else os.path.join(cfg["_dir"], p)


def ass_color(hex_rgb, alpha=0):
    h = hex_rgb.lstrip("#")
    if len(h) != 6:
        die(f"bad color {hex_rgb}")
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def ff_color(hex_rgb):
    return "0x" + hex_rgb.lstrip("#")


def ass_time(t):
    t = max(0.0, t)
    cs = int(round(t * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def srt_time(t):
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def ass_escape(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")").replace("\n", " ")


def write_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


def read_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def proportional_words(text, start, end):
    """Spread words of `text` over [start, end] by character length."""
    words = text.split()
    if not words:
        return []
    weights = [len(w) + 2 for w in words]
    total = sum(weights)
    out, t = [], start
    for w, wt in zip(words, weights):
        d = (end - start) * wt / total
        out.append({"text": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


PUNCT = "!?,.।॥:;\"'…)]-—"


def restore_punct(text, words):
    """Edge word boundaries drop punctuation; copy it back from the script text."""
    cur = 0
    for w in words:
        k = text.find(w["text"], cur)
        if k < 0 or k - cur > 40:
            continue
        end = k + len(w["text"])
        while end < len(text) and text[end] in PUNCT:
            end += 1
        w["text"] = text[k:end]
        cur = end
    return words


def remap_caption(caption_text, spoken_words):
    """Use spoken word timings for a different caption text (e.g. Roman Hinglish)."""
    cap = caption_text.split()
    if not spoken_words:
        return []
    if len(cap) == len(spoken_words):
        return [{"text": c, "start": w["start"], "end": w["end"]} for c, w in zip(cap, spoken_words)]
    return proportional_words(caption_text, spoken_words[0]["start"], spoken_words[-1]["end"])


# ----------------------------------------------------------------- TTS
async def _edge_one(text, voice, rate, pitch, out_mp3):
    import edge_tts
    words = []
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    with open(out_mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                st = ch["offset"] / 1e7
                words.append({"text": ch["text"], "start": round(st, 3), "end": round(st + ch["duration"] / 1e7, 3)})
    return words


def tts_edge(text, voice, rate, pitch, out_mp3):
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        die("edge-tts not installed. Run: python -m pip install edge-tts")
    last = None
    for _ in range(3):
        try:
            return asyncio.run(_edge_one(text, voice, rate, pitch, out_mp3))
        except Exception as e:  # network hiccups
            last = e
    die(f"edge-tts failed for voice {voice}: {last}")


def _chunks(text, limit=1800):
    parts = re.split(r"(?<=[।.!?])\s+", text.strip())
    out, cur = [], ""
    for p in parts:
        if len(cur) + len(p) + 1 > limit and cur:
            out.append(cur)
            cur = p
        else:
            cur = (cur + " " + p).strip()
    if cur:
        out.append(cur)
    return out


def tts_sarvam(text, sv, out_wav):
    key = os.environ.get("SARVAM_API_KEY")
    if not key:
        die("engine 'sarvam' needs the SARVAM_API_KEY environment variable (get one at dashboard.sarvam.ai)")
    import requests
    model = sv.get("model", "bulbul:v3")
    lang = sv.get("language", "hi-IN")
    pieces = []
    for i, chunk in enumerate(_chunks(text)):
        body = {
            "text": chunk,
            "model": model,
            "speaker": sv.get("speaker", "shubh"),
            "pace": sv.get("pace", 1.0),
            "speech_sample_rate": 48000,
            "enable_preprocessing": True,
        }
        last_err = None
        for lang_field in ("target_language_code", "language_code"):
            b = dict(body)
            b[lang_field] = lang
            r = requests.post("https://api.sarvam.ai/text-to-speech", json=b,
                              headers={"api-subscription-key": key}, timeout=120)
            if r.ok:
                break
            last_err = f"{r.status_code} {r.text[:300]}"
        else:
            die(f"Sarvam TTS failed: {last_err}")
        audio = b"".join(base64.b64decode(a) for a in r.json()["audios"])
        piece = out_wav + f".part{i}.wav"
        with open(piece, "wb") as f:
            f.write(audio)
        pieces.append(piece)
    if len(pieces) == 1:
        os.replace(pieces[0], out_wav)
    else:
        lst = out_wav + ".txt"
        with open(lst, "w", encoding="utf-8") as f:
            for p in pieces:
                f.write(f"file '{os.path.basename(p)}'\n")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:a", "pcm_s16le", out_wav],
            cwd=os.path.dirname(out_wav))
        for p in pieces:
            os.remove(p)
        os.remove(lst)
    dur = probe_duration(out_wav)
    return proportional_words(text, 0.05, max(0.1, dur - 0.1))


def to_pcm(src, dst):
    run(["ffmpeg", "-y", "-i", src, "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", dst])


def cmd_tts(cfg):
    need("ffmpeg")
    b = cfg["_build"]
    timeline, voice_frames = [], bytearray()
    t0 = 0.0
    n = len(cfg["scenes"])
    for i, sc in enumerate(cfg["scenes"]):
        say = (sc.get("say") or "").strip()
        words, adur = [], 0.0
        if say:
            engine = sc.get("engine", cfg["engine"])
            if engine == "edge":
                raw = os.path.join(b, f"vo_{i:03d}.mp3")
                words = restore_punct(say, tts_edge(say, sc.get("voice", cfg["voice"]),
                                                    sc.get("rate", cfg["rate"]), sc.get("pitch", cfg["pitch"]), raw))
            elif engine == "sarvam":
                raw = os.path.join(b, f"vo_{i:03d}.src.wav")
                sv = dict(cfg.get("sarvam", {}))
                sv.update(sc.get("sarvam", {}))
                words = tts_sarvam(say, sv, raw)
            else:
                die(f"unknown engine {engine}")
            pcm = os.path.join(b, f"vo_{i:03d}.wav")
            to_pcm(raw, pcm)
            with wave.open(pcm) as w:
                data = w.readframes(w.getnframes())
            if engine == "edge" and words:
                # Edge pads ~1 s of silence after the last word; trim it for tighter pacing
                keep = int((words[-1]["end"] + 0.2) * SR)
                data = data[: keep * 2]
            adur = len(data) / 2 / SR
            if not words:
                words = proportional_words(say, 0.05, adur)
        else:
            data = b""
            adur = 0.0
        hold = float(sc.get("duration", 0) or 0)
        pad = cfg["gap"] + (cfg["tail"] if i == n - 1 else 0)
        dur = max(adur + pad, hold, 0.5)
        frames = math.ceil(dur * FPS)
        dur = frames / FPS
        need_samples = int(round(dur * SR))
        data = data[: need_samples * 2]
        voice_frames += data + b"\x00\x00" * (need_samples - len(data) // 2)
        cap_words = remap_caption(sc["caption"], words) if sc.get("caption") else words
        timeline.append({
            "index": i, "start": round(t0, 4), "duration": round(dur, 4), "frames": frames,
            "speech": round(adur, 3),
            "words": [{"text": w["text"], "start": round(t0 + w["start"], 3), "end": round(t0 + w["end"], 3)}
                      for w in cap_words],
        })
        print(f"  scene {i + 1}/{n}: {dur:5.2f}s  {say[:60]}")
        t0 += dur
    with wave.open(os.path.join(b, "voice.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(bytes(voice_frames))
    write_json(os.path.join(b, "timeline.json"), {"total": round(t0, 4), "scenes": timeline})
    print(f"voiceover: {t0:.1f}s total -> build/voice.wav, build/timeline.json")


# ----------------------------------------------------------------- captions
def chunk_words(words, max_words, max_chars):
    chunks, cur = [], []
    for w in words:
        cur_len = sum(len(x["text"]) + 1 for x in cur)
        if cur and (len(cur) >= max_words or cur_len + len(w["text"]) > max_chars):
            chunks.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[,।.!?;:]$", w["text"]):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def caption_layout(fmt, style):
    W, H = FORMATS[fmt] if fmt in FORMATS else fmt
    short_side = min(W, H)
    vertical = H > W
    if style == "pop":
        return dict(size=int(short_side * (0.085 if vertical else 0.068)), max_words=3 if vertical else 4,
                    max_chars=16 if vertical else 26, margin_v=int(H * (0.26 if vertical else 0.10)),
                    outline=max(4, short_side // 160))
    return dict(size=int(short_side * (0.060 if vertical else 0.050)), max_words=7 if vertical else 10,
                max_chars=26 if vertical else 46, margin_v=int(H * (0.18 if vertical else 0.07)),
                outline=max(3, short_side // 300))


def build_ass(W, H, words_by_scene, titles, cfg, style):
    lay = caption_layout((W, H), style)
    font = cfg.get("caption_font", DEFAULTS["caption_font"])
    white = ass_color(cfg.get("caption_color", DEFAULTS["caption_color"]))
    hl = ass_color(cfg.get("highlight_color", DEFAULTS["highlight_color"]))
    tcol = ass_color(cfg.get("title_color", DEFAULTS["title_color"]))
    black = "&H00000000"
    shadow = "&H96000000"
    title_size = int(min(W, H) * (0.095 if H > W else 0.075))
    side = int(W * 0.07)
    lines = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
        "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, "
        "MarginR, MarginV, Encoding",
        f"Style: Cap,{font},{lay['size']},{white},{hl},{black},{shadow},-1,0,0,0,100,100,0,0,1,{lay['outline']},"
        f"{max(2, lay['outline'] // 2)},2,{side},{side},{lay['margin_v']},1",
        f"Style: Title,{font},{title_size},{tcol},{hl},{black},{shadow},-1,0,0,0,100,100,0,0,1,"
        f"{max(4, title_size // 14)},3,8,{side},{side},{int(H * (0.12 if H > W else 0.10))},1",
        "", "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ]
    srt = []
    for t in titles:
        txt = "\\N".join(ass_escape(part) for part in t["text"].replace("\\N", "\n").split("\n"))
        lines.append(f"Dialogue: 1,{ass_time(t['start'])},{ass_time(t['end'])},Title,,0,0,0,,"
                     f"{{\\fad(200,150)\\fscx80\\fscy80\\t(0,180,\\fscx100\\fscy100)}}{txt}")
    for words in words_by_scene:
        if not words:
            continue
        cap_chunks = chunk_words(words, lay["max_words"], lay["max_chars"])
        for ci, ch in enumerate(cap_chunks):
            c_start = ch[0]["start"]
            last_end = ch[-1]["end"]
            if ci + 1 < len(cap_chunks):
                nxt = cap_chunks[ci + 1][0]["start"]
                # bridge short pauses so captions don't flicker off; clear the screen on long pauses
                c_end = nxt if nxt - last_end < 1.0 else min(nxt, last_end + 0.4)
            else:
                c_end = last_end + 0.4
            c_end = max(c_end, c_start + 0.3)
            srt.append((c_start, c_end, " ".join(w["text"] for w in ch)))
            if style == "pop":
                for wi, w in enumerate(ch):
                    s = c_start if wi == 0 else w["start"]
                    e = ch[wi + 1]["start"] if wi + 1 < len(ch) else c_end
                    if e <= s:
                        continue
                    parts = []
                    for wj, x in enumerate(ch):
                        t = ass_escape(x["text"])
                        parts.append(f"{{\\c{hl}}}{t}{{\\c{white}}}" if wj == wi else t)
                    pop = "{\\fscx88\\fscy88\\t(0,100,\\fscx100\\fscy100)}" if wi == 0 else ""
                    lines.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
            else:
                txt = ass_escape(" ".join(w["text"] for w in ch))
                lines.append(f"Dialogue: 0,{ass_time(c_start)},{ass_time(c_end)},Cap,,0,0,0,,{{\\fad(80,60)}}{txt}")
    return "\n".join(lines) + "\n", srt


def write_srt(path, entries):
    with open(path, "w", encoding="utf-8") as f:
        for k, (s, e, t) in enumerate(entries, 1):
            f.write(f"{k}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n\n")


def fmt_clock(t):
    t = int(t)
    h, rem = divmod(t, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def cmd_captions(cfg):
    b = cfg["_build"]
    tl_path = os.path.join(b, "timeline.json")
    if not os.path.exists(tl_path):
        die("run 'tts' first (build/timeline.json missing)")
    tl = read_json(tl_path)
    W, H = FORMATS[cfg["format"]]
    style = cfg["caption_style"]
    words = [s["words"] for s in tl["scenes"]] if style != "none" else []
    titles = []
    hold_default = cfg.get("title_seconds", 4.0 if cfg["format"] == "long" else None)
    for sc, t in zip(cfg["scenes"], tl["scenes"]):
        if sc.get("title"):
            end = t["start"] + t["duration"] - 0.05
            hold = sc.get("title_seconds", hold_default)
            if hold and sc.get("say"):
                end = min(end, t["start"] + float(hold))
            titles.append({"text": sc["title"], "start": t["start"] + 0.05, "end": end})
    ass, srt = build_ass(W, H, words, titles, cfg, style if style != "none" else "clean")
    with open(os.path.join(b, "captions.ass"), "w", encoding="utf-8-sig") as f:
        f.write(ass)
    if not srt:  # caption_style none: still export subtitles for upload
        _, srt = build_ass(W, H, [s["words"] for s in tl["scenes"]], [], cfg, "clean")
    base = os.path.splitext(rel(cfg, cfg["output"]))[0]
    write_srt(base + ".srt", srt)
    chapters = [(t["start"], sc["chapter"]) for sc, t in zip(cfg["scenes"], tl["scenes"]) if sc.get("chapter")]
    if chapters:
        chapters[0] = (0.0, chapters[0][1])  # YouTube needs the first chapter at 0:00
        with open(base + ".chapters.txt", "w", encoding="utf-8") as f:
            for s, name in chapters:
                f.write(f"{fmt_clock(s)} {name}\n")
        print(f"chapters -> {os.path.basename(base)}.chapters.txt")
    print(f"captions -> build/captions.ass, {os.path.basename(base)}.srt  (style: {style})")


# ----------------------------------------------------------------- render
def scene_segment(cfg, i, sc, t, W, H, out):
    v = sc.get("visual") or {"type": "gradient"}
    kind = v.get("type", "gradient")
    n, d = t["frames"], t["duration"]
    dim = float(v.get("dim", cfg["dim"]))
    enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
           "-frames:v", str(n), "-an", out]
    darken = f",drawbox=x=0:y=0:w=iw:h=ih:color=black@{dim}:t=fill" if dim > 0 else ""
    if kind in ("gradient", "color"):
        cols = v.get("colors") or [["#0f2027", "#2c5364"], ["#232526", "#414345"], ["#1a1a2e", "#e94560"],
                                   ["#141e30", "#243b55"], ["#3a1c71", "#d76d77"]][i % 5]
        if kind == "color" or len(cols) == 1:
            src = f"color=c={ff_color(v.get('color', cols[0]))}:s={W}x{H}:r={FPS}:d={d:.3f}"
        else:
            cs = ":".join(f"c{k}={ff_color(c)}" for k, c in enumerate(cols[:8]))
            src = (f"gradients=s={W}x{H}:r={FPS}:d={d:.3f}:nb_colors={len(cols[:8])}:{cs}"
                   f":x0=0:y0=0:x1={W}:y1={H}:speed={v.get('speed', 0.012)}:type={v.get('style', 'linear')}")
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", src, "-vf", "format=yuv420p"] + enc)
    elif kind == "image":
        path = rel(cfg, v["path"])
        if not os.path.exists(path):
            die(f"scene {i + 1}: image not found: {path}")
        zoom_to = float(v.get("zoom", 1.12))
        inc = (zoom_to - 1) / max(n, 1)
        cx = ["iw/2-(iw/zoom/2)", "0", "iw-iw/zoom"][i % 3] if v.get("pan", True) else "iw/2-(iw/zoom/2)"
        vf = (f"scale={W * 2}:{H * 2}:force_original_aspect_ratio=increase,crop={W * 2}:{H * 2},"
              f"zoompan=z='min(1+{inc:.6f}*on,{zoom_to})':x='{cx}':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS}"
              f"{darken},format=yuv420p")
        run(["ffmpeg", "-y", "-i", path, "-vf", vf] + enc)
    elif kind == "video":
        path = rel(cfg, v["path"])
        if not os.path.exists(path):
            die(f"scene {i + 1}: video not found: {path}")
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1"
              f"{darken},format=yuv420p")
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-ss", str(v.get("start", 0)), "-i", path, "-vf", vf] + enc)
    else:
        die(f"scene {i + 1}: unknown visual type '{kind}' (use gradient, color, image, video)")


def cmd_render(cfg):
    need("ffmpeg")
    b = cfg["_build"]
    tl_path = os.path.join(b, "timeline.json")
    if not os.path.exists(tl_path) or not os.path.exists(os.path.join(b, "captions.ass")):
        die("run 'tts' and 'captions' first (or use 'make')")
    tl = read_json(tl_path)
    if len(tl["scenes"]) != len(cfg["scenes"]):
        die("scene count changed since tts - run 'make' again")
    W, H = FORMATS[cfg["format"]]
    segs = []
    for i, (sc, t) in enumerate(zip(cfg["scenes"], tl["scenes"])):
        seg = os.path.join(b, f"seg_{i:03d}.mp4")
        scene_segment(cfg, i, sc, t, W, H, seg)
        segs.append(os.path.basename(seg))
        print(f"  visual {i + 1}/{len(cfg['scenes'])} done")
    with open(os.path.join(b, "segments.txt"), "w", encoding="utf-8") as f:
        for s in segs:
            f.write(f"file '{s}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "segments.txt", "-c", "copy", "bg.mp4"], cwd=b)

    out = os.path.abspath(rel(cfg, cfg["output"]))
    inputs = ["-i", "bg.mp4", "-i", "voice.wav"]
    music = cfg.get("music")
    loud = f"loudnorm=I={cfg['loudness']}:TP=-1.5:LRA=11"
    if music:
        mpath = os.path.abspath(rel(cfg, music))
        if not os.path.exists(mpath):
            die(f"music not found: {mpath}")
        inputs += ["-stream_loop", "-1", "-i", mpath]
        afilt = (f"[1:a]aformat=channel_layouts=stereo,asplit=2[vo][sc];"
                 f"[2:a]aformat=channel_layouts=stereo,volume={cfg['music_volume']}[mu];"
                 f"[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[duck];"
                 f"[vo][duck]amix=inputs=2:duration=first:normalize=0,{loud}[a]")
    else:
        afilt = f"[1:a]aformat=channel_layouts=stereo,{loud}[a]"
    fc = f"[0:v]subtitles=captions.ass[v];{afilt}"
    run(["ffmpeg", "-y"] + inputs + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{tl['total']:.3f}",
         "-movflags", "+faststart", out], cwd=b)
    print(f"DONE -> {out}  ({tl['total']:.1f}s, {W}x{H})")


# ----------------------------------------------------------------- footage mode
def add_cuda_dlls():
    """Let CTranslate2 find CUDA DLLs from pip wheels (nvidia-cublas-cu12, nvidia-cudnn-cu12) on Windows."""
    if os.name != "nt":
        return
    import site
    roots = site.getsitepackages() + [site.getusersitepackages()]
    for root in roots:
        base = os.path.join(root, "nvidia")
        if not os.path.isdir(base):
            continue
        for sub in ("cublas", "cudnn", "cuda_runtime", "cuda_nvrtc"):
            d = os.path.join(base, sub, "bin")
            if os.path.isdir(d):
                os.add_dll_directory(d)
                os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


def cmd_transcribe(media, lang, model, out, prompt, vad=False, device="auto"):
    add_cuda_dlls()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        die("faster-whisper not installed. Run: python -m pip install faster-whisper")
    lang = None if lang == "auto" else lang
    if prompt is None and lang == "hi":
        prompt = "यह एक Hinglish वीडियो है, जिसमें Hindi और English words mix होते हैं, जैसे video, content, tips."
    need("ffmpeg")
    import numpy as np
    # decode with ffmpeg ourselves (avoids PyAV version problems inside faster-whisper)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", media, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True)
    if raw.returncode != 0:
        die(f"could not decode audio from {media}: {raw.stderr.decode(errors='replace')[-300:]}")
    audio = np.frombuffer(raw.stdout, dtype=np.float32)
    print(f"loading whisper '{model}' (first run downloads the model)...")

    def go(device):
        m = WhisperModel(model, device=device, compute_type="int8" if device == "cpu" else "int8_float16")
        segs, info = m.transcribe(audio, language=lang, word_timestamps=True, vad_filter=vad,
                                  initial_prompt=prompt, beam_size=5)
        words, text = [], []
        for s in segs:
            line = [w for w in (s.words or []) if w.word.strip()]
            if not line:
                continue
            seg_id = len(text)
            text.append(s.text.strip())
            for w in line:
                words.append({"text": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3),
                              "seg": seg_id})
        return words, text, info

    import time
    t_start = time.time()
    if device == "auto":
        try:
            import ctranslate2
            device = "cuda" if ctranslate2.get_cuda_device_count() > 0 else "cpu"
        except Exception:
            device = "cpu"
    try:
        words, text, info = go(device)
        used = device
    except Exception as e:  # e.g. GPU present but CUDA/cuDNN libraries missing
        if device == "cpu":
            raise
        print(f"GPU transcription failed ({str(e)[:160]}); retrying on CPU...")
        words, text, info = go("cpu")
        used = "cpu"
    print(f"transcribed on {used} in {time.time() - t_start:.0f}s")
    out = out or os.path.splitext(media)[0] + ".words.json"
    write_json(out, words)
    with open(os.path.splitext(out)[0] + ".txt", "w", encoding="utf-8") as f:
        f.write("\n".join(text))
    end = words[-1]["end"] if words else 0
    print(f"language={info.language} ({info.language_probability:.2f}); {len(text)} lines, {len(words)} words, "
          f"speech until {end:.1f}s of {len(audio) / 16000:.1f}s -> {out}")
    print(f"transcript (one line per segment) -> {os.path.splitext(out)[0]}.txt")


def cmd_retext(words_json, fixed_txt, out):
    """Replace transcript text with corrected lines while keeping Whisper's timings."""
    words = read_json(words_json)
    with open(fixed_txt, encoding="utf-8-sig") as f:
        lines = [ln.strip() for ln in f.read().splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    segs = {}
    for w in words:
        segs.setdefault(w.get("seg", 0), []).append(w)
    ids = sorted(segs)
    if len(lines) != len(ids):
        die(f"{fixed_txt} has {len(lines)} lines but the transcript has {len(ids)} segments - keep one line per "
            f"segment (an empty line deletes that segment's captions)")
    new = []
    for sid, line in zip(ids, lines):
        for w in remap_caption(line, segs[sid]) if line else []:
            w["seg"] = sid
            new.append(w)
    out = out or words_json
    write_json(out, new)
    print(f"{len(new)} words re-timed -> {out}")


def cmd_burn(video, words_json, fmt, style, out, cfg_over):
    need("ffmpeg")
    words = read_json(words_json)
    video = os.path.abspath(video)
    out = os.path.abspath(out or os.path.splitext(video)[0] + ".captioned.mp4")
    work = os.path.dirname(out)
    vf_pre = ""
    if fmt == "keep":
        r = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                 "-of", "csv=p=0", video])
        W, H = map(int, r.stdout.strip().split(",")[:2])
    else:
        W, H = FORMATS[fmt]
        vf_pre = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,"
    cfg = dict(DEFAULTS)
    cfg.update(cfg_over)
    style = style or ("clean" if W > H else "pop")
    ass, srt = build_ass(W, H, [words], [], cfg, style)
    ass_name = os.path.splitext(os.path.basename(out))[0] + ".ass"
    with open(os.path.join(work, ass_name), "w", encoding="utf-8-sig") as f:
        f.write(ass)
    write_srt(os.path.splitext(out)[0] + ".srt", srt)
    run(["ffmpeg", "-y", "-i", video, "-vf", f"{vf_pre}subtitles='{ass_name}'", "-c:v", "libx264",
         "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", out], cwd=work)
    print(f"DONE -> {out}")


def cmd_assemble(edl_path):
    """Cut chosen takes from source clips, join them, add punch-ins, captions and titles."""
    need("ffmpeg")
    edl_path = os.path.abspath(edl_path)
    base = os.path.dirname(edl_path)
    edl = read_json(edl_path)
    fmt = edl.get("format", "short")
    W, H = FORMATS[fmt]
    cfg = dict(DEFAULTS)
    cfg.update({k: v for k, v in edl.items() if k in DEFAULTS})
    style = edl.get("caption_style") or ("clean" if fmt == "long" else "pop")
    punch = float(edl.get("punch_in", 1.0))
    work = os.path.join(base, "build_assemble")
    os.makedirs(work, exist_ok=True)

    def p(x):
        return x if os.path.isabs(x) else os.path.join(base, x)

    word_cache, words_by_seg, titles, names = {}, [], [], []
    t = 0.0
    for i, s in enumerate(edl["segments"]):
        src = p(s["src"])
        if not os.path.exists(src):
            die(f"segment {i + 1}: source not found: {src}")
        st, en = float(s["start"]), float(s["end"])
        frames = max(1, round((en - st) * FPS))
        dur = frames / FPS
        z = float(s.get("zoom", punch if i % 2 else 1.0))
        sw, sh = int(round(W * z / 2) * 2), int(round(H * z / 2) * 2)
        vf = (f"scale={sw}:{sh}:force_original_aspect_ratio=increase,"
              f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.4,setsar=1,fps={FPS},format=yuv420p")
        af = f"aresample={SR},afade=t=in:d=0.02,afade=t=out:st={max(0, dur - 0.04):.3f}:d=0.04"
        name = f"seg_{i:03d}.mp4"
        run(["ffmpeg", "-y", "-ss", f"{st:.3f}", "-i", src, "-t", f"{dur:.3f}", "-vf", vf, "-af", af,
             "-ac", "2", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-r", str(FPS),
             "-frames:v", str(frames), "-c:a", "aac", "-b:a", "192k", name], cwd=work)
        names.append(name)
        # captions: Whisper word timings from the take, re-texted with the script line
        seg_words = []
        if s.get("words"):
            wp = p(s["words"])
            if wp not in word_cache:
                word_cache[wp] = read_json(wp)
            seg_words = [{"text": w["text"], "start": round(t + w["start"] - st, 3), "end": round(t + w["end"] - st, 3)}
                         for w in word_cache[wp] if w["start"] >= st - 0.05 and w["end"] <= en + 0.15]
        text = s.get("text")
        if text:
            seg_words = remap_caption(text, seg_words) if seg_words else proportional_words(text, t + 0.05, t + dur - 0.1)
        words_by_seg.append(seg_words)
        if s.get("title"):
            hold = s.get("title_seconds")
            titles.append({"text": s["title"], "start": t + 0.03,
                           "end": t + (min(float(hold), dur) if hold else dur) - 0.03})
        print(f"  cut {i + 1}/{len(edl['segments'])}: {os.path.basename(src)} {st:.2f}-{en:.2f} ({dur:.2f}s)")
        t += dur
    with open(os.path.join(work, "segments.txt"), "w", encoding="utf-8") as f:
        for n in names:
            f.write(f"file '{n}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "segments.txt", "-c", "copy", "joined.mp4"], cwd=work)
    ass, srt = build_ass(W, H, words_by_seg, titles, cfg, style if style != "none" else "clean")
    if style == "none":
        ass, _ = build_ass(W, H, [], titles, cfg, "clean")
    with open(os.path.join(work, "captions.ass"), "w", encoding="utf-8-sig") as f:
        f.write(ass)
    out = os.path.abspath(p(edl.get("output", "assembled.mp4")))
    write_srt(os.path.splitext(out)[0] + ".srt", srt)
    run(["ffmpeg", "-y", "-i", "joined.mp4", "-vf", "subtitles=captions.ass",
         "-af", f"loudnorm=I={cfg['loudness']}:TP=-1.5:LRA=11", "-c:v", "libx264", "-preset", "medium",
         "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", out], cwd=work)
    print(f"DONE -> {out}  ({t:.1f}s, {W}x{H}, {len(names)} cuts)")


def cmd_voices():
    import edge_tts
    vs = asyncio.run(edge_tts.list_voices())
    for v in vs:
        if v["Locale"] in ("hi-IN", "en-IN") or "Multilingual" in v["ShortName"]:
            print(f"{v['ShortName']:40s} {v['Gender']:7s} {v['Locale']}")


# ----------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for c in ("make", "tts", "captions", "render"):
        sub.add_parser(c).add_argument("project")
    t = sub.add_parser("transcribe")
    t.add_argument("media")
    t.add_argument("--lang", default="hi", help="hi (default), en, or auto")
    t.add_argument("--model", default="medium", help="tiny|base|small|medium (default)|large-v3")
    t.add_argument("--out")
    t.add_argument("--prompt", default=None)
    t.add_argument("--vad", action="store_true",
                   help="skip silent parts (faster on long recordings with gaps, but can drop short lines)")
    t.add_argument("--device", default="auto", choices=["auto", "cuda", "cpu"])
    rt = sub.add_parser("retext")
    rt.add_argument("words")
    rt.add_argument("fixed_txt")
    rt.add_argument("--out")
    bu = sub.add_parser("burn")
    bu.add_argument("video")
    bu.add_argument("words")
    bu.add_argument("--format", default="keep", choices=["keep"] + list(FORMATS))
    bu.add_argument("--style", choices=["pop", "clean"])
    bu.add_argument("--font")
    bu.add_argument("--highlight")
    bu.add_argument("--out")
    sub.add_parser("voices")
    sub.add_parser("assemble").add_argument("edl")
    a = ap.parse_args()

    if a.cmd in ("make", "tts", "captions", "render"):
        cfg = load_project(a.project)
        if a.cmd in ("make", "tts"):
            print("[1/3] voiceover")
            cmd_tts(cfg)
        if a.cmd in ("make", "captions"):
            print("[2/3] captions")
            cmd_captions(cfg)
        if a.cmd in ("make", "render"):
            print("[3/3] render")
            cmd_render(cfg)
    elif a.cmd == "transcribe":
        cmd_transcribe(a.media, a.lang, a.model, a.out, a.prompt, vad=a.vad, device=a.device)
    elif a.cmd == "retext":
        cmd_retext(a.words, a.fixed_txt, a.out)
    elif a.cmd == "burn":
        over = {}
        if a.font:
            over["caption_font"] = a.font
        if a.highlight:
            over["highlight_color"] = a.highlight
        cmd_burn(a.video, a.words, a.format, a.style, a.out, over)
    elif a.cmd == "voices":
        cmd_voices()
    elif a.cmd == "assemble":
        cmd_assemble(a.edl)


if __name__ == "__main__":
    main()
