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

# Dated caption promos (Rolland, 2026-12-21). While today (Central) is inside a window, every
# caption must carry the urgency line, then the CTA with a reason. Ends by itself after "to".
# No price or discount in a reel (voice.md), and no "closes tonight".
PROMOS = [
    {"name": "Christmas sale 2026 (biggest sale ever, 3 days, Dec 22-24: the next 21 posts)",
     "from": "2026-12-22", "to": "2026-12-24",
     "must_include": ["christmas", "biggest sale", "3 days"],
     # course prices and discounts only: deal numbers like $2,150 a load stay allowed
     "must_not_include": [r"\$\s?(47|67|107|40)\b", r"\d+\s?% off", r"\$\s?\d+\s?off", "closes tonight", "discount"],
     "example": ("To celebrate the joy of Christmas, we're running our biggest sale ever, and it only lasts 3 days.\n"
                 "Comment \"Access\" and I'll send you the link before the sale ends"),
     "note": "Urgency line right before the CTA line. Vary the wording; keep the three facts. "
             "The CTA still says what they get (the link to the sale)."},
]
