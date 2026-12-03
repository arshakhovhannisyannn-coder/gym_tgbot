import asyncio
from dataclasses import replace

import pytest

from fitness_coach.ai import MODEL, TEMPERATURE, AIGenerationError, PlanGenerator, create_groq_client
from fitness_coach.calculations import calculate_targets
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
from tests.conftest import make_fake_client


def test_generator_sends_expected_request(fake_client):
    client, completions = fake_client
    text = PlanGenerator(client).generate("hello")
    assert text.startswith("<b>Workout Plan</b>")
    call = completions.calls[0]
    assert call["model"] == MODEL == "llama-3.3-70b-versatile"
    assert call["temperature"] == TEMPERATURE == 0.3
    assert call["messages"][0] == {"role": "system", "content": SYSTEM_PROMPT}
    assert call["messages"][1] == {"role": "user", "content": "hello"}


def test_generator_wraps_api_errors():
    client, _ = make_fake_client(error=ConnectionError("network down"))
    with pytest.raises(AIGenerationError):
        PlanGenerator(client).generate("hello")


@pytest.mark.parametrize("content", ["", "   ", None])
def test_generator_rejects_empty_answers(content):
    client, _ = make_fake_client(content=content)
    with pytest.raises(AIGenerationError):
        PlanGenerator(client).generate("hello")


def test_async_generation(fake_client):
    client, _ = fake_client
    assert asyncio.run(PlanGenerator(client).agenerate("hi")).startswith("<b>")


def test_create_groq_client_requires_key():
    with pytest.raises(ValueError):
        create_groq_client("")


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
    assert str(plan.targets.calories) in completions.calls[0]["messages"][1]["content"]


def test_acreate_plan(profile, fake_client):
    client, _ = fake_client
    plan = asyncio.run(acreate_plan(profile, PlanGenerator(client), FORMAT_MARKDOWN))
    assert plan.text
