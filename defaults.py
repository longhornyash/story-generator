from typing import Any, Dict, List

CATEGORIES: List[str] = ["adventure", "friendship", "silly", "bedtime-calm", "learning", "animal", "magic", "everyday"]

DEFAULT_THEMES: List[str] = [
    "kindness", "bravery", "sharing toys", "making a new friend", "saying goodnight", 
    "patience", "listening", "being helpful", "overcoming a small fear", "the joy of small things"
]

DEFAULT_SETTINGS: List[str] = [
    "Grandma's big sunny kitchen", 
    "the quiet space under a big, friendly mushroom",
    "a pile of soft, clean laundry",
    "a cozy town library",
    "a hidden garden beneath a willow tree", 
    "a friendly, quiet farm", 
    "inside a giant warm treehouse",
    "a shimmering cloud ship sailing the night sky", 
    "the moon's gentle, dusty surface", 
    "the bottom of a calm, colorful lake",
    "inside a gigantic, half-eaten pumpkin",
    "a giant stack of pancakes"
]

DEFAULT_HEROES: List[str] = ["Maya", "Leo", "Hana", "Sam", "Ari", "Nora", "Ben", "Asha", "Kit", "Finn"]

DEFAULT_COMPANIONS: List[str] = [
    "a talking cat", "a tiny dragon", "a wise turtle", "a playful robot",
    "a kind fox", "a musical bird", "a giggling cloud", "a brave acorn"
]

CATEGORIES_FOR_ANALYZER = [
    "bedtime-calm", "friendship", "adventure", "silly",
    "learning", "animal", "magic", "everyday", "general-bedtime"
]

CATEGORY_STRATEGY: Dict[str, Dict[str, Any]] = {
    "bedtime-calm":   {"calmness": "high", "stakes": "very-low", "dialogue": "light", "imagery": "soothing"},
    "friendship":     {"calmness": "moderate", "stakes": "low", "dialogue": "moderate", "focus": "empathy"},
    "adventure":      {"calmness": "moderate", "stakes": "low", "dialogue": "moderate", "imagery": "vivid"},
    "silly":          {"calmness": "moderate", "stakes": "very-low", "dialogue": "snappy", "wordplay": "light"},
    "learning":       {"calmness": "moderate", "stakes": "low", "facts": "sprinkle"},
    "animal":         {"calmness": "moderate", "stakes": "low", "relatability": "high"},
    "magic":          {"calmness": "moderate-high", "stakes": "low", "imagery": "sparkly"},
    "everyday":       {"calmness": "high", "stakes": "low", "routine": "present"},
    "general-bedtime":{"calmness": "high", "stakes": "very-low", "dialogue": "light", "imagery": "cozy"}
}

TONES = [
    "warm, gentle, and hopeful",
    "calm and sleepy",
    "cozy and soothing",
    "playful and kind"
]
LENGTH_BANDS = ["350-550", "400-600", "450-650"]


QUALITY_THRESHOLD = 8.5
MAX_ITERS = 3