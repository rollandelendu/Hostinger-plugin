---
name: fact-flash
description: Rolland's "Fact Flash" edit for a talking-head reel - one-word captions, every number or key fact flashes in blurred and fills solid on the exact word (thin lead-in line, huge bold number, italic serif accent), whoosh/pop/ka-ching sound effects, a custom music bed ducked under his voice, and punch-in zooms on the key moments. Use when he says "Fact Flash this", "fact flash", "do the Fact Flash edit", "same edit as Load to Kenya / $100k strategy", or "edit this like last time".
---

# Fact Flash

The house edit Rolland approved on "Load to Kenya" and "$100k strategy" (Dec 2026). The text
style comes from @wafa_explains' reel DgXsS_MBrys. Four layers, all synced to his words:

1. **One-word captions**: Inter Bold, about 62 px, white with a soft shadow, centered at chest height.
2. **Fact moments** for every number, money figure, key word or punchline:
   - lead-in line: Inter Regular, about 52 px, wide word spacing, each word typed in as he says it;
   - BIG line: Inter Bold, 230 px, tight tracking, auto-shrunk to 960 px wide;
   - italic accent: Instrument Serif Italic, 175 px (`brand-kit/fonts/`), overlapping the BIG line slightly.
   - The BIG and italic words show as a faint blur only **0.15 s** before he says them, then fill solid
     on the word. He rejected a longer preview: "I don't wanna see a blurred writing and already guess
     what it is."
   - A short punchline can be an italic-only block ("I was broke.", "No fluff, just math.").
   - Captions are hidden while a fact block is on screen.
3. **Sound**:
   - a whoosh on each BIG line; a ka-ching on the biggest money figures; a soft glass pop on each
     italic accent; a swish on italic-only punchlines; a notification ding on the CTA keyword;
   - a custom instrumental music bed, sidechain-ducked under his voice (sound effects alone sounded
     "awkward");
   - **re-hooks** before the facts where a viewer might scroll away (the setup line right before a
     number). His rule: "cinema is best when the viewer is not paying attention to the sound." Mix
     three devices so no single trick repeats:
     - `riser`: a violin riser climbs to the reveal word, then everything drops (music falls about
       25 dB for 0.5 s and eases back over 1.2 s). **At most 2 per video, far apart.** He said the
       risers were overused when every re-hook had one;
     - `filter`: the music is slowly muffled (low-pass) through the setup line and snaps back to
       full clarity on the word;
     - `dropout`: the music vanishes for 0.5 s on the word, then eases back; no riser;
     - a soft low `boom` on the 2-3 biggest reveals only, on any device;
   - whole reel normalized to -14 LUFS.
4. **Punch-in zooms**: snap in (0.07 s) to 1.10-1.27x on each BIG number, hardest on the emotional
   and payoff lines. Between punches, a slow 1.00-1.05 push-in. A slow push through the CTA to the end.
   The zoom anchor is his face. Text is not zoomed.

**"Save this video"**: every time he says it, add the `ig-save` animation (Instagram Reels screen,
finger taps the save button). Run `.claude/skills/ig-save/ig_save.py` on the rendered video before the mix.

**Do not**:
- add AI camera angles; the Higgsfield/Kling side-angle B-cam failed because the lips didn't sync;
- put text over his face;
- re-grade, re-cut or reframe his footage.

## Steps

All work happens in the scratchpad; deliverables go to `edits/` in the repo.

1. **Get the video.** It is usually in Google Drive (`search_files` with `title contains '...'`).
   The connector refuses files over 10 MB. Download directly instead:
   `curl -sSL -o src.mov 'https://drive.usercontent.google.com/download?id=<FILE_ID>&export=download&confirm=t'`.
   Check the byte size matches.
2. **Transcribe with word timestamps.**
   - Run WhisperX with alignment (command in CLAUDE.md) on `ffmpeg -ac 1 -ar 16000` audio.
   - Fix mishearings: "axis" is always **ACCESS** (his CTA word).
   - Check the maths: a misheard figure must be corrected from the numbers he gives, e.g. "$21.50"
     was really 43,000 lbs x 5¢ = **$2,150**. Tell him about any correction.
3. **Check framing.** Make a 1 fps contact sheet. Find where his face ends and his chest is, then set:
   - `block_center_y`: 1180 to 1270;
   - `caption_y`: 1060 to 1120;
   - `zoom_anchor` on his face, about [540, 420-600].
   - If he leans in anywhere, a 4-line block can cover his mouth: lower it.
4. **Write `spec.json`.** Copy `examples/100k-strategy.json`.
   - Each block is `{start, end, lines: [[style, [[word, t_solid], ...]], ...]}`.
   - Styles: `eyebrow`, `big`, `italic`. `t_solid` is the word's start time from WhisperX.
   - Start a block about 0.03 s before its first word. End it at the next sentence (`null` = end of video).
   - Use `¢` for cents, and show numbers as figures ("9M", "3-4", "$0").
   - Put the biggest money figures in `cash_words`.
   - Add a `zoom` list of `[start, end, scale_from, scale_to]` segments, punching in at each BIG
     word's time.
5. **Sound effects.** Download fresh copies for every video with Higgsfield `download_sound_effect`
   (quality high). The Epidemic licence is one download per track per video. Save as:

   | File | Epidemic ID |
   |---|---|
   | `whoosh.mp3` | `epidemic_sound:e1c4c3b0-fdd4-47c3-8339-8ddc787e8176` |
   | `swish.mp3` | `epidemic_sound:93505bfe-e95d-4b5f-96aa-508d405b7013` |
   | `pop.mp3` | `epidemic_sound:9da883ac-6b03-4df0-b8e6-cd85c7c926a5` |
   | `cash.mp3` | `epidemic_sound:6caad476-d3e4-44ad-afa1-1e9187c46bd0` |
   | `ding.mp3` | `epidemic_sound:b671d57a-4e9e-4b0b-bef3-b8753b5b4f2b` |

   Fetch each from `pdn.epidemicsound.com`.
   For re-hooks, also download:

   | File | Epidemic ID |
   |---|---|
   | `riser_short.mp3` (1.3 s climb, "Orchestral String Riser 01") | `epidemic_sound:f61e58e4-dd5f-4c28-840d-28aee198e7c3` |
   | `riser_long.mp3` (2.85 s swell, "Orchestral Strings Tension Riser Swell") | `epidemic_sound:c912245c-b29b-4964-b8e4-0fd247a0ad99` |
   | `boom.mp3` ("Designed, Boom, Low Hit") | `epidemic_sound:6d82b75c-2d2f-40b3-9e1b-4d822c1173d5` |

   Most string risers in the library are horror-styled: avoid those.

   Add a `"tension"` list to the spec: `{"t": reveal_word_time, "type": "riser"|"filter"|"dropout",
   "riser": "long"|"short", "from": setup start, "boom": bool}`.
   - Choose 5-7 re-hook points: the hook number, each setup line before a key number, the
     "here's the trick" line, the biggest payoff and the CTA keyword.
   - Give `riser` (long, `from` = start of the setup line) to only the 2 biggest moments, spaced far
     apart (e.g. the turn and the final payoff/CTA). Alternate `filter` (with `from`) and `dropout`
     for the rest, never the same device twice in a row.
   - Put a boom on the 2-3 biggest only.
   - The riser's climax and the filter's snap always land on `t`.
   - The music's own build under the voice is good: he liked it "progressively getting louder".
6. **Music.** Generate a new track per video with Higgsfield `generate_audio`:
   - model `elevenlabs_music_v2_5`, `force_instrumental: true`, `batch_size: 1`,
     `duration` = video length + 2 s. About 7.5 credits; quote first with `estimate_audio_cost`.
   - Default (strategy, maths or "how it works" videos, his choice on $100k): a "cinematic
     strategy/documentary underscore, 90 BPM, tight pizzicato violin ostinato, low cello pulse, soft
     ticking percussion, subtle sub bass, sustained violins; intelligent, focused, like important
     information is being revealed; no vocals, leaves room for a voiceover".
   - Add a time map of builds before each reveal and releases on them. The AI follows the map only
     loosely; the `tension` automation gives the exact timing.
   - For a story-style reel (Load to Kenya), the 90-95 BPM hip-hop bed (warm Rhodes, soft 808) also
     worked.
   - Download from `d8j0ntlcm91z4.cloudfront.net` and set `"music"` in the spec. `music_db` -17 sits
     about 10 dB under his voice.
7. **Render and mix.**
   ```bash
   S=.claude/skills/fact-flash/scripts
   python3 $S/render.py spec.json src.mov transcript.json text.mp4   # ~80 s for 50 s of video
   python3 $S/mix.py spec.json text.mp4 final.mp4 sfx_dir
   ```
8. **Check before sending.**
   - Pull frames at each block's solid moment and at a few blur moments. Check that text is clear of
     his face and that the blur shows only just before each word.
   - Check loudness with `ebur128` (about -14 LUFS).
   - Check for static: the music must not turn to noise (median spectral flatness should match the
     last approved mix, about 0.30-0.35; 0.6 means broken audio).
   - **Check his voice is never buried.** Render with `FF_RAW=1 mix.py ... raw.wav` (un-normalized
     WAV) and compare it with his voice alone in 0.25 s windows across every riser and big reveal. He
     often drops his voice on the payoff ("3 loads for $30,000" got drowned on Kenya). Keep his voice
     at least about 5 dB above everything else. Fix a buried line with the tension `gain` (riser dB),
     no `boom` there, `word_gain` (`{"$30,000.": -7}`) and `voice_boost` (`[[start, end, dB]]`).
   - You can't listen to it: ask him to check the mix.
9. **Deliver.**
   - Copy to `edits/<title> - edit.mp4` along with the spec, then commit and push.
   - Send the file with SendUserFile.
   - Report the fact-moment table (time / lead-in / big / italic / sound), any transcript or maths
     corrections, the credits spent and the credits left (Higgsfield `balance`).

## Hosts this needs (already allowed)

- `drive.usercontent.google.com`
- `pdn.epidemicsound.com`
- `d8j0ntlcm91z4.cloudfront.net`
- `upload.higgsfield.ai`

## Optional: explainer cutaways ("add explainer scenes")

First done on "Wasting years" (Dec 2026), styled on @longevitypenguin's reel DghkvwXzg1m:
- **White full-screen scenes that replace him** on the lines that describe a process, about 35-40% of
  the runtime, never on the hook or the CTA.
- **Look:** Archivo Narrow Bold caps (`brand-kit/fonts/ArchivoNarrow.ttf`):
  - a small black lead line typed word by word, then a big orange (#DD5A1F) word;
  - black boxes with orange text and orange pills;
  - thin bracket lines with orange dots;
  - simple UI mock-ups (calendar, listing form, chart);
  - a small black running word caption at the bottom.
- Every element appears on its word.
- **Templates:** `examples/wasting-years-explainers.html`; `examples/reselling-2027-explainers.html`
  (uses a product PNG, a loop diagram and a lessons list).
  - Each scene is a `.scene` with `data-a`/`data-b`. Elements take `data-t` (the word time) and
    `data-fx`: pop, fade, up, draw, wipe, wipedown, type or slap.
  - It reads `WORDS` (a `words.js` built from the transcript) for the bottom caption.
  - Render it with `doc-story/scripts/render_illus.js page.html scenes/`.
- **On his shots, a glow meter** (one segment per step: 4 on Wasting years, 3 on Reselling 2027) at chest height fills as he reaches each step and drains
  on the payoff.
- **Compose** with `scripts/compose_explainers.py text.mp4 scenes/ video.mp4`, which hard-cuts the
  scenes in (run it last, after any reel or image overlays). Drop the Fact Flash blocks that fall inside a
  scene window so their sounds don't double up. Then run `mix.py` on `video.mp4`.
- **Extra sounds:** add `"sfx": [[kind, t, dB]]` to the spec (whoosh, swish, pop, cash, ding, stamp).
  The stamp is `epidemic_sound:d530c5b9-3047-42fe-a06a-7c479d637b60`.
- **If his face sits low in the frame,** put the blocks above his head (`block_center_y` about 390,
  `zoom_anchor` at the top of his head so punch-ins push his face down, not up into the text).
- **On a bright wall,** add `"scrim": [0, 860, 0.45]`: a soft dark band behind the text only while a
  block is up.
- **Music:** with no Higgsfield credits, Epidemic musical loops work: "Pizzicato Strings, Finding Out
  01/02" alternated, fade in over 1.8 s, `music_db` about -6 (the loops are about -25 LUFS).

## Showing other reels on screen (Reselling 2027)

When he points up at "content like this", pop in muted phone-style cards of example reels with
their view counts. Get the reels via the Apify routes in CLAUDE.md, then run
`scripts/reels_overlay.py spec.json src.mov text.mp4 video.mp4` (edit its `REELS` list:
file, word time, x, views label, platform) and mix `video.mp4` instead of `text.mp4`.
A difference key against a median clean plate of the room keeps his raised arm and hand
in front of the cards. The key ignores bright pixels, so curtain shifts don't punch through.
The reels play with no sound (`-an`).
For a still cut-out (a product PNG, e.g. the bale on "like this"), use `scripts/image_overlay.py`
(set `IMG, IT, IEND, IX, IY, IH` at the top) on the reels output. End any text block that sits where he
points just before the image pops in.

## Landscape videos (Checkout video, 1920x1080)

`render.py` reads the frame size from the source. For a 16:9 talking head, keep the framing (don't
crop to 9:16) and put the fact blocks in the empty side of the frame. On "Checkout video" that was the
dark door on the right: `block_center_x` 1690, `block_center_y` 520, `max_width` 440, `font_scale`
0.74, captions at `caption_x` 960, `caption_y` 850, `zoom_anchor` on his face [930, 330].
Split long BIG lines into two BIG lines ("MINI COURSE" / "2"), then mute the second line's whoosh
with `word_gain` -60 so one block gets one hit. For `image_overlay.py`, set `W, H` to 1920, 1080 and
`KEY_H` to 1080.
