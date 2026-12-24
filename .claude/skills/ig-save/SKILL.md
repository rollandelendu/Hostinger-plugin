---
name: ig-save
description: Rolland's "save this video" moment - an Instagram Reels phone screen pops in playing his own clip, a finger taps the save (bookmark) button, it fills, a "Saved / View collection" toast slides up. Use EVERY TIME he says "save this video" in any reel he gives you, in every edit style (Fact Flash, Doc Story, overlays-only, cuts with overlays). Not the cream-serif "Save this video" title.
---

# IG Save (approved on "Start from scratch", Dec 2026)

His standing rule: **every time he says "save this video", use this animation**, whatever
else the edit is. Reference: `edits/Start from scratch - fact flash.mp4` at 8.4 s.

## What it looks like
- Frame dims to about 40 %. A 580x1031 phone-style Reels screen (rounded, black bezel) pops in
  centred near the top, **playing his own clip live** (from the un-texted source).
- Real Reels UI: "Reels" header + camera icon, right rail (like, comment, share, bookmark, more),
  avatar ring + @rollandelendu + Follow, one caption line (the hook / the line he's saying).
- A white finger-tap dot slides to the bookmark and taps on the word after "video"; the bookmark
  fills white with a bounce and a ripple; a "Saved · View collection" toast slides up.
- The card drops out about 0.25 s before his next sentence.
- Sounds: swish on entry (-10 dB in fact-flash `sfx`), pop on the tap.

## How
```bash
S=.claude/skills/ig-save
python3 $S/ig_save.py in.mp4 out.mp4 SAVE_T TAP_T OUT_T "caption line" screen_src.mp4
```
- `SAVE_T` = start of "Save" (WhisperX), `TAP_T` = next word after "video", `OUT_T` = next
  sentence start minus ~0.25 s. `screen_src` = the clean source (no captions) at the same timeline.
- Run it on the rendered video (e.g. Fact Flash `text.mp4`) **before** `mix.py`; audio is copied.
- Hide or end any fact block that overlaps the save window.
- `assets/save.html` is the UI (seek(t), params via the URL query).
