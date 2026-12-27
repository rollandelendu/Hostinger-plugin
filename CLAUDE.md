# Working notes for Claude

## How to work with Rolland

Be proactive. When asked to do something and you don't know how, or whether it
will work, research it yourself first (web search, Apify docs via
`search-apify-docs`, tool docs) and come back with the answer. Don't ask Rolland
to find things out or hand the question back to him.

## Apify is the research tool, not just a downloader

The Apify MCP is connected. Use it for any social media or web research: search
the Apify Store for the scraper that best fits the goal, check its input schema,
and run it with a `maxTotalChargeUsd` cap (tell the user the cost).

- **"Research this page/profile/channel"** (Facebook, Instagram, TikTok, YouTube,
  etc.): use a profile/page/channel scraper for that platform and pull its posts
  and stats.
- **Studying a video** ("why is this reel doing so well", "why is this channel
  getting so many views", "was this the outlier"): pull *everything* about it,
  not only the file: caption copy, hashtags, thumbnail, title, views, likes,
  comments, shares, post date, duration, audio/music, and the account's other
  recent posts so the video can be compared against the account's normal
  performance (outlier = far above the account's typical views/engagement).
  Then watch the video itself (below) and explain why it worked: the hook,
  visuals, script, caption and packaging.

### Rolland's Instagram (@rollandelendu)

- Apify plan: **Starter** (paid), so `includeSharesCount: true` works on
  `apify/instagram-reel-scraper`. Shares are a key metric: his breakout reels
  are the ones with high shares.
- He posts each video as a **trial reel first** (shown to non-followers), then
  as a regular reel. Near-duplicates with the same duration posted minutes apart
  are trial/regular pairs, not mistakes. To tell them apart, run the scraper a
  second time with `skipTrialReels: true`; posts missing from that run are
  trials. Compare trials with trials and regulars with regulars, and compare
  each video's trial vs regular result.

## Watching videos

The `watch` skill (`.claude/skills/watch/`) turns a video file into timestamped
frames and a word-level transcript. It runs locally: ffmpeg for frames, WhisperX
(small model, CPU) for speech. The environment's setup script installs WhisperX
at the start of each fresh session.

- **Local files** (uploaded in chat or fetched from Google Drive via the Google
  Drive connector): run the watch skill on the file directly.
- **Links (Instagram, Facebook, TikTok, YouTube, etc.)**: this cloud machine is
  blocked from downloading them directly (YouTube asks for bot sign-in; social
  CDNs need wildcard hosts). Use the connected **Apify MCP** to retrieve the
  video (alongside its metadata, as above):
  1. `search-actors` for a scraper/downloader for that platform (e.g.
     `apify/instagram-reel-scraper` with `includeDownloadedVideo`,
     `streamers/youtube-video-downloader` with `storeInKVStore: true`).
  2. Run it with a `maxTotalChargeUsd` cap; tell the user the cost.
  3. Download the saved file from `api.apify.com` (allowed in the environment),
     then run the watch skill on it locally. The account's storages are likely
     "Restricted" (Apify's default), so a bare record URL needs a token. In order:
     a. Use the pre-signed record URL the Actor puts in its dataset output, if any.
     b. Read the record through the Apify MCP resource (`resources/read` on
        `https://api.apify.com/v2/key-value-stores/{storeId}/records/{key}`);
        large records come back as a download URL.
     c. Get the store via the MCP (its response includes `urlSigningSecretKey`
        for writers) and sign the record URL per Apify's reference
        implementation (apify-client-js `key_value_store.ts` `getRecordPublicUrl`).
  **What actually worked (Instagram, Nov 2026):** run `apify/instagram-reel-scraper`
  *without* `includeDownloadedVideo` (its download sub-run sat queued and timed
  out; aborted). Its dataset gives `videoUrl` and `displayUrl` (thumbnail):
  signed Instagram CDN links that download directly with curl. The CDN host
  (e.g. `scontent-ssn1-1.cdninstagram.com`) must be in the environment's allowed
  hosts; it can vary, so if a new `scontent-*` host shows up, add that exact host.
  This route costs only the scrape (~$0.003 per reel).
  **Facebook (worked Nov 2026):** `facebook.com/share/r/...` short links aren't
  accepted by scrapers; resolve them first with the Apify `apify--web-fetch`
  tool (its `fetch.loadedUrl` is the real `/reel/<id>/` URL). Then run
  `apivault_labs/facebook-reels-video-scraper` with `workflow: "videoUrls"` and
  that URL (~$0.004). Output has `videoMp4HdUrl`, caption, hashtags, reactions,
  comments, and Facebook's own captions (which can be the wrong language;
  transcribe with WhisperX instead). Views and shares came back null. The MP4
  host (e.g. `video-dfw6-2.xx.fbcdn.net`) must be allowed, same as Instagram.
  **TikTok (worked Nov 2026):** `clockworks/tiktok-video-scraper` with
  `postURLs` (short `tiktok.com/t/...` links work as-is),
  `shouldDownloadVideos: true` (~$0.003). The video lands in the run's
  key-value store; `get-key-value-store-record` on it returns a **signed
  api.apify.com link** (route b above) that curl downloads directly, so no new
  host approval is needed. Stats include plays, likes, comments, shares, saves.
  For the account comparison use `clockworks/tiktok-scraper` with `profiles`
  (this Actor requires `maxTotalChargeUsd` of at least $0.50).
  **YouTube (worked Nov 2026):** stats from `streamers/youtube-scraper`
  (`startUrls: [{url}]`, `maxResults: 1`; views, likes, comments, subscribers,
  description, duration). **Video: use `hipersoft/youtube-downloader`**
  (`videoUrls: [url]`, `format: "360"`). Race on a 9-min video (Nov 2026):
  finished in 15 s, ~$0.003 flat per video, file in Apify storage with a signed
  `downloadUrl` (curl, ~2 s, has audio). Fallback if it fails:
  `marielise.dev/youtube-video-downloader` (`urls: [{url}]`, `quality: "360"`,
  `residentialProxyMode: "disabled"`; 16 s, ~$0.01/min). Also worked:
  `thenetaji/youtube-video-downloader` (26 s, `saveMedia: true`, needs
  `region`), `scraper_one/yt-downloader` (23 s, ignores quality, serves from
  `d3ggl2n0g1f8w9.cloudfront.net`, which is allowed). **Avoid
  `streamers/youtube-video-downloader`: 14 min for the same video.**
  Pass `https://www.youtube.com/watch?v=ID` (strip `youtu.be` share params).
  Speed matters as much as price: when a scraper is slow, race alternatives.
  When Rolland only says "watch this", watch the video; don't add channel
  research unless he asks.
- No Gemini key is configured; the Gemini engine is not in use.

For word-level timestamps (precise trims, text on the exact word), run
WhisperX directly with alignment instead of the skill's default `--no_align`:

```bash
HF_HUB_DISABLE_XET=1 ~/.cache/watch/whisperx-venv/bin/whisperx audio.wav \
  --model small --device cpu --compute_type int8 --language en \
  --vad_method silero --output_format json --output_dir out
```

The user's editing style lives in the `rolland-edit-style` skill. Brand fonts are
in `brand-kit/fonts/`.

## Instagram agent skills (`/ig-*`)

Thirteen skills from github.com/Jakeschincariol/instagram-agent-skill (MIT)
live in `.claude/skills/ig-*`, **unmodified**. Rolland is testing the whole pack
as its author built it. Do not edit these files, and do not swap in, merge or
layer his other skills (four-step-hook, carousel-maker, open-loop-script, etc.)
when an `/ig-*` skill is running. Run each step as the SKILL.md says.

- **His existing skills stay as they were.** When he names an `/ig-*` skill,
  run that one as written. When he asks for content without naming one, his
  usual skills apply as before; if both clearly fit, ask which he wants.
- **Adapting to him happens only through the pack's own input files**: his
  voice profile at `instagram/voice.md` (the pack's `templates/voice.md`, written
  Dec 2026 from three of his reels; `{{...}}` fields still need his answers), plus
  the swipe file, plan and log the skills write themselves.
- **Saving those files:** the skills read and write `~/.claude/instagram/`,
  which is wiped with each cloud container. A SessionStart hook in
  `.claude/settings.json` links it to the repo's `instagram/` folder so the
  files persist; if `~/.claude/instagram` is missing, run
  `mkdir -p ~/.claude && ln -sfn "$PWD/instagram" ~/.claude/instagram` from the
  repo root. Commit changes to `instagram/`.
- `/ig-viral` step 2 says to read with a browser the user drives, or have him
  paste, and explicitly says not to use a scraping service. Follow that, not
  the Apify routine above, when running `/ig-viral`.

## Fact Flash (his approved reel edit)

"Fact Flash" is the name for the edit done on "Load to Kenya" and "$100k strategy": one-word
captions, numbers that flash in blurred and fill solid on the word, sound effects, a ducked music
bed and punch-in zooms. When he says "Fact Flash this" (or "same edit as last time"), use the
`fact-flash` skill (`.claude/skills/fact-flash/`). No AI camera angles: lip sync failed.

## Doc Story (his approved story-reel edit)

"Doc Story" is the edit done on "My journey": small yellow documentary captions (red and white accent
words), full-screen illustrated cutaways on the drawable lines, his b-roll, punch-in zooms and a two-act
score (struggle, silence at the turn, rise). When he says "Doc Story this" (or "same edit as My
journey"), use the `doc-story` skill (`.claude/skills/doc-story/`). For strategy or numbers videos, use
Fact Flash instead.

## Point & Rate (his favourite edit look, Dec 2026)

"Point & Rate" is the edit done on "Bad good excellent": muted clip cards pop up above his head when he points,
a colored Liquid Glass tube fills bottom-up to rate things (bad/good/excellent), a 3-step progress bar, Fact
Flash-style text on his chest, and sound effects without music. He called it "my edit look". When he says "Point & Rate this",
"same edit as Bad good excellent" or "my edit look", use the `point-rate` skill (`.claude/skills/point-rate/`).
Always cut from the graded file using his last complete takes, and check every cut's first and last word.

## UI Hook Cover (his approved thumbnail look)

His reel covers ("My journey", "Wasting years") are made with the `ui-hook-cover` skill
(`.claude/skills/ui-hook-cover/`), inspired by @alessandro.marfella. Each one has:
- him cut out of a real frame of the video;
- a native phone UI card as the visual hook;
- a hook line starting "I can't believe...", "If you..." or "Can I...?", in italic serif plus a lime
  highlight, with his hair overlapping it for depth;
- a 9:16 cover plus a 3:4 grid version.

Use it when he asks for the phone-UI cover look.

## Payoff Cover (his thumbnail approach, Dec 2026)

Inspired by @hilzuckerman: the thumbnail tells the viewer the payoff ("10 years of selling used clothing explained
in **90 seconds**") without giving the answer away, so the right viewer gets curious and taps. A clean video frame
plus 3 lines of Poppins above his head: white set-up lines, a huge payoff phrase in his warm yellow `#FFC400`. He approved "Bad
good excellent" cover A. When he asks for a thumbnail or cover, use the `payoff-cover` skill
(`.claude/skills/payoff-cover/`) by default. Use `ui-hook-cover` only when he asks for the phone-UI look.

## "Save this video" moments (standing rule, Dec 2026)

**Every time** he says "save this video" in any of his videos, use the `ig-save` skill
(`.claude/skills/ig-save/`): the Instagram Reels screen with his clip, a finger tapping the save
button, "Saved" toast. It applies in every edit style (Fact Flash, Doc Story, overlays-only).
Not the cream-serif "Save this video" title.

## His colour grade (LUT, Dec 2026)

`brand-kit/looks/rolland-grade.cube` is his own grade, measured pixel for pixel from the raw vs graded
"Bad good excellent" footage (36 frame pairs, error about 1.5/255, no vignette): warmer skin, deeper shadows,
more contrast. When he asks to grade footage "to match my look", apply it to his camera footage only (not other
people's clips): `ffmpeg -i in.mov -vf lut3d=brand-kit/looks/rolland-grade.cube:interp=tetrahedral ...`.
It was fit on his iPhone HEVC footage in that room; check a frame against a graded reference on other cameras or lighting.
