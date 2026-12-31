"""Read-only Instagram numbers for the reels in the Log, from Meta's Graph API (the same
META_ACCESS_TOKEN that posts). Nothing here writes to Instagram: the only POST is Graph's batch
wrapper around GET requests.

Two sources (docs checked 2026-12-31, v27.0):
  1. GET /{ig}/media fields. Needs only instagram_basic. Trial reels ARE in this list
     (is_shared_to_feed=false). Gives total_views_count, shares_count, reposts_count, likes, comments.
  2. GET /{media}/insights. Needs instagram_manage_insights. Gives METRICS below, incl. reels_skip_rate.
     `follows` and `profile_visits` exist for FEED and STORY only, not REELS.

Without the insights permission everything still works on source 1 (views only, no skip rate).

Cache: data/insights.json (gitignored: public repo), plus a private copy in Drive, because every
hourly run starts in a fresh container.
"""
from __future__ import annotations

import datetime as dt
import json
import time

import requests

from . import meta
from .config import FOLDERS, ROOT

CACHE_FILE = ROOT / "data" / "insights.json"
DRIVE_NAME = "Text Reels - insights cache.json"
MATURE_DAYS = 14        # insights pulled at this age or later are final: never re-pulled

LIST_FIELDS = ["id", "shortcode", "permalink", "timestamp", "media_product_type", "is_shared_to_feed",
               "like_count", "comments_count", "total_views_count", "shares_count", "reposts_count"]
METRICS = ["views", "reach", "ig_reels_avg_watch_time", "ig_reels_video_view_total_time",
           "reels_skip_rate", "shares", "saved", "total_interactions"]
RATE_CODES = {4, 17, 32, 613, 80002}


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def parse_ts(s: str) -> dt.datetime:
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%S%z")


# ------------------------------------------------------------------ cache
def empty() -> dict:
    return {"refreshed_at": None, "insights_permission": None, "media": {}}


def load(g) -> dict:
    """Newest of the local file and the Drive copy."""
    found = []
    if CACHE_FILE.exists():
        found.append(json.loads(CACHE_FILE.read_text()))
    f = g.find_in_folder(FOLDERS["daily"], DRIVE_NAME)
    if f:
        found.append(json.loads(g.read_bytes(f[0]["id"])))
    found = [c for c in found if c.get("refreshed_at")]
    return max(found, key=lambda c: c["refreshed_at"]) if found else empty()


def save(g, cache: dict):
    CACHE_FILE.parent.mkdir(exist_ok=True)
    body = json.dumps(cache, indent=1)
    CACHE_FILE.write_text(body)
    g.put_file(DRIVE_NAME, FOLDERS["daily"], body.encode(), "application/json")


def age_days(cache: dict) -> float | None:
    if not cache.get("refreshed_at"):
        return None
    return (now() - dt.datetime.fromisoformat(cache["refreshed_at"])).total_seconds() / 86400


# ------------------------------------------------------------------ pull
def list_media(since: dt.datetime) -> list[dict]:
    """All media newer than `since`, newest first, following the cursor."""
    out, after = [], None
    while True:
        p = {"fields": ",".join(LIST_FIELDS), "limit": 50}
        if after:
            p["after"] = after
        r = meta._call("GET", f"{meta.GRAPH}/{meta.IG_USER}/media", params=p)
        data = r.get("data", [])
        out += data
        after = r.get("paging", {}).get("cursors", {}).get("after")
        if not data or not after or not r["paging"].get("next") or parse_ts(data[-1]["timestamp"]) < since:
            return [m for m in out if parse_ts(m["timestamp"]) >= since]


def _batch(urls: list[str]) -> list[dict]:
    """Up to 50 GETs per call; rate-limited items are retried with a growing wait."""
    results: list[dict | None] = [None] * len(urls)
    todo, wait = list(range(len(urls))), 20
    for attempt in range(4):
        limited = []
        for i in range(0, len(todo), 50):
            idx = todo[i:i + 50]
            r = meta._call("POST", meta.GRAPH + "/", data={
                "include_headers": "false",
                "batch": json.dumps([{"method": "GET", "relative_url": urls[j]} for j in idx])})
            for j, item in zip(idx, r):
                body = json.loads(item["body"]) if item and item.get("body") else {"error": {"code": 4, "message": "no answer"}}
                results[j] = body
                if (body.get("error") or {}).get("code") in RATE_CODES:
                    limited.append(j)
        if not limited or attempt == 3:
            break
        todo = limited
        time.sleep(wait)
        wait *= 2
    return results


def _values(body: dict) -> dict:
    out = {}
    for m in body.get("data", []):
        v = m["values"][0].get("value") if m.get("values") else (m.get("total_value") or {}).get("value")
        if v is not None:
            out[m["name"]] = v
    return out


def has_permission(cache: dict) -> bool:
    """Asks for one known reel, to notice the moment the token gets instagram_manage_insights."""
    m = next(iter(cache["media"].values()), None)
    try:
        return bool(m) and bool(meta._call("GET", f"{meta.GRAPH}/{m['id']}/insights", params={"metric": "views"}, retries=1))
    except (meta.MetaError, requests.RequestException):
        return False


def fetch_insights(ids: list[str]) -> tuple[bool, dict[str, dict]]:
    """(permission ok, {media id: metrics}). One request per reel; if Meta rejects the list for a
    reel, its metrics are asked one by one, so a renamed metric never loses the others."""
    if not ids:
        return True, {}
    try:
        meta._call("GET", f"{meta.GRAPH}/{ids[0]}/insights", params={"metric": "views"}, retries=2)
    except (meta.MetaError, requests.RequestException) as e:
        if '"code": 10,' in str(e) or '"code": 200,' in str(e):
            return False, {}
        raise
    got = {}
    bodies = _batch([f"{i}/insights?metric={','.join(METRICS)}" for i in ids])
    for i, b in zip(ids, bodies):
        if b.get("error"):
            b = {"data": [m for one in _batch([f"{i}/insights?metric={x}" for x in METRICS])
                          for m in one.get("data", [])]}
        got[i] = _values(b)
    return True, got


def refresh(cache: dict, rows: list[dict]) -> dict:
    """Update the cache for the Log's posted reels (rows with a `shortcode`)."""
    rows = [r for r in rows if r.get("shortcode")]
    if not rows:
        return cache
    first = min(r["date"] for r in rows)
    since = dt.datetime.fromisoformat(first).replace(tzinfo=dt.timezone.utc) - dt.timedelta(days=2)
    live = {m["shortcode"]: m for m in list_media(since)}
    t = now()
    media = cache["media"]
    need = []
    for r in rows:
        m = live.get(r["shortcode"])
        if not m:
            continue
        old = media.get(r["shortcode"], {})
        rec = {**old, **m, "listed_at": t.isoformat()}
        media[r["shortcode"]] = rec
        if not rec.get("insights_final"):
            need.append(rec)
    ok, got = fetch_insights([m["id"] for m in need])
    for m in need:
        if got.get(m["id"]):
            m["insights"] = got[m["id"]]
            m["insights_at"] = t.isoformat()
            m["insights_final"] = (t - parse_ts(m["timestamp"])).days >= MATURE_DAYS
    cache.update(refreshed_at=t.isoformat(), insights_permission=ok,
                 missing=[r["shortcode"] for r in rows if r["shortcode"] not in live])
    return cache
