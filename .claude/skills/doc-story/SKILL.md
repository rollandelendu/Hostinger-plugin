---
name: doc-story
description: Rolland's "Doc Story" edit for a personal-story reel (his journey, a turning point, a before/after) - cut like a mini documentary - small yellow movie-style captions with red and white accent words, full-screen illustrated explainer cutaways that replace him on key lines, his b-roll inserts, punch-in zooms, and a two-act emotional score (struggle, silence, rise). Optional lock-screen cover. Use when he says "Doc Story this", "doc story", "same edit as My journey", or asks for a story/journey video edited "like last time" with illustrations and b-roll. For strategy/numbers videos use fact-flash instead.
---

# Doc Story

The edit Rolland approved on "My journey" (Dec 2026). It is not a strategy video, so it is not Fact Flash:
the eyes get variety (him, illustration, b-roll) and the music tells the story.
Reference: `edits/My journey - edit.mp4`; every file that made it is in `examples/`.

## The look

1. **Captions**: small documentary subtitles, about 50 px Inter SemiBold, centered at y 1440, a phrase
   at a time (2-6 words), soft shadow and a thin dark stroke. Colors:
   - **yellow** `#FFD23F` for most words;
   - **red** `#FF4B3A` for the hits (failing, negative, couldn't qualify, not a single one, "no", the
     CTA keyword);
   - **white** for the turning points (numbers, time, "the one thing", "changed").
   Captions stay on across illustrations and b-roll. Clean cuts between phrases, no cross-fades: they
   ghost.
2. **Illustrated cutaways**: full screen, he disappears, his voice carries on. About half the reel.
   - Pick the lines that are a *thing you can draw*: a list of stakes, a form that gets DENIED, a
     counter (30 applications), a calendar flipping, a truck being loaded, a money count-up, a chart
     that turns around, lesson cards.
   - Keep him **on camera** for the emotional lines (his face sells "not a single one of them", "the one
     thing"), the hook's first second and the CTA.
   - Design system (in `examples/my-journey-illustrations.html`):
     - near-black green background with a vignette and film grain, matching his dark-green coat;
     - warm paper `#EFE8DA`;
     - accents in the caption colors;
     - eyebrow labels in Inter 600 with wide spacing, big numbers in Instrument Serif, handwriting in
       Shadows Into Light.
   - Content stays between y 250 and 1300, so it is clear of the captions.
   - Every element lands on the word he says. Entrances overshoot slightly, the camera always pushes
     slowly (1.0 to 1.045), and counters ease out over about 1 s.
   - Callbacks work: the red falling chart from the opening returns, faded, under the rising yellow one.
3. **B-roll**: his own clips, matched to the line ("a load every week" goes over his colour-coded iPad
   schedule; "compiled everything I know" goes over him pacing with the iPad). Slow push 1.04 to 1.10 on
   the subject.
4. **Punch-in zooms** on his shots: the same as Fact Flash (snap 0.07 s in, 1.12-1.24x on the
   emotional word; slow push through the CTA).
5. **Two-act score** from the Epidemic library through Higgsfield `download_sound_effect`. This needs no
   credits; the licence is one download per track per video.
   - Act 1 (struggle): sparse melancholic bed. Used: "Designed, Drone, Musical, Ethereal, Pad,
     Beautiful, Melancholic, Sad, Shimmery" `epidemic_sound:3db8522e-1548-4189-b219-54532430cce5`,
     from 44 s in.
   - The turn: Act 1 fades out on the line before the reveal ("And finally, after three months"). The
     illustration plays in near-silence.
   - Act 2 (rise): enters on the reveal line and climbs about 3.5 dB to the end. Used: "Musical, Loop,
     Orchestra, Piano, Choir, Sentimental" `epidemic_sound:36c83161-bf40-44d0-8835-f9927b8d5197`, from
     70 s in. Dip 2.5 dB under the CTA.
   - Search for others with `search_sound_effects` ("emotional cinematic piano strings"). Profile
     loudness and brightness with ffmpeg before choosing, because you can't listen to them.
   - Generating music with `elevenlabs_music_v2_5` also works, but costs about 10 credits for 70 s.
6. **Sound design**: quiet, tied to the animation, never louder than his voice. His rule: "cinema is
   best when the viewer is not paying attention to the sound."

   | File | Epidemic ID | Use |
   |---|---|---|
   | `stamp.mp3` | `d530c5b9-3047-42fe-a06a-7c479d637b60` | DENIED stamp |
   | `paper.mp3` | `4b1eeb52-0176-4c79-b2e3-4d78d8127903` | a form or card sliding in |
   | `flip.mp3` | `aae0a758-5362-4e17-a578-8b1400b9932b` | calendar page |
   | `tick.mp3` | `844f57e0-db47-4ea9-b712-8757b37ef151` | list rows and highlights |
   | `whoosh.mp3` | `e1c4c3b0-fdd4-47c3-8339-8ddc787e8176` | into a cutaway, a truck driving in, a chart rising |
   | `pop.mp3` | `9da883ac-6b03-4df0-b8e6-cd85c7c926a5` | a badge or word popping |
   | `cash.mp3` | `6caad476-d3e4-44ad-afa1-1e9187c46bd0` | the money count-up landing |
   | `ding.mp3` | `b671d57a-4e9e-4b0b-bef3-b8753b5b4f2b` | CTA keyword |

   Prefix each ID with `epidemic_sound:`.

**"Save this video"**: every time he says it, add the `ig-save` animation (Instagram Reels screen,
finger taps the save button). Run `.claude/skills/ig-save/ig_save.py` on the rendered video before the mix.

**Do not**:
- invent numbers or facts in the illustrations; use only what he says. Generic labels ("Lesson 1") are
  fine. Tell him about any detail you added (his name on a form, for example);
- use AI camera angles;
- put text over his face.

## Steps

Work in the scratchpad, copy the scripts there, and deliver to `edits/`.

1. **Get the files** from Drive: the talking video and any b-roll. Files over 10 MB need the direct
   `drive.usercontent.google.com` curl (see fact-flash).
2. **Watch.** Run WhisperX with alignment (command in CLAUDE.md) and make contact sheets of both. Find
   his face position (the zoom anchor) and what is in the b-roll.
3. **Storyboard first.** Write a cut table of time, source (cam / illustration / b-roll) and line, and
   show it in your reply.
   - Rules: him for the hook's first second, the emotional lines and the CTA. Illustrations on the
     drawable lines. B-roll where it literally matches.
   - No stretch longer than about 8 s without his face.
4. **Illustrations.** Copy `examples/my-journey-illustrations.html` and replace the scenes. Each scene
   is a `<div class="scene" data-a=start data-b=end>`, and `seek(T)` sets every style from absolute
   video time.
   - Check the busiest frames: `node scripts/stills.js $PWD/illus/index.html stills 7.0 14.6 ...`.
   - Render: `node scripts/render_illus.js $PWD/illus/index.html $PWD/scenes [s1,s2]` (about 2 min for 8
     scenes).
5. **Spec.** Copy `examples/my-journey-spec.json`.
   - `cuts`: illustration cuts get `src: scenes/sN.mp4`; b-roll cuts get `offset` and `anchor`.
   - `zoom` and `zoom_anchor` are as in fact-flash.
   - `captions`: one string per phrase, using the transcript's own words in order (word counts must
     match). Mark red words with `^`, white with `~`. Use `_` as a placeholder for a transcript word you
     merged into the previous one (for example "beginner-friendly _").
   - `score` and `sfx`: see the top of `scripts/mix.py`.
6. **Render**:
   ```bash
   S=/home/user/Hostinger-plugin/.claude/skills/doc-story/scripts
   python3 $S/compose.py spec.json out/video.mp4      # ~3 min for 68 s
   python3 $S/mix.py spec.json out/video.mp4 out/final.mp4
   ```
7. **Check.**
   - Frames at every cut (no ghosted captions, nothing over his face).
   - `mix.py`'s voice report: under +5 dB is acceptable only in pauses between sentences.
   - Loudness about -14 to -15 LUFS.
   - Median spectral flatness about 0.30-0.35; 0.6 means static.
8. **Deliver.**
   - Re-encode with `-crf 20` if the file is over about 90 MB (GitHub's limit is 100 MB).
   - Copy to `edits/<title> - edit.mp4` and the work files to `edits/<title>/`, then commit and push.
   - Send with SendUserFile, then report the cut table, the caption colors, the music and any added
     detail.

## Cover (optional, when he asks for a thumbnail)

`examples/lock-screen-cover.html` is the "My journey" cover. It is in the style of @alessandro.marfella
(real phone UI as the hook).
- His frame is the lock-screen wallpaper, and the clock sits behind his head (depth effect).
- Notifications tell the story: the oldest at the bottom, "4y ago", the payoff on top, "now", with a
  gold glow.
- Cut him out with BiRefNet-lite ONNX (`huggingface.co/onnx-community/BiRefNet_lite-ONNX`, runs on CPU
  through onnxruntime) and render with Playwright.
- Deliver a 9:16 version plus a 3:4 grid crop.
