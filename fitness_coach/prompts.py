"""Prompt construction for the AI coach.

The Telegram prompt keeps the structure of the original bot (HTML <b> tags,
5 exercises, four meals). The web app asks for Markdown plus two section
markers so the answer can be split into a workout tab and a nutrition tab.
"""

from __future__ import annotations

from fitness_coach.calculations import NutritionTargets
from fitness_coach.i18n import option_label
from fitness_coach.models import UserProfile

SYSTEM_PROMPT = "You are an elite professional fitness coach."

FORMAT_HTML = "html"
FORMAT_MARKDOWN = "markdown"

WORKOUT_MARKER = "===WORKOUT==="
NUTRITION_MARKER = "===NUTRITION==="

_FORMAT_RULES = {
    FORMAT_HTML: "- Use ONLY <b> HTML tags.\n- No markdown.\n- No emojis.",
    FORMAT_MARKDOWN: (
        "- Use Markdown (bold text and bullet lists).\n"
        "- No HTML.\n"
        "- No emojis.\n"
        f"- Put a line containing only {WORKOUT_MARKER} right before the workout plan.\n"
        f"- Put a line containing only {NUTRITION_MARKER} right before the diet plan."
    ),
}


def _fmt_number(value: float) -> str:
    return str(int(value)) if float(value).is_integer() else f"{value:.1f}"


def build_prompt(
    profile: UserProfile,
    targets: NutritionTargets,
    output_format: str = FORMAT_HTML,
) -> str:
    if output_format not in _FORMAT_RULES:
        raise ValueError(f"Unknown output format: {output_format!r}")

    # Option values are passed in English so the model always understands
    # them; the answer language is controlled by the instruction below.
    muscle = (
        option_label("English", "muscle", profile.muscle)
        if profile.muscle
        else "Not applicable (full body)"
    )
    bold = (lambda s: f"<b>{s}</b>") if output_format == FORMAT_HTML else (lambda s: f"**{s}**")

    return f"""
You are an elite professional fitness coach.

IMPORTANT:
- Respond ONLY in {profile.language}.
{_FORMAT_RULES[output_format]}

User Data:
Age: {profile.age}
Height: {_fmt_number(profile.height_cm)} cm
Weight: {_fmt_number(profile.weight_kg)} kg
Gender: {option_label("English", "gender", profile.gender)}
Activity: {option_label("English", "activity", profile.activity)}
Goal: {option_label("English", "goal", profile.goal)}
Level: {option_label("English", "level", profile.level)}
Target Muscle: {muscle}

Nutrition Targets:
Calories: {targets.calories}
Protein: {targets.protein_g}g
Fats: {targets.fat_g}g
Carbs: {targets.carbs_g}g

STRUCTURE:

{bold("Personal Data")}

{bold("Workout Plan")}
5 exercises formatted:
Exercise – sets x reps
Short tip.

{bold("Diet Plan")}
Breakfast
Lunch
Dinner
Snack
""".strip()


def split_sections(text: str) -> tuple[str, str, str]:
    """Split a Markdown answer into (intro, workout, nutrition).

    If the model ignored the markers, everything is returned as the intro and
    the other parts are empty, so callers can fall back to showing it whole.
    """
    if WORKOUT_MARKER not in text or NUTRITION_MARKER not in text:
        return text.strip(), "", ""
    intro, rest = text.split(WORKOUT_MARKER, 1)
    if NUTRITION_MARKER not in rest:  # nutrition marker came first
        return text.replace(WORKOUT_MARKER, "").replace(NUTRITION_MARKER, "").strip(), "", ""
    workout, nutrition = rest.split(NUTRITION_MARKER, 1)
    return intro.strip(), workout.strip(), nutrition.strip()
