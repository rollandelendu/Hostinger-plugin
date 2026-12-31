# Daily Text Reels: Rolland's rules (never change)

Rolland Elendu (@rollandelendu) teaches people how to wholesale used clothing.
This project makes one B-roll + on-screen-text reel every morning and saves it
to his Google Drive. The daily procedure is in `RUN.md`.

## Hard rules
- Never rename, move, edit or delete his original footage. Work on local copies.
- Never publish unless the Settings doc says exactly `POST MODE (SAVE / AUTO-POST): AUTO-POST`.
  Missing, blank or unclear = save only. Never publish a test reel.
- Never put a password, token or API key in a doc, log, script, commit or message.
  Google credentials live in environment variables (GOOGLE_CLIENT_ID,
  GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN) or a local `.env` that git ignores.
- A link is not a delivery. A run counts as done only when the MP4 is in the
  Daily Text Reels folder and Drive's size equals the local file size
  (`deliver` checks this).
- Never invent a number, result or story about Rolland. Every number comes
  from the Knowledge Base. Lines tagged [CONFIRM]: skip them or use the most
  conservative figure.
- Don't touch Reel Lab or Carousel Lab files. Knowledge Base, Voice Notes and
  Exact Words are read only.
- No TikTok drafts, no Upload-Post (ignore those lines in Settings). No
  Higgsfield or any cloud video service: all editing is local ffmpeg.
- Publishing goes through Meta's Graph API (`reels/meta.py`, token in
  META_ACCESS_TOKEN), only in AUTO-POST mode. Nothing else is ever written to
  Instagram: no comments, no deletes, no edits. Windsor is read-only here.

## Say it the way he says it now (beats every other doc)
- "Textile recyclers", "sorters", "collectors", "exporters" -> **used clothing
  wholesalers**. Read the sentence after swapping: suppliers are thrift stores
  and nonprofits; buyers are used clothing wholesalers. If an old line used
  "collector" for the supplier, rewrite so the deal still makes sense.
- Revenue is "generated", never "made" ("I generated $500,000 in a single
  year" is gross, not profit).
- Credentials and mixed rags are "types of loads", never "grades".
- Vary numbers. Never present a profit as fixed, guaranteed, a cap or a floor.
- Remake the angle, not the text. Never repost an old video word for word,
  never stitch old transcripts together.
- The enemy is reselling: hours in Goodwill bins for thin margins. Beginners
  think thrifting is the way in; resellers think their listing is the problem.
  Reselling itself is the problem.
- Name a real place/platform in the first few words: Goodwill bins, eBay,
  Depop, Vinted or Poshmark.
- Hooks for templates 1 and 3 use his four-step hook (`four-step-hook` skill):
  one person's frustration, what it costs, a new angle that breaks the belief,
  a specific promise. Check: full context, one person, stakes, new angle,
  specific promise, true proof. Never the "work harder isn't the answer" angle.
  Never repeat a hook already in the Log.

## Concepts (Rolland, 2026-12-21)
- Every auto-post is a trial reel, so each one reaches different
  non-followers. Repeating a concept is fine; don't hunt for novelty.
- Concepts come from the **Concept Library** doc in Drive (Daily Text
  Reels folder, id in state.json), which grows from his own reels (RUN.md
  step 4). Each plan names its concept code. Still write each reel in fresh
  words: never copy a reel's text word for word.

## Full context for a stranger (Rolland, 2026-12-21)
Trial reels only reach people who have never heard of him. Reels with no
context got low views, e.g. "Refreshing eBay for one $30 sale? My $10,000
test-load buyer got stuck abroad..." (who is the buyer? test load of what?) and
"You're at the wrong bins. Most donation bins are owned by businesses..." (so
what? what does he do?). Every reel must:
- Say in plain words what he does: he buys extra donations from thrift stores
  by the truckload and sells them to used clothing wholesalers (or the part of
  that the reel is about). Never assume the viewer knows.
- Connect the opener to the payoff. The platform line (eBay, Goodwill bins...)
  must be the problem the rest of the text solves, not a question bolted onto
  an unrelated story. If a story doesn't fit a platform opener, set it up
  first ("I sell truckloads of used clothing. Last week my buyer...").
- Not skip steps. Each line follows from the one before; explain any term a
  stranger wouldn't know ("test load", "credentials", "graded").
- Pass the cold read in RUN.md before rendering.
### Approved examples (Rolland, 2026-12-21: "a job well done")
People understood these when they read them, and each got saves. Copy the
pattern, not the words:
1. Platform pain in one line (eBay, Depop, Goodwill bins, Poshmark...).
2. The fact that flips it: thrift stores sell their extra donations by the
   truckload.
3. What he does with it, in plain words: sells those loads to used clothing
   wholesalers (or the buy/sell math per pound).
4. One concrete payoff: a number from the Knowledge Base or his proof.
Every line follows from the one before. No jargon, no unexplained people.

- "Still rewriting eBay titles on items that sit for weeks? The listing isn't
  your problem. Reselling is. I was broke when I started calling thrift stores
  that sell extra donations by the truckload. My first load sold for $12,900,
  no listings needed."
- "Don't list another Depop shirt for $15. Do this instead: 1- Thrift stores
  sell extra donations by the truckload 2- Buy at about 30¢ a pound 3- Sell to
  used clothing wholesalers for 10¢ more 4- 10¢ on 43,000 lb = $4,300"
- "Spent your Saturday in Goodwill bins for one $25 flip? Thrift stores sell
  their extra donations by the truckload. Resell one load to used clothing
  wholesalers 10 cents a pound higher: about $4,300 on 43,000 lb. I generated
  $500,000 in one year doing this."
- "Boxing up eBay orders for $25 profits? Thrift stores sell extra donations
  by the truckload. I buy at 30¢ a pound and sell to a used clothing
  wholesaler at 35¢. On 43,000 lbs, that 5¢ gap is $2,150"
- "Pricing Poshmark listings at midnight for $25 sales? What most resellers
  never realize: thrift stores sell their extra donations by the truckload. I
  sell those loads to used clothing wholesalers. That's how I generated
  $500,000 in a single year, with $0 upfront."
- "Don't spend another weekend in Goodwill bins. Thrift stores sell their
  extra donations by the truckload, bags like these. I sell them to used
  clothing wholesalers. That's how I generated $500,000 in a single year with
  $0 upfront."

## Reel format
- Classic: 7-15 s (words x 0.3 + 3), 1080x1920, 30 fps, H.264. 25-45 words,
  one block of text the whole time over muted B-roll, between 14% from top
  and 35% from bottom. Loop formats: see "Loop formats" below.
- Max two emojis on screen, from 💰 💡 📞.
- Styles alternate: **box** (black on white rounded boxes, 46px, top at 17%) /
  **outline** (white, black outline, 52px). TikTok Sans, Montserrat fallback.
- Templates (never the same twice in a row; 80% proven copy + clip, 20% tests,
  from the Scoreboard: RUN.md "80/20 pick"):
  hook+proof, title+facts, realization story, formula+math, deal breakdown.
- Caption (classic and typed): 3-6 short lines expanding the idea, ending with the CTA line built
  from CURRENT CTA in Settings. **The CTA must give a reason** (Rolland,
  2026-12-21: people don't know what they're commenting for): keyword + what
  they get, tied to THIS reel. His approved example (2026-12-21): `Comment
  "Access" and I'll show you exactly how it works`. Also fine: `Comment
  "Access" and I'll send you a link to my full lesson on <topic>`. Never a
  bare `Comment "Access"`. Lint enforces a reason after the keyword.
  No hashtags. No emojis except 📅. Number points "1-", "2-".
- **Caption close** (Rolland, 2026-12-21; his own wording): after the info,
  end with a proof line about the lessons, then the CTA. E.g. "I've sold over
  9 million pounds of used clothing and I just filmed the lessons showing you
  exactly what to do step by step, so you never have to guess." / "If you want
  access, just comment the word "Access" and I'll send you a link."
- Promos (Rolland, 2026-12-21/22): during a dated promo in `config.PROMOS` every
  caption ends with its close. Christmas sale 2026: every caption Dec 22-25
  (sale ends 11:59 PM Central Dec 25) ends with his exact two lines in
  `config.PROMOS` ("...I just recorded 7 mini courses showing you how to do
  this, step by step." / "And to celebrate the joy of Christmas, we're running
  our biggest sale ever: from Dec 22 through Dec 25 you can now get all 7
  courses for just $47 instead of $107, if you comment "Access"."). He OK'd
  the price in captions for this sale (overrides voice.md for captions only).
  Never a price on screen.

## Hot clips (Rolland, 2026-12-22)
**Since 2026-12-31 the Scoreboard picks the clip** (RUN.md "80/20 pick"). HOT lines
now only supply the start time; the slot rule below is the fallback when there
is no pick.
His experience: the footage is often what stops the scroll. The **Clip
Scoreboard** doc (Drive, id in state.json) lists HOT clips: clip + start time
whose reel had <= 36% skipped in the first 3 s and 2,000+ views. Every
other reel (slots 0, 2, 4...: 4 of 7, 5 of 10) reuses a HOT clip from that
exact start (lint enforces it); the rest use fresh footage, so hot vs fresh can be compared. Seeded Dec 22 from Windsor
insights: 7 HOT clips. Add new HOT lines as better reels come in.

## Loop formats (Rolland, 2026-12-21)
**Format test (Rolland, 2026-12-31):** keep the rotation below (3 classic, 4 short, of 7)
and study it. If classic beats both short formats two months straight since they
started (Dec 22-Jan 21 and Jan 22-Feb 21, median views), classic wins and every
reel uses classic and its length. `format_winner` in `reels/score.py` applies this
by itself from Feb 25, 2027; don't change the split before then.
Mixed into the day: the slot rotation is classic, typed, caption-loop, classic,
typed, caption-loop, classic (`format_today` in status; lint enforces it).
Both loop formats are **4.3 s** so viewers watch them several times, which
keeps watch time high. Same B-roll, styles, context rules, concepts and CTA
rules as classic. Use a second clip (`clip2_id`, `start2`) for a cut at the
halfway point when a good one fits (both examples cut once).
- **typed** (studied from maria.wendt DhLLL9ppj6I): the headline (first
  paragraph) is on screen from frame 1; after a blank line, 2-4 short lines
  type in one character at a time with a cursor, and all of it shows for the
  last 0.6 s. 15-40 words. Too much to read in one pass on purpose. Best for
  math, steps and deal numbers. Caption as classic.
- **caption-loop** (studied from maria.wendt Dg-TN2pRers, 54K plays, 302
  comments): only the headline is on screen (6-20 words), promising the
  information, ending with ":" or "Here's...". A hand-drawn arrow draws itself
  down toward the caption. The caption delivers it: 3+ numbered points ("1-"),
  5-15 lines, then the CTA with a reason. The context rule applies to headline
  + caption together.

## Sound
- SAVE mode: silent audio track; the doc names a sound trending *now* (with the
  date checked) + two backups; Rolland adds it in the app.
- AUTO-POST mode (Rolland's decision, 2026-12-17): attach a trending sound
  from Instagram's own library through Meta's Audio API (`python -m reels.run
  audio` lists what's trending and authorized for third-party use). The MP4
  stays silent; Instagram attaches the licensed sound. Pick one that fits the
  reel's mood, not one used in the last 3 Log lines. No sound picked ->
  don't post, save and tell him. Never post silent.
- Never download a trending/commercial song and burn it in.
