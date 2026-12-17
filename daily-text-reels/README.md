# Daily Text Reels

Makes one B-roll + on-screen-text reel every morning (9:00 AM Central) and
saves the MP4 and a caption doc to Drive > Daily Text Reels, then logs it.

- `CLAUDE.md`: Rolland's rules. `RUN.md`: the daily procedure.
- `reels/`: scripts. `render.py` (Pillow + ffmpeg), `gapi.py` (Drive/Docs,
  resumable), `cache.py` (clip cache, 8 GB cap), `scrape.py` (Apify),
  `outliers.py` (median-of-10 math), `run.py` (the CLI).
- `fonts/`: TikTok Sans, Montserrat (OFL), Noto Color Emoji.
- `data/`: scraped posts and labels for the outlier study (weekly refresh adds new posts only).

## Run it by hand
    cd daily-text-reels
    python -m reels.run prep        # then follow RUN.md
Test mode: `"test": true` in the plan and `deliver --test` (no Log line, no posting).

## Pause / change time
- Pause: in the Settings doc set `PAUSE (Y/N): Y`.
- Time: ask Claude to change the "Daily Text Reels" scheduled task, or edit it
  at claude.ai/code > Scheduled.

## Google sign-in
Credentials are environment variables on the cloud environment (never in git):
GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN. The Google Cloud
app is published "In production", so the sign-in doesn't expire after 7 days.
If runs fail with `invalid_grant`, redo the OAuth Playground step.
