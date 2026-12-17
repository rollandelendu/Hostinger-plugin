"""Instagram publishing through Meta's own Graph API (Facebook Login), so a reel
can go out with a library sound attached (Instagram Audio API, docs updated
June 2026). Windsor's create_video_post has no audio option, which is why this
exists.

Flow (all documented by Meta):
  1. GET  /ig_audio?audio_type=music&user_id=IG   no search_query -> trending music
  2. POST /{ig}/media  media_type=REELS, upload_type=resumable, caption,
                        audio_configuration={"audio_id", "audio_volume", "video_volume"}
  3. POST rupload.facebook.com/ig-api-upload/{v}/{container}  the MP4 bytes
     (no public video host needed)
  4. GET  /{container}?fields=status_code   until FINISHED
  5. POST /{ig}/media_publish  creation_id=container

The token is read from META_ACCESS_TOKEN (environment variable) and is never
printed, logged or written anywhere.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

VERSION = "v27.0"
GRAPH = f"https://graph.facebook.com/{VERSION}"
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{VERSION}"
IG_USER = os.environ.get("META_IG_USER_ID", "17841445679824324")   # @rollandelendu


class MetaError(RuntimeError):
    pass


def _token() -> str:
    t = os.environ.get("META_ACCESS_TOKEN", "").strip()
    if not t:
        raise MetaError("META_ACCESS_TOKEN is not set: add it as an environment variable "
                        "on the Hostinger-plugin cloud environment, then start a new session")
    return t


def _clean(msg: str) -> str:
    t = os.environ.get("META_ACCESS_TOKEN", "")
    return msg.replace(t, "<token>") if t else msg


def _call(method, url, *, params=None, data=None, headers=None, body=None, retries=3, timeout=120):
    params = dict(params or {})
    hdrs = {"Authorization": f"OAuth {_token()}", **(headers or {})}
    last = None
    for attempt in range(retries):
        try:
            r = requests.request(method, url, params=params, data=body if body is not None else data,
                                 headers=hdrs, timeout=timeout)
        except requests.RequestException as e:
            last = _clean(str(e))
            time.sleep(2 * (attempt + 1))
            continue
        try:
            j = r.json()
        except ValueError:
            j = {"raw": r.text[:500]}
        if r.ok and not (isinstance(j, dict) and j.get("error")):
            return j
        err = j.get("error", j) if isinstance(j, dict) else j
        last = _clean(f"HTTP {r.status_code}: {json.dumps(err)[:800]}")
        # transient: rate limit / server errors
        if r.status_code >= 500 or (isinstance(err, dict) and err.get("is_transient")):
            time.sleep(3 * (attempt + 1))
            continue
        break
    raise MetaError(last or "unknown Meta API error")


# ------------------------------------------------------------------ reads
def whoami() -> dict:
    return _call("GET", f"{GRAPH}/{IG_USER}", params={"fields": "id,username,name,followers_count"})


def trending_audio(audio_type: str = "music", query: str | None = None) -> list[dict]:
    """No query -> Meta's trending list. Only audio authorized for third-party use comes back."""
    p = {"audio_type": audio_type, "user_id": IG_USER}
    if query:
        p["search_query"] = query
    return _call("GET", f"{GRAPH}/ig_audio", params=p).get("audio", [])


def audio_meta(audio_id: str) -> dict:
    return _call("GET", f"{GRAPH}/{audio_id}", params={"user_id": IG_USER})


# ------------------------------------------------------------------ publish
def create_reel_container(caption: str, audio: dict | None, share_to_feed=True,
                          thumb_offset: int | None = None, trial: str | None = None,
                          video_url: str | None = None) -> dict:
    """video_url = Meta fetches a public link. That's the only route where Meta honors
    trial_params and audio_configuration: the resumable route silently dropped both on the
    first real post (2026-12-17), so post_reel refuses resumable when either is set."""
    d = {"media_type": "REELS", "caption": caption}
    if video_url:
        d["video_url"] = video_url
    else:
        d["upload_type"] = "resumable"
    if not trial:
        d["share_to_feed"] = "true" if share_to_feed else "false"
    if thumb_offset is not None:
        d["thumb_offset"] = str(int(thumb_offset))
    if audio:
        d["audio_configuration"] = json.dumps({
            "audio_id": str(audio["audio_id"]),
            "audio_volume": int(audio.get("audio_volume", 100)),
            # the reel's own track is silent; 1 is the lowest Meta accepts
            "video_volume": int(audio.get("video_volume", 1))})
    if trial:
        d["trial_params"] = json.dumps({"graduation_strategy": trial})
    return _call("POST", f"{GRAPH}/{IG_USER}/media", data=d, retries=1)


def upload_video(container_id: str, path: Path) -> dict:
    size = path.stat().st_size
    with open(path, "rb") as fh:
        return _call("POST", f"{RUPLOAD}/{container_id}", body=fh.read(),
                     headers={"offset": "0", "file_size": str(size)}, retries=2, timeout=600)


def wait_ready(container_id: str, timeout_s=900) -> dict:
    t0 = time.time()
    while True:
        s = _call("GET", f"{GRAPH}/{container_id}", params={"fields": "status_code,status"})
        code = s.get("status_code")
        if code == "FINISHED":
            return s
        if code in ("ERROR", "EXPIRED"):
            raise MetaError(f"container {code}: {s.get('status')}")
        if time.time() - t0 > timeout_s:
            raise MetaError(f"container not ready after {timeout_s}s (last: {code})")
        time.sleep(10)


def publish(container_id: str) -> dict:
    m = _call("POST", f"{GRAPH}/{IG_USER}/media_publish", data={"creation_id": container_id}, retries=1)
    try:
        m.update(_call("GET", f"{GRAPH}/{m['id']}", params={"fields": "permalink,shortcode,timestamp"}))
    except MetaError:
        pass
    return m


def container_info(container_id: str) -> dict:
    return _call("GET", f"{GRAPH}/{container_id}", params={"fields": "status_code,status"})


def post_reel(path: Path, caption: str, audio: dict | None, trial: str | None = None,
              thumb_offset: int | None = 500, video_url: str | None = None,
              do_publish: bool = True) -> dict:
    """Container + publish. With do_publish=False it stops at a FINISHED container (nothing is
    posted; Meta drops unpublished containers after 24 h). Returns {'container', 'id', ...}."""
    if (audio or trial) and not video_url:
        raise MetaError("sound/trial need the video_url route: Meta ignores them on resumable uploads")
    c = create_reel_container(caption, audio, thumb_offset=thumb_offset, trial=trial, video_url=video_url)
    if not video_url:
        upload_video(c["id"], path)
    ready = wait_ready(c["id"])
    if not do_publish:
        return {"container": c["id"], "status": ready, "published": False}
    m = publish(c["id"])
    m["container"] = c["id"]
    return m


if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else "whoami"
    if cmd == "whoami":
        print(json.dumps(whoami(), indent=1))
    elif cmd == "trending":
        q = " ".join(sys.argv[2:]) or None
        for a in trending_audio("music", q)[:25]:
            print(f"{a.get('audio_id')} | {a.get('title')} - {a.get('display_artist')} | "
                  f"{round((a.get('duration_in_ms') or 0) / 1000)}s | {a.get('on_platform_audio_preview_link') or ''}")
