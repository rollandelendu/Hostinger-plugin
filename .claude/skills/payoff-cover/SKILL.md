---
name: payoff-cover
description: Rolland's "payoff cover" thumbnail (approved Dec 2026, "Bad good excellent" cover A), inspired by @hilzuckerman - a clean frame of the video with a 3-line headline above his head (small white setup line, medium white line, huge warm-yellow payoff phrase in Poppins) that tells the viewer what they'll get from the video without giving the answer away. Use when he asks for a thumbnail/cover "like the last one", "payoff cover", "same as Bad good excellent cover", or gives you the cover text to put on a frame.
---

# Payoff Cover

The approved example is `examples/bad-good-excellent-A.png`: "10 years of selling used clothing / explained in / **90 seconds**".

## The thinking (his brief)

He wants every thumbnail to work like @hilzuckerman's:
- **It names the payoff.** Before spending any attention, the viewer knows what they'll get: "Great hooks answer these 3 questions", "Steal my December content plan", "Your 100 day personal brand roadmap".
- **It doesn't give the payoff away.** It says *that* there's an answer, not *what* the answer is: the 3 questions, the plan, the 6 rules. Curiosity does the rest.
- **It filters.** The right viewer, a used-clothing seller or someone curious about it, feels it's for them and taps. Everyone else scrolls on, which is fine.

When writing the text (if he hasn't given it):
- **Put the payoff phrase in big yellow.** That's the promise: a number, a time, a result ("90 seconds", "3 questions", "roadmap", "in 2027").
- **The white lines are the set-up.** They say who it's for or what it's about ("10 years of selling used clothing", "explained in").
- Write 2-3 options and recommend one. Never promise what the video doesn't deliver.
- If a number in the text is checkable, check it against the video. "90 seconds" on a 1:45 video is a stretch: tell him and let him choose.

## The look

- **Frame:** a clean one from the cut or graded file, never the edited file with captions and cards.
  - He looks into the camera with his eyes open and his mouth closed or relaxed.
  - His hands are low, not pointing up into the text area.
  - Plain wall above his head.
  - Scan 1 fps contact sheets, then check 0.1 s steps around your pick for blinks.
- **Text:** centred above his head, fitted to 960 px wide.
  - Line 1: Poppins SemiBold, 70 px, white.
  - Line 2: Poppins Bold, 96 px, white.
  - Line 3: Poppins Bold, 210 px, **his warm yellow `#FFC400`** (Dec 2026: "make my yellow so much warmer... I want it to stand
    out in a sea of other Reel thumbnails"). It replaces @hilzuckerman's pale `#F0DE87`, so the look is his own.
    `#FFB800` turns orange and `#FFD400` is cooler. Override with the `YEL=RRGGBB` env var only if he asks.
  - Tight tracking (-4.5%), a soft dark shadow plus a small drop shadow.
- **Placement:** the text starts at y 255, inside the 3:4 profile-grid crop (y 240-1680), so one image works for both the reel and the grid. The text bottom must stay above the top of his hair.
- **Never put text over his face.** No emojis, no extra graphics.

## Steps

```bash
python3 .claude/skills/payoff-cover/scripts/cover.py cut.mov 8.1 cover.png \
  "10 years of selling used clothing" "explained in" "90 seconds"
```

- Any line can be `""`. An optional 7th argument moves the top.
- The script prints the text bottom: compare it with where his hair starts.
- Look at the result at phone size.
- If he wants options, make a second layout: for example, the big yellow phrase first and the white lines under it, with 30 px more gap after the big line so the descenders clear.
- Save as `edits/<title> - cover.png`, commit, push and send with SendUserFile.
- Recommend one in a line or two, saying why that payoff phrase is the curiosity driver.

For the phone-UI style cover (lock screen, Screen Time card, cut-out with hair over the text), use `ui-hook-cover` instead.
