# Benchmarks from real viral Hinglish long videos (measured 7 Dec 2026, scripts/script_dna.py --heat)

"Replay peak" = YouTube's most-replayed heatmap (value 1.00 = most rewatched part), read with
yt-dlp metadata only (no video download). Intro (first 30 s) is skipped because it is always high.

| Video | Views | Length | Pace | Cold open | Biggest replay peaks | Dead zone (0.00) |
|---|---|---|---|---|---|---|
| Dhruv: Why always tired (B12/D) | 26M | 19 min | 3.4 w/s (~200 wpm) | Case story: "April 2025, Chandigarh ke hospital mein 26 saal ka ladka..." whole family sick | 12:36 "aam parivar kya kar sakta hai" (1.00); 6:52 mechanism + personal stake "mere jaise vegetarians ke liye buri khabar" (0.80) | outro |
| Dhruv: Japan superpower | 28M | 28 min | (Eng track) | Then vs now: "aaj bullet trains... 80 saal pehle lakdi aur chuhe khaane ke tips" | n/a | n/a |
| Think School: Delimitation bill | 5.8M | 21 min | (Eng track) ~170 wpm | "Ladies and gentlemen, 16 April 2026..." + Parliament clip + "could redraw the map" | 11:21 worked example "Kerala 20→30, UP 80→120. Sounds fair, right?" (1.00); 8:12 history "come back to the story... 1970s family planning" (1.00); 4:50 "quick recap: what is delimitation" (0.99) | outro "bye bye" |
| Abhi & Niyu: Indus Valley | 2.4M | 18 min | (Eng track) | Comparison: "jab Egypt pyramid banana seekh raha tha... grid like New York, trade like Dubai" | n/a | n/a |
| Nitish Rajput: Art. 370 planning | 46M | 42 min | 3.9 w/s (~230 wpm) | Thriller, present tense: "Aadhi raat mein PM secret gaadi mein..." | 18:01 origin of Art. 370 (Gopalaswami Ayyangar) (1.00); 4:36 partition map "yeh khali part aapko dikh raha hai" (0.89); 7:32 Junagadh plebiscite (0.61) | **2:31 sponsor (hair-fall ad) 0.00** |

## What this says
1. **Cold open = a scene, not a summary.** Case story with date+place, then-vs-now image, thriller
   in present tense, or a live clip of the fight. Zero "namaskar dosto" before the scene; Dhruv's
   "Namaskar doston" comes at ~2:50, after the hook.
2. **People rewind for 4 things:** (a) the worked example with real small numbers, (b) "aap kya
   kar sakte ho" / practical takeaway, (c) a map or visual that needs a second look, (d) the
   origin moment of the thing ("yeh kisne banaya, kyun"). Plan one of these per chapter.
3. **"Quick recap / basics" is sought, not skipped** (0.99): give a 30-60 s plain recap with a
   chapter marker so returning viewers can jump.
4. **Dead zones:** a sponsor in the first 3 minutes (0.00) and any outro. Put sponsors after the
   first payoff (~30-40%), end on the punch line, no "bye bye".
5. **Pace:** Hindi long-form runs 200-230 wpm. For Sanyam, plan ~160-180 wpm (2.7-3.0 w/s) for
   clarity; speed up hype stretches, slow down at the worked example.
6. **Length** of the top ones: 18-42 min. Nitish's 42-min thrillers prove length isn't the
   problem; dead stretches are.

## Re-measure
`python ../shorts-script/scripts/script_dna.py <ids> --out C:\vedit\research\viral-study\long --hook 60 --heat`
