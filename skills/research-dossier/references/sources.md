# Source tiers and where to look (India-first)

## Tiers
| Tier | What | Use |
|---|---|---|
| **T1 primary** | The thing itself: government/ECI/Census/RBI/NSSO data, gazette, court judgment, Lok Sabha / Rajya Sabha debates, the original study (paper, not the press release), official statement or video, the law text | Can carry a number alone |
| **T2 reputable reporting** | Wire services (PTI, Reuters, AP, AFP), BBC, The Hindu, Indian Express, Hindustan Times, Mint, Scroll, ThePrint, The Wire, NDTV; region-specific desks (see below) | Need 2 independent ones for a number. "Independent" = not both quoting the same wire copy |
| **T3 secondary** | Wikipedia, explainers, books quoting others, other YouTubers, blogs | Leads only: follow their footnote to T1/T2 |
| **T4 viral** | WhatsApp forwards, X/Instagram posts, reels, "I heard" | The claim to check, never proof |

Books by serious historians (Guha, Shani, Chandra...) count as T2 for history, T1 if they quote
an archive document you can name.

## Craft / platform / tool research (craft mode)
| Source | Tier |
|---|---|
| Official platform help page, blog, Creator Insider, platform head's own post or video | T1 (often undated: note "undated") |
| Creator's own words: their own page/video/document, or a verbatim transcript hosted elsewhere | T1 (flag machine transcripts; a leaked doc is T1 for what it says, note its scope) |
| Peer-reviewed paper (abstract only seen = note `[abstract]`) | T1 |
| Vendor/industry study with its own data (Buffer, Emplifi, Hootsuite) | T2, must note sample size, period, platform; cap at `partly` if single study |
| A GitHub repo / SKILL.md page | T1 for its own existence, license, stars, features; T3 for any "it works well" claim |
| News article quoting an official video you didn't watch | T2 |
| AI-written digests, listicles, "ultimate guide" blogs | T3 (leads only) |

## India: where the primary source usually is
- Elections: ECI reports and statistical reports (eci.gov.in), "Report on the First General
  Elections in India 1951-52" (Vol I narrative, Vol II stats), Lok Sabha Secretariat.
- Laws and courts: indiacode.nic.in, Indian Kanoon, sci.gov.in judgments, PRS Legislative Research.
- Parliament: sansad.in / eparlib.nic.in (Lok Sabha debates since 1952, searchable).
- Data: Census (censusindia.gov.in), NFHS (rchiips.org/nfhs), PLFS/NSSO (mospi.gov.in), RBI, NCRB.
- Government claims: PIB releases (pib.gov.in) - what the government *says*, not proof of the effect.
- Old photos/newsreels: Films Division (YouTube channel, official), Photo Division, Wikimedia
  Commons (check the license; downloads from his IP get HTTP 429 - use the page, screenshot).
- Fact-checkers (counter-search): Alt News, BOOM, Factly, PIB Fact Check, India Today Fact Check,
  Newschecker. A claim already debunked there is a gift: it becomes the "TV pe aapko bataya jayega" beat.

## Foreign / conflict zones
- Afghanistan: Afghanistan International, Amu TV, Hasht-e Subh (8am.media), Rukhshana Media,
  Tolo News (operates under Taliban), UNAMA reports (T1 for UN findings), Human Rights Watch,
  Amnesty. Exile outlets are close to the ground but anti-Taliban; Tolo is inside but censored.
  For a single-province claim, try to get 2 of them, plus the original decree text or a named
  official, before calling it verified.
- Pakistan, Bangladesh, China: name the outlet's position in the note.

## Search moves that find primary sources
- `site:eci.gov.in <topic> filetype:pdf`, `site:eparlib.nic.in <name>`, `site:pib.gov.in <scheme>`.
- Search the exact number in quotes ("28 lakh") to find who said it first.
- Search the claim + "fact check" / "false" / "misleading" / "debunk".
- For a quote: the earliest dated appearance wins. No source older than the viral post = fake.
- archive.org Wayback for pages that changed or vanished.
