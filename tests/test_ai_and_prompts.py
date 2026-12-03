import asyncio
from dataclasses import replace

import pytest

from fitness_coach.ai import (
    DEFAULT_MODEL,
    ERROR_AUTH,
    ERROR_GENERIC,
    ERROR_RATE_LIMIT,
    ERROR_TIMEOUT,
    AIGenerationError,
    PlanGenerator,
    classify_error,
    create_gemini_client,
    get_api_key,
    get_model_name,
    get_thinking_level,
)
from fitness_coach.calculations import calculate_targets
from fitness_coach.i18n import TEXTS
from fitness_coach.prompts import (
    FORMAT_HTML,
    FORMAT_MARKDOWN,
    NUTRITION_MARKER,
    SYSTEM_PROMPT,
    WORKOUT_MARKER,
    build_prompt,
    split_sections,
)
from fitness_coach.service import acreate_plan, create_plan
from tests.conftest import make_fake_client, prompt_of


class FakeAPIError(Exception):
    """Mimics google.genai.errors.APIError, which carries the HTTP status in .code."""

    def __init__(self, code, message="error"):
        super().__init__(f"{code} {message}")
        self.code = code


class ReadTimeout(Exception):
    """Same class name as httpx.ReadTimeout."""


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for name in ("GEMINI_API_KEY", "GEMINI_MODEL", "GEMINI_THINKING_LEVEL"):
        monkeypatch.delenv(name, raising=False)


def config_value(config, name):
    return config[name] if isinstance(config, dict) else getattr(config, name)


def test_generator_sends_expected_request(fake_client):
    client, models = fake_client
    text = PlanGenerator(client).generate("hello")
    assert text.startswith("<b>Workout Plan</b>")
    call = models.calls[0]
    assert call["model"] == DEFAULT_MODEL
    assert prompt_of(call) == "hello"
    assert config_value(call["config"], "system_instruction") == SYSTEM_PROMPT


def test_default_model_is_a_flash_model():
    assert DEFAULT_MODEL.startswith("gemini-") and "flash" in DEFAULT_MODEL


def test_model_is_configurable(monkeypatch, fake_client):
    monkeypatch.setenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    client, models = fake_client
    PlanGenerator(client).generate("hi")
    assert models.calls[0]["model"] == "gemini-3.5-flash-lite"
    assert PlanGenerator(client, model="custom").model == "custom"


def test_api_key_and_model_from_env(monkeypatch):
    assert get_api_key() is None
    monkeypatch.setenv("GEMINI_API_KEY", "  ")
    assert get_api_key() is None
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    assert get_api_key() == "test-key"
    assert get_model_name() == DEFAULT_MODEL


def test_thinking_level(monkeypatch):
    assert get_thinking_level() == "low"
    monkeypatch.setenv("GEMINI_THINKING_LEVEL", "default")
    assert get_thinking_level() is None
    monkeypatch.setenv("GEMINI_THINKING_LEVEL", "High")
    assert get_thinking_level() == "high"


def test_create_gemini_client_requires_key():
    with pytest.raises(ValueError):
        create_gemini_client("")


@pytest.mark.parametrize(
    "error, kind",
    [
        (FakeAPIError(429, "RESOURCE_EXHAUSTED"), ERROR_RATE_LIMIT),
        (FakeAPIError(401), ERROR_AUTH),
        (FakeAPIError(403, "PERMISSION_DENIED"), ERROR_AUTH),
        (FakeAPIError(400, "API key not valid. Please pass a valid API key."), ERROR_AUTH),
        (FakeAPIError(400, "Invalid argument"), ERROR_GENERIC),
        (FakeAPIError(504, "DEADLINE_EXCEEDED"), ERROR_TIMEOUT),
        (FakeAPIError(500, "INTERNAL"), ERROR_GENERIC),
        (ReadTimeout("timed out"), ERROR_TIMEOUT),
        (TimeoutError(), ERROR_TIMEOUT),
        (ConnectionError("network down"), ERROR_GENERIC),
    ],
)
def test_errors_are_classified(error, kind):
    assert classify_error(error) == kind
    client, _ = make_fake_client(error=error)
    with pytest.raises(AIGenerationError) as info:
        PlanGenerator(client).generate("hello")
    assert info.value.kind == kind


@pytest.mark.parametrize("kind", [ERROR_GENERIC, ERROR_RATE_LIMIT, ERROR_TIMEOUT, ERROR_AUTH])
def test_every_error_kind_is_translated(kind):
    for lang in TEXTS:
        assert TEXTS[lang][kind]


def test_error_message_does_not_leak_details():
    client, _ = make_fake_client(error=FakeAPIError(400, "API key not valid: secret-value"))
    with pytest.raises(AIGenerationError) as info:
        PlanGenerator(client).generate("hello")
    assert "secret-value" not in str(info.value)


@pytest.mark.parametrize("content", ["", "   ", None])
def test_generator_rejects_empty_answers(content):
    client, _ = make_fake_client(content=content)
    with pytest.raises(AIGenerationError):
        PlanGenerator(client).generate("hello")


def test_async_generation(fake_client):
    client, _ = fake_client
    assert asyncio.run(PlanGenerator(client).agenerate("hi")).startswith("<b>")


def test_html_prompt_keeps_original_structure(profile):
    targets = calculate_targets(28, 178, 75, "male", "moderate")
    prompt = build_prompt(profile, targets, FORMAT_HTML)
    assert "Respond ONLY in English" in prompt
    assert "Use ONLY <b> HTML tags" in prompt
    assert "<b>Workout Plan</b>" in prompt and "<b>Diet Plan</b>" in prompt
    assert "5 exercises" in prompt
    assert f"Calories: {targets.calories}" in prompt
    assert "Target Muscle: Chest" in prompt
    assert "Gender: Male" in prompt and "Activity: Moderate" in prompt


def test_prompt_without_muscle_does_not_crash(profile):
    # The original bot raised KeyError here for "Lose Weight" / "Maintain".
    lose = replace(profile, goal="lose_weight", muscle=None, language="Armenian")
    prompt = build_prompt(lose, calculate_targets(28, 178, 75, "male", "moderate"))
    assert "Target Muscle: Not applicable" in prompt
    assert "Respond ONLY in Armenian" in prompt


def test_markdown_prompt_has_markers(profile):
    prompt = build_prompt(profile, calculate_targets(28, 178, 75, "male", "moderate"), FORMAT_MARKDOWN)
    assert WORKOUT_MARKER in prompt and NUTRITION_MARKER in prompt
    assert "**Workout Plan**" in prompt and "<b>" not in prompt


def test_unknown_format_rejected(profile):
    with pytest.raises(ValueError):
        build_prompt(profile, calculate_targets(28, 178, 75, "male", "moderate"), "pdf")


def test_split_sections():
    text = f"Intro\n{WORKOUT_MARKER}\nSquats\n{NUTRITION_MARKER}\nOats"
    assert split_sections(text) == ("Intro", "Squats", "Oats")


def test_split_sections_falls_back_when_markers_missing():
    assert split_sections("Just a plan") == ("Just a plan", "", "")
    reversed_text = f"{NUTRITION_MARKER}\nOats\n{WORKOUT_MARKER}\nSquats"
    intro, workout, nutrition = split_sections(reversed_text)
    assert workout == nutrition == "" and "Oats" in intro and "===" not in intro


def test_create_plan_uses_shared_calculation(profile, fake_client):
    client, completions = fake_client
    plan = create_plan(profile, PlanGenerator(client))
    assert plan.targets == calculate_targets(28, 178, 75, "male", "moderate")
    assert str(plan.targets.calories) in prompt_of(completions.calls[0])


def test_acreate_plan(profile, fake_client):
    client, _ = fake_client
    plan = asyncio.run(acreate_plan(profile, PlanGenerator(client), FORMAT_MARKDOWN))
    assert plan.text
