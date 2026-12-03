"""Calorie and macronutrient calculations.

The formulas are the same as in the original bot:

* BMR: Mifflin-St Jeor (``10*kg + 6.25*cm - 5*age + 5`` for men, ``- 161`` for women)
* TDEE: BMR multiplied by the activity factor
* Protein: 2 g per kg of body weight
* Fat: 0.8 g per kg of body weight
* Carbs: the remaining calories divided by 4
"""

from __future__ import annotations

from dataclasses import dataclass

from fitness_coach.constants import ACTIVITY_FACTORS, GENDERS

PROTEIN_G_PER_KG = 2.0
FAT_G_PER_KG = 0.8
KCAL_PER_G_PROTEIN = 4
KCAL_PER_G_CARBS = 4
KCAL_PER_G_FAT = 9


@dataclass(frozen=True)
class NutritionTargets:
    calories: int
    protein_g: int
    fat_g: int
    carbs_g: int


def calculate_bmr(age: int, height_cm: float, weight_kg: float, gender: str) -> float:
    """Basal metabolic rate using the Mifflin-St Jeor equation."""
    if gender not in GENDERS:
        raise ValueError(f"Unknown gender: {gender!r}")
    base = 10 * weight_kg + 6.25 * height_cm - 5 * age
    return base + 5 if gender == "male" else base - 161


def calculate_targets(
    age: int,
    height_cm: float,
    weight_kg: float,
    gender: str,
    activity: str,
) -> NutritionTargets:
    """Daily calorie and macronutrient targets."""
    if activity not in ACTIVITY_FACTORS:
        raise ValueError(f"Unknown activity level: {activity!r}")

    tdee = calculate_bmr(age, height_cm, weight_kg, gender) * ACTIVITY_FACTORS[activity]

    protein = weight_kg * PROTEIN_G_PER_KG
    fat = weight_kg * FAT_G_PER_KG
    remaining_kcal = tdee - (protein * KCAL_PER_G_PROTEIN + fat * KCAL_PER_G_FAT)
    # Never return negative carbs for very small calorie budgets.
    carbs = max(remaining_kcal, 0) / KCAL_PER_G_CARBS

    return NutritionTargets(
        calories=round(tdee),
        protein_g=round(protein),
        fat_g=round(fat),
        carbs_g=round(carbs),
    )
