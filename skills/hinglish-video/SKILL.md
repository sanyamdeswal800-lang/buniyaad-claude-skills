---
name: hinglish-video
description: Make short (Reels/Shorts/TikTok, 9:16) and long (YouTube, 16:9) videos in Hinglish, Hindi or English - writes the script, generates the voiceover (free Microsoft Edge Hindi/Indian-English voices or Sarvam Bulbul), adds word-highlighted Devanagari/Latin captions, titles, backgrounds, music ducking, SRT subtitles and YouTube chapters, and renders an MP4 with ffmpeg. Also captions the user's own footage (Whisper Hindi transcription -> corrected Hinglish captions burned in, optional 16:9 -> 9:16 crop). Use whenever the user wants a Hindi, Hinglish or Indian-English video, reel, short, YouTube video, voiceover, or Hindi/Hinglish captions/subtitles - even if they don't say "Hinglish".
---

# Hinglish Video

One tool does everything: `scripts/hv.py` (Python 3.10+, ffmpeg with libass; no Node).
Run it as `python "<skill dir>/scripts/hv.py" <command> ...` and set `PYTHONIOENCODING=utf-8`
first on Windows (PowerShell: `$env:PYTHONIOENCODING="utf-8"`).

Dependencies: `ffmpeg`/`ffprobe` on PATH, `python -m pip install edge-tts` (voiceover),
`faster-whisper` (only for own-footage captions). Check them first and install missing Python
packages; ask before installing anything else.

## Pick the mode

| User has... | Mode |
|---|---|
| Their own recorded video (talking head, vlog, screen recording) | **B. Caption own footage** (`transcribe` -> `retext` -> `burn`) |
| A topic / idea / script, no footage, and wants a voiceover video | **A. Script -> video** (`make`) |

**Sanyam's channel:** he shoots himself and uses only real clips and memes, so mode B is the normal
path; mode A is for drafts, animatics, or when he asks for a voiceover video. Scripts for his
channel come from the `viral-script` skill (his rules), never from generic templates. Captions
default to Roman Hinglish, matching how he writes (Devanagari only if he asks).

Ask only what you can't infer: short or long, language mix (Hinglish default), voice gender,
and any images/clips/music they want used. Otherwise pick sensible defaults and go.

## A. Script -> video

1. **Get the script** - for Sanyam's channel from the `viral-script` skill; otherwise write it
   following `references/script-style.md` (read it). Key rules:
   - In `say`, Hinglish = Hindi words in **Devanagari**, English words in **Latin script**
     (`आज हम बात करेंगे AI tools के बारे में`). Never romanize Hindi in `say` - TTS mispronounces it.
     Put the Roman version in `caption` when captions should match a Roman script.
   - Short: hook (visual first) in the first 3 seconds; long: cold-open mystery, chapters.
   - One scene = one beat. Use `title` for the on-screen text (frame 1: 6 words or fewer).
   Show the script to the user for a quick OK before rendering long videos.
2. **Create a project folder** with `project.json` (format below) and an `assets/` folder for
   any images, clips or music. Paths in project.json are relative to that folder.
3. **Render**: `python hv.py make path/to/project.json`
   (or step by step: `tts`, then `captions`, then `render`; re-run `captions` + `render` only
   when you changed titles/styles/visuals but not the spoken text).
4. **Check the result**: extract a few frames
   (`ffmpeg -i out.mp4 -vf "select='eq(n\,30)+eq(n\,300)',scale=360:-1,tile=2x1" -frames:v 1 -fps_mode vfr check.png`)
   and look at them: captions readable, Devanagari shaped correctly, titles not covering faces.
5. **Deliver**: the MP4, the `.srt` (upload as YouTube subtitles), the `.chapters.txt`
   (paste into the YouTube description), plus a Hinglish title, description and 5-15 hashtags.

Rendering speed: about 1-1.5 s of compute per second of video on a normal laptop.

### project.json

(The `//` comments below are explanations only - real JSON must not contain them. A clean,
working example is in `assets/example-project.json`.)

```jsonc
{
  "format": "short",                 // short 1080x1920 | long 1920x1080 | square 1080x1080
  "engine": "edge",                  // edge (free, no key) | sarvam (needs SARVAM_API_KEY)
  "voice": "hi-IN-MadhurNeural",     // see references/voices.md
  "rate": "+8%",                     // edge speaking speed; shorts sound better at +5..+12%
  "caption_style": "pop",            // pop (2-3 words, active word highlighted) | clean (subtitle lines) | none
  "caption_font": "Nirmala UI",      // must cover Devanagari + Latin
  "highlight_color": "#FFD400",
  "music": "assets/music.mp3",       // optional, looped and auto-ducked under the voice
  "music_volume": 0.14,
  "output": "my-video.mp4",
  "scenes": [
    {
      "say": "रुको! अगर आप रोज़ घंटों waste करते हो, तो ये video आपके लिए है।",
      "title": "3 AI Tools\nजो Time बचाएँ",
      "visual": {"type": "gradient", "colors": ["#1a1a2e", "#e94560"]}
    },
    {
      "say": "Number one: ChatGPT से emails लिखवाओ।",
      "caption": "Number one: ChatGPT se emails likhwao.",   // optional Roman-script caption
      "voice": "hi-IN-SwaraNeural",                           // optional per-scene voice
      "chapter": "Emails",                                    // long videos: YouTube chapter
      "visual": {"type": "image", "path": "assets/email.png", "zoom": 1.12}
    },
    {"say": "", "duration": 2.5, "title": "Part 2", "visual": {"type": "color", "color": "#111111"}},
    {"say": "...", "visual": {"type": "video", "path": "assets/broll.mp4", "start": 3, "dim": 0.2}}
  ]
}
```

Other optional keys: `pitch` ("+0Hz"), `gap` (pause between scenes, 0.25 s), `tail` (0.6 s),
`dim` (default darkening of image/video backgrounds, 0.35), `title_seconds` (how long titles stay;
whole scene for short, 4 s for long), `caption_color`, `title_color`, `loudness` (-14 LUFS),
`sarvam` ({"model": "bulbul:v3", "speaker": "shubh", "language": "hi-IN", "pace": 1.0}).
Per scene you can override `voice`, `engine`, `rate`, `pitch`, `sarvam`, `title_seconds`.
Visual types: `gradient` (animated, `colors` 2-8, `style` linear|radial|circular|spiral),
`color`, `image` (slow Ken Burns zoom/pan), `video` (looped/trimmed, muted). Visuals are
cover-cropped to the frame, so any aspect ratio works.

Notes:
- `caption` lets captions differ from the spoken text (e.g. Roman Hinglish for a young audience,
  or shorter wording). Same word count = exact per-word timing; otherwise timing is spread
  proportionally.
- Edge voices give exact word timings. Sarvam doesn't, so its captions are timed proportionally
  (fine for `clean`, slightly looser for `pop`).
- Edge sends the script text to Microsoft's online TTS service; Sarvam sends it to Sarvam.
  Mention this if the content is confidential.

## B. Caption the user's own footage

1. `python hv.py transcribe video.mp4 --out work/words.json`
   - Defaults: Hindi, Whisper `medium` (best Hinglish quality), NVIDIA GPU if available
     (CUDA 12 DLLs are picked up automatically from the `nvidia-cublas-cu12` / `nvidia-cudnn-cu12`
     pip packages), otherwise CPU. Rough speed for 30 s of audio: medium ~30-40 s on a GTX 1650,
     ~100 s on CPU; `--model small` ~5 s on GPU (less accurate Hindi spelling).
   - `--lang en` for English-only, `--device cpu|cuda` to force a device.
   - `--vad` skips silent stretches (faster for long recordings with gaps) but can drop short
     lines, especially English sentences inside Hindi audio - leave it off unless speed matters,
     and if you use it, compare the transcript against the video length.
   - Writes `words.json` (word timings) and `words.txt` (one line per segment).
2. **Proofread `words.txt` yourself** and write a corrected copy (`fixed.txt`), keeping exactly one
   line per segment: fix misheard words, put English words back in Latin script
   (`इमेल्स` -> `emails`, `चैट जी पीटी` -> `ChatGPT`), fix Hindi spelling/nuqta
   (`जुरत` -> `ज़रूरत`), add punctuation (। ! ? ,) - punctuation also controls caption line breaks.
   An empty line removes that segment's captions. Show the user the corrected transcript if
   names/brands are uncertain.
3. `python hv.py retext work/words.json work/fixed.txt --out work/words.fixed.json`
4. `python hv.py burn video.mp4 work/words.fixed.json --format short --out out.mp4`
   - `--format keep` (default, same size as source) | `short` (center-crop to 9:16) | `long` | `square`
   - `--style pop|clean` (default pop for vertical, clean for horizontal), `--font`, `--highlight "#00E5FF"`
   - Also writes `out.srt`.

## C. Edit recorded takes into a cut ("edit kar de")

When the user records lines of a script (several clips, retakes, mistakes):
1. `transcribe` every clip (one words.json each). Then read each `.txt` and match segments to
   the script lines. Where a line was recorded more than once, keep the best take: complete,
   no stumble, no restart, clear energy - usually the last full take. Drop false starts, filler
   and off-script chatter. Trim each cut to ~0.05 s before the first word and ~0.12 s after the
   last word (use the word timings), so pauses between lines disappear.
2. Write `edl.json` (paths relative to it):
   ```json
   {"output": "cut.mp4", "format": "short", "caption_style": "pop", "punch_in": 1.12,
    "segments": [
      {"src": "C:/path/VID_1.mp4", "start": 12.30, "end": 15.62,
       "words": "takes/VID_1.words.json", "text": "Exact script line in Roman Hinglish",
       "title": "PATAKHE YA PARALI?\nDONO GALAT", "title_seconds": 3}
    ]}
   ```
   `text` = what he actually said, in his script's spelling (captions use Whisper's timing with
   this text). `punch_in` zooms every second cut (a fake camera change); set `"zoom"` per
   segment to override. `title` = on-screen text from the edit plan for that cut.
3. `python hv.py assemble edl.json` -> 1080x1920 MP4 + SRT, loudness-normalised.
4. Check frames, then tell the user which takes you picked, which script lines are still
   missing (not recorded), and which B-roll/clips from the edit plan still need adding in their
   editor.

For motion graphics on talking-head footage, the `it-reelsmaker` skill (needs Node.js) can do
heavier edits.

## Troubleshooting

- Boxes/squares instead of Hindi letters: the font lacks Devanagari. Use `Nirmala UI` (Windows),
  `Noto Sans Devanagari`, `Mukta` or `Hind` (install the font first).
- `edge-tts` errors: it needs internet; retry, or switch voice. `python hv.py voices` lists voices.
- Whisper `cublas64_12.dll` / `cudnn` message: CUDA libraries missing - it continues on CPU.
  To enable the GPU: `python -m pip install nvidia-cublas-cu12 "nvidia-cudnn-cu12==9.*"`
  (needs an NVIDIA driver supporting CUDA 12; hv.py adds the DLL folders itself).
- GPU "out of memory" on 4 GB cards: use `--model small` or `--device cpu`.
- Scene count changed error: you edited scenes after `tts` - run `make` again.
- YouTube chapters need at least 3 chapters, each 10 s or longer, the first at 0:00 (the tool
  forces 0:00).
