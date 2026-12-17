"""Scrape Rolland's own Instagram and TikTok posts through Apify's REST API.

Auth to api.apify.com is injected by the cloud environment's proxy, so no key
lives in this repo. Every run carries a spending cap (maxTotalChargeUsd).

Data is kept in data/<platform>.json (gitignored: public repo; persist via Drive), so the weekly refresh only
asks Apify for posts newer than the newest one already stored.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
API = "https://api.apify.com/v2"
IG_HANDLE = "rollandelendu"
TT_HANDLE = "rollandelendu"

PRICE = {  # USD per item at Rolland's tier (checked Dec 2026)
    "instagram": 0.0023 + 0.006,   # reel + shares add-on
    "tiktok": 0.002,               # + 0.001 when the date filter is used
}


def _headers():
    tok = os.environ.get("APIFY_TOKEN")  # optional; the proxy injects auth otherwise
    return {"Authorization": f"Bearer {tok}"} if tok else {}


def usage() -> dict:
    d = requests.get(f"{API}/users/me/limits", headers=_headers(), timeout=30).json()["data"]
    return {"limit_usd": d["limits"]["maxMonthlyUsageUsd"],
            "used_usd": round(d["current"]["monthlyUsageUsd"], 2),
            "cycle_end": d["monthlyUsageCycle"]["endAt"][:10]}


def run_actor(actor: str, inp: dict, cap_usd: float, timeout_s: int = 1800) -> list[dict]:
    r = requests.post(f"{API}/acts/{actor.replace('/', '~')}/runs",
                      params={"maxTotalChargeUsd": cap_usd}, json=inp,
                      headers=_headers(), timeout=60)
    if r.status_code >= 400:
        raise RuntimeError(f"Apify {actor}: {r.status_code} {r.text[:300]}")
    run = r.json()["data"]
    t0 = time.time()
    while run["status"] in ("READY", "RUNNING"):
        if time.time() - t0 > timeout_s:
            raise TimeoutError(f"Apify {actor} run {run['id']} still running")
        time.sleep(10)
        run = requests.get(f"{API}/actor-runs/{run['id']}", headers=_headers(), timeout=30).json()["data"]
    if run["status"] != "SUCCEEDED":
        raise RuntimeError(f"Apify {actor} run {run['id']} ended {run['status']}")
    items, off = [], 0
    while True:
        page = requests.get(f"{API}/datasets/{run['defaultDatasetId']}/items",
                            params={"clean": "true", "offset": off, "limit": 1000},
                            headers=_headers(), timeout=60).json()
        items += page
        if len(page) < 1000:
            break
        off += 1000
    cost = run.get("usageTotalUsd")
    print(f"[apify] {actor}: {len(items)} items, cost ${cost}")
    return items


# ------------------------------------------------------------- normalise
def norm_instagram(x: dict) -> dict:
    mi = x.get("musicInfo") or {}
    return {
        "platform": "instagram", "id": x.get("shortCode"), "url": x.get("url"),
        "date": (x.get("timestamp") or "")[:10], "timestamp": x.get("timestamp"),
        "plays": x.get("videoPlayCount") or x.get("videoViewCount"),
        "views": x.get("videoViewCount"), "likes": x.get("likesCount"),
        "comments": x.get("commentsCount"), "shares": x.get("sharesCount"),
        "saves": None, "duration": x.get("videoDuration"),
        "caption": x.get("caption"), "hashtags": x.get("hashtags"),
        "video_url": x.get("videoUrl"), "thumb_url": x.get("displayUrl"),
        "sound": {"title": mi.get("song_name"), "artist": mi.get("artist_name"),
                  "original": mi.get("uses_original_audio"), "audio_id": mi.get("audio_id")},
        "product_type": x.get("productType"), "trial": None,
    }


def norm_tiktok(x: dict) -> dict:
    mm = x.get("musicMeta") or {}
    vm = x.get("videoMeta") or {}
    return {
        "platform": "tiktok", "id": str(x.get("id")), "url": x.get("webVideoUrl"),
        "date": (x.get("createTimeISO") or "")[:10], "timestamp": x.get("createTimeISO"),
        "plays": x.get("playCount"), "views": x.get("playCount"), "likes": x.get("diggCount"),
        "comments": x.get("commentCount"), "shares": x.get("shareCount"),
        "saves": x.get("collectCount"), "duration": vm.get("duration"),
        "caption": x.get("text"), "hashtags": [h.get("name") for h in x.get("hashtags") or []],
        "video_url": None, "thumb_url": vm.get("coverUrl") or vm.get("originalCoverUrl"),
        "sound": {"title": mm.get("musicName"), "artist": mm.get("musicAuthor"),
                  "original": mm.get("musicOriginal"), "audio_id": mm.get("musicId"),
                  "link": f"https://www.tiktok.com/music/x-{mm.get('musicId')}" if mm.get("musicId") else None},
        "is_slideshow": bool(x.get("isSlideshow")), "author": (x.get("authorMeta") or {}).get("name"),
    }


# ------------------------------------------------------------- store
def load(platform: str) -> list[dict]:
    p = DATA / f"{platform}.json"
    return json.loads(p.read_text()) if p.exists() else []


def save(platform: str, posts: list[dict]):
    DATA.mkdir(exist_ok=True)
    posts = sorted({p["id"]: p for p in posts}.values(), key=lambda p: p["timestamp"] or "")
    (DATA / f"{platform}.json").write_text(json.dumps(posts, indent=1, ensure_ascii=False))


def merge(platform: str, new: list[dict]) -> int:
    old = {p["id"]: p for p in load(platform)}
    added = 0
    for p in new:
        if p["id"] not in old:
            added += 1
            old[p["id"]] = p
        else:  # keep our labels (format, frames, notes); refresh public numbers
            keep = old[p["id"]]
            for k in ("plays", "views", "likes", "comments", "shares", "saves", "video_url", "thumb_url"):
                if p.get(k) is not None:
                    keep[k] = p[k]
    save(platform, list(old.values()))
    return added


def newest_date(platform: str) -> str | None:
    ds = [p["date"] for p in load(platform) if p.get("date")]
    return max(ds) if ds else None


def scrape_instagram(full: bool = False, cap_usd: float = 6.0, limit: int = 1000):
    inp = {"username": [IG_HANDLE], "resultsLimit": limit, "includeSharesCount": True}
    since = None if full else newest_date("instagram")
    if since:
        inp["onlyPostsNewerThan"] = (dt.date.fromisoformat(since) - dt.timedelta(days=1)).isoformat()
    items = [norm_instagram(x) for x in run_actor("apify/instagram-reel-scraper", inp, cap_usd)
             if x.get("shortCode")]
    return merge("instagram", items), len(items)


def mark_trials(cap_usd: float = 3.0, since: str | None = None):
    """Second pass with skipTrialReels: reels missing from it are trial reels."""
    inp = {"username": [IG_HANDLE], "resultsLimit": 1000, "skipTrialReels": True}
    if since:
        inp["onlyPostsNewerThan"] = since
    regular = {x.get("shortCode") for x in run_actor("apify/instagram-reel-scraper", inp, cap_usd)}
    posts = load("instagram")
    for p in posts:
        if since and p["date"] < since:
            continue
        p["trial"] = p["id"] not in regular
    save("instagram", posts)


def scrape_tiktok(full: bool = False, cap_usd: float = 3.0, limit: int = 1500, handle=TT_HANDLE):
    inp = {"profiles": [handle], "resultsPerPage": limit, "profileSorting": "latest",
           "shouldDownloadCovers": False, "shouldDownloadVideos": False}
    since = None if full else newest_date("tiktok")
    if since:
        inp["oldestPostDateUnified"] = since
    items = [norm_tiktok(x) for x in run_actor("clockworks/tiktok-profile-scraper", inp, cap_usd)
             if x.get("id")]
    return merge("tiktok", items), len(items)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["usage", "instagram", "tiktok", "trials", "weekly"])
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--cap", type=float)
    a = ap.parse_args()
    if a.what == "usage":
        print(usage())
    elif a.what == "instagram":
        print(scrape_instagram(a.full, a.cap or 6.0))
    elif a.what == "tiktok":
        print(scrape_tiktok(a.full, a.cap or 3.0))
    elif a.what == "trials":
        mark_trials(a.cap or 3.0)
    elif a.what == "weekly":
        since = newest_date("instagram")
        print("instagram new:", scrape_instagram(False, a.cap or 1.0))
        if since:
            mark_trials(a.cap or 1.0, since)
        print("tiktok new:", scrape_tiktok(False, a.cap or 1.0))
