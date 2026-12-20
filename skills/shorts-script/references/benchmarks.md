# Benchmarks from real viral Hinglish Shorts (measured 7 Dec 2026 with scripts/script_dna.py)

Sample: the top Shorts by views from Dhruv Rathee (18-23M views), Think School (1-15M; its Hindi
track is an AI dub of English, so its language numbers are skipped), Abhi and Niyu (1.1-3.4M).
Captions are YouTube auto-Hindi (Devanagari), so the "latin share" is meaningless for them.

| Video | Views | Length | Words/s | Q/min | "aap"/min | Hook type |
|---|---|---|---|---|---|---|
| Dhruv: iPhone Duo | 23M | 79 s | 3.7 | 3.8 | 12.2 | News as conclusion → "hairan ho jaoge" → price as lived objects ("3 AC") |
| Dhruv: masale ban | 22M | 62 s | 3.6 | 2.9 | 0 | "Kuch din pehle ki khabar, lekin shocking" + named brands |
| Dhruv: plane crash | 21M | 130 s | 3.3 | 2.8 | 0.9 | Breaking event, flight number, "sirf 40 second baad" |
| Dhruv: Indian media | 18M | 81 s | 3.3 | 3.7 | 2.2 | "Teen khabrein jo news channels pe kahin nahi milengi" |
| Think School: AI jobs | 15M | 55 s | 3.9 | 3.3 | 6.6 | Shock stat in line 1 (90% jobs) |
| Think School: Musk Mars | 1.4M | 40 s | 4.3 | 5.9 | 8.9 | Question as hook + interview clip |
| Abhi & Niyu: oldest cos | 3.4M | 118 s | 2.9 | 3.1 | 2.5 | Quiz: "Agar aapka jawab Tata hai... you're wrong" |
| Abhi & Niyu: petrol | 1.3M | 99 s | 3.2 | 6.7 | 0.6 | Visual first: "Yeh dekhiye, yeh banda pressure cooker mein petrol..." |

## What this says (use as targets, not laws)
- **Pace: 3.3-3.9 words/s** (avg ~3.5). His 3.3 w/s planning number is right; hype lines can go 3.8.
- **Length: 55-80 s** carries most of the top views; 100-130 s works only for breaking news or a list.
- **Line 1 is never a definition.** It is one of: news-as-conclusion, a shock number, a quiz the
  viewer will get wrong, or "yeh dekhiye" over a strange visual.
- **Numbers become objects** inside 10 s ("₹3 lakh = 3 AC"). The abstract number alone is not the hook.
- **Questions: ~3-6 per minute** (one every 10-20 s). Most are the narrator's own "kyun?", not asks.
- **"Aap" density varies** (0-12/min): news Shorts stay 3rd person; money/consumer ones talk to "aap".
- **Forbidden-knowledge frame** ("news channels nahi dikhayenge") is Dhruv's; Sanyam's neutral
  default needs a version without attacking the media: "TV pe aapko bataya jayega... lekin..."

## Re-measure
`python scripts/script_dna.py <ids> --out C:\vedit\research\viral-study\shorts --hook 12`
Get ids with: `python -m yt_dlp --flat-playlist -I 1:80 --print "%(id)s|%(view_count)s|%(title)s" https://www.youtube.com/@<channel>/shorts`
