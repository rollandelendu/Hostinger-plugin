# The hourly run (9 AM to 3 PM Central, 7 a day)

A scheduled task fires at :45 past the hour (Central), so each reel posts
around the top of the hour. **Each run makes and posts exactly one reel.**
The number per day comes from REELS PER DAY in Settings (7), unless a dated
override in `config.REELS_PER_DAY_OVERRIDES` applies: Dec 22-26, 2026 = 10 a
day, with the task firing 8:45 AM-5:45 PM (posts 9 AM-6 PM). On Dec 27 the
schedule goes back to 8:45 AM-2:45 PM (posts 9 AM-3 PM), 7 a day. Extra runs
after the day's quota stop at prep. Every other reel (slots 0, 2, 4...) uses
a hot clip.

Work from `daily-text-reels/`. Scripts do the mechanics; you do the judgment.
Follow `CLAUDE.md`. If one step fails, still deliver what worked, and say what
failed in the first sentence of the notification. Test mode = add `"test": true`
to the plan and `--test` to deliver: no Log line, no posting.

1. **Read.** `python -m reels.run prep`. It writes `work/<date>/status.json` and
   the docs as text in `work/<date>/context/` (settings, log, catalog,
   outliers, knowledge, voice, exact_words). Read them all.
   - `paused: true` -> stop, notify "Paused in Settings", nothing else.
   - `already_done_today: true` (`reels_today` >= `reels_per_day`) -> stop:
     today's quota is done. Otherwise make ONE reel this run.
   - Several reels a day: style, template and clip still alternate against the
     latest Log line (earlier today counts); never reuse a hook from the Log,
     including today's.
   - Follow everything under NOTES FOR THE RUN.
2. **Learn from his edits.** `rolland_edits` lists reel docs from the last 7
   days where ROLLAND'S COPY differs from AS WRITTEN BY THE RUN. Write today in
   his wording style. If the difference is about wording, add one dated lesson
   to NOTES FOR THE RUN (append to the Settings doc). Design changes on one reel
   are for that reel only: no lesson.
3. **Catalog new clips.** For each item in `new_clips`:
   `python -m reels.run frames <file id>`, look at the contact sheet, give it a
   code in the existing style (BALES-09, TALK-08...), then
   `python -m reels.run catalog-add "CODE | id | folder | what's in it | best for"`.
   Code it SKIP-NN with "DON'T USE (reason)" if it has burned-in text, someone
   else's face, or copyrighted footage.
4. **Grow the Concept Library (first run of the day only, `reels_today` = 0).**
   `python -m reels.run concept-candidates` lists Rolland's recent reels that
   people engaged with and that aren't in the library yet. For his own reels,
   read the caption; for the run's reels, the on-screen text is in the reel
   doc in Drive. Add up to 3 NEW concepts (not a reworded copy of an existing
   line) with `python -m reels.run concept-add "concept | idea in plain words |
   proof and numbers | source reel codes"`. Numbers must be in the Knowledge
   Base. Skip launch/cart posts and anything with no clear idea.
5. **Write the text, then pick the clip.**
   - Pick a concept from the Concept Library (`context/concepts.txt`) and put
     its code in the plan as `"concept": "C03"`. Repeating a concept is fine:
     trial reels reach different non-followers every time (Rolland,
     2026-12-21). Favor the concepts from his approved and most-engaged reels.
     Write it in new words following the approved pattern in CLAUDE.md.
   - **Format** = `format_today` from status (classic / typed /
     caption-loop; CLAUDE.md "Loop formats"). Put it in the plan as `"format"`.
     typed: headline, blank line, then the lines that type in. caption-loop:
     only the headline on screen; the numbered information goes in the
     caption. Both: `"duration": 4.3`, optional `"clip2_id"` + `"start2"`.
   - Start from a proven angle in the Outliers doc (remake list), with footage
     like what worked, unless today is the test day (about 1 reel in 4; check the
     Log's "outlier" column: if the last 3 were all outlier-based, test).
   - Style = `style_today`. Template != `last_template`.
   - Write per CLAUDE.md. Check every number against the Knowledge Base.
   - **Cold read** (CLAUDE.md "Full context for a stranger"): read ONLY the
     on-screen text as someone who has never seen him and write in the plan
     `"cold_read": {"what_he_does": ..., "the_point": ..., "hook_link": ...}`:
     what this guy does, the one point of the reel, and how the first line
     connects to the last. If any answer needs knowledge that isn't on screen,
     rewrite the text first. Lint requires all three.
   - Caption ends with the CTA keyword plus a reason that fits this reel, like
     his approved `Comment "Access" and I'll show you exactly how it works` or
     `... and I'll send you a link to my full lesson on <topic>`. Never a bare
     `Comment "Access"`: it has to say what they get.
   - **Close** every caption like his example (CLAUDE.md "Caption close"):
     a proof line about the lessons, then `...comment the word "Access" and
     I'll send you a link.`
   - **Promo** (`promo` in status, from `config.PROMOS`): while one is
     active, the caption ends with its close, after the info. Christmas sale
     2026 (every caption Dec 22-25; the sale ends 11:59 PM Central Dec 25),
     Rolland's exact wording, as the last two lines:
     "I've sold over 9 million pounds of used clothing, and I just recorded 7
     mini courses showing you how to do this, step by step." /
     "And to celebrate the joy of Christmas, we're running our biggest sale
     ever: from Dec 22 through Dec 25 you can now get all 7 courses for just
     $47 instead of $107, if you comment "Access"."
     Price in the caption only, never on screen. Lint checks it.
   - **Hot clip or fresh** (Clip Scoreboard doc, `context/clips.txt`): when
     `hot_slot` is true (4 of the 7 daily slots), use the FIRST clip in
     `hot_clips` (least recently used) at its listed `start`, and set
     `"clip_pick": "hot"` (Log marks it [hot clip]). Same clip, same moment:
     we're testing whether the footage stops the scroll. Write the text to fit
     that footage. Otherwise set `"clip_pick": "fresh"` and pick as below.
   - Pick the clip from `work/<date>/catalog_usable.json` (no SKIP, not the last
     clip). Prefer Used Clothing. Between good matches, the lowest `uses`.
     Hot tub/lifestyle only for lines about freedom. TALK clips have Rolland
     talking: avoid for B-roll reels.
6. **Find the moment.** `python -m reels.run frames CODE`; read the contact sheet;
   choose a steady, on-topic stretch; set `start`.
7. **Sound.** AUTO-POST mode: `python -m reels.run audio` (trending, no query)
   or `python -m reels.run audio "keyword"`; pick one that fits and add it to the
   plan as `"ig_audio": {"audio_id": "...", "title": "...", "artist": "...",
   "checked": "YYYY-MM-DD", "audio_volume": 100}`. Also fill `sound` with the same
   track for the reel doc. SAVE mode: search what's trending on Instagram Reels this week
   (web search; note the date checked), favor sounds like the outliers' sounds,
   give one pick + two backups (business accounts can't use every song). If you
   can't confirm it's trending now, say so in `note`.
8. **Plan + lint + render.** Write `work/<date>/plan.json`:
   ```json
   {"date": "YYYY-MM-DD", "topic": "short topic", "template": "hook+proof",
    "style": "box", "text": "on-screen text, \\n for line breaks",
    "hook": "first sentence", "caption": "line\nline\nComment \"Access\" ...",
    "clip_id": "...", "clip_code": "BALES-03", "start": 4.0, "duration": 12.6,
    "outlier": "IG DgGBqKeRUs8 angle", "concept": "C03",
    "cold_read": {"what_he_does": "...", "the_point": "...", "hook_link": "..."},
    "sound": {"name": "", "artist": "",
    "link": "", "checked": "YYYY-MM-DD", "note": ""},
    "sound_backups": [{...}, {...}]}
   ```
   `python -m reels.run lint work/<date>/plan.json` until clean, then
   `python -m reels.run render work/<date>/plan.json`.
9. **Look at the result.** Read the three check frames (first second, middle,
   end; for loop formats 0.6 s, 2.0 s and 4.0 s: typing under way / arrow
   drawing, halfway, everything on screen). Fix text cut off, a lone word on a line, hard-to-read text, sideways
   footage, blur, or footage that doesn't match. Re-render until clean.
10. **Save.** `python -m reels.run deliver work/<date>/plan.json`: uploads the MP4
   (size-verified), creates the reel doc, appends the Log line.
11. **Post** only if `post_mode` is AUTO-POST (see POSTING.md). Always a
   **trial reel, MANUAL graduation** (non-followers only; never shared to his
   followers automatically: Rolland, 2026-12-18). `post` forces this; don't
   set `trial` to anything else.
   `python -m reels.run post work/<date>/plan.json`. It re-reads Settings,
   refuses test reels, silent reels and reels not yet saved to Drive, uploads
   the MP4 straight to Meta with the sound attached, publishes, and marks the
   Log line "posted <link>". If it fails, the reel stays saved: say so first in
   the notification. Otherwise skip.
12. **Notify** Rolland: hook, sound to add, saved or posted, links. Failures first.
