---
name: point-rate
description: Rolland's "Point & Rate" edit, approved on "Bad good excellent" (Dec 2026) and his favourite look - when he points up, a clip card (other people's reels or his b-roll, always muted) pops into the space above his head; a colored Liquid Glass tube fills from the bottom up to rate things (BAD red / GOOD yellow / EXCELLENT green); a 3-step progress bar; Fact Flash-style text kept on his chest below his face; sound effects only, no music. Use when he says "Point & Rate this", "same edit as Bad good excellent", "my edit look", or gives a talking video plus clips to show "when I point".
---

# Point & Rate

His favourite look so far ("I love this look so much... I might have found my edit look").
Reference: `edits/Bad good excellent - edit.mp4`. Every file that made it is in `edits/bad-good-excellent/`;
this skill's `examples/` holds its specs.

## The look (top to bottom of the frame)

1. **Clip cards, top area (y 60-670, above his head).** When he points up, a phone-shaped card pops in
   (back-out bounce, 0.3 s) and plays the clip.
   - **Clips are always muted.** He asked for this explicitly. Only his voice and the sound effects are heard.
   - Card style copies his own reel DgzxZ5LRGln:
     - white 6 px border, rounded, soft shadow;
     - a dark "Facebook"/"Instagram" tag top-left;
     - a white "▶ 1.5M views" pill bottom-left;
     - **only real numbers from the scrape; leave both out for his own b-roll.**
   - Card layouts:
     - **Hook trio**: if he lists several things at the start ("this is a bad / good / excellent way..."),
       three cards pop in one by one as he points. A colored rating label stamps onto each on its word.
     - **Point card**: one bigger card when he comes back to that item ("so the first one..."). It stays
       for that section (about 7-9 s).
     - **Duo**: card A pops, then slides left as card B pops in beside it ("a library today, a hot tub tomorrow").
     - **Green outline + ding**: the last point, the one in the CTA ("how to do *this*").
2. **Liquid Glass rating meter, top area**, on "we rate this X". His words: "a colored Liquid Glass thing
   going from down to up", not a speedometer.
   - **The tube**: a frosted glass tube (blurred, magnified, darkened backdrop; rim highlight; specular streak).
   - **The liquid**:
     - rises from the bottom with a moving wavy surface and bubbles;
     - changes color as it rises: red, then yellow, then green;
     - lands exactly on the rating word, then sloshes.
   - **The labels**: glass pills beside the tube. On landing the matching one fills with color and pops; the others dim.
   - **Extras on landing**: BAD shakes; EXCELLENT bursts confetti.
3. **Text on his chest (centre y 1450, scale 0.86)**, never over his face. It uses the fact-flash renderer:
   - a thin lead-in line;
   - a huge bold word on the exact word;
   - an italic serif accent.
4. **Progress bar (y 1700)**: three segments (red / yellow / green) labelled with the three items. Each fills as
   he starts that point.
5. **"Save this video"**: the `ig-save` animation, every time (standing rule).
6. **Zooms**: fact-flash punch-ins, kept at 1.12x or less while a card is up, so his hair stays clear of the card.

**Sound**: effects only, no music; download them fresh per video (Higgsfield `download_sound_effect`).

| Moment | Sound | Epidemic ID |
|---|---|---|
| card pops | `whoosh` (-25) | `e1c4c3b0-fdd4-47c3-8339-8ddc787e8176` |
| rating label, small accents | `pop` (-19..-25) | `9da883ac-6b03-4df0-b8e6-cd85c7c926a5` |
| big words (alternate with pop) | `swish` (-25) | `93505bfe-e95d-4b5f-96aa-508d405b7013` |
| liquid starts rising | `bubbles` (-24) | `49689e13-183b-49e5-b1e4-127201ca4eff` |
| liquid lands | `clink` (-20) | `3fd6ee42-1d8a-43df-a11e-7c69e6f39daa` |
| BAD lands | `buzz` (-36, very low) | `15fb5184-c52e-4dbf-ab44-b99879eb60ba` |
| GOOD lands | `chime` (-31) | `750b3bb7-497d-4e08-a828-198e0121bba2` |
| EXCELLENT lands | `sparkle` (-24) | `ec863bd3-4878-4ca6-9224-c8fd644a3a12` |
| money figures | `cash` (-17..-23) | `6caad476-d3e4-44ad-afa1-1e9187c46bd0` |
| CTA point and keyword | `ding` (-24..-27) | `b671d57a-4e9e-4b0b-bef3-b8753b5b4f2b` |

Prefix each ID with `epidemic_sound:`. Keep his voice at least 5 dB above everything (`mix.py ... CHECK`);
then set `gain_db` for about -14.5 LUFS.

## Steps

Work in the scratchpad and deliver to `edits/`.

### 1. Get everything

- **His video:** from Drive. **Always use the graded version** ("(graded)" in the title; ask if you can't find one).
  Over 10 MB, download with the `drive.usercontent.google.com` curl.
- **Facebook clips:** resolve share links with `apify--web-fetch`, then run
  `apivault_labs/facebook-reels-video-scraper` (`workflow: "videoUrls"`, `startUrls`). The output has `videoMp4Url`
  and `viewCount`.
- **Instagram clips:** `apify/instagram-reel-scraper` gives `videoUrl` and views.
- **His b-roll:** from Drive by title. If two files share a name, take the newest upload and say so.

### 2. Cut: use his LAST COMPLETE takes

His rule: "use my very last complete takes cos those are my best".

1. Transcribe the whole source with WhisperX and alignment (command in CLAUDE.md), and list each line's takes.
2. Distrust the whole-file transcript:
   - **Merged retakes**: WhisperX joins retakes into one "complete" line. On "Bad good excellent", the "last"
     "rate this good" take was really three false starts.
   - **Hidden repeats**: it drops repeated words, so a false start right before a take ("And I just record— And
     I just recorded") looks clean.
   - **The check**: re-transcribe short windows around each chosen take before trusting it.
3. `python3 scripts/bounds.py audio16k.wav rough.txt segs.txt`
   - It ends each take only at a real pause of 0.30 s or more, plus 0.12 s.
   - A short dip between words is not the end: the old threshold clipped "$25 pro|fit".
4. `scripts/verify_takes.sh audio16k.wav segs.txt`
   - It transcribes each segment's first and last moments **on their own**.
   - Every head must start on the first word and every tail must end on the complete last word.
   - Drop any segment that is a false start.
5. **Graded vs raw.** If you transcribed one file and cut another, cross-correlate their audio first:
   - The graded file was a constant +0.0233 s later, at 30 fps instead of 29.97.
   - `python3 scripts/cutsegs.py graded.mov segs.txt cut.mov 0.0233`
   - Then re-transcribe `cut.mov` for the text timing.

### 3. Find where he points

Make a 0.5 s contact sheet of each pointing line. He raises his marker or hand above his head.
- Pop a card about 0.1-0.2 s after his hand goes up, or on the item word.
- Drop it before the next idea.

### 4. Text

Write a fact-flash `spec.json`: the "How" part of the fact-flash skill, and `examples/bad-good-excellent-text.json`.
- Set `block_center_y: 1450`, `caption_y: 1420`, `font_scale: 0.86`, `zoom_anchor: [540, 950]`.
- Use his words only, in order. Big words in caps ("RESELLER", "AS IS", "$500K" for "half a million dollars").
- Render with `python3 ../fact-flash/scripts/render.py spec.json cut.mov transcript.json text.mp4`.

### 5. Overlays

Copy `examples/bad-good-excellent-overlay.json`. All times are on the final cut.
- `clips`: `{key: {path, label?, views?}}`.
- `hook.cards`: `[clip, pop_t, label_t]` x3, plus `hook.out`.
- `points`: `[clip, start, end]`, with an optional 4th field `"green"`.
- `duos`: `[clipA, clipB, a_t, b_t, end]`.
- `ratings`: `[start ("we rate this"), land_t (the rating word), end, level 0/1/2]`.
- `rating_labels`: three labels.
- `progress`: `{labels: [3], start, end, fills: [3]}`.

Check stills first, then render:
```bash
P=.claude/skills/point-rate/scripts
python3 $P/overlay.py overlay.json text.mp4 STILLS 1.0 27.6 47.8 72.9   # writes stills/
python3 $P/overlay.py overlay.json text.mp4 ov.mp4                       # ~4 min for 105 s
python3 .claude/skills/ig-save/ig_save.py ov.mp4 ov_s.mp4 SAVE_T TAP_T OUT_T "hook line" cut.mov
```

### 6. Mix

Copy `examples/bad-good-excellent-mix.json`; events are `[t, name, dB]`.
```bash
python3 $P/mix.py mix.json cut.mov CHECK       # voice margin: fix anything under +5 dB that isn't a pause
python3 $P/mix.py mix.json ov_s.mp4 mixed.mp4  # then ebur128; adjust gain_db to about -14.5 LUFS
ffmpeg -i mixed.mp4 -c:v libx264 -crf 20 -c:a copy -movflags +faststart final.mp4  # stay under ~90 MB
```

### 7. Check, deliver, report

- Frames at every card, meter, duo and the CTA: nothing over his face, and the text clears the progress bar.
- Copy to `edits/<title> - edit.mp4` and the specs to `edits/<slug>/`, then commit and push.
- Send with SendUserFile.
- Report the takes you chose (and any you skipped as false starts), the clip moments, and the costs
  (Apify about $0.01; sound effects are free downloads).

## If you retime after rendering

When a fix changes segment lengths (dropping a false start, extending a clipped word), every later time shifts.
- Remap with a per-segment table: new = new segment start + (old t - old segment start) + start-extension delta.
  See `edits/bad-good-excellent/tmap.py`.
- Then check the events that sat at a segment edge. Once the $25 line got longer, the meter started over "profit".

## Don't

- Play the clips' audio.
- Put text above his chest (the cards and the meter live up there) or over his face.
- Use a speedometer gauge (he replaced it with the Liquid Glass tube).
- Add music unless he asks.
- Invent view counts or labels for his own b-roll.
