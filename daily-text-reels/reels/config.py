"""IDs and constants. No secrets here."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = ROOT / "work"            # per-run scratch (gitignored)
LOGS = ROOT / "logs"            # local run log (gitignored)
CACHE = Path.home() / ".cache" / "daily-text-reels" / "clips"
CACHE_LIMIT_GB = 8.0

FOLDERS = {
    "daily": "1gEgOtIh9FOx-xViI0DLTSDcODOjWbnOt",
    "brolls": "1LIk81YfJHg3hV0VbB49GZ9f032ppJgqM",
    "used_clothing": "1uyTkirrV_kA1cNw9BTAF4hMgkamJ7YWZ",
    "random": "1QyJnH3YKyLaU4vgLCW2U3H-3YvXOSBP7",
    "day_in_life": "15MRP7rVRbbGjHP2ff5z7H8Bqa9I2BbII",
    "fun": "1dSOlASrwh1o846OTst5hrb3OXEpallaN",
    "memes": "1_mcilx0slU0mbKJz-Ap2NoZcf8fwId46",   # never used
}
DOCS = {
    "settings": "1wIPekeLxnUgaE3zIrzgs0-UbJwXKVL4mrRUM4c6Fi80",
    "log": "1M2hjJZGpFR6EH8BV_cecvcDM_ye9BcdyFhOoKJzh5NM",
    "catalog": "1PC1ZBC1b0h7x5q_fSstVwLP4PiXOujO2qNVy7TBjv48",
    "knowledge": "1R_CROB2HMkjyy0qMEOnEVLiBOjrETRY_eEI-wyCwWoA",   # read only
    "voice": "1JpDMzexV9uYLGIBE2lzegk90oYMveKJNSmc-hPxU_rY",        # read only
    "exact_words": "18NjYi5vGn9mOrGn85sfAXKUSJCb0B0Iwvn6hSwSs_vw",  # read only
}
READ_ONLY_DOCS = {DOCS["knowledge"], DOCS["voice"], DOCS["exact_words"]}
STATE_FILE = ROOT / "state.json"   # ids of docs/folders this system created (Outliers doc, Reel Music)

TEMPLATES = ["hook+proof", "title+facts", "realization story", "formula+math", "deal breakdown"]
STYLES = ["box", "outline"]

# Words that must never appear in a reel (Rolland's current wording rule).
BANNED = [
    (r"\btextile recycl\w*", "say 'used clothing wholesalers'"),
    (r"\bsorters?\b", "say 'used clothing wholesalers'"),
    (r"\bcollectors?\b", "say 'used clothing wholesalers' (or rewrite: suppliers are thrift stores/nonprofits)"),
    (r"\bexporters?\b", "say 'used clothing wholesalers'"),
    (r"\brecyclers?\b", "say 'used clothing wholesalers'"),
    (r"\bgrades?\b", "say 'types of loads'"),
    (r"\bI made \$|\bmade \$\d|\bmade (over |more than )?\$", "revenue is 'generated', never 'made'"),
    (r"work harder", "never use the 'work harder isn't the answer' angle"),
    (r"guarantee", "never present profit as guaranteed"),
]
PLACES = ["goodwill", "ebay", "depop", "vinted", "poshmark"]
ALLOWED_EMOJI = {"💰", "💡", "📞"}

# Dated caption promos (Rolland, 2026-12-21/22). While today (Central) is inside a window, the
# caption ends with the promo close: proof + what the lessons are, the sale (Christmas, biggest
# sale ever, normally $107, $47 through Dec 25), then "comment Access and I'll send you a link".
# Rolland OK'd the price in CAPTIONS for this sale (Dec 21). Never on screen.
PROMOS = [
    {"name": "Christmas sale 2026 (Dec 22-25, ends 11:59 PM Central Dec 25)",
     "from": "2026-12-22", "to": "2026-12-25",
     "must_include": ["christmas", "biggest sale", "$107", "$47", "all 7", "dec 25"],
     "must_not_include": ["closes tonight"],
     "no_price_on_screen": True,
     # Rolland's own wording (Dec 22): use it as written, as the last two lines of the caption.
     "example": ("I've sold over 9 million pounds of used clothing, and I just recorded 7 mini courses showing you how to do this, step by step.\n"
                 "And to celebrate the joy of Christmas, we're running our biggest sale ever: from Dec 22 through Dec 25 "
                 "you can now get all 7 courses for just $47 instead of $107, if you comment \"Access\"."),
     "note": "Rolland's wording: end every caption with these two lines exactly."},
]

# Format test (Rolland, 2026-12-31): keep the classic / typed / caption-loop rotation (3 classic of 7).
# If classic has the higher median views than BOTH 4.3 s formats in each of the two months since they
# went into the rotation, classic wins and every reel becomes classic. Each window is [from, to].
FORMAT_TEST = {"months": [("2026-12-22", "2027-01-21"), ("2027-01-22", "2027-02-21")],
               "decide_from": "2027-02-25"}     # the last reels need 72 h before they count

# Dated overrides of REELS PER DAY (Rolland, 2026-12-22: 10 a day through Dec 25, back to 7 on Dec 26).
# Inside a window this wins over the Settings doc; outside it, Settings decides.
REELS_PER_DAY_OVERRIDES = [
    {"from": "2026-12-22", "to": "2026-12-25", "n": 10},
]
