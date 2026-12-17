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

## Not verified yet
- Nothing has been posted through this path. The first real post is the test.
- Meta's docs show `audio_configuration` with `video_url`; we send it with
  `upload_type=resumable`. If Meta rejects that combination, fall back to a
  `file_url` upload or a temporary public copy.
