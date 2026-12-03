import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fitness_coach.models import UserProfile  # noqa: E402


class FakeCompletions:
    """Stands in for ``groq.Groq().chat.completions`` - no network calls."""

    def __init__(self, content="<b>Workout Plan</b>\nSquat – 3 x 10", error=None):
        self.content = content
        self.error = error
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        message = SimpleNamespace(content=self.content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def make_fake_client(content="<b>Workout Plan</b>\nSquat – 3 x 10", error=None):
    completions = FakeCompletions(content, error)
    return SimpleNamespace(chat=SimpleNamespace(completions=completions)), completions


@pytest.fixture
def fake_client():
    return make_fake_client()


@pytest.fixture
def profile():
    return UserProfile(
        language="English",
        age=28,
        height_cm=178,
        weight_kg=75,
        gender="male",
        activity="moderate",
        goal="build_muscle",
        level="intermediate",
        muscle="chest",
    )
