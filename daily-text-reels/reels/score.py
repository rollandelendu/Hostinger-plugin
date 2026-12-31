"""Scoreboard (which copy and which clips work) and the 80/20 pick for the next reel.

Pure arithmetic on the Log + the insights cache: the same inputs always give the same answer.
Copy is the main lever (the same clip swings from ~140 to 3,300 views depending on the text), so
copy is chosen first and the clip second.
"""
from __future__ import annotations

import datetime as dt
import io
import re
from collections import defaultdict
from statistics import median
from zoneinfo import ZoneInfo

from . import config, insights

TZ = ZoneInfo("America/Chicago")
SHEET_NAME = "Text Reels - Scoreboard"
SHEET_MIME = "application/vnd.google-apps.spreadsheet"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

# Settings doc line -> (key, default). Rolland edits the numbers in the doc.
SETTINGS = {
    "SCORE MIN REELS": ("min_reels", 3),
    "SCORE USE MULTIPLE": ("use_x", 1.5),
    "SCORE RETIRE MULTIPLE": ("retire_x", 0.6),
    "SCORE MIN AGE HOURS": ("min_age_h", 72),
    "SCORE REFRESH DAYS": ("refresh_days", 7),
    "REPURPOSE PERCENT": ("repurpose_pct", 80),
    "RETEST AT MOST 1 IN": ("retest_every", 20),
}
RECENT_PAIR = 14        # a template x clip pair rests for this many reels (2 days)
COPY_DIMS = ["template", "hook_form", "platform", "concept", "format"]


def thresholds(settings_text: str) -> dict:
    out = {}
    for line, (key, default) in SETTINGS.items():
        m = re.search(rf"^{re.escape(line)}[^:\n]*:[ \t]*([\d.]+)", settings_text or "", re.M | re.I)
        try:
            out[key] = float(m.group(1)) if m else float(default)
        except ValueError:
            out[key] = float(default)
    out["repurpose_pct"] = min(100.0, max(0.0, out["repurpose_pct"]))
    return out


# ------------------------------------------------------------------ reading a Log line
def hook_form(hook: str) -> str:
    """How the hook opens: "Don't X" (also Stop / Never / Skip / Quit), question, or statement."""
    h = hook.strip().lower().replace("’", "'")
    if re.match(r"(don't|do not|stop|never|skip|quit)\b", h):
        return "Don't X"
    first = re.match(r"[^.?!]*[.?!]?", h).group()
    return "question" if first.endswith("?") else "statement"


def platform(hook: str) -> str:
    low = hook.lower()
    hits = sorted((low.find(p), p) for p in config.PLACES if p in low)
    names = {"goodwill": "Goodwill", "ebay": "eBay", "depop": "Depop", "vinted": "Vinted", "poshmark": "Poshmark"}
    return names[hits[0][1]] if hits else "(none)"


def enrich(rows: list[dict], cache: dict, th: dict) -> list[dict]:
    """Log rows + traits + metrics. `scored` = posted and at least min_age_h old WHEN PULLED."""
    out = []
    for r in rows:
        m = re.search(r"instagram\.com/(?:reel|p)/([\w-]+)", r["post"])
        notes = r["outlier"]
        low = notes.lower()
        c = re.search(r"\bC\d{2,}\b", notes)
        x = {**r, "shortcode": m.group(1) if m else None, "hook_form": hook_form(r["hook"]),
             "platform": platform(r["hook"]), "concept": c.group() if c else "(no code)",
             "format": "caption-loop" if "caption-loop" in low else "typed" if "typed" in low else "classic",
             "scored": False, "kind": "not posted"}
        rec = cache["media"].get(x["shortcode"]) if x["shortcode"] else None
        if x["shortcode"]:
            x["kind"] = "trial" if "trial" in r["post"].lower() else "regular"
        if rec:
            # posted as a trial but now shared to feed = Rolland graduated it: followers saw it too
            if x["kind"] == "trial" and rec.get("is_shared_to_feed"):
                x["kind"] = "graduated"
            ins = rec.get("insights") or {}
            posted = insights.parse_ts(rec["timestamp"])
            x["posted"] = posted.astimezone(TZ)
            y, w, _ = x["posted"].isocalendar()
            x["week"] = f"{y}-W{w:02d}"
            x["age_h"] = (dt.datetime.fromisoformat(rec["listed_at"]) - posted).total_seconds() / 3600
            views = rec.get("total_views_count")
            x["views"] = views if views is not None else ins.get("views")
            x["shares"] = ins.get("shares", rec.get("shares_count"))
            x["likes"], x["comments"] = rec.get("like_count"), rec.get("comments_count")
            x["reposts"] = rec.get("reposts_count")
            x["reach"], x["saved"] = ins.get("reach"), ins.get("saved")
            x["interactions"] = ins.get("total_interactions")
            for key, name in (("avg_watch_s", "ig_reels_avg_watch_time"), ("total_watch_s", "ig_reels_video_view_total_time")):
                x[key] = round(ins[name] / 1000, 1) if ins.get(name) is not None else None   # Meta sends ms
            x["skip"] = ins.get("reels_skip_rate")
            x["scored"] = x["views"] is not None and x["age_h"] >= th["min_age_h"]
        out.append(x)
    # skip rate as a percentage, whichever scale Meta uses
    skips = [x["skip"] for x in out if x.get("skip") is not None]
    if skips and max(skips) <= 1:
        for x in out:
            if x.get("skip") is not None:
                x["skip"] = round(100 * x["skip"], 1)
    weeks = defaultdict(list)
    for x in out:
        if x["scored"]:
            weeks[(x["kind"], x["week"])].append(x["views"])
    for x in out:
        base = median(weeks[(x["kind"], x["week"])]) if x["scored"] else 0
        x["vs_week"] = round(x["views"] / base, 2) if base else None
    return out


# ------------------------------------------------------------------ groups and verdicts
def _med(xs):
    xs = [x for x in xs if x is not None]
    return round(median(xs), 2) if xs else None


def overall(reels: list[dict], kind="trial") -> dict:
    s = [r for r in reels if r["scored"] and r["kind"] == kind]
    return {"n": len(s), "views": _med([r["views"] for r in s]), "skip": _med([r["skip"] for r in s])}


def verdict(n, med, skip, base, th) -> tuple[str, str]:
    if n < th["min_reels"] or not base["views"]:
        return "TEST", f"only {n} scored reel{'s' * (n != 1)}"
    x = med / base["views"]
    if x <= th["retire_x"]:
        return "RETIRE", f"{x:.1f}x the overall median"
    if x >= th["use_x"]:
        if skip is None or base["skip"] is None:
            return "USE", f"{x:.1f}x the overall median (views only: no skip rate yet)"
        if skip <= base["skip"]:
            return "USE", f"{x:.1f}x the overall median, skip rate {skip:.0f}% vs {base['skip']:.0f}%"
        return "TEST", f"{x:.1f}x views, but skip rate {skip:.0f}% is above {base['skip']:.0f}%"
    return "TEST", f"in between ({x:.1f}x)"


def group(reels, key, th, kind="trial") -> list[dict]:
    """One row per value of `key` (a field name or a tuple of them), best median views first."""
    base = overall(reels, kind)
    keys = key if isinstance(key, tuple) else (key,)
    g = defaultdict(list)
    for r in reels:
        if r["scored"] and r["kind"] == kind:
            g[" x ".join(r[k] for k in keys)].append(r)
    out = []
    for name, rs in g.items():
        med, skip = _med([r["views"] for r in rs]), _med([r["skip"] for r in rs])
        v, why = verdict(len(rs), med, skip, base, th)
        out.append({"kind": kind, "name": name, "n": len(rs), "views": med, "x": round(med / base["views"], 2) if base["views"] else None,
                    "vs_week": _med([r["vs_week"] for r in rs]), "skip": skip, "watch": _med([r["avg_watch_s"] for r in rs]),
                    "classic": _med([r["views"] for r in rs if r["format"] == "classic"]), "over_1k": round(100 * sum(r["views"] > 1000 for r in rs) / len(rs)), "verdict": v, "why": why})
    return sorted(out, key=lambda r: -r["views"])


def boards(reels, th) -> dict:
    b = {d: group(reels, d, th) for d in COPY_DIMS}
    b["clip"] = group(reels, "clip_code", th)
    b["pair"] = group(reels, ("template", "clip_code"), th)
    return b


def daily(reels) -> list[dict]:
    d = defaultdict(list)
    for r in reels:
        if r["kind"] == "trial":
            d[r["date"]].append(r)
    return [{"date": k, "posted": len(v), "scored": sum(r["scored"] for r in v),
             "views": _med([r["views"] for r in v if r["scored"]]),
             "loops": sum(r["format"] != "classic" for r in v)} for k, v in sorted(d.items())]


def format_medians(reels, start, end) -> dict:
    """{format: (scored trial reels, median views)} for reels posted from start to end (dates)."""
    out = {}
    for f in ("classic", "typed", "caption-loop"):
        v = [r["views"] for r in reels if r["scored"] and r["kind"] == "trial" and r["format"] == f and start <= r["date"] <= end]
        out[f] = (len(v), _med(v))
    return out


def format_winner(reels, refreshed_at: str | None, today: str) -> str | None:
    """'classic' once it beat both short formats in every month of config.FORMAT_TEST. None = keep
    rotating (too early, numbers older than the decision day, too few reels, or classic lost a month)."""
    t = config.FORMAT_TEST
    if today < t["decide_from"] or not refreshed_at or refreshed_at[:10] < t["decide_from"]:
        return None
    for start, end in t["months"]:
        m = format_medians(reels, start, end)
        if any(n < 10 for n, _ in m.values()) or m["classic"][1] <= max(m["typed"][1], m["caption-loop"][1]):
            return None
    return "classic"


# ------------------------------------------------------------------ Google Sheet
def write_sheet(g, reels, th, cache) -> dict:
    """Rebuilds the whole Sheet (same link every time) from an xlsx through the Drive API: the
    Sheets API is off in Rolland's Google Cloud project, and this needs nothing new."""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    wb.remove(wb.active)
    color = {"USE": "C6EFCE", "RETIRE": "F8CBAD", "TEST": "FFF2CC"}

    def tab(name, head, rows, widths=()):
        ws = wb.create_sheet(name)
        ws.append(head)
        for c in ws[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="D9E1F2")
        for row in rows:
            ws.append(row)
            for c in ws[ws.max_row]:
                if c.data_type == "f":          # text that starts with "=" is never a formula here
                    c.data_type = "s"
                if c.value in color:
                    c.fill = PatternFill("solid", fgColor=color[c.value])
        ws.freeze_panes = "A2"
        for i, w in enumerate(widths):
            ws.column_dimensions[chr(65 + i)].width = w

    base = overall(reels)
    ok = cache.get("insights_permission")
    tab("Summary", ["Text Reels - Scoreboard", ""], [
        ["Refreshed", dt.datetime.fromisoformat(cache["refreshed_at"]).astimezone(TZ).strftime("%Y-%m-%d %H:%M Central")],
        ["Trial reels scored", base["n"]], ["Overall median views", base["views"]],
        ["Overall median skip rate %", base["skip"] if base["skip"] is not None else "not available"],
        ["Skip rate, watch time, reach, saves", "on" if ok else "OFF: the Meta token needs the instagram_manage_insights permission. Verdicts use views only until then."],
        ["USE", f"{th['min_reels']:g}+ reels, median views {th['use_x']:g}x the overall median or more, skip rate at or below the overall median"],
        ["RETIRE", f"{th['min_reels']:g}+ reels, median views {th['retire_x']:g}x the overall median or less"],
        ["TEST", "everything else"],
        ["Scored after", f"{th['min_age_h']:g} hours"],
        ["Change the thresholds in", "the Text Reels - Settings doc (SCORE ... lines)"],
        ["Careful", "This file is rebuilt at every refresh. Notes typed here are lost."],
        ["vs same week", "Median of (views / median views of reels posted the same week). Near 1 while the main multiple is high = that week was strong, not that copy or clip."],
        ["Classic format only", "Last column of Copy, B-roll and Pairs. The format (classic / typed / caption-loop) moves views a lot, so a template or clip used mostly in one format can look better or worse than it is."],
        ["Follows, profile visits", "Meta doesn't offer these per reel (posts and stories only)."],
    ], (34, 110))
    cols = [("Date", "date"), ("Kind", "kind"), ("Style", "style"), ("Template", "template"), ("Clip", "clip_code"), ("Hook", "hook"),
            ("Hook form", "hook_form"), ("Platform", "platform"), ("Concept", "concept"), ("Format", "format"),
            ("Views", "views"), ("vs same week", "vs_week"), ("Skip rate %", "skip"), ("Avg watch s", "avg_watch_s"),
            ("Total watch s", "total_watch_s"), ("Reach", "reach"), ("Shares", "shares"), ("Saved", "saved"), ("Likes", "likes"),
            ("Comments", "comments"), ("Reposts", "reposts"), ("Total interactions", "interactions"), ("Scored", "scored"),
            ("Notes", "outlier"), ("Sound", "sound"), ("Post", "post"), ("Video", "video"), ("Clip file id", "clip_id")]
    tab("Reels", [c[0] for c in cols],
        [["yes" if r.get(k) is True else "no" if r.get(k) is False else r.get(k) for _, k in cols] for r in reversed(reels)],
        (11, 10, 9, 18, 18, 60, 11, 11, 10, 12))
    head = ["Kind", "Group", "Name", "Reels", "Median views", "x overall", "vs same week", "Median skip %",
            "Median watch s", "% over 1,000", "Verdict", "Why", "Median views, classic format only"]
    label = {"template": "Template", "hook_form": "Hook form", "platform": "Platform in hook", "concept": "Concept",
             "format": "Format", "clip_code": "Clip"}

    def grows(key, title):
        return [[r["kind"], title, r["name"], r["n"], r["views"], r["x"], r["vs_week"], r["skip"], r["watch"], r["over_1k"],
                 r["verdict"], r["why"], r["classic"]] for kind in ("trial", "regular", "graduated") for r in group(reels, key, th, kind)]
    w = (10, 17, 34, 8, 13, 10, 13, 14, 15, 13, 10, 60, 32)
    tab("Copy", head, [row for d in COPY_DIMS for row in grows(d, label[d])], w)
    tab("B-roll", head, grows("clip_code", "Clip"), w)
    tab("Pairs", head, grows(("template", "clip_code"), "Template x clip"), w)
    tab("Daily", ["Date", "Trial reels posted", "Scored", "Median views", "Loop-format reels"],
        [[d["date"], d["posted"], d["scored"], d["views"], d["loops"]] for d in daily(reels)], (12, 18, 10, 14, 18))
    weeks, day = [], dt.date.fromisoformat(config.FORMAT_TEST["months"][0][0])
    while reels and day.isoformat() <= max(r["date"] for r in reels):
        weeks.append((day.isoformat(), (day + dt.timedelta(days=6)).isoformat()))
        day += dt.timedelta(days=7)
    tab("Formats", ["Period", "From", "To", "Classic reels", "Classic median", "Typed reels", "Typed median",
                    "Caption-loop reels", "Caption-loop median"],
        [[p, a, b, *(x for f in format_medians(reels, a, b).values() for x in f)]
         for p, (a, b) in [(f"Month {i}", m) for i, m in enumerate(config.FORMAT_TEST["months"], 1)] + [("Week", w) for w in weeks]],
        (10, 12, 12, 13, 14, 12, 13, 18, 19))
    buf = io.BytesIO()
    wb.save(buf)
    return g.put_file(SHEET_NAME, config.FOLDERS["daily"], buf.getvalue(), XLSX_MIME, SHEET_MIME)


# ------------------------------------------------------------------ the 80/20 pick
def is_test_slot(n: int, repurpose_pct: float) -> bool:
    """Spreads tests evenly: at 80% every 5th reel is a test (1-2 of 7 a day). n = reels made so far."""
    share = round((100 - repurpose_pct) * 100)      # integer math: no rounding drift
    return (n + 1) * share // 10000 > n * share // 10000


def pick(reels, th, usable, hot, concepts, last_template=None, force: str | None = None) -> dict | None:
    """What the next reel should be. None = not enough scored reels: plan the old way.
    reels = enriched Log rows, oldest first. usable = catalog clips minus SKIP and the last clip.
    force = 'repurpose' | 'test-copy' | 'test-clip' (dry runs only)."""
    base = overall(reels)
    if base["n"] < 10:
        return None
    b = boards(reels, th)
    logged = [r for r in reels if r["new_format"]]
    n = len(logged)
    by = {d: {r["name"]: r for r in rows} for d, rows in b.items()}

    def v(dim, name):
        return by[dim].get(name, {}).get("verdict", "TEST")

    def x(dim, name):
        return by[dim].get(name, {}).get("x") or 1.0

    def desc(dim, name):
        r = by[dim].get(name)
        return f"{name} [{r['verdict']}: median {r['views']:g} views over {r['n']} reels, {r['x']}x overall]" if r else f"{name} [never scored]"

    # --- proven copy: template x hook form, at least one of them USE, neither RETIRE
    templates = [t for t in config.TEMPLATES if t != last_template and v("template", t) != "RETIRE"]
    forms = [f for f in ("Don't X", "question", "statement") if v("hook_form", f) != "RETIRE"]
    combos = [(t, f) for t in templates for f in forms]
    use = [c for c in combos if "USE" in (v("template", c[0]), v("hook_form", c[1]))]
    copy_proven = bool(use)
    pool = use or [c for c in combos if min(by["template"].get(c[0], {}).get("n", 0), by["hook_form"].get(c[1], {}).get("n", 0)) >= th["min_reels"]]
    if not pool:
        return None
    # better copy runs more often, but each recent use lowers its turn, so no winner wears out
    late = logged[-RECENT_PAIR:]

    def turn(c):
        t_used = sum(r["template"] == c[0] for r in late)
        f_used = sum(r["hook_form"] == c[1] for r in late)
        return x("template", c[0]) / (1 + t_used) * x("hook_form", c[1]) / (1 + f_used)
    pool.sort(key=lambda c: -turn(c))

    # --- clips. TALK clips show him talking: not for B-roll text reels
    last_use = {r["clip_code"]: i for i, r in enumerate(logged)}
    ok_clips = [c for c in usable if not c["code"].startswith("TALK")]
    codes = {c["code"]: c for c in ok_clips}
    use_clips = [c for c in codes if v("clip", c) == "USE"]
    clip_proven = bool(use_clips)
    if not use_clips:       # nothing is USE yet: the best of the rest with enough reels
        use_clips = [r["name"] for r in b["clip"] if r["name"] in codes and r["verdict"] == "TEST" and r["n"] >= th["min_reels"]][:3]
    if not use_clips:
        return None
    use_clips.sort(key=lambda c: last_use.get(c, -1))       # least recently used first: don't wear out a winner
    recent = {(r["template"], r["clip_code"]) for r in late}

    def clip_info(code):
        h = next((h for h in hot if h["code"] == code), None)
        return {"code": code, "id": codes[code]["id"], "what": codes[code]["what"], "best_for": codes[code]["best_for"],
                "score": desc("clip", code), **({"start": h["start"]} if h else {})}

    tests_done = sum(is_test_slot(i, th["repurpose_pct"]) for i in range(n))
    mode = force or ("repurpose" if not is_test_slot(n, th["repurpose_pct"]) else
                     "test-copy" if tests_done % 2 == 0 else "test-clip")

    tried = {}
    for r in logged:
        tried[r["concept"]] = tried.get(r["concept"], 0) + 1
    used_clip = {}
    for r in logged:
        used_clip[r["clip_code"]] = used_clip.get(r["clip_code"], 0) + 1
    proven_concepts = sorted((c["code"] for c in concepts if tried.get(c["code"]) and v("concept", c["code"]) != "RETIRE"),
                             key=lambda c: (v("concept", c) != "USE", -x("concept", c)))
    retired = {d: [r["name"] for r in b[d] if r["verdict"] == "RETIRE"] for d in ("template", "hook_form", "platform", "concept", "clip")}
    all_ids = {r["clip_code"]: r["clip_id"] for r in logged}
    out = {"retired_clip_ids": {all_ids[c]: c for c in retired["clip"] if c in all_ids},
           "mode": "repurpose" if mode == "repurpose" else "test", "n": n, "retired": retired,
           "basis": "views + skip rate" if base["skip"] is not None else "views only (no skip rate yet)",
           "retest_allowed": not any("retest" in r["outlier"].lower() for r in logged[-int(th["retest_every"] - 1):]) if th["retest_every"] > 1 else True}

    clips = use_clips
    if mode == "test-clip":
        fresh = [c for c in codes if v("clip", c) == "TEST" and used_clip.get(c, 0) < th["min_reels"]]
        used = [c for c in fresh if codes[c]["folder"].startswith("Used Clothing")]
        clips = sorted(used or fresh or [c for c in codes if v("clip", c) == "TEST"], key=lambda c: used_clip.get(c, 0))[:8] or use_clips

    # best copy whose pair with an allowed clip hasn't run lately, else simply the best copy
    options = [(t, f, [c for c in clips if (t, c) not in recent]) for t, f in pool]
    t, f, rested = next((o for o in options if o[2]), (*pool[0], clips))
    out.update(template=t, hook_form=f, clips=[clip_info(c) for c in rested], concepts=proven_concepts,
               copy_options=[{"template": a, "hook_form": h} for a, h in pool],
               why_copy=f"{desc('template', t)} + {desc('hook_form', f)}",
               why_clip=clip_info(rested[0])["score"])
    if not copy_proven:
        out["why_copy"] += " (no copy is USE yet: best so far)"
    if not clip_proven and mode != "test-clip":
        out["why_clip"] += " (no clip is USE yet: best so far)"

    if mode == "repurpose":
        out["label"] = "repurpose"
        out["why"] = "Proven copy in fresh words over a proven clip; the least recently used proven clip comes first."
    elif mode == "test-clip":
        out["changed"] = "clip"
        out["label"] = f"test: clip {rested[0]}"
        out["why"] = f"Proven copy, one change: a clip with fewer than {th['min_reels']:g} reels (used {used_clip.get(rested[0], 0)}x)."
    else:
        out["changed"] = "copy"
        angles = sorted((tried.get(c["code"], 0), c["code"], c["concept"]) for c in concepts if v("concept", c["code"]) == "TEST")
        if not angles:
            return {**out, "mode": "repurpose", "label": "repurpose", "why": "No untested concept left, so this test slot repurposes."}
        few = [a for a in angles if a[0] < th["min_reels"]] or angles
        out["concepts"] = [a[1] for a in few]
        out["label"] = f"test: concept {few[0][1]}"
        out["why"] = (f"Proven template, hook form and clip, one change: concept {few[0][1]} ({few[0][2]}), "
                      f"used {few[0][0]}x so far.")
    return out


def check_plan(plan: dict, p: dict) -> list[str]:
    """Lint: the plan follows the pick."""
    errs = []
    if plan.get("mode") != p["mode"]:
        errs.append(f'plan needs "mode": "{p["mode"]}" (status.pick, the 80/20 split)')
    retest = bool(plan.get("retest"))
    if p["mode"] == "test" and not retest and plan.get("changed") != p.get("changed"):
        errs.append(f'plan needs "changed": "{p.get("changed")}": the one new thing in this test')
    if retest and (p["mode"] != "test" or not p["retest_allowed"]):
        errs.append("a retest of something RETIRED only fits a test slot, at most 1 in 20 reels")
    form = hook_form(plan.get("hook", ""))
    combo = {"template": plan.get("template"), "hook_form": form}
    if retest:
        return errs
    if combo not in p["copy_options"]:
        errs.append(f'copy "{combo["template"]}" + "{form}" hook is not proven: use one of ' +
                    "; ".join(f'{c["template"]} + {c["hook_form"]}' for c in p["copy_options"]))
    ids = {c["id"]: c["code"] for c in p["clips"]}
    if plan.get("clip_id") not in ids:
        errs.append(f"clip must be one of status.pick.clips: {', '.join(ids.values())}")
    if plan.get("clip2_id") in p["retired_clip_ids"]:
        errs.append(f"second clip {p['retired_clip_ids'][plan['clip2_id']]} is RETIRED")
    if p["concepts"] and plan.get("concept") not in p["concepts"]:
        what = "the one thing being tested is the concept" if p.get("changed") == "copy" else "only the clip may be new" if p["mode"] == "test" else "a repurpose uses a tried concept"
        errs.append(f"concept must be one of {', '.join(p['concepts'])} ({what})")
    return errs


def note(plan: dict) -> str:
    """The Log notes prefix, so results can be attributed later."""
    if plan.get("mode") == "repurpose":
        return "repurpose; "
    if plan.get("mode") == "test":
        what = (f"retest of {plan['retest']}" if plan.get("retest") else
                f"clip {plan.get('clip_code')}" if plan.get("changed") == "clip" else f"concept {plan.get('concept')}")
        return f"test: {what}; "
    return ""
