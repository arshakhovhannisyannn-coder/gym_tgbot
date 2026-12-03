"""High-level use case shared by both interfaces."""

from __future__ import annotations

from dataclasses import dataclass

from fitness_coach.ai import PlanGenerator
from fitness_coach.calculations import NutritionTargets, calculate_targets
from fitness_coach.models import UserProfile
from fitness_coach.prompts import FORMAT_HTML, build_prompt


@dataclass(frozen=True)
class FitnessPlan:
    targets: NutritionTargets
    text: str


def targets_for(profile: UserProfile) -> NutritionTargets:
    return calculate_targets(
        profile.age, profile.height_cm, profile.weight_kg, profile.gender, profile.activity
    )


def prepare_prompt(profile: UserProfile, output_format: str = FORMAT_HTML) -> tuple[NutritionTargets, str]:
    targets = targets_for(profile)
    return targets, build_prompt(profile, targets, output_format)


def create_plan(
    profile: UserProfile,
    generator: PlanGenerator,
    output_format: str = FORMAT_HTML,
) -> FitnessPlan:
    targets, prompt = prepare_prompt(profile, output_format)
    return FitnessPlan(targets=targets, text=generator.generate(prompt))


async def acreate_plan(
    profile: UserProfile,
    generator: PlanGenerator,
    output_format: str = FORMAT_HTML,
) -> FitnessPlan:
    targets, prompt = prepare_prompt(profile, output_format)
    return FitnessPlan(targets=targets, text=await generator.agenerate(prompt))
