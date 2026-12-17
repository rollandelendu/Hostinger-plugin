"""Outlier math. Pure arithmetic: no judgment here.

For each post, the baseline is the median plays of the ~10 posts nearest in
time on the SAME platform (Instagram plays are never compared with TikTok
views). On Instagram, trial reels are compared with trial reels and regular
reels with regular reels.

  ratio >= 2.0      -> outlier
  1.5 <= ratio < 2  -> near miss
  ratio <= 0.5      -> flop (used to test whether a trait is really the reason)
"""
from __future__ import annotations

import statistics
from datetime import datetime

from . import scrape

N_NEAREST = 10


def _ts(p):
    return datetime.fromisoformat((p.get("timestamp") or p["date"]).replace("Z", "+00:00")).timestamp()


def baseline(posts: list[dict], i: int, n: int = N_NEAREST) -> float | None:
    me = posts[i]
    others = [p for j, p in enumerate(posts) if j != i and p.get("plays") is not None]
    if len(others) < 3:
        return None
    others.sort(key=lambda p: abs(_ts(p) - _ts(me)))
    return statistics.median(p["plays"] for p in others[:n])


def score(platform: str) -> list[dict]:
    posts = [p for p in scrape.load(platform) if p.get("plays") is not None and not p.get("is_slideshow")]
    groups = {}
    for p in posts:
        key = (platform, bool(p.get("trial"))) if platform == "instagram" else (platform, False)
        groups.setdefault(key, []).append(p)
    out = []
    for key, g in groups.items():
        g.sort(key=_ts)
        for i, p in enumerate(g):
            b = baseline(g, i)
            r = round(p["plays"] / b, 2) if b else None
            label = ("outlier" if r >= 2 else "near_miss" if r >= 1.5 else
                     "flop" if r <= 0.5 else "normal") if r is not None else "unknown"
            out.append({**p, "baseline_median": b, "x_median": r, "label": label,
                        "group": "trial" if key[1] else "regular"})
    return sorted(out, key=lambda p: p["timestamp"] or "")


if __name__ == "__main__":
    import sys
    plat = sys.argv[1] if len(sys.argv) > 1 else "instagram"
    rows = score(plat)
    for r in rows:
        if r["label"] in ("outlier", "near_miss"):
            print(f"{r['date']} {r['id']:<14} plays={r['plays']:>7} median={r['baseline_median']:>7} "
                  f"x{r['x_median']:<5} {r['label']:<9} {r.get('format', '?')}")
