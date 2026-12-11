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

- **His own Instagram insights come from the Windsor.ai connector** (connector
  `instagram`, one account: rollandelendu), connected Dec 2026. Use it first for
  his own reels: views, reach, skip rate (first 3s), avg watch time, shares,
  saves, comments, likes, follower/non-follower reach, comments text. Call
  `get_fields` before `get_data`. Apify stays the tool for other accounts.
  Never use Windsor's write actions (posting, commenting) without his explicit
  OK for that specific change.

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

## SamCart (`samcart` MCP server, built Dec 2026)

SamCart has no official MCP, so `mcp/samcart/server.mjs` (zero-dependency Node,
registered in `.mcp.json`) wraps its Public API (developer.samcart.com).

- **Key:** Rolland's personal environment variable `SAMCART_API_KEY` (the iPad app
  shows no Network secrets section). It's sent in the `sc-api` header.
  `api.samcart.com` is in the allowed hosts. A 401 "No API key" means the
  variable is missing; a new session picks up changes.
- **Tools:** `samcart_get` (orders, customers, products, subscriptions, charges,
  failed charges, refunds, funnel/upsell orders), `samcart_sales_summary`, and
  write tools: refund, cancel/schedule-cancel/update subscription, order custom
  field, add product to order (single and batch).
- **Always confirm the exact change with Rolland before any write tool**: they
  move real money (refunds, charging saved cards) or cancel customers' billing.
- The API cannot create or edit products, prices, coupons, checkout pages,
  funnels or customers; those stay in the SamCart dashboard. Rate limit
  120 req/min (Core) or 240 (Pro/Enterprise); money values are in cents.

## Skool bot (SamCart coaching buyers → Skool members), started Dec 2026

Rolland's Skool is on the **Hobby** plan, so there is no Zapier plugin, API key
or webhook. He chose a Playwright bot that logs into Skool as him and adds each
new buyer of **"12 Months of Group Coaching with Rolland"** (SamCart product
1145421) as a member. Risks he accepted: Skool's terms may not allow bots, a
redesign can break it, and the worst case is his account getting flagged. Keep
it human-paced, run it only when there's a new buyer, and on any failure alert
him instead of retrying.

- **Login:** personal env vars `SKOOL_EMAIL` / `SKOOL_PASSWORD` (never print or
  log them). Skool asks for no login code, so a fresh login each run is fine.
- **Network allowed:** skool.com, www.skool.com, api2.skool.com,
  assets.skool.com, 017ae153ccc5.edge.sdk.awswaf.com (AWS WAF bot check). Plain
  curl gets 403 from Skool; headless Chromium loads /login fine. Stripe, Sentry
  and ct.skool.com stay blocked (not needed so far).
- **Status (Dec 11 2026):** login tested and works (headless Chromium, typed
  at human pace; after login Skool opens the last-visited group, not his).
  His group: **Used Clothing Income Mastery**, `skool.com/tr-mavericks-4803`.
  Members page: `/-/members` (tabs Active / Cancelling / Churned / Banned,
  INVITE button). Hobby **does** offer invite by email: INVITE → "Invite
  people via email or CSV" → one "Email address" field + SEND INVITE, which
  grants instant free access. That is the bot's target.
- **Script:** `skool-bot/add-buyers.mjs` (written and tested Dec 11 2026).
  Default is a dry run (fills the form, never presses SEND INVITE); `--live`
  sends. Reads live, charged orders of product 1145421 from SamCart, skips
  orders in `skool-bot/processed.json` (no emails stored there), and opens
  Skool only when a buyer is new. Per buyer: Members list/search by first +
  last name, skip if already a member, else invite by email. Max 3 per run,
  human-paced typing and pauses, no retries: on failure it prints
  `ALERT: ...`, saves `.skool-bot-shots/failure.png` (gitignored) and exits 2.
  Last output line is a JSON summary. Tested: no-new-buyers path, member
  detection (Braddock), invite form filled (`--form-test`), failure alert.
  **Not yet tested: a real SEND INVITE** (its success check is a guess:
  confirmation text or the email field clearing). Watch the first live run.
- **Scheduled task** (Dec 11 2026): "Skool bot: add new coaching buyers",
  `trig_01GWQKtFYHHH1ChycSd7mQp6`, twice a day at 11:54 and 23:54 UTC
  (hourly was too expensive for Rolland, Dec 11 2026), a fresh session each
  run, phone push on. It checks out claude/happy-edison-8g6yyg, runs the
  script with `--live` once, commits and pushes `processed.json` when a buyer
  is handled, and pings Rolland per buyer added or on any ALERT. With no new
  buyer it does nothing. The script lives only on that branch until merged
  to main; if it is merged, update the task's prompt.
  Fired sessions start with **no repository**: the prompt has them call
  `add_repo` and clone first (first test failed without it; second test
  Dec 11 16:04 UTC worked, "No new buyers", ~21 s). Each run costs about
  $0.18 of model usage even when idle (~$0.36/day, ~$11/month at twice a day).
- Hosts still blocked but not needed: groups-ps.skool.com, image.video.skool.com,
  giphy media hosts.
- First buyer Braddock M Krahn (order 26885243, Nov 27 2026) is **already a
  member**: joined Nov 28 from an email invite. Seed him into the processed log.
