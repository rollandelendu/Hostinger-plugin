# Auto-posting to Instagram (Meta Graph API)

Windsor can't attach a sound, so posting uses Meta's own API
(`reels/meta.py`). Docs: Instagram Audio API (updated June 2026) and IG User
Media (v27.0) on developers.facebook.com.

## How a post goes out
1. `python -m reels.run audio` -> trending music authorized for third-party use
   (Meta: "the available selection may vary from what appears in the native app").
2. Container: `POST /{ig-user}/media` with `media_type=REELS`,
   `upload_type=resumable`, caption, `audio_configuration`
   `{"audio_id", "audio_volume": 100, "video_volume": 1}`.
3. The MP4 goes straight to `rupload.facebook.com` (no public copy anywhere).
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
Tested 2026-12-17: Meta fetched the Drive link and the container (MSG sound +
SS_PERFORMANCE) reached FINISHED. Not yet proven on a published reel: Meta
can't preview attached audio, and the resumable route also raised no error.
(Apify storage was the first choice for the temp copy but the account hit its
monthly usage limit.)

## Not verified yet
- Nothing has been posted through this path. The first real post is the test.
- Meta's docs show `audio_configuration` with `video_url`; we send it with
  `upload_type=resumable`. If Meta rejects that combination, fall back to a
  `file_url` upload or a temporary public copy.
