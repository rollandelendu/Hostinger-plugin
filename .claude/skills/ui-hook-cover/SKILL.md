---
name: ui-hook-cover
description: Rolland's reel cover / thumbnail look, inspired by @alessandro.marfella - him cut out of a real frame of the video, layered with a native phone UI (Screen Time card, lock screen, notifications) that is itself the hook, plus a hook line on top ("I can't believe...", "If you...", "Can I...?") in italic serif + lime highlight, with his hair overlapping the text for depth. Makes the 9:16 cover and a 3:4 profile-grid version. Use when he asks for a thumbnail, cover, "image hook", "same thumbnail look", or "thumbnail like Alessandro".
---

# UI Hook Cover

Approved Dec 2026:
- **"My journey"**: lock screen with notifications.
- **"Wasting years"**: Screen Time card.

The look comes from @alessandro.marfella: every image is a hook because he interacts with everyday phone UI (Instagram stories, a music player, a lock screen, an incoming call), and the photo has depth.

## The four layers (back to front)

1. **His real frame from the video.**
   - It is scaled up about 1.2x so his face is big and fully clear.
   - Never cover his face: eyes, nose and mouth stay fully visible.
2. **The hook line on top.**
   - Line 1: Instrument Serif Italic in white with a soft shadow (`brand-kit/fonts/InstrumentSerif-Italic.ttf`).
   - Line 2: Inter ExtraBold in black on a lime box (`#D4FF1A`), rotated -2°.
3. **The cutout of him (`cutout.png`).** It sits over the text, so the top of his hair just clips the lime box (only 20-40 px; the words must stay readable).
4. **The phone UI card over his chest.** This is the visual hook.
   - Use a real iOS look: white card, radius 46 px, Inter, system colours.
   - Ideas:
     - a Screen Time card (time wasted);
     - a lock screen with notifications (a story; see `examples/my-journey-lockscreen.html`);
     - a bank deposit or bank app;
     - an incoming call;
     - a battery or storage warning;
     - a progress bar.

## The hook line (his rule)

The text must be a hook that opens a loop, not a title. Start it with:
- **"I can't believe ..."**, e.g. "I can't believe / resellers still do this". The "this" points at the UI card. This was his pick for Wasting years.
- **"If you ..."**, e.g. "If you resell clothes, / watch this".
- **"Can I ...?"**, e.g. "Can I share a secret?"

How to write it:
- Write 3 options, one per opener.
- Render all 3 side by side.
- Recommend one, and tell him why.
- Skip any option that promises something the video doesn't say (e.g. "save you 8 hours a day" when the video never claims that).
- Keep it short:
  - serif line: 3 words or fewer, about 165 px;
  - lime line: about 4 words, about 92 px.

## Truth rule

- Every number on the UI card must come from the script. "8h+" was the low ends of "5+ hours" plus "3-5 hours".
- Items whose duration he never gave get no number.
- Never invent results, dates or amounts.

## Steps

All work happens in the scratchpad.

1. **Pick the frame.** Run:
   ```
   python3 scripts/faces.py src.mov faces.jpg
   ```
   - Choose the strongest expression that fits the hook (Wasting years: chin down, eyes up, mouth closed at 39.5 s).
   - Then check about 6 frames around it at full resolution and take the sharpest one with the mouth closed.
   - Extract it with `ffmpeg -ss T -i src.mov -frames:v 1 base.png`.
2. **Cut him out.** Run:
   ```
   python3 scripts/cutout.py base.png .
   ```
   - It downloads BiRefNet-lite once, about 224 MB, from `huggingface.co`.
   - Look at `maskchk.jpg`: the hair edges should be clean.
3. **Build the page.**
   - Copy `examples/wasting-years-cover.html` next to `base.png` and `cutout.png`.
   - Set the hook line and the card.
   - The image layers use `left:-108px; top:-384px; width:1296px; height:2304px`, i.e. 1.2x and raised. Adjust `top` until his chin clears the card and his hair just overlaps the lime box.
4. **Render the full cover.** Run:
   ```
   node scripts/shot.js cover.html cover.png
   ```
   - Check it at phone size: face clear, hook readable, card readable.
   - Fix any overlap and render again.
5. **Make the 3:4 grid version.**
   - Instagram's profile grid crops a cover to the middle 1080x1440 (y 240-1680), which cuts off the title. So make a separate layout from `examples/wasting-years-grid.html`:
     - smaller hook: serif about 120 px, lime about 70 px;
     - photo `top` about -540;
     - card scaled to 0.88 with the whole card in frame.
   - Render it with:
     ```
     node scripts/shot.js grid.html grid.png 1080 1440
     ```
6. **Deliver.**
   - Save as `edits/<title> - cover.png` and `edits/<title> - cover 3x4 grid.png`.
   - Put the HTML in `edits/<slug>/`.
   - Commit, push, and send both with SendUserFile.
   - Explain the idea in 2-3 lines: why the UI is the hook, where the numbers come from, and which frame you used.

## Don't

- Use emojis on the cover.
- Use more than 2 text lines in the hook.
- Use more than one UI card.
- Add a generic title ("Wasting years") instead of a hook.
- Put the card or text over his face.
