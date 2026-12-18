# Gossip Gaadi production files

- `week-2026-12-06/stories/` – final scripts (Telugu + English narration, cards, titles, captions) for the week of 6–13 Dec 2026.
- `week-2026-12-06/research/` – fact sheets with sources used for those scripts.
- `tools/` – the video builder (`gg.py`, `build.py`), outro recorder, schedule writer and the script spec.
  - Telugu voice: vidIQ "Sai Datta" (voiceId f4UZfBDD7d4QR1DcXAMf).
  - English voice: Kokoro, 0.6 × hm_psi + 0.4 × bm_fable ("Indian male B softened with British"). Backup: hf_alpha ("Indian female A").
- `../schedule/week-2026-12-06.json` – what gets posted where and when; the scheduled tasks read it.
- Media files for posting live in `../posts/<date>/` and are deleted automatically 2 days after their date.
