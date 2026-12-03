"""Shared business logic for the AI Fitness Coach.

Both interfaces (the Telegram bot and the Streamlit web app) import from this
package, so calculations, validation, localization, prompts and AI handling
live in exactly one place.
"""

from fitness_coach.calculations import NutritionTargets, calculate_targets
from fitness_coach.models import UserProfile
from fitness_coach.service import FitnessPlan, create_plan

__all__ = [
    "FitnessPlan",
    "NutritionTargets",
    "UserProfile",
    "calculate_targets",
    "create_plan",
]
