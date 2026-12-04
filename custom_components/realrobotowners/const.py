"""Constants for the RealRobotOwners integration.

The integration only asks owners for a review. It never sends anything anywhere:
it opens a link to the review form, and only when the owner clicks it.
"""

from __future__ import annotations

DOMAIN = "realrobotowners"
STORAGE_KEY = "realrobotowners_asked"
STORAGE_VERSION = 1

REVIEW_URL = "https://realrobotowners.com/review/"
LINK_SOURCE = "home-assistant"

CONF_ASK_AFTER_MONTHS = "ask_after_months"
CONF_SKIP_DEVICES = "skip_devices"
DEFAULT_ASK_AFTER_MONTHS = 6

# When the robot's age is unknown (no usable "added" date), ask this many days
# after the integration first saw it, without guessing how long it has been owned.
UNKNOWN_AGE_ASK_AFTER_DAYS = 7

# Ask at this local hour, once a day at most.
ASK_HOUR = 10

# Devices with one of these entity types are home robots.
ROBOT_ENTITY_DOMAINS = frozenset({"vacuum", "lawn_mower"})

# Self-cleaning litter boxes that do not expose a vacuum entity are matched on the
# device's manufacturer and model only (never the name the owner typed), with
# letters and digits kept and everything else dropped. Feeders and fountains from
# the same makers do not match.
LITTER_BOX_MODEL_PATTERNS = (
    "litter",
    "puramax",
    "purax",
    "purobot",
    "scooper",
    "scoopfree",
    "neakasam1",
)

# Manufacturer/model text (lowercase) -> RealRobotOwners company slug.
# First match wins, so model prefixes such as "roborock.vacuum" on Xiaomi devices
# are found before anything else.
COMPANY_KEYWORDS: tuple[tuple[str, str], ...] = (
    ("roborock", "roborock"),
    ("dreame", "dreame"),
    ("ecovacs", "ecovacs"),
    ("deebot", "ecovacs"),
    ("yeedi", "yeedi"),
    ("irobot", "irobot"),
    ("roomba", "irobot"),
    ("eufy", "eufy"),
    ("shark", "shark"),
    ("whisker", "whisker"),
    ("litter-robot", "whisker"),
    ("litter robot", "whisker"),
    ("husqvarna", "husqvarna"),
    ("automower", "husqvarna"),
    ("navimow", "segway-navimow"),
    ("segway", "segway-navimow"),
    ("mammotion", "mammotion"),
    ("luba", "mammotion"),
    ("worx", "worx"),
    ("landroid", "worx"),
    ("positec", "worx"),
    ("yarbo", "yarbo"),
    ("maytronics", "maytronics"),
    ("dolphin", "maytronics"),
    ("aiper", "aiper"),
    ("beatbot", "beatbot"),
    ("wybot", "wybot"),
    ("hobot", "hobot"),
    ("petkit", "petkit"),
    ("catlink", "catlink"),
    ("neakasa", "neakasa"),
    ("petsafe", "petsafe"),
    ("petlibro", "petlibro"),
)

# Model slugs listed on realrobotowners.com (4 Dec 2026), per company. A model is
# only sent when the device's model clearly names one of these; otherwise the link
# carries the company and the owner picks the model on the form.
MODEL_SLUGS: dict[str, tuple[str, ...]] = {
    "whisker": ("litter-robot-3", "litter-robot-4", "litter-robot-5"),
    "petkit": ("pura-max", "pura-x", "purobot"),
    "catlink": ("catlink-open-x", "catlink-pro-x"),
    "neakasa": ("neakasa-m1",),
    "petsafe": ("scoopfree",),
    "husqvarna": (
        "automower-315x",
        "automower-405xe",
        "automower-415x",
        "automower-420",
        "automower-430x",
        "automower-450x",
    ),
    "segway-navimow": ("navimow-i220-lidar", "navimow-x430"),
    "mammotion": ("luba-3-awd",),
    "ecovacs": (
        "deebot-n8",
        "deebot-n10-plus",
        "deebot-n20-plus",
        "deebot-t8-plus",
        "deebot-t9",
        "deebot-t50-omni",
        "deebot-t80-omni",
        "deebot-x9-pro-omni",
        "deebot-x11-omnicyclone",
    ),
    "maytronics": (
        "dolphin-advantage-ultra",
        "dolphin-explorer-e30",
        "dolphin-nautilus-cc-plus",
    ),
    "aiper": ("aiper-surfer-s2",),
    "beatbot": ("iskim-ultra",),
    "wybot": ("wybot-c1",),
    "yarbo": ("yarbo-core",),
}

# Answers the review form accepts for "How long have you owned it?".
OWNED_BUCKETS: tuple[tuple[int, str], ...] = (
    (30, "Under 1 month"),
    (90, "1 to 3 months"),
    (180, "3 to 6 months"),
    (365, "6 to 12 months"),
    (730, "1 to 2 years"),
)
OWNED_OVER_2_YEARS = "Over 2 years"
