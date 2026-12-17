"""Local clip cache with a size limit. Clips are downloaded once (resumably),
kept by Drive file id + checksum, and the least recently used are evicted when
the cache grows past CACHE_LIMIT_GB. Originals in Drive are never touched:
everything works on these local copies."""
from __future__ import annotations

import os
import time
from pathlib import Path

from .config import CACHE, CACHE_LIMIT_GB


def _usage():
    files = [p for p in CACHE.glob("*") if p.is_file() and not p.name.endswith(".part")]
    return sum(p.stat().st_size for p in files), files


def evict(keep: Path | None = None, limit_gb: float = CACHE_LIMIT_GB):
    total, files = _usage()
    files.sort(key=lambda p: p.stat().st_atime)
    for p in files:
        if total <= limit_gb * 1e9:
            break
        if keep and p == keep:
            continue
        total -= p.stat().st_size
        p.unlink()


def get_clip(g, file_id: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    m = g.meta(file_id, "id,name,size,md5Checksum")
    ext = Path(m["name"]).suffix.lower() or ".mp4"
    dest = CACHE / f"{file_id}_{(m.get('md5Checksum') or 'nomd5')[:8]}{ext}"
    if dest.exists() and dest.stat().st_size == int(m["size"]):
        os.utime(dest, (time.time(), dest.stat().st_mtime))
        return dest
    # make room first so a 700 MB clip doesn't fill the disk
    evict(limit_gb=max(0.5, CACHE_LIMIT_GB - int(m["size"]) / 1e9))
    g.download(file_id, dest, int(m["size"]))
    evict(keep=dest)
    return dest
