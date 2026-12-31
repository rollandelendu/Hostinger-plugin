"""Daily Text Reels: the mechanical steps. Claude makes the judgment calls
between them (see RUN.md).

  python -m reels.run prep            read docs, settings, log, catalog; decide style; find new clips
  python -m reels.run frames ID|CODE  cache a clip and make a contact sheet to choose a moment
  python -m reels.run catalog-add "CODE | id | folder | what | best for"
  python -m reels.run lint PLAN       check the copy against the rules
  python -m reels.run render PLAN     render the MP4 + check frames
  python -m reels.run deliver PLAN [--test]   upload (size-verified), reel doc, Log line
  python -m reels.run post-preview PLAN       show exactly what AUTO-POST would send (sends nothing)
  python -m reels.run audio [QUERY]           trending Instagram library music (Meta Audio API)
  python -m reels.run post PLAN               AUTO-POST only: publish the delivered reel with its sound
  python -m reels.run score                   refresh Instagram numbers + the Scoreboard Sheet
  python -m reels.run pick                    dry run: the next pick, plus an example of each kind
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import traceback
from pathlib import Path
from zoneinfo import ZoneInfo

from . import dynamic, cache, config, render, score
from .config import DOCS, FOLDERS, WORK, LOGS

TZ = ZoneInfo("America/Chicago")


def today() -> str:
    return dt.datetime.now(TZ).date().isoformat()


def runlog(event: str, **kw):
    LOGS.mkdir(exist_ok=True)
    rec = {"ts": dt.datetime.now(TZ).isoformat(timespec="seconds"), "event": event, **kw}
    with open(LOGS / f"{today()[:7]}.jsonl", "a") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def state() -> dict:
    return json.loads(config.STATE_FILE.read_text()) if config.STATE_FILE.exists() else {}


def save_state(s: dict):
    config.STATE_FILE.write_text(json.dumps(s, indent=1))


def google():
    from .gapi import Google
    return Google()


# ------------------------------------------------------------------ parsing
def settings_from(text: str) -> dict:
    s = {"raw": text}
    for key in ("PAUSE", "POST MODE", "CURRENT CTA", "REELS PER DAY"):
        m = re.search(rf"^{re.escape(key)}[^:\n]*:[ \t]*(.*)$", text, re.M | re.I)
        s[key] = m.group(1).strip() if m else None
    m = re.search(r"NOTES FOR THE RUN[^\n]*\n(.*)", text, re.S | re.I)
    s["NOTES"] = m.group(1).strip() if m else ""
    pm = (s["POST MODE"] or "").strip().upper()
    s["auto_post"] = pm == "AUTO-POST"          # anything else (missing, blank, unclear) = save only
    s["paused"] = (s["PAUSE"] or "").strip().upper().startswith("Y")
    return s


def log_rows(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        parts = [p.strip().replace("\\_", "_") for p in line.split(" | ")]
        if len(parts) >= 6 and re.match(r"\d{4}-\d{2}-\d{2}$", parts[0]):
            new = len(parts) >= 10
            rows.append({"date": parts[0], "style": parts[1], "template": parts[2],
                         "clip_id": parts[3], "clip_code": parts[4], "hook": parts[5],
                         "video": parts[6] if len(parts) > 6 else "",
                         "outlier": parts[7] if new else "", "sound": parts[8] if new else "",
                         "post": parts[9] if new else (parts[7] if len(parts) > 7 else ""),
                         "new_format": new})
    return rows


def catalog_rows(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        parts = [p.strip().replace("\\_", "_") for p in line.split(" | ")]
        if len(parts) >= 5 and re.match(r"^[A-Z0-9][A-Z0-9-]*\d+$", parts[0].split()[-1] if parts[0] else ""):
            code = parts[0]
            skip = code.upper().startswith("SKIP") or "DON'T USE" in line.upper() or "DONT USE" in line.upper()
            rows.append({"code": code, "id": parts[1], "folder": parts[2], "what": parts[3],
                         "best_for": " | ".join(parts[4:]), "skip": skip})
    return rows


def split_copy(doc_text: str) -> tuple[str, str]:
    m1 = re.search(r"ROLLAND'S COPY[^\n]*\n(.*?)\nAS WRITTEN BY THE RUN", doc_text, re.S)
    m2 = re.search(r"AS WRITTEN BY THE RUN[^\n]*\n(.*?)\n(?:DETAILS|TEMPLATE:)", doc_text, re.S)
    return (m1.group(1).strip() if m1 else ""), (m2.group(1).strip() if m2 else "")


# ------------------------------------------------------------------ prep
def cmd_prep(a):
    g = google()
    d = WORK / today()
    ctx = d / "context"
    ctx.mkdir(parents=True, exist_ok=True)
    st = state()
    docs = dict(DOCS)
    if st.get("outliers_doc"):
        docs["outliers"] = st["outliers_doc"]
    if st.get("concepts_doc"):
        docs["concepts"] = st["concepts_doc"]
    if st.get("clip_scores_doc"):
        docs["clips"] = st["clip_scores_doc"]
    texts = {}
    for name, did in docs.items():
        try:
            texts[name] = g.doc_text(did)
            (ctx / f"{name}.txt").write_text(texts[name])
        except Exception as e:
            texts[name] = ""
            print(f"WARNING: could not read {name}: {e}")
    s = settings_from(texts["settings"])
    logs = log_rows(texts["log"])
    cat = catalog_rows(texts["catalog"])
    out = {"date": today(), "paused": s["paused"], "post_mode": "AUTO-POST" if s["auto_post"] else "SAVE",
           "post_mode_raw": s["POST MODE"], "cta": s["CURRENT CTA"], "notes": s["NOTES"]}

    done_today = [r for r in logs if r["date"] == today() and r["new_format"] and "test" not in r["post"].lower()]
    try:
        per_day = max(1, int(re.sub(r"\D", "", s["REELS PER DAY"] or "1") or 1))
    except ValueError:
        per_day = 1
    ov = next((o for o in config.REELS_PER_DAY_OVERRIDES if o["from"] <= today() <= o["to"]), None)
    if ov:
        per_day = ov["n"]
    out["reels_per_day"] = per_day
    out["reels_today"] = len(done_today)
    out["already_done_today"] = len(done_today) >= per_day      # today's quota is used up
    # Rolland (2026-12-21): mix loop formats into the day: classic, typed, caption-loop, repeat
    out["format_today"] = dynamic.FORMATS[len(done_today) % len(dynamic.FORMATS)]
    out["promo"] = active_promo()

    real = [r for r in logs if r["new_format"]] or logs
    last = real[-1] if real else None
    out["last_style"] = last["style"] if last else None
    out["style_today"] = "outline" if (last and last["style"].lower().startswith("box")) else "box"
    out["last_template"] = last["template"] if last else None
    out["last_clip_id"] = logs[-1]["clip_id"] if logs else None
    hot = hot_rows(texts.get("clips", ""))
    last_use = {}
    for i, r in enumerate(logs):
        last_use[r["clip_id"]] = i
    hot.sort(key=lambda h: last_use.get(h["id"], -1))   # least recently used first
    out["hot_clips"] = [h for h in hot if h["id"] != out["last_clip_id"]]
    out["hot_slot"] = bool(out["hot_clips"]) and len(done_today) % 2 == 0
    out["pick"] = None
    uses = {}
    for r in logs:
        uses[r["clip_id"]] = uses.get(r["clip_id"], 0) + 1
    out["recent_hooks"] = [r["hook"] for r in logs]
    usable = [dict(c, uses=uses.get(c["id"], 0)) for c in cat if not c["skip"] and c["id"] != out["last_clip_id"]]
    out["usable_clips"] = len(usable)
    # 80/20 from the Scoreboard. If anything here fails, plan the old way: never block a reel.
    try:
        th = score.thresholds(texts["settings"])
        ic, warn = fresh_insights(g, logs, th)
        if warn:
            out["score_warning"] = warn
        scored = score.enrich(logs, ic, th)
        if score.format_winner(scored, ic["refreshed_at"], today()):
            out["format_today"] = "classic"
            out["format_decision"] = "classic beat both 4.3 s formats two months in a row: every reel is classic now"
        out["pick"] = score.pick(scored, th, usable, hot,
                                 concept_rows(texts.get("concepts", "")), out["last_template"])
    except Exception as e:
        out["score_warning"] = f"scoreboard unavailable, plan the old way: {e}"
        runlog("score_failed", error=str(e), trace=traceback.format_exc()[-1500:])
    if out["pick"]:
        out["hot_slot"] = False         # the Scoreboard now decides the clip; hot rows only give the start time
    (d / "catalog_usable.json").write_text(json.dumps(usable, indent=1, ensure_ascii=False))

    # new clips not in the catalog (Memes never used)
    known = {c["id"] for c in cat}
    vids = g.walk_videos(FOLDERS["brolls"], "B-Rolls", skip_ids={FOLDERS["memes"]})
    new = [{"id": v["id"], "name": v["name"], "folder": v["folder"].replace("B-Rolls/", ""),
            "mb": round(int(v.get("size", 0)) / 1e6, 1)} for v in vids if v["id"] not in known]
    out["new_clips"] = new
    out["big_clips_over_100mb"] = [{"id": v["id"], "name": v["name"], "mb": round(int(v.get("size", 0)) / 1e6)}
                                   for v in vids if int(v.get("size", 0)) > 100e6]
    (d / "all_clips.json").write_text(json.dumps(vids, indent=1))

    # learn from Rolland's edits: reel docs changed in the last 7 days
    since = (dt.datetime.utcnow() - dt.timedelta(days=7)).strftime("%Y-%m-%dT%H:%M:%S")
    edits = []
    for f in g.list_children(FOLDERS["daily"], f"mimeType = 'application/vnd.google-apps.document' and modifiedTime > '{since}' and name contains 'Text Reel -'"):
        try:
            mine, run = split_copy(g.doc_text(f["id"]))
        except Exception:
            continue
        if mine and run and mine.strip() != run.strip():
            edits.append({"doc": f["name"], "rolland": mine, "run": run})
    out["rolland_edits"] = edits
    (d / "status.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    runlog("prep", **{k: v for k, v in out.items() if k not in ("recent_hooks", "new_clips", "big_clips_over_100mb", "notes")},
           new_clips=len(new))
    print(json.dumps({k: v for k, v in out.items() if k != "recent_hooks"}, indent=1, ensure_ascii=False))
    print(f"\ncontext docs in {ctx}")


# ------------------------------------------------------------------ scoreboard + 80/20 pick
def refresh_scoreboard(g, logs, th, ic=None) -> tuple[dict, str | None, dict | None]:
    """Pull live numbers, save the cache, rebuild the Sheet. Returns (cache, warning, sheet)."""
    from . import insights
    ic = insights.refresh(ic or insights.load(g), with_shortcodes(logs))
    warn, sheet = [], None
    if not ic["insights_permission"]:
        warn.append("Meta token lacks instagram_manage_insights: views only, no skip rate")
    try:
        insights.save(g, ic)
    except Exception as e:
        warn.append(f"insights cache not saved to Drive: {e}")
    try:
        sheet = score.write_sheet(g, score.enrich(logs, ic, th), th, ic)
    except Exception as e:
        warn.append(f"Scoreboard Sheet not updated: {e}")
    runlog("score", media=len(ic["media"]), warnings=warn)
    return ic, "; ".join(warn) or None, sheet


def with_shortcodes(logs) -> list[dict]:
    out = []
    for r in logs:
        m = re.search(r"instagram\.com/(?:reel|p)/([\w-]+)", r["post"])
        if m:
            out.append({**r, "shortcode": m.group(1)})
    return out


def fresh_insights(g, logs, th) -> tuple[dict, str | None]:
    """The cached numbers, refreshed first when older than SCORE REFRESH DAYS. A failed refresh
    keeps the old numbers."""
    from . import insights
    ic = insights.load(g)
    age = insights.age_days(ic)
    if age is not None and age <= th["refresh_days"]:
        if ic["insights_permission"]:
            return ic, None
        if not insights.has_permission(ic):
            return ic, "Meta token lacks instagram_manage_insights: views only, no skip rate"
    try:
        ic, warn, _ = refresh_scoreboard(g, logs, th, ic)
        return ic, warn
    except Exception as e:
        if age is None:
            raise
        return ic, f"refresh failed, using numbers from {ic['refreshed_at'][:10]}: {e}"


def cmd_score(a):
    g = google()
    th = score.thresholds(g.doc_text(DOCS["settings"]))
    logs = log_rows(g.doc_text(DOCS["log"]))
    ic, warn, sheet = refresh_scoreboard(g, logs, th)
    reels = score.enrich(logs, ic, th)
    base = score.overall(reels)
    print(f"{len(ic['media'])} reels pulled, {base['n']} trial reels scored. Overall median {base['views']} views, "
          f"skip rate {base['skip'] if base['skip'] is not None else 'n/a'}")
    if ic.get("missing"):
        print("in the Log but not on Instagram:", ", ".join(ic["missing"]))
    if warn:
        print("WARNING:", warn)
    for name, rows in score.boards(reels, th).items():
        print(f"\n{name}")
        for r in rows if name != "pair" else rows[:8]:
            print(f"  {r['verdict']:<7}{r['name']:<36}n={r['n']:<4}median={r['views']:<8g}x{r['x']:<6}week x{r['vs_week']:<6}"
                  f">1k={r['over_1k']}%  skip={r['skip']}  watch={r['watch']}")
    print("\ndaily (posted / median views)")
    for d in score.daily(reels):
        print(f"  {d['date']}  {d['posted']:>2} posted, {d['loops']} loops, median {d['views']}")
    if not sheet:
        sys.exit(1)
    print("\nSheet:", sheet.get("webViewLink"))


def cmd_pick(a):
    """Shows the picks. Changes nothing."""
    from . import insights
    g = google()
    st = state()
    th = score.thresholds(g.doc_text(DOCS["settings"]))
    logs = log_rows(g.doc_text(DOCS["log"]))
    ic = insights.load(g)
    if not ic.get("refreshed_at"):
        raise SystemExit("no numbers yet: run `python -m reels.run score` first")
    last = [r for r in logs if r["new_format"]][-1]
    usable = [c for c in catalog_rows(g.doc_text(DOCS["catalog"])) if not c["skip"] and c["id"] != last["clip_id"]]
    hot = hot_rows(g.doc_text(st["clip_scores_doc"])) if st.get("clip_scores_doc") else []
    concepts = concept_rows(g.doc_text(st["concepts_doc"])) if st.get("concepts_doc") else []
    reels = score.enrich(logs, ic, th)
    for title, force in (("NEXT RUN", None), ("EXAMPLE repurpose", "repurpose"),
                         ("EXAMPLE test of copy", "test-copy"), ("EXAMPLE test of a clip", "test-clip")):
        p = score.pick(reels, th, usable, hot, concepts, last["template"], force)
        print(f"\n=== {title}")
        if not p:
            print("not enough scored reels: the run plans the old way")
            continue
        print(f"  {p['label']}  ({p['basis']})\n  why:  {p['why']}\n  copy: {p['why_copy']}")
        for c in p["clips"][:4]:
            print(f"  clip: {c['score']}  start {c.get('start', 'pick from frames')}  {c['what'][:60]}")
        print(f"  concepts: {', '.join(p['concepts'][:8])}")
    n = p["n"] if p else 0
    print("\nnext 20 slots:", " ".join("T" if score.is_test_slot(n + i, th["repurpose_pct"]) else "R" for i in range(20)))


# ------------------------------------------------------------------ frames
def resolve_clip(g, ref: str) -> tuple[str, str]:
    if re.match(r"^[A-Za-z0-9_-]{20,}$", ref) and not re.match(r"^[A-Z]+-\d+$", ref):
        return ref, ref
    cat = catalog_rows(g.doc_text(DOCS["catalog"]))
    for c in cat:
        if c["code"].upper() == ref.upper():
            return c["id"], c["code"]
    raise SystemExit(f"clip {ref} not in catalog")


def cmd_frames(a):
    g = google()
    fid, code = resolve_clip(g, a.clip)
    path = cache.get_clip(g, fid)
    info = render.probe(str(path))
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    dur = float(info["format"]["duration"])
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    outdir = WORK / today() / "frames" / code
    outdir.mkdir(parents=True, exist_ok=True)
    n = 12
    step = dur / n
    sheet = outdir / "contact.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-vf",
                    f"fps=1/{step:.3f},scale=270:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=6x2",
                    "-frames:v", "1", str(sheet)], check=True)
    res = {"code": code, "id": fid, "local": str(path), "bytes": path.stat().st_size,
           "duration": round(dur, 2), "w": v["width"], "h": v["height"], "rotation": rot,
           "contact_sheet": str(sheet), "seconds_per_tile": round(step, 2)}
    print(json.dumps(res, indent=1))


def cmd_catalog_add(a):
    g = google()
    line = a.line.strip()
    if len(line.split(" | ")) < 5:
        raise SystemExit("format: CODE | Drive file id | folder | what's in it | best for")
    g.doc_append(DOCS["catalog"], "\n" + line + "\n")
    runlog("catalog_add", line=line)
    print("added:", line)


# ------------------------------------------------------------------ lint
def lint(plan: dict, status: dict | None = None) -> list[str]:
    errs = []
    text = plan["text"]
    alltext = text + "\n" + plan.get("caption", "")
    for pat, why in config.BANNED:
        for m in re.finditer(pat, alltext, re.I):
            errs.append(f"banned wording '{m.group()}': {why}")
    fmt = plan.get("format", "classic")
    words = render.word_count(text)
    if fmt not in dynamic.FORMATS:
        errs.append(f"format must be one of {dynamic.FORMATS}")
    elif fmt == "classic" and not 25 <= words <= 45:
        errs.append(f"on-screen text is {words} words (needs 25-45)")
    elif fmt == "typed":
        head, rest = dynamic.split_text(text)
        if not head or len(rest) < 2:
            errs.append("typed: text needs a headline paragraph, a blank line, then 2+ lines that type in")
        if not 15 <= words <= 40:
            errs.append(f"typed: on-screen text is {words} words (needs 15-40)")
    elif fmt == "caption-loop":
        if not 6 <= words <= 20:
            errs.append(f"caption-loop: on-screen text is {words} words (needs 6-20: only the headline)")
        if "\n\n" in text.strip():
            errs.append("caption-loop: on screen is only the headline; the information goes in the caption")
        if not re.search(r"(:|👇|⤵|here'?s|caption|below)", text.lower()):
            errs.append("caption-loop: the headline must promise the info and point to the caption (end with ':' or 'Here's...')")
    if fmt in ("typed", "caption-loop") and plan.get("duration") not in (None, dynamic.LOOP_SECONDS):
        errs.append(f"{fmt}: duration must be {dynamic.LOOP_SECONDS}s (short, so it loops)")
    if status and status.get("format_today") and fmt != status["format_today"]:
        errs.append(f"format should be {status['format_today']} for this slot (rotation in RUN.md)")
    emojis = render.EMOJI_RE.findall(text)
    if len(emojis) > 2:
        errs.append(f"{len(emojis)} emojis on screen (max 2)")
    bad = [e for e in emojis if e.strip("\ufe0f") not in config.ALLOWED_EMOJI]
    if bad:
        errs.append(f"emoji not in Rolland's set: {bad}")
    first = " ".join(re.sub(r"[^\w$ ]", " ", text.lower()).split()[:12])
    if not any(p in first for p in config.PLACES):
        errs.append("no real place/platform (Goodwill bins, eBay, Depop, Vinted, Poshmark) in the first words")
    # Rolland (2026-12-21): reels with no context make no sense to a stranger.
    low = (text + "\n" + plan.get("caption", "")).lower() if fmt == "caption-loop" else text.lower()
    if "used clothing" not in low and not ("thrift store" in low and "load" in low):
        errs.append("no context: the on-screen text must say what this is about in plain words "
                    "(used clothing, or thrift stores + truckloads) so a stranger can follow it")
    if not re.match(r"^C\d{2,}$", str(plan.get("concept", ""))):
        errs.append('plan needs "concept": the code of the Concept Library line this reel remakes (e.g. "C03")')
    cr = plan.get("cold_read") or {}
    for k in ("what_he_does", "the_point", "hook_link"):
        if len(str(cr.get(k, "")).split()) < 5:
            errs.append(f"cold_read.{k} missing: answer it as a stranger reading only the on-screen text (see RUN.md)")
    if plan.get("template") not in config.TEMPLATES:
        errs.append(f"template must be one of {config.TEMPLATES}")
    if plan.get("style") not in config.STYLES:
        errs.append("style must be box or outline")
    cap = plan.get("caption", "")
    if "#" in cap:
        errs.append("caption has a hashtag")
    cap_emoji = [e for e in render.EMOJI_RE.findall(cap) if e not in ("📅", "🗓", "🗓️")]
    if cap_emoji:
        errs.append(f"caption emojis other than the calendar: {cap_emoji}")
    cap_lines = [l for l in cap.splitlines() if l.strip()]
    promo_on = bool((status or {}).get("promo") or active_promo(plan.get("date")))
    if fmt == "caption-loop":
        if not 5 <= len(cap_lines) <= (19 if promo_on else 16):
            errs.append(f"caption-loop: caption has {len(cap_lines)} lines (5-15 plus the CTA: it holds the information)")
        if len([l for l in cap_lines if re.match(r"^\d+[-.)]", l.strip())]) < 3:
            errs.append('caption-loop: the caption needs the promised info as 3+ numbered points ("1-", "2-")')
    elif not 3 <= len(cap_lines) <= (10 if promo_on else 8):
        errs.append(f"caption has {len(cap_lines)} lines (3-6 of info, then the close{' with the promo' if promo_on else ''})")
    errs += cta_errors(cap_lines[-1] if cap_lines else "", (status or {}).get("cta"))
    promo = (status or {}).get("promo") or active_promo(plan.get("date"))
    errs += promo_errors(cap, promo)
    if promo and promo.get("no_price_on_screen") and re.search(r"\$\s?(47|107)\b", text):
        errs.append("promo: the course price goes in the caption only, never on screen")
    if status:
        if plan.get("template") == status.get("last_template"):
            errs.append("same template as the last reel")
        norm = lambda s: re.sub(r"\W+", " ", s.lower()).strip()
        if any(norm(plan.get("hook", "")) == norm(h) for h in status.get("recent_hooks", [])):
            errs.append("hook already in the Log")
        if status.get("pick"):
            errs += score.check_plan(plan, status["pick"])
        elif status.get("hot_slot"):
            hot = {h["id"]: h for h in status.get("hot_clips", [])}
            h = hot.get(plan.get("clip_id"))
            if not h:
                errs.append("hot-clip slot: use a HOT clip from the Clip Scoreboard (status.hot_clips; first = least recently used)")
            elif abs(float(plan.get("start", 0)) - h["start"]) > 0.5:
                errs.append(f"hot-clip slot: start {h['code']} at {h['start']}s, the moment that held viewers")
            if plan.get("clip_pick") != "hot":
                errs.append('hot-clip slot: set "clip_pick": "hot"')
        elif plan.get("clip_pick") not in ("fresh", None):
            errs.append('not a hot-clip slot: "clip_pick" should be "fresh"')
        if plan.get("clip_id") and plan.get("clip_id") == status.get("last_clip_id"):
            errs.append("same clip as the last reel")
        if plan.get("style") != status.get("style_today"):
            errs.append(f"style should be {status.get('style_today')} today (alternates)")
    want = render.reel_length(words)
    if fmt == "classic" and plan.get("duration") and abs(plan["duration"] - want) > 0.05:
        errs.append(f"length should be {want}s (words x 0.3 + 3, 7-15)")
    return errs


def active_promo(day: str | None = None) -> dict | None:
    day = day or today()
    return next((p for p in config.PROMOS if p["from"] <= day <= p["to"]), None)


def promo_errors(caption: str, promo: dict | None) -> list[str]:
    if not promo:
        return []
    low = caption.lower().replace("’", "'")
    errs = [f'promo "{promo["name"]}": caption must mention "{w}"' for w in promo["must_include"] if w not in low]
    errs += [f'promo: caption must not contain "{m.group()}"'
             for pat in promo.get("must_not_include", []) for m in [re.search(pat, low)] if m]
    return errs


def cta_keyword(cta_setting: str | None) -> str:
    m = re.search(r'["“]([^"”]+)["”]', cta_setting or "")
    return (m.group(1) if m else "Access").strip()


def cta_errors(last_line: str, cta_setting: str | None) -> list[str]:
    """Rolland (2026-12-21): a bare 'Comment "Access"' is stupid: people don't know what
    they're commenting for. The last caption line must name the keyword AND give a reason:
    what they get once they comment. His approved example:
    'Comment "Access" and I'll show you exactly how it works'."""
    kw = cta_keyword(cta_setting)
    low = re.sub(r'["“”]', "", last_line).lower().replace("’", "'")
    errs = []
    m = re.search(rf"comment (?:the word )?{re.escape(kw.lower())}\b(.*)", low)
    if not m:
        errs.append(f'caption must end with the CTA line: Comment "{kw}" and I\'ll ...')
        return errs
    rest = m.group(1)
    before = low[:m.start()]
    r = re.search(r"\b(and|so) (i'll|i will|ill|i'm going to)\b(.*)", rest)
    # the reason can also come first: "...get all 7 courses for just $47, if you comment Access"
    reason_first = len(before.split()) >= 8 and re.search(r"\b(get|send|show|access to)\b", before)
    if not reason_first and (not r or len(r.group(3).split()) < 4):
        errs.append(f'CTA gives no reason: say what they get, e.g. Comment "{kw}" and I\'ll show you '
                    f'exactly how it works / and I\'ll send you a link to my full lesson on <topic>')
    return errs


def load_plan(p) -> dict:
    return json.loads(Path(p).read_text())


def status_today():
    p = WORK / today() / "status.json"
    return json.loads(p.read_text()) if p.exists() else None


def cmd_lint(a):
    errs = lint(load_plan(a.plan), status_today())
    print("\n".join(errs) if errs else "lint: clean")
    sys.exit(1 if errs else 0)


# ------------------------------------------------------------------ render
def out_name(plan) -> str:
    topic = re.sub(r"[^\w\s-]", "", plan["topic"]).strip()[:60]
    name = f"{plan.get('date', today())} - Text Reel - {topic}"
    return name + (" (TEST)" if plan.get("test") else "")


def cmd_render(a):
    g = google()
    plan = load_plan(a.plan)
    path = cache.get_clip(g, plan["clip_id"])
    d = WORK / plan.get("date", today())
    d.mkdir(parents=True, exist_ok=True)
    out = d / (out_name(plan) + ".mp4")
    fmt = plan.get("format", "classic")
    if fmt == "classic":
        dur = plan.get("duration") or render.reel_length(render.word_count(plan["text"]))
        res = render.render(str(path), plan["text"], plan["style"], str(out), float(plan.get("start", 0)),
                            dur, plan.get("music_local"))
        res["frames"] = render.frames(str(out), str(d / "check"))
    else:
        clip2 = str(cache.get_clip(g, plan["clip2_id"])) if plan.get("clip2_id") else None
        res = dynamic.render_loop(fmt, str(path), plan["text"], plan["style"], str(out),
                                  float(plan.get("start", 0)), clip2, float(plan.get("start2", 0)))
        # typed: start of typing, middle, everything on screen; caption-loop: arrow drawing, drawn, end
        res["frames"] = render.frames(str(out), str(d / "check"), [0.6, 2.0, 4.0])
    res["out"] = str(out)
    res["source_bytes"] = path.stat().st_size
    runlog("render", out=str(out), **{k: res[k] for k in ("duration", "bytes", "safe", "font_px", "style")})
    print(json.dumps(res, indent=1, ensure_ascii=False))


# ------------------------------------------------------------------ deliver
def reel_doc_text(plan, video, status) -> str:
    s = plan["sound"]
    b = plan.get("sound_backups", [])
    def snd(x):
        return f"{x.get('name')} - {x.get('artist')} - {x.get('link') or 'no link'}"
    lines = [out_name(plan), "",
             f"VIDEO IN DRIVE: {video['webViewLink']}",
             f"Size: {video['verified_bytes']:,} bytes (matches the local file)", "",
             f"SOUND TO ADD (trending check done {s.get('checked')}): {snd(s)}",
             ]
    ia = plan.get("ig_audio")
    if ia and status and status.get("post_mode") == "AUTO-POST":
        lines[-1] = (f"SOUND (attached by auto-post from Instagram's trending library, checked {ia.get('checked')}): "
                     f"{ia.get('title')} - {ia.get('artist')} (audio id {ia.get('audio_id')})")
    if s.get("note"):
        lines.append(f"Note: {s['note']}")
    for i, x in enumerate(b[:2], 1):
        lines.append(f"Backup {i}: {snd(x)}")
    lines += ["", "POSTING STEPS",
              "Instagram: 1- Download the MP4 from the link above to your phone. 2- Instagram > + > Reel > pick the video. "
              "3- Tap the music note, search the sound above (use a backup if your account can't use it), set its volume, and keep the clip's own audio at 0 (it's silent). "
              "4- Paste the caption below. 5- Post as a trial reel first if you're testing, then as a regular reel.",
              "TikTok: 1- Download the MP4. 2- TikTok > + > Upload > pick the video. 3- Add sound > search the sound above. "
              "4- Paste the caption below. 5- Post.", "",
              "CAPTION", plan["caption"], "",
              "ROLLAND'S COPY (edit here)", plan["text"], "",
              "AS WRITTEN BY THE RUN (don't edit)", plan["text"], "",
              "DETAILS",
              f"Format: {plan.get('format', 'classic')}", f"Template: {plan['template']}", f"Style: {plan['style']}",
              f"Clip: {plan['clip_code']} ({plan['clip_id']})",
              f"Start: {plan.get('start', 0)}s   Length: {plan.get('duration')}s",
              f"Based on: {plan.get('outlier') or 'test'}",
              f"Post mode at run time: {status.get('post_mode') if status else 'unknown'}"]
    return "\n".join(lines) + "\n"


def log_notes(plan) -> str:
    """repurpose / test: <what changed>, then the angle, always with the concept code (the Scoreboard reads both)."""
    n = score.note(plan) + (plan.get("outlier") or ("" if plan.get("mode") else "test"))
    c = str(plan.get("concept") or "")
    if c and not re.search(rf"\b{re.escape(c)}\b", n):
        n += f", concept {c}"
    fmt = plan.get("format", "classic")
    if fmt != "classic" and fmt not in n.lower():
        n += f", {fmt}"
    return n.replace(" | ", " / ").replace("\n", " ").replace("; ,", ";").strip()


def cmd_deliver(a):
    g = google()
    plan = load_plan(a.plan)
    plan["test"] = plan.get("test") or a.test
    status = status_today() or {}
    if status.get("already_done_today") and not plan["test"] and not a.force:
        raise SystemExit("today's REELS PER DAY are already in the Log; not making another (use --force if Rolland asked)")
    errs = lint(plan, None)
    if errs and not a.allow_lint:
        raise SystemExit("lint failed:\n" + "\n".join(errs))
    d = WORK / plan.get("date", today())
    mp4 = d / (out_name(plan) + ".mp4")
    if not mp4.exists():
        raise SystemExit(f"render first: {mp4} missing")
    report = {"hook": plan["hook"], "sound": plan["sound"], "saved": False, "posted": False, "errors": []}
    try:
        video = g.upload_verified(mp4, FOLDERS["daily"], mp4.name)
        report.update(saved=True, video_link=video["webViewLink"], video_id=video["id"], bytes=video["verified_bytes"])
        runlog("upload", file=video["id"], bytes=video["verified_bytes"], test=plan["test"])
    except Exception as e:
        report["errors"].append(f"upload failed: {e}")
        runlog("upload_failed", error=str(e))
        print(json.dumps(report, indent=1, ensure_ascii=False))
        sys.exit(1)
    try:
        doc = g.doc_create(out_name(plan), FOLDERS["daily"], reel_doc_text(plan, video, status))
        report["doc_link"] = doc.get("webViewLink") or f"https://docs.google.com/document/d/{doc['id']}/edit"
    except Exception as e:
        report["errors"].append(f"reel doc failed: {e}")
    sound = f"{plan['sound'].get('name')} - {plan['sound'].get('artist')}"
    post_status = "TEST, not logged" if plan["test"] else ("saved" if not plan.get("post_link") else f"posted {plan['post_link']}")
    line = " | ".join([plan.get("date", today()), plan["style"], plan["template"], plan["clip_id"], plan["clip_code"],
                       plan["hook"].replace("\n", " "), video["webViewLink"],
                       log_notes(plan) + (" [hot clip]" if plan.get("clip_pick") == "hot" else ""),
                       sound, post_status])
    report["log_line"] = line
    if not plan["test"]:
        try:
            g.doc_append(DOCS["log"], "\n" + line + "\n")
            report["logged"] = True
        except Exception as e:
            report["errors"].append(f"log append failed: {e}")
    runlog("deliver", **{k: v for k, v in report.items() if k != "sound"})
    (d / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, indent=1, ensure_ascii=False))


def _post_audio(plan) -> dict | None:
    a = plan.get("ig_audio")
    if not a or not a.get("audio_id"):
        return None
    return {"audio_id": str(a["audio_id"]), "audio_volume": int(a.get("audio_volume", 100)),
            "video_volume": int(a.get("video_volume", 1))}


def _post_payload(plan) -> dict:
    return {"api": "Meta Graph API (Facebook Login), not Windsor",
            "ig_user": "17841445679824324",
            "1_create_container": {"media_type": "REELS", "video_url": "<temporary Drive copy, anyone-with-link, deleted after>",
                                   "caption": plan["caption"], "share_to_feed": True, "thumb_offset": 500,
                                   "audio_configuration": _post_audio(plan),
                                   "trial_params": {"graduation_strategy": TRIAL_STRATEGY}},
            "2_upload": "Meta fetches the temp copy (sound + trial only work on this route)",
            "3_wait": "container status_code FINISHED",
            "4_publish": "media_publish creation_id=<container>",
            "sound": plan.get("ig_audio")}


# Rolland (2026-12-18): every auto-post is a trial reel (non-followers only) and is NEVER
# shared to followers automatically. MANUAL = only he can graduate it, in the app.
# Never use SS_PERFORMANCE (that auto-shares trials that do well).
TRIAL_STRATEGY = "MANUAL"


def post_via_temp_copy(g, mp4, plan, audio, do_publish=True) -> dict:
    """Meta only honors sound + trial when it fetches the video from a link, so put a temporary
    copy in Drive (anyone-with-link), let Meta pull it, then delete the copy."""
    from . import meta
    tmp_folder = g.create_folder("_posting temp (auto-deleted)", FOLDERS["daily"])["id"]
    copy = g.upload_verified(mp4, tmp_folder, "post-" + mp4.name)
    try:
        url = g.share_anyone(copy["id"])
        if plan.get("trial") != TRIAL_STRATEGY:
            raise SystemExit(f"refusing to post: trial must be {TRIAL_STRATEGY}, got {plan.get('trial')!r}")
        return meta.post_reel(mp4, plan["caption"], audio, trial=plan.get("trial"),
                              video_url=url, do_publish=do_publish)
    finally:
        try:
            g.delete(copy["id"])
        except Exception as e:
            runlog("temp_copy_delete_failed", file=copy["id"], error=str(e))


def cmd_post_test(a):
    """Everything a post does except publishing: temp copy, container with sound + trial,
    wait for FINISHED, delete the copy. Nothing appears on Instagram."""
    plan = load_plan(a.plan)
    plan["trial"] = TRIAL_STRATEGY
    audio = _post_audio(plan)
    if not audio:
        raise SystemExit("no ig_audio in the plan")
    mp4 = WORK / plan.get("date", today()) / (out_name(plan) + ".mp4")
    r = post_via_temp_copy(google(), mp4, plan, audio, do_publish=False)
    print(json.dumps(r, indent=1))
    print("NOT PUBLISHED.")


def cmd_post_preview(a):
    """What AUTO-POST would send. Sends nothing."""
    plan = load_plan(a.plan)
    print(json.dumps(_post_payload(plan), indent=1, ensure_ascii=False))
    if not _post_audio(plan):
        print("\nWARNING: no ig_audio in the plan; AUTO-POST refuses to post a silent reel.")
    print("\nNOT SENT.")


def cmd_post(a):
    """Publish today's delivered reel to Instagram with its library sound. Only in AUTO-POST mode."""
    from . import meta
    plan = load_plan(a.plan)
    if plan.get("test"):
        raise SystemExit("test reel: never published")
    g = google()
    live = settings_from(g.doc_text(DOCS["settings"]))      # re-read right before posting
    if not live["auto_post"]:
        raise SystemExit(f"POST MODE is '{live['POST MODE']}', not AUTO-POST: not posting (saved only)")
    if live["paused"]:
        raise SystemExit("paused in Settings: not posting")
    audio = _post_audio(plan)
    if not audio:
        raise SystemExit("no ig_audio in the plan: never post silent")
    plan["trial"] = TRIAL_STRATEGY      # Rolland: always a trial reel, never auto-shared to followers
    d = WORK / plan.get("date", today())
    rep_path = d / "report.json"
    report = json.loads(rep_path.read_text()) if rep_path.exists() else {}
    if not report.get("saved"):
        raise SystemExit("deliver first: the reel must be saved and size-verified in Drive before posting")
    if report.get("posted"):
        raise SystemExit(f"already posted: {report.get('post_link')}")
    mp4 = d / (out_name(plan) + ".mp4")
    errs = lint(plan, None)
    if errs:
        raise SystemExit("lint failed:\n" + "\n".join(errs))
    try:
        m = post_via_temp_copy(g, mp4, plan, audio)
    except Exception as e:
        runlog("post_failed", error=str(e))
        report.setdefault("errors", []).append(f"post failed: {e}")
        rep_path.write_text(json.dumps(report, indent=1, ensure_ascii=False))
        raise SystemExit(f"post failed (reel stays saved in Drive): {e}")
    link = m.get("permalink") or f"media {m.get('id')}"
    report.update(posted=True, post_link=link, media_id=m.get("id"))
    runlog("posted", media=m.get("id"), link=link, audio=plan.get("ig_audio"))
    line = report.get("log_line")
    if line:
        prefix = line.rsplit(" | ", 1)[0]
        try:
            if not g.doc_replace_line(DOCS["log"], prefix, prefix + f" | posted trial {link}"):
                report.setdefault("errors", []).append("log line not found to mark posted")
        except Exception as e:
            report.setdefault("errors", []).append(f"log update failed: {e}")
    rep_path.write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, indent=1, ensure_ascii=False))


def cmd_audio(a):
    """Trending (or searched) Instagram library music this account can attach."""
    from . import meta
    rows = meta.trending_audio("music", a.query or None)
    for r in rows[:a.n]:
        print(json.dumps({k: r.get(k) for k in ("audio_id", "title", "display_artist", "duration_in_ms",
                                                 "is_ads_eligible", "on_platform_audio_preview_link")},
                         ensure_ascii=False))


# ------------------------------------------------------------------ clip scoreboard
# Rolland (2026-12-22): the clip is often what stops the scroll. Reuse the B-roll (at the same
# moment) from the reels that held viewers past 3 seconds, to test whether the footage is why.
HOT_SKIP_MAX = 0.36      # skip rate in the first 3 s at or below this ...
HOT_VIEWS_MIN = 2000     # ... and at least this many views = a hot clip + start
# every other reel uses a hot clip (slots 0, 2, 4...): 4 of 7, 5 of 10; the rest are fresh

SCORE_HEADER = """TEXT REELS - CLIP SCOREBOARD
Which B-roll clip (and which moment of it) the best reels used. A HOT line is a clip + start time
whose reel held viewers past the first 3 seconds (skip rate <= 36%) and reached 2,000+ views.
4 of the 7 daily reels reuse a HOT clip from that start; the other 3 use fresh footage, so we can
see whether the footage is the reason. Rolland can add or remove lines.

Format: HOT | CLIP CODE | clip id | start seconds | best result | source reel
"""


def scoreboard_doc(g) -> str:
    st = state()
    if not st.get("clip_scores_doc"):
        doc = g.doc_create("Text Reels - Clip Scoreboard", FOLDERS["daily"], SCORE_HEADER)
        st["clip_scores_doc"] = doc["id"]
        save_state(st)
    return st["clip_scores_doc"]


def hot_rows(text: str) -> list[dict]:
    out = []
    for line in text.splitlines():
        parts = [x.strip() for x in line.split(" | ")]
        if len(parts) >= 4 and parts[0] == "HOT":
            try:
                out.append({"code": parts[1], "id": parts[2], "start": float(parts[3]),
                            "result": parts[4] if len(parts) > 4 else "", "source": parts[5] if len(parts) > 5 else ""})
            except ValueError:
                pass
    return out


# ------------------------------------------------------------------ concept library
CONCEPTS_HEADER = """TEXT REELS - CONCEPT LIBRARY
The hourly run picks each reel's concept from this list. It grows from Rolland's own reels:
the first run each day adds concepts from his recent reels that people engaged with.
Rolland can add, edit or delete lines. Repeating a concept is fine: trial reels reach
different non-followers every time. Remake the concept in new words; never copy a reel's text.

Format: CODE | concept | the idea in plain words | proof and numbers (Knowledge Base only) | source reels | added

"""


def concept_rows(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        parts = [x.strip() for x in line.split(" | ")]
        if len(parts) >= 5 and re.match(r"^C\d{2,}$", parts[0]):
            rows.append({"code": parts[0], "concept": parts[1], "idea": parts[2], "proof": parts[3],
                         "sources": parts[4], "added": parts[5] if len(parts) > 5 else ""})
    return rows


def concepts_doc(g) -> str:
    st = state()
    if not st.get("concepts_doc"):
        doc = g.doc_create("Text Reels - Concept Library", FOLDERS["daily"], CONCEPTS_HEADER)
        st["concepts_doc"] = doc["id"]
        save_state(st)
        print(f"created Concept Library doc {doc['id']} (commit state.json)")
    return st["concepts_doc"]


def cmd_concept_add(a):
    """Append one concept line. The code is assigned automatically."""
    g = google()
    did = concepts_doc(g)
    rows = concept_rows(g.doc_text(did))
    n = max([int(r["code"][1:]) for r in rows] or [0]) + 1
    parts = [x.strip() for x in a.line.split(" | ")]
    if len(parts) < 4:
        raise SystemExit("format: concept | idea in plain words | proof and numbers | source reels")
    line = " | ".join([f"C{n:02d}"] + parts[:4] + [today()])
    g.doc_append(did, line + "\n")
    runlog("concept_add", line=line)
    print(line)


def cmd_concept_candidates(a):
    """His recent reels (Meta API) that people engaged with and that aren't in the library yet.
    Read them, then add the good ones with concept-add. Saves need instagram_manage_insights on the
    token; without it the score is likes + 3 x comments."""
    from . import meta
    g = google()
    lib = g.doc_text(concepts_doc(g))
    r = meta._call("GET", f"{meta.GRAPH}/{meta.IG_USER}/media",
                   params={"fields": "id,caption,like_count,comments_count,timestamp,permalink,media_product_type",
                           "limit": a.n})
    out = []
    for m in r.get("data", []):
        code = (m.get("permalink") or "").rstrip("/").split("/")[-1]
        if not code or code in lib or m.get("media_product_type") != "REELS":
            continue
        saves = None
        try:
            ins = meta._call("GET", f"{meta.GRAPH}/{m['id']}/insights", params={"metric": "saved"}, retries=1)
            saves = ins["data"][0]["values"][0]["value"]
        except Exception:
            pass
        score = (m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0) + 4 * (saves or 0)
        if score >= a.min_score:
            out.append({"code": code, "date": m["timestamp"][:10], "score": score, "likes": m.get("like_count"),
                        "comments": m.get("comments_count"), "saves": saves, "caption": m.get("caption") or ""})
    out.sort(key=lambda x: -x["score"])
    print(json.dumps(out[:a.top], indent=1, ensure_ascii=False))
    print(f"\n{len(out)} candidates (showing {min(len(out), a.top)}). The run's own reels have their "
          "on-screen text in the matching reel doc in Drive.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prep")
    sub.add_parser("score")
    sub.add_parser("pick")
    p = sub.add_parser("frames"); p.add_argument("clip")
    p = sub.add_parser("catalog-add"); p.add_argument("line")
    p = sub.add_parser("lint"); p.add_argument("plan")
    p = sub.add_parser("render"); p.add_argument("plan")
    p = sub.add_parser("deliver"); p.add_argument("plan"); p.add_argument("--test", action="store_true")
    p.add_argument("--force", action="store_true"); p.add_argument("--allow-lint", action="store_true")
    p = sub.add_parser("post-preview"); p.add_argument("plan")
    p = sub.add_parser("post"); p.add_argument("plan")
    p = sub.add_parser("post-test"); p.add_argument("plan")
    p = sub.add_parser("audio"); p.add_argument("query", nargs="?"); p.add_argument("-n", type=int, default=15)
    p = sub.add_parser("concept-add"); p.add_argument("line")
    p = sub.add_parser("concept-candidates"); p.add_argument("-n", type=int, default=60)
    p.add_argument("--top", type=int, default=10); p.add_argument("--min-score", type=int, default=6)
    a = ap.parse_args()
    try:
        {"prep": cmd_prep, "score": cmd_score, "pick": cmd_pick, "frames": cmd_frames, "catalog-add": cmd_catalog_add, "lint": cmd_lint,
         "render": cmd_render, "deliver": cmd_deliver, "post-preview": cmd_post_preview,
         "post": cmd_post, "post-test": cmd_post_test, "audio": cmd_audio,
         "concept-add": cmd_concept_add, "concept-candidates": cmd_concept_candidates}[a.cmd](a)
    except SystemExit:
        raise
    except Exception as e:
        runlog("error", cmd=a.cmd, error=str(e), trace=traceback.format_exc()[-1500:])
        raise


if __name__ == "__main__":
    main()
