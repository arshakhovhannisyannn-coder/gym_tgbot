"""Canonical option keys used across the project.

User-facing labels differ per language (see ``fitness_coach.i18n``), but the
business logic always works with these language-independent keys.
"""

LANGUAGES = ("English", "Armenian", "Russian")
DEFAULT_LANGUAGE = "English"

GENDERS = ("male", "female")
ACTIVITY_LEVELS = ("sedentary", "light", "moderate", "active", "very_active")
GOALS = ("lose_weight", "build_muscle", "maintain")
TRAINING_LEVELS = ("beginner", "intermediate", "advanced")
MUSCLE_GROUPS = ("chest", "back", "legs", "arms", "shoulders")

# Goals for which the user is NOT asked to pick a target muscle group
# (same behaviour as the original bot).
GOALS_WITHOUT_MUSCLE = ("lose_weight", "maintain")

OPTION_CATEGORIES = {
    "gender": GENDERS,
    "activity": ACTIVITY_LEVELS,
    "goal": GOALS,
    "level": TRAINING_LEVELS,
    "muscle": MUSCLE_GROUPS,
}

# Mifflin-St Jeor activity multipliers (unchanged from the original bot).
ACTIVITY_FACTORS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}

# Accepted input ranges.
AGE_RANGE = (10, 100)
HEIGHT_RANGE_CM = (100, 250)
WEIGHT_RANGE_KG = (30, 300)
