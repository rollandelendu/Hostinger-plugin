# Auto-posting to Instagram (Meta Graph API)

Windsor can't attach a sound, so posting uses Meta's own API
(`reels/meta.py`). Docs: Instagram Audio API (updated June 2026) and IG User
Media (v27.0) on developers.facebook.com.

## How a post goes out
1. `python -m reels.run audio` -> trending music authorized for third-party use
   (Meta: "the available selection may vary from what appears in the native app").
2. Container: `POST /{ig-user}/media` with `media_type=REELS`,
   `video_url`, caption, `trial_params` (trials), `audio_configuration`
   `{"audio_id", "audio_volume": 100, "video_volume": 1}`.
3. Meta fetches the MP4 from a temporary Drive link (see the lesson below).
4. Wait for `status_code=FINISHED`, then `media_publish`.
5. Meta: "Previewing a Reel with attached audio is not supported. The Reel will
   be published as configured." So `post-preview` shows the payload instead.

Allowed hosts on the environment: graph.facebook.com, rupload.facebook.com,
developers.facebook.com (docs).

## One-time setup (Rolland)
Needs: Instagram professional account linked to a Facebook Page, and a token
with instagram_basic, instagram_content_publish, pages_read_engagement,
pages_show_list (+ business_management for a system user).

1. Meta for Developers -> My Apps -> Create app -> type **Business**, name
   "Daily Text Reels", connect it to your business portfolio. Add the
   **Instagram** product (Instagram API with Facebook Login).
2. Meta Business Suite -> Settings -> Users -> **System users** -> Add
   (Admin). Assign assets: your Facebook Page and Instagram account (full
   control) and the "Daily Text Reels" app.
3. Same screen -> **Generate token** -> pick the app, expiry **Never**, tick the
   permissions above.
4. Save it as the environment variable **META_ACCESS_TOKEN** on the
   Hostinger-plugin cloud environment (like SAMCART_API_KEY). Never paste it in
   chat or a doc. Start a new session.
5. Claude runs `python -m reels.meta whoami` (prints only the account) and
   `python -m reels.run audio`, then one real post you approve.

The app can stay in Development mode: it only posts to your own account.

## Rolland's posting rules (2026-12-18)
- Every auto-post is a **trial reel** with `graduation_strategy: MANUAL`: shown
  to non-followers only, never shared to followers automatically. He graduates
  one himself in the app if he wants. `TRIAL_STRATEGY` in `reels/run.py`; `post`
  refuses anything else. Never SS_PERFORMANCE.
- 7 a day, one per hour 9 AM to 3 PM Central (scheduled task, see RUN.md).

## Lesson from the first post (2026-12-17)
The first real post used `upload_type=resumable` (bytes to rupload.facebook.com).
Meta accepted it with no error but **dropped both the sound and the trial
setting**: it went out as a regular, silent reel. Meta's docs list
`trial_params` (and show `audio_configuration`) only on the `video_url` route.
So posting now works like this:
1. Upload a temporary copy of the MP4 to Drive (`Daily Text Reels/_posting temp
   (auto-deleted)`), share it anyone-with-link, give Meta its direct-download URL.
2. Container with `video_url`, `audio_configuration`, `trial_params`
   (no `share_to_feed` on trials). Wait for FINISHED.
3. Delete the copy (also on failure), then publish.
`meta.post_reel` refuses the resumable route when a sound or trial is set.
`python -m reels.run post-test PLAN` does steps 1-3 without publishing.
**Verified 2026-12-17:** https://www.instagram.com/reel/DhESa2xubN3/ went out
this way; Rolland confirmed in the app it's a trial reel and plays MSG (Don
Toliver). The API reports `is_shared_to_feed=false` for trials.
(Apify storage was the first choice for the temp copy but the account hit its
monthly usage limit.)

## Still to watch
- Meta's trending list changes daily and isn't the same as the app's. Pick the
  sound from `audio` on the day of posting.
- The temp copy is anyone-with-link for about a minute, then deleted. If a run
  dies mid-post, check `_posting temp (auto-deleted)` in Drive and empty it.
