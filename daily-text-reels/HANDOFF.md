# Handoff: where the Daily Text Reels build stands (2026-12-17)

Read Rolland's full brief in the first message of session
https://claude.ai/code/session_01XxbYZkAP1eGfX4RvBWFCLh if available; the
rules are condensed in `CLAUDE.md`, the daily procedure in `RUN.md`.

## Decisions Rolland made
- Runs as a **Claude Code scheduled task** (fresh cloud session daily), not on
  his own computer. **9:00 AM Central, daily.** Schedule only after he approves
  the first reel. Store Google Drive/Docs + Windsor + Apify connectors on it.
- Google account: **reviatex@gmail.com** (owns the B-roll).
- CURRENT CTA: `Comment "Access"` (add the line to the Settings doc).
- Ignore Upload-Post / TikTok drafts lines in Settings.

## Done
- `reels/render.py`: both styles render and were checked by eye on a test clip
  (box: black on white hugging boxes 46px top 17%; outline: white + black
  outline 52px, extra word spacing). Color emoji works. No lone last word,
  numbers stay with the next word.
- `reels/gapi.py` (resumable download/upload, size-verified upload, Docs read/
  append/create), `cache.py` (8 GB LRU), `scrape.py` (Apify REST, incremental),
  `outliers.py` (median of 10 nearest, same platform, IG trial vs regular),
  `run.py` CLI (prep, frames, catalog-add, lint, render, deliver, post-preview).
  These Google parts are untested until the credentials exist.
- Google Cloud project "Daily Text Reels" under reviatex: Drive + Docs APIs on,
  consent screen External + **In production** (no 7-day expiry), Web client with
  the OAuth Playground redirect, refresh token minted with scopes drive + documents.
  Rolland saved GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET / GOOGLE_REFRESH_TOKEN as
  environment variables. Never print them.

## Findings
- The Google Drive MCP connector caps downloads at 10 MB and uploads at ~7 MB:
  81 of 95 B-roll clips are over 10 MB, so the API is required.
- Windsor instagram `create_video_post`: video_url, caption, cover_url or
  thumb_offset, share_to_feed, trial_params (MANUAL / SS_PERFORMANCE),
  user_tags, collaborators, is_ai_generated. **No library-sound option.**
  Publishes immediately. Account id 17841445679824324.
- Apify: monthly hard limit $19, already used $19.01; cycle resets 2026-12-26.
  Asked Rolland whether to raise it (Billing > Limits). Study estimate:
  IG ~$0.0083/reel with shares, TikTok ~$0.002/video. Must show him the TikTok
  profile found before the full scrape, and the cost estimate.
- Log doc has old-format lines incl. two dated 2026-12-17 from the old system;
  `prep` only counts new-format (10-field) lines for "already done today".
- Settings doc lacks POST MODE and CURRENT CTA lines: add
  `POST MODE (SAVE / AUTO-POST): SAVE` and `CURRENT CTA: Comment "Access"`.

## Session 2 (2026-12-17, later)
- `.claude/settings.json` now allows `python -m reels.run`, `reels.gapi whoami`,
  ffmpeg, ffprobe for the unattended run.
- The GOOGLE_* variables live on the **Hostinger-plugin** cloud environment
  (env_018qh38CvzvHR5nYxWoiUvs2), not on Default. Work there, and create the
  scheduled task with that environment_id.
- **This repo is public.** Never commit Rolland's insights, scraped posts or
  catalog data: keep them in Drive (Outliers doc) or local `work/`. Don't create
  `data/` here.
- `data/` is now gitignored; `scrape.py` still says it commits there. Store the
  scrape cache in Drive (a JSON file in Daily Text Reels) so the weekly
  incremental refresh survives fresh containers.
- Windsor 30-day reel pull done (75 reels); the summary is in Rolland's prompt
  for the next session, not in git.

## Next steps (in order)
1. `python -m reels.gapi whoami` to confirm the sign-in (prints only the account).
2. Add POST MODE + CURRENT CTA lines to Settings (`doc_replace_line` / append).
3. Create "Text Reels - Outliers" doc and "Reel Music" folder in Daily Text
   Reels; record their ids in `state.json` (`outliers_doc`, `reel_music`).
4. Pull Windsor IG insights (last 30 days) for the 7 posts in the brief;
   when Apify is available: confirm TikTok profile, give cost, full scrape,
   label B-roll+text by frames (thumbnails first, then frames for candidates),
   study outliers vs flops, write the Outliers doc. Show Rolland before the reel.
5. First real reel from a clip >100 MB (e.g. 565D132C...mp4 398 MB,
   id 1pSg4iRnLjqI9KBtsw0gH2xpS9EYz5d-4, catalog BAGS-02), plus the other style
   rendered and checked; `post-preview` shown, not sent.
6. Public host for AUTO-POST (needs Rolland's approval), then the
   scheduled task after his approval; confirm one scheduled run worked.

## Session 3 (2026-12-17, evening)
- whoami OK. Settings has the POST MODE (SAVE) and CURRENT CTA lines.
  Outliers doc + Reel Music folder created; ids in `state.json`.
- Outliers doc written from Windsor (findings live in the doc only, not here).
- Windsor `media_thumbnail_url` images download with curl when their
  scontent host is allowed; some hosts are still blocked.
- Fixed: lint's CTA check never matched a CTA containing quotes; the renderer
  counted an emoji as a word when avoiding a lone last word.
- First real reel delivered in SAVE mode (outline style, BAGS-02) and logged.
  Box version rendered as a test, not delivered.

## Next steps
1. After Rolland approves: create the scheduled task (9:00 AM Central daily,
   fresh session, environment env_018qh38CvzvHR5nYxWoiUvs2, Google Drive/Docs +
   Windsor + Apify connectors).
2. After the Apify reset (Dec 26): TikTok study, trial vs regular split, check
   the remaining on-screen hooks listed in the Outliers doc's TO DO.
3. Public host for AUTO-POST still needs his approval.

## Session 3b: real auto-post with trending audio (Rolland chose option 2)
- Windsor's create_video_post has no audio option (re-checked 2026-12-17).
- Built `reels/meta.py` on Meta's Instagram Audio API + resumable upload:
  trending library music, `audio_configuration` on the REELS container, MP4
  bytes to rupload.facebook.com (no public host needed), publish. Commands:
  `python -m reels.run audio [query]`, `post PLAN` (gated: live Settings must
  say AUTO-POST, not test, not silent, already delivered). See POSTING.md.
- Allowed hosts added: graph.facebook.com, rupload.facebook.com,
  developers.facebook.com.
- Waiting on Rolland: Meta app + system-user token saved as META_ACCESS_TOKEN
  (steps in POSTING.md). Then: audio list, one approved real post, then the
  scheduled task.

## Session 3c: token checks (2026-12-17, read-only)
- META_ACCESS_TOKEN works: whoami = @rollandelendu (17841445679824324).
  System-user token for app "Daily Text Reels", never expires, scopes
  instagram_basic, instagram_content_publish, pages_read_engagement,
  pages_show_list, business_management. Publishing quota 0/100 per 24 h.
- `audio` trending + keyword search both work. Not every song is offered
  (Don Toliver "VOGUE" isn't; "MSG (feat. SZA)" is).
- Nothing posted. POST MODE still SAVE. Waiting on Rolland: OK for the first
  post, and trial (SS_PERFORMANCE) vs regular for auto-posts.
- 2026-12-17 22:32 UTC: FIRST REAL POST, one-time exception approved by
  Rolland in chat while POST MODE stayed SAVE: today's BAGS-02 reel as a trial
  (SS_PERFORMANCE) with "MSG (feat. SZA)" - Don Toliver, via resumable upload
  + audio_configuration. Meta accepted it: https://www.instagram.com/reel/DhEQg8BhwF2/
  Log line marked posted. The API can't read back trial_params or the audio,
  so Rolland checks both in the app. Still open: trial vs regular for
  auto-posts, and POST MODE (his call).
- Result: it went out as a REGULAR reel with NO sound. Meta ignores
  trial_params and audio_configuration on resumable uploads (no error).
  Fixed: posting now goes through a temporary anyone-with-link Drive copy +
  video_url (POSTING.md "Lesson from the first post"). `post-test` built a
  FINISHED container with MSG + SS_PERFORMANCE that way, unpublished; copy
  deleted. Next real post is the proof.
- 2026-12-17 22:49 UTC: second post (Rolland approved, same one-time exception):
  same reel as a TRIAL with MSG via the video_url route:
  https://www.instagram.com/reel/DhESa2xubN3/ . API now reports
  is_shared_to_feed=false (first post: true). Waiting on Rolland to confirm
  in the app that it's a trial and plays the sound.
- 2026-12-18: Rolland confirmed DhESa2xubN3 is a trial reel and plays MSG.
  The video_url route is proven. Still open: trial vs regular for auto-posts,
  POST MODE (his call), then the daily scheduled task.

## Session 3d: hourly trial auto-posts (2026-12-18)
- Rolland: always trial reels, never auto-shared to followers -> MANUAL
  graduation, forced in code. AUTO-POST on (he said yes; I set it), REELS PER
  DAY 7, one per hour 9 AM-3 PM Central. prep counts today's Log lines against
  REELS PER DAY. Scheduled task "Text Reels - hourly trial auto-post" fires
  :45 past 8-14 Central, one reel per run. Old disabled task
  trig_01HZ3ifUPy5nPaCMuS4FHjG1 (TikTok/Higgsfield version) left disabled.
- 2026-12-21: CTA must give a reason (Rolland: bare "Comment Access" is
  meaningless). Settings CURRENT CTA is now a template; lint requires the last
  caption line to have Comment "<keyword>" + "send you" + "link" + 10+ words.
  Hourly schedule and 7/day unchanged, per Rolland.
- Loosened: any real reason after the keyword passes. Rolland approved "Comment \"Access\" and I'll show you exactly how it works" (DhOX_sLhNZG).
- 2026-12-21: "Full context for a stranger" rules (CLAUDE.md), cold_read in every plan (RUN.md step 4), lint: on-screen text must say used clothing or thrift stores + loads, and cold_read must be filled.
- 2026-12-21: Rolland approved 5 reels as "a job well done" (all got saves); added to CLAUDE.md as the pattern to copy.
- 2026-12-21: Concept Library doc (Drive, state.json concepts_doc), seeded with 8 concepts from his reels. Plans need "concept"; first run of the day adds up to 3 from concept-candidates (Meta API likes/comments; saves need instagram_manage_insights on the token). Repeating concepts is fine (trial = new audience).
- 2026-12-21: loop formats typed + caption-loop (reels/dynamic.py, 4.3 s, optional second clip). prep sets format_today rotating classic/typed/caption-loop by reels_today; lint per format. Studied maria.wendt DhLLL9ppj6I and Dg-TN2pRers.
- 2026-12-21: Christmas sale CTA for Dec 22-24 (21 posts): config.PROMOS, status.promo, lint promo_errors (needs christmas / biggest sale / 3 days; blocks $47/$67/$107/$40, % off, closes tonight). Auto-off Dec 25.
- 2026-12-21 evening: Rolland OK'd price in captions for the sale: close = proof/lessons line + Christmas biggest sale, normally $107, all 7 for $47 through Dec 25 + comment the word Access and I'll send you the link. Never price on screen. Default close (no promo) = his screenshot: 9M lbs + filmed the lessons + comment the word Access and I'll send you a link.
- 2026-12-22: promo extended to Dec 25 (sale ends 11:59 PM CT Dec 25); his exact two-line close in config.PROMOS; CTA check accepts the reason before the keyword ("...for just $47 instead of $107, if you comment Access").
- 2026-12-22: Clip Scoreboard doc (state clip_scores_doc), 7 HOT clip+start rows from Windsor (skip<=36%, views>=2000). prep: hot_clips (least recently used first), hot_slot for reels_today in 0,2,4,6. lint enforces hot clip + start + clip_pick; Log outlier column gets [hot clip]. Refreshing HOT rows needs views: Windsor (interactive) or instagram_manage_insights on the token.
- 2026-12-22: 10 trial reels a day Dec 22-25 (config.REELS_PER_DAY_OVERRIDES); task cron 45 8-17 CT; send_later reminder trig_01QMmCd1Y7ojKeA8TTjLiwFo on Dec 26 7:30 CT to set cron back to 45 8-14. Hot slots = every even slot.
- 2026-12-26: back to 7 a day; task cron restored to 45 8-14 CT (posts 9 AM-3 PM). Christmas promo ended Dec 25.
- 2026-12-31: performance loop. `reels/insights.py` (Meta numbers, cache in data/ + a private JSON in Drive because containers are fresh), `reels/score.py` (verdicts, Sheet, 80/20 pick), `run.py score` / `pick`, prep writes `status.pick`, lint enforces it. Results live in the Sheet only (public repo).
  - Trial reels are in GET /{ig}/media (is_shared_to_feed=false). total_views_count + shares_count work with instagram_basic. /insights (reels_skip_rate, watch time, reach, saved, total_interactions) returns (#10) until the token has instagram_manage_insights; the hourly run notices by itself once it does. follows + profile_visits don't exist for reels.
  - Sheets API is disabled in the Google Cloud project: the Sheet is rebuilt from an xlsx through Drive (same link).
  - 2026-12-31, later: the token has instagram_manage_insights. Every METRICS name returned a value for every reel, trials included. reels_skip_rate comes as a percentage (0-100), watch times in milliseconds.
  - Format test (config.FORMAT_TEST): rotation stays until Feb 2027; `format_winner` switches to classic by itself if it wins both months.
