# Talking-head outlier analysis: @rollandelendu, Dec 14 2026

Sources: Windsor.ai Instagram insights (last 30 days only, trial limit: skip rate, avg watch
time, shares, saves); Apify `instagram-reel-scraper` (about 110 reels back to Sept, views/likes/comments,
trial vs regular split); all 28 videos downloaded, framed and transcribed with WhisperX.

Baseline: median reel = **313 views** (last 30 days). Outlier = 3x or more (about 1,000+).

**Retention caveat:** the Instagram API gives only the 3-second skip rate and the average watch
time. It does not give the second-by-second retention curve. The drop points below are inferred:
average watch time is lined up against the word-level transcript. Confirm them against the retention
graph in the app (Insights on each reel).

## The talking-head outliers

| Reel | Views | vs median | Skip (3s) | Avg watch | Shares | Saves | Opening |
|---|---|---|---|---|---|---|---|
| Df24rvIhw3d (regular) | 7,917 | 25x | 35% | 23.0s / 34s (68%) | **182** | 162 | "I made $13,000 last week collecting clothing donations the way nonprofits do, but I kept 100% of the profits." Title: *Selling free clothes for $13,000* |
| DfnAy9wRS2H (Nov 11) | 6,785 | 22x | n/a | n/a | 67 | n/a | "9 years exporting used clothing... biggest lessons in 60 seconds". Green screen in front of a wall of bales |
| DfU4QLgRA0x (Nov 4) | 4,835 | 15x | n/a | n/a | n/a | n/a | "This is a bad / good / excellent way to make money selling used clothing", pointing at 3 clips. **32 comments, the most of any reel** |
| DflBv8KxPkp (trial) | 3,350 | 11x | n/a | n/a | 45 | n/a | "How to go from reseller to wholesaler in 90 days". Green screen over a bale warehouse |
| Dfpqg3RRFW6 | 3,286 | 10x | n/a | n/a | 42 | n/a | "Can you make money buying and selling truckloads... as a complete beginner?" Over footage of a crowd swarming a clothing market |
| DgI9gVnxlbl (regular) | 3,246 | 10x | 45% | 16.0s / 41s (40%) | 58 | **170** | "Do you want to know how to find suppliers to buy a 100 lb bale... like these?" Text box plus an inset of the bale at 4s |
| DgBSCqrRPrW (trial) | 2,243 | 7x | 37% | **35.3s** / 70s (51%) | 29 | 56 | "30 cents per pound sounds cheap until you realize that container is worth $5,000 in pure profit." Coins, then a forklift |
| DerWVuYREwQ | 2,174 | 7x | n/a | n/a | n/a | n/a | "If I was a reseller trying to make $50K+... I will not post one more item." Ring graphic around *$50K+* |
| Dfdlt05RKqG | 1,509 | 5x | n/a | n/a | 8 | n/a | "Here's what a full container load of used clothing actually costs in 2026" |
| DezH3CwxFH9 | 1,308 | 4x | n/a | n/a | n/a | n/a | "Give me 60 seconds... buy a 43,000 lb container load without any of your own money" |

The account's two biggest reels overall are not talking heads: DgGBqKeRUs8 (14,679 views, 10s
B-roll with a text box) and DgGH_lIxmHv (7,987 views, 175 shares, a screen-recorded step-by-step with
bank-wire proof). Both use trending audio.

## Why the winners worked

1. **Hook = a specific dollar result + an unexpected way of getting it.** Free clothes become $13,000.
   30 cents becomes $5,000. A 100 lb bale and a supplier search "so stupid simple you'll think I'm
   an idiot". Every top-3 talking-head hook has a number and a twist in its first sentence.
2. **Insider facts that people forward.** "Those donation bins around town... most of them are owned
   by for-profits" (Df24) is a did-you-know line, and it is why that reel has the most shares
   (23 per 1,000 views; the median reel gets about 1). The cost of a load, the search term for
   suppliers and the "test load" discount phrase work the same way.
3. **The value comes fast and the video is short.** Df24 is 34s and delivers its reveal by 16s.
   DgI9 gives the answer at 15 to 20s.
4. **Utility gets saved.** DgI9 gets 5.2 saves per 100 views (median reel: 0.9).
   "Save this video right now so you don't forget" at 10s, plus a searchable answer.

## Where retention drops (inferred)

- **DgI9gVnxlbl:** the average viewer leaves at 16s, right after "search *textile recyclers in
  [city]*" (14.7 to 20.6s). They got the answer and left. The burger analogy (28 to 38s) holds no one.
  Fix: hold the answer back ("there are 3 searches, the 3rd pulls the most suppliers") or end
  just after the reveal.
- **DgBSCqrRPrW:** 35s average out of 70s. The likely leak is the white "Here are the 3 easy steps"
  card (24 to 26s): the story ends and a list begins. Even so, its 35s is the longest absolute
  watch time of any reel.
- **Df24rvIhw3d:** 68% watched. It barely drops. The only exit is after the "$13,000 per load"
  payoff (27s), and by then the video is nearly over.
- **DgLmRswx8SZ (part 2):** 54% skip. It opens with "So I made this video... let's call this part two":
  8.6s of preamble before any value.
- **Dg5mbVAx2hn:** 59% skip, average 6.5s out of 77s. Viewers leave during "Let me describe a person..."
  and a 16-second list of chores.
- **DgSXaRyxwl2:** the reverse case. It keeps 76% of its length (38.5s of 51s), but 44% skip
  because there is no hook ("Number one, take $100..."). The body is good; it needed a first line.

## Topic and angle

| Angle | Examples | Result |
|---|---|---|
| Hidden mechanism turning cheap or free stuff into big money | Df24, DgBSC, DezH3, Dfpqg3 | Best: low skip, the most shares |
| Insider industry info and prices | DgI9, Dfdlt05, DfnAy9 | High saves |
| Ranking or comparison (bad/good/excellent) | DfU4QL | The most comments |
| Calling out resellers' pain ("if you're still going through Goodwill bins", "tell me if this is you", "if you wanna waste years") | Dgzx, Dg5mb, DgyA, Dg2iK | Worst: 57 to 70% skip, 200 to 700 views |

Since Dec 7 almost every reel opens on reseller pain plus a course call to action. December's
median views fell to 268 (November: 414).

## Visual hooks

- **An industry visual in the first 3 seconds** (bales, warehouse, coins, forklift, inset B-roll):
  median skip **41%** and median views 1,525. **Face plus captions only:** median skip **57%**
  and median views 694. These are talking heads in the 30-day window; the sample is small
  (4 vs 9), so read it as a strong lead, not proof.
- 5 of the 6 older talking-head outliers open with you green-screened over **walls of bales,
  a bale warehouse or a crowd swarming racks**, with a serif "How to..." title. None of the
  December reels do. They open in a room with word-by-word captions.
- **A title card that states the payoff** also works without B-roll (Df24: *Selling free clothes for
  $13,000*).
- **The "???" meme cutaway at "let me explain" (6 to 8s)** appears in both Df24 and DgBSC, both
  outliers. It is a pattern interrupt at a point where viewers usually leave.
- **Inset B-roll exactly when the thing is named** (donation bins at 10s, the baler at 18s, the bale
  at 4s) is in every top reel.
- Word-by-word kinetic captions show up only on low performers. This is tangled up with their
  reseller-callout hooks, so the cause is not proven (see the test below).

## Trial vs regular: same file, very different result

Df24 regular got 7,917 views; its trial got 197 (65% skip). DgBSC trial got 2,243; its regular
got 695. DgI9 regular got 3,246; its trial got 901. One trial result is not a verdict on an idea.

## What to do next

1. Write hooks as **dollar result + unexpected mechanism** ("free clothes → $13k"), not reseller pain.
2. Open on **bales, trucks, a warehouse or money** in frame 1, plus a serif title with the payoff.
3. Give the answer late, or end right after it. Cut analogies after the reveal.
4. Remake DgSXa (strong body, no hook) with a Df24-style first line.
5. Test: the same money hook, once with word-by-word kinetic captions and once with the serif title
   and B-roll open, to see whether the caption style hurts.
6. Confirm the drop points: send screenshots of the in-app retention graph for Df24, DgI9, DgBSC
   and Dg5mb.

## Comments vs saves: what the Dec 2026 data showed (added Dec 19)

**Comments: Dg8O9ElxAlZ ("Comment GUIDE", Dec 14).** 55 comments from 743 views, about 7 per 100 views
(others get 1 to 2). It got 8 saves.
- The offer comes at about 10 s, not in the last seconds. Avg watch was 12 s, so most viewers heard it.
- Everything after the ask makes the guide look more valuable (9M lbs, no bins, phone + laptop, $500K,
  "no money down" twice). It teaches nothing, so commenting is the only way to get the value.
- The offer is "I made you a free guide".
- The caption is only the CTA. 34 s long.

**Saves: DhA0HNQxB9j (30 cents replica edit, Dec 16).** 84 saves and 34 shares from 2,354 views. The
original 30 cents reel (DgBSCqrRPrW) got 56 saves from 2,287 views.
- The save ask ("save this video so you don't forget") comes right before step one, not after the value.
- The save animation (screen shrinks into the IG feed and taps save) shows the action as it's asked.
- It's a copyable recipe: an exact Google search, exact prices (30c / 42c), 43,000 lb, a 3-point checklist.
- It gives the method away, so it got only 8 comments. The only spoken ask is "follow me".

**Combined formula (Rolland's): give one, hold back two.** Ask for the save, then give one method away in
full. At the moment it falls short, name the gap: "this search pulls results for some cities, states and
countries and not others, so I use 2 other search terms to fix that. If you want them, comment X and I'll
send them." The save rewards what's given; the comment rewards the gap the viewer just found.
Each reel gets its own keyword, so the DM delivers exactly what that video promised.
