# Gossip Gaadi story script spec

Gossip Gaadi is a cinema-facts brand with a Telugu channel (YouTube + Instagram @gossip_gaadi) and an English channel (YouTube @GossipGaadiEnglish + Instagram @gossip_gaadi_english). Promise: "Gossip kaadu, nijaalu maatrame" / "Facts only, no rumours". Visual style: bold text cards, one card per narration line, no photos.

Each story becomes:
- a LONG YouTube video (narration ~2.5–3 min) per language, followed by a separate silent subscribe outro, and
- a SHORT (Reel / YouTube Short) per language made from the FIRST `short_lines` lines of the same narration, then a silent end card "Full story tomorrow morning on YouTube".

So the opening lines must work alone as a 35–45 second short that ends on a cliffhanger, and the long video continues naturally from there.

## File format: one JSON file per story

```json
{
  "slug": "silk-smitha",
  "name_en": "Silk Smitha",
  "name_te": "సిల్క్ స్మిత",
  "te": {
    "lines": [
      {"say": "Telugu narration (1–2 sentences)", "chapter": "హుక్", "card": {"small": "...", "big": "...", "sub": "...", "pill": "..."}}
    ],
    "short_lines": 6,
    "youtube": {"title": "...", "description": "...", "tags": ["..."]},
    "short_youtube": {"title": "... #Shorts", "description": "...", "tags": ["..."]},
    "instagram_caption": "...",
    "thumb": {"a": "...", "b": "...", "c": "...", "q1": "...", "q2": "...", "p": "..."}
  },
  "en": { same keys, in English }
}
```

### Narration (`lines`)
- 16–22 lines per language. Each line is what the narrator says while one card is on screen (about 6–10 seconds).
- **Telugu total length: 1,700–1,950 characters** of `say` text combined (count with Python `len()`); NEVER over 1,950 — the voice is billed per 500 characters.
- **English total: 380–440 words.**
- Telugu: natural spoken Telugu, the way a Telugu YouTube storyteller talks (simple, warm, a little dramatic), not bookish. English film titles and common English words written in Telugu script are fine (సినిమా, హీరో, రెమ్యునరేషన్). Write numbers as Telugu words where they are spoken (e.g. "పంతొమ్మిది వందల ఎనభై", "నాలుగు వందలకు పైగా") so the voice reads them correctly.
- English: Indian English narrator, clear and punchy. Write years as digits (1980) and big numbers as words ("more than four hundred").
- Order: hook → origins → struggle → breakthrough → peak (with numbers) → lesser-known fact(s) → legacy → closing line inviting viewers to comment / subscribe (one line, e.g. "Which of her films is your favourite? Tell us in the comments.").
- `short_lines`: the first N lines (usually 5–7) that make the short: hook + origins + a cliffhanger last line ("But how did Vijayalakshmi become 'Silk'? That story is even more surprising."). Telugu short section ≈ 450–560 characters; English ≈ 95–120 words.
- `chapter`: put a short chapter title on the first line of each section (first line MUST have one). 4–6 chapters total. These become YouTube chapters.

### Cards (`card`)
- `small`: label above, ≤ 30 characters (e.g. "Born", "First film · 1980").
- `big`: the hero text, ≤ 14 characters — a number, year, name or 1–3 words (e.g. "1960", "400+", "Silk", "Touch-up artist").
- `sub`: line under it, ≤ 40 characters.
- `pill`: optional highlight, ≤ 45 characters. Use on about a third of the cards; "" otherwise.
- Telugu cards in Telugu (numbers/years as digits are fine on cards), English cards in English.

### Facts (most important)
- Use ONLY facts from the research file you are given. Prefer facts marked "two-source". A "single-source" fact may be used only if it's harmless and worded with care; never for names, dates, first films or awards.
- Where the research lists a conflict, follow its recommended safe wording (e.g. "around 250 films", "born in the mid-1930s", "inspired by her life", "reportedly").
- No rumours, private-relationship gossip, or speculation. Deaths: date and place only, said respectfully, no cause or method.
- Never invent quotes.

### Metadata
- `youtube.title`: ≤ 90 characters, star's name early, curiosity-driven, no clickbait lies. Telugu titles may mix Telugu + English (e.g. "సిల్క్ స్మిత అసలు కథ | Silk Smitha Untold Story").
- `youtube.description`: 2–4 lines: a one-line hook, then a 2–3 line summary. (Chapters, links and channel footer are added automatically — don't write them.)
- `youtube.tags`: 12–15 tags mixing the star's name (Telugu + English spellings), films mentioned, and topic words.
- `short_youtube.title`: ≤ 90 characters ending with "#Shorts".
- `instagram_caption`: in the style below. Telugu:
  "<hook question/line> 🎬\n\n<one line teaser>\n\nపూర్తి కథ రేపు ఉదయం మా YouTube లో! 🎥\nఇలాంటి నిజాల కోసం @gossip_gaadi ని ఫాలో అవ్వండి.\n\n#Tag1 #Tag2 #Tollywood #TeluguReels #UntoldStory #GossipGaadi #TeluguFacts"
  English: same shape with "Full story tomorrow morning on our YouTube channel! 🎥\nFollow @gossip_gaadi_english for more untold stories." and hashtags like #StarName #IndianCinema #UntoldStory #CinemaFacts #GossipGaadi (5–8 hashtags).
- `thumb` (YouTube thumbnail text, 1280×720, red panel on the left, dark right side):
  - `a`: small label in the red panel, ≤ 14 chars (e.g. "అసలు పేరు" / "Real name")
  - `b`: big symbol/number in the red panel, ≤ 5 chars (e.g. "?", "400+", "1960")
  - `c`: small line under it, ≤ 18 chars
  - `q1`: headline line 1 (white), ≤ 16 chars — usually the star's name
  - `q2`: headline line 2 (yellow), ≤ 16 chars — the promise ("అసలు కథ", "Untold Story")
  - `p`: pill text, ≤ 30 chars

Validate before finishing: parse the JSON, count Telugu `say` characters and English words, and check every card length limit. Fix anything out of range.
