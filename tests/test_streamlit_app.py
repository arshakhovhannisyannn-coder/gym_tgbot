"""Streamlit UI tests using streamlit.testing (no browser, no real AI calls).

These need streamlit installed (they run in GitHub Actions).
"""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")

from streamlit.testing.v1 import AppTest  # noqa: E402

from fitness_coach.i18n import t  # noqa: E402
from fitness_coach.prompts import NUTRITION_MARKER, WORKOUT_MARKER  # noqa: E402
from tests.conftest import make_fake_client  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "streamlit_app.py")


@pytest.fixture(autouse=True)
def no_real_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    # Make sure a developer's local .env never leaks into tests.
    monkeypatch.setattr("dotenv.load_dotenv", lambda *a, **k: False)
    # The app caches its Gemini client; start every test with a fresh one.
    import streamlit as st

    st.cache_resource.clear()


def test_app_renders_in_every_language():
    for language, title in [("English", "AI Fitness Coach"), ("Armenian", "AI Ֆիթնես Մարզիչ"), ("Russian", "AI Фитнес-тренер")]:
        at = AppTest.from_file(APP, default_timeout=30).run()
        assert not at.exception
        at.selectbox(key="language").select(language).run()
        assert title in at.title[0].value


def test_muscle_field_only_for_build_muscle():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.selectbox(key="goal").select("build_muscle").run()
    assert any(sb.key == "muscle" for sb in at.selectbox)
    at.selectbox(key="goal").select("lose_weight").run()
    assert not any(sb.key == "muscle" for sb in at.selectbox)


@pytest.mark.parametrize("language", ["English", "Armenian", "Russian"])
def test_missing_key_warning_names_gemini_variable(language):
    """Regression: the warning must name GEMINI_API_KEY, never the old GROQ_KEY."""
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.selectbox(key="language").select(language).run()
    at.button[0].click().run()

    assert not at.exception
    assert len(at.warning) == 1
    warning = at.warning[0].value
    assert warning == t(language, "missing_key")
    assert "GEMINI_API_KEY" in warning
    assert "GROQ" not in warning.upper()


def test_without_key_shows_targets_and_warning():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.number_input[0].set_value(28)
    at.number_input[1].set_value(178.0)
    at.number_input[2].set_value(75.0)
    at.radio(key="gender").set_value("male")
    at.selectbox(key="activity").select("moderate")
    at.button[0].click().run()
    assert not at.exception
    assert at.metric[0].value == "2678 kcal"
    assert len(at.warning) == 1


def test_with_mocked_ai_shows_workout_and_nutrition_tabs(monkeypatch):
    content = f"Intro\n{WORKOUT_MARKER}\n**Squat** – 3 x 10\n{NUTRITION_MARKER}\n**Breakfast**: oats"
    client, completions = make_fake_client(content)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr("fitness_coach.ai.create_gemini_client", lambda key: client)

    at = AppTest.from_file(APP, default_timeout=30).run()
    at.button[0].click().run()

    assert not at.exception
    assert len(completions.calls) == 1
    assert len(at.tabs) == 2
    markdown = " ".join(m.value for m in at.markdown)
    assert "Squat" in markdown and "oats" in markdown


def test_rate_limit_shows_localized_error(monkeypatch):
    class RateLimited(Exception):
        code = 429

    client, _ = make_fake_client(error=RateLimited("RESOURCE_EXHAUSTED"))
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr("fitness_coach.ai.create_gemini_client", lambda key: client)

    at = AppTest.from_file(APP, default_timeout=30).run()
    at.selectbox(key="language").select("Russian").run()
    at.button[0].click().run()

    assert not at.exception
    assert at.error[0].value == t("Russian", "ai_rate_limit")
    assert len(at.metric) == 4  # targets are still shown
