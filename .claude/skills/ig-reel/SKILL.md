---
name: ig-reel
description: >-
  Write an Instagram Reel from a raw idea - hook options off 26 formulas, the
  spoken script, the on-screen text, and a timed beat sheet - in the user's own
  voice and scored before they shoot it. Use whenever the user wants a Reel, a
  short-form video script, a hook, a voiceover, "make a reel about X", "what
  should I say in this video", or is about to record and does not have the
  first line yet.
---

# ig-reel

Turns one raw idea into a Reel that somebody finishes.

Hooks are built with `hook-checklist.md` (Rolland's 4-step guide). Length is
measured, not guessed, and every script is tested on two no-context viewers
(`viewers/`) before the user sees it.

```bash
python3 beats.py script.txt --target 30     # timed beat sheet before you shoot
```

> Rolland's version of the pack's ig-reel (Dec 2026): hooks from his checklist
> instead of hooks.json/hookscore.py, and a two-viewer test as the last step.
> Everything else is the original skill.

## Before you write

1. Read `~/.claude/instagram/voice.md` if it exists. That is the user's voice
   profile: how they talk on camera, what they never say, who they are talking
   to. If it does not exist, ask for **three of their own reels**, transcribe or
   read them, infer the voice, and write the file. A script in the wrong voice
   is unusable, because they have to say it out loud.
2. Read `hook-checklist.md` in this folder (Rolland's hook guide: one person,
   what's at stake, a new angle, a clear promise). Every hook is built with it.
   `hooks.json` and `hookscore.py` are no longer used for hooks.
3. If the idea is thin, do not pad it. Ask one batched question: what happened,
   to whom, and what did it cost or return. A Reel needs one specific true
   thing. Get it before writing.
4. If `~/.claude/instagram/swipe.md` exists, read it. `/ig-viral` writes that
   file, and it is the user's own evidence about which formulas are working in
   their niche right now. It beats the defaults in this file.

## The shape

A Reel is decided in the first two seconds and kept by the next five.

```
0:00 - ~0:12  HOOK        the 4-step hook from hook-checklist.md: one person and
                          their frustration (this part stops the scroll in the
                          first 2 seconds), what's at stake, a new angle, a clear
                          promise. Spoken line and on-screen line, written
                          separately. Motion in the first frame, not a static face.
0:07 - ...    THE BODY    one idea per beat, and the frame changes every beat.
LAST 3s       THE PAYOFF  deliver what the hook promised, then the single ask.
LAST LINE     THE LOOP    echo one word from the hook so the replay lands clean.
```

Length: 15 to 45 seconds is the working range. Reels run to 3 minutes and
almost nobody should use it. Under 7 seconds the loop counts inflate and
nothing else does.

## The loop

**1. Write three hooks with the checklist.** Fill in `hook-checklist.md` three
times for the idea: one person and their frustration, what's at stake, a new
angle, a clear promise. Show the four filled-in steps for each, then the hook
put together as connected spoken sentences, plus its on-screen line. Make the
three genuinely different (a different person, or a different angle), not
three rewrites of one.

**2. Pick one.** The first line must answer "what's in it for me?" for a
stranger who has never heard of the user. Never open on the user's offer,
course or deadline. Recommend one hook and say why in a sentence; the user
decides.

**3. Write the script** on the winning hook. Plain spoken language, the way the
user actually talks. Contractions. Short lines. No sentence they would have to
rehearse.

**4. Time it.** Run `beats.py script.txt --target {length}`. Fix every flag:
a hook past 3 seconds, any beat over 4 seconds, a run of beats with nothing
concrete in them, no loop. Re-run until it is clean. (The 4-step hook runs past
3 seconds by design; ignore that one flag. Fix a long beat by changing what is
on screen inside it, not by chopping a sentence into fragments.)

**5. Humanize it.** Run the script through `/ig-human` before showing it. A
written-sounding line is obvious the moment someone says it out loud.

**6. Test it on two viewers.** Launch two subagents (Agent tool), each with no
context except its persona file and the script:

- `viewers/reseller.md`: a 22-year-old reseller worn out by the bins and the
  listing grind. Knows reselling words, not wholesale words.
- `viewers/nine-to-five.md`: a 35-year-old 9-to-5 worker who wants a low-risk
  business with 6-7 figure upside. Knows neither.

Give each the full script (spoken lines and on-screen cards) and ask it to
watch it as that person, knowing nothing else, and return:

1. **Understand** (1-10): could they follow every line? Quote each line that
   confused them and say why ("who is he talking to?", "what $40?").
2. **Save** (yes/no): did the reel, or a part of it, give them information
   valuable enough to save and come back to? Which part, or why not.
3. **Comment the CTA** (yes/no): would they comment the CTA word? If no,
   explain exactly why not.

Fix every line either viewer quoted as confusing, keeping the rest word for
word, and re-run both viewers on the new version. Stop when both understand
it (8+), or after three rounds, and show the user the last round's results.
Sounding human beats the beat sheet: never fix a line by making it choppier.

**7. Print the block.** The script in a fenced block, the on-screen text as a
separate list with timings, and then:

```
REEL READY
hook:       4-step (person / stake / angle / promise), one line on why
length:     38.4s across 12 beats at 190 wpm
on-screen:  6 cards
humanizer:  4 artefacts stripped, human score 81 PASS
viewers:    reseller  understand 9/10 · save yes · comment yes
            9-to-5    understand 8/10 · save yes · comment no (why)
caption:    run /ig-caption next

Reply "yes" to log it, or tell me what to change.
```

**8. Never publish.** This skill produces a script. The user shoots it and
posts it. On "yes", append to `~/.claude/instagram/log.md` with the date, the
hook formula used and the first line, so `/ig-audit` has a history later.

## On-screen text is a separate script

Write it separately, every time. It is read before it is heard.

- **Six words or fewer per card.** It is being read at arm's length by someone
  who is not listening yet.
- **The hook card is up at frame 1**, not after a beat of silence.
- **Keep it inside the safe zone.** On a 1080x1920 frame, nothing above y=230
  or below y=1440, and keep the right 230 pixels clear. The interface sits on
  top of everything outside that box: the caption, the action rail, the audio
  strip.
- **Never put the hook where the caption sits.** That is the bottom of the
  frame and it is covered.
- **Burn in captions for the body.** Most people watch muted first.

## Rules that make the difference

- **One idea per Reel.** If the script has two, you have two Reels. Say so.
- **Numbers over adjectives.** "$4,200" beats "a lot". If the user has not
  given a number, ask for one rather than writing around the hole.
- **Cut the intro.** No greeting, no "in this video", no name, no logo sting.
  The video starts at the sentence you would normally reach at second six.
- **Change the frame every beat.** A static shot for 8 seconds is where people
  leave, and `beats.py` will flag it.
- **One ask at the end.** Comment a keyword, save it, or follow. One.
- **Never fabricate.** No invented metrics, clients, revenue or outcomes under
  the user's name, even as a placeholder. If a number is needed and unknown,
  leave `{{your number}}` in the script and flag it.
- **Do not write a script around a trending audio the user cannot use.** If the
  idea needs the user's own voice, say so.

## Example

```
/ig-reel we cut proposal time from 5 hours to 20 minutes with one template
```

```
HOOK 1
  one person   freelancer spending 5 hours writing every proposal
  stake        that's a full workday a week you don't get paid for
  new angle    the time isn't the writing, it's starting from a blank page
  promise      the one template that got mine to 20 minutes
  spoken:      "If you're spending 5 hours writing every proposal, that's a
                full workday a week nobody pays you for. The problem isn't the
                writing. It's starting from a blank page. Here's the template
                that got mine down to 20 minutes."
  on screen:   5 HOURS -> 20 MIN

(HOOK 2 and HOOK 3 the same way, with a different person or angle.)

Shooting hook 1: the stranger hears their own problem in the first line.
```
