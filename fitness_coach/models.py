"""Data models shared by both interfaces."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from fitness_coach.constants import GOALS_WITHOUT_MUSCLE


def needs_muscle_group(goal: str) -> bool:
    """Return True when the user should pick a target muscle group."""
    return goal not in GOALS_WITHOUT_MUSCLE


@dataclass(frozen=True)
class UserProfile:
    """A validated user profile.

    ``gender``, ``activity``, ``goal``, ``level`` and ``muscle`` hold the
    canonical keys from ``fitness_coach.constants``.
    """

    language: str
    age: int
    height_cm: float
    weight_kg: float
    gender: str
    activity: str
    goal: str
    level: str
    muscle: Optional[str] = None
