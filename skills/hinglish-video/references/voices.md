# Voices

## Microsoft Edge voices (engine "edge") - free, no API key, exact word timings

| Voice | Gender | Best for |
|---|---|---|
| `hi-IN-MadhurNeural` | Male | Hinglish & Hindi - energetic shorts, explainers (default) |
| `hi-IN-SwaraNeural` | Female | Hinglish & Hindi - warm, explainers, storytelling |
| `en-IN-PrabhatNeural` | Male | Indian-accent English sections |
| `en-IN-NeerjaNeural` | Female | Indian-accent English sections |
| `en-IN-NeerjaExpressiveNeural` | Female | More expressive Indian English |

- Hindi voices read Latin-script English words inside Devanagari sentences well - that is the
  normal Hinglish setup.
- Switch voice per scene (`"voice": ...`) for dialogue/podcast style or an English-only scene.
- Tune with `rate` ("+8%", "-5%") and `pitch` ("+2Hz", "-3Hz").
- `python hv.py voices` lists current voices (also Multilingual ones).
- Needs internet; the script text is sent to Microsoft's TTS service.

## Sarvam Bulbul (engine "sarvam") - paid API, very natural Indian voices

- Set `SARVAM_API_KEY` (from dashboard.sarvam.ai). Never write the key into project.json.
- Config: `"sarvam": {"model": "bulbul:v3", "speaker": "shubh", "language": "hi-IN", "pace": 1.0}`
- v3 speakers include: shubh, priya, ritu, simran, ishita, rohan, dev, sunny, ratan, anand, roopa,
  varun, pooja, neha, tarun, aditya, shreya, kavya, amit, kabir, shruti, suhani, advait, tanya.
- Same writing rule: English words in Latin, Hindi in Devanagari. `language` "en-IN" for English.
- No word timings from the API: captions are timed proportionally (use `clean` style or keep
  scenes short for `pop`).
- The Sarvam path in hv.py has not been tested against a live key yet - if a request fails,
  read the error, check https://docs.sarvam.ai for the current field names, and fix `tts_sarvam`.

## Your own voice

Record per-scene audio, or record the whole thing and use mode B (transcribe -> retext -> burn)
on a video made from it.
