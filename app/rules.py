# Simple rule engine (configurable). Each rule returns a value in [0,1].

BODY_SHAPE_RULES = {
    "hourglass": {
        "recommend": ["waist_defining", "fitted", "belts"],
        "avoid": ["boxy", "oversized"]
    },
    "pear": {
        "recommend": ["a-line", "high_waist", "flared_bottoms"],
        "avoid": ["very_tight_bottoms"]
    },
    "apple": {
        "recommend": ["v-neck", "flowy_top", "structured_outer"],
        "avoid": ["tight_midriff"]
    }
}

COLOR_PALETTES = {
    "warm": ["beige","brown","olive","mustard","rust","cream","gold"],
    "cool": ["navy","charcoal","white","silver","teal","blue"],
    "neutral": ["black","white","gray","beige"]
}

OCCASION_TAGS = {
    "casual": ["casual","everyday","weekend"],
    "work": ["work","office","formal"],
    "date": ["date","party","evening"]
}

WEIGHTS = {
    "compatibility": 0.5,
    "profile_fit": 0.25,
    "occasion": 0.15,
    "personalization": 0.10,
    "penalty": 0.20
}
