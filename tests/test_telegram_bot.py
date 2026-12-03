"""Telegram handler tests with mocked messages and a fake AI client.

These need aiogram installed (they run in GitHub Actions).
"""

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

pytest.importorskip("aiogram")

from aiogram.exceptions import TelegramBadRequest  # noqa: E402
from aiogram.fsm.context import FSMContext  # noqa: E402
from aiogram.fsm.storage.base import StorageKey  # noqa: E402
from aiogram.fsm.storage.memory import MemoryStorage  # noqa: E402
from aiogram.methods import SendMessage  # noqa: E402

from fitness_coach.ai import PlanGenerator  # noqa: E402
from fitness_coach.i18n import CHOOSE_LANGUAGE_PROMPT, t  # noqa: E402
from telegram_bot import handlers  # noqa: E402
from telegram_bot.formatting import split_message, strip_html  # noqa: E402
from telegram_bot.keyboards import language_keyboard, options_keyboard  # noqa: E402
from telegram_bot.states import ProfileStates  # noqa: E402
from tests.conftest import make_fake_client, prompt_of  # noqa: E402


def run(coro):
    return asyncio.run(coro)


def new_state() -> FSMContext:
    return FSMContext(storage=MemoryStorage(), key=StorageKey(bot_id=1, chat_id=1, user_id=1))


def new_message(text):
    loading = SimpleNamespace(delete=AsyncMock())
    return SimpleNamespace(text=text, answer=AsyncMock(return_value=loading), loading=loading)


def answers(message):
    return [call.args[0] for call in message.answer.call_args_list]


def button_texts(markup):
    return [row[0].text for row in markup.keyboard]


# ---------------------------------------------------------------- keyboards


def test_language_keyboard_labels():
    assert button_texts(language_keyboard()) == ["English", "Հայերեն", "Русский"]


def test_options_keyboard_keeps_original_labels_and_restart():
    assert button_texts(options_keyboard("English", "goal")) == [
        "Lose Weight",
        "Build Muscle",
        "Maintain",
        "🔄 Restart",
    ]
    assert button_texts(options_keyboard("Armenian", "gender"))[-1] == "🔄 Սկսել նորից"


# ---------------------------------------------------------------- formatting


def test_split_message_respects_limit():
    text = "\n".join(f"Line {i} " + "x" * 50 for i in range(200))
    chunks = split_message(text, limit=500)
    assert all(len(chunk) <= 500 for chunk in chunks)
    assert "".join(chunks).replace("\n", "") == text.replace("\n", "")


def test_split_message_short_text_and_long_line():
    assert split_message("hello") == ["hello"]
    assert split_message("") == []
    chunks = split_message("y" * 1200, limit=500)
    assert [len(c) for c in chunks] == [500, 500, 200]


def test_strip_html():
    assert strip_html("<b>Plan</b> 3 < 5") == "Plan 3 < 5"


# ---------------------------------------------------------------- flow


async def walk_to_gender(state, lang_label="English", goal="Lose Weight"):
    await handlers.cmd_start(new_message("/start"), state)
    await handlers.proc_language(new_message(lang_label), state)
    await handlers.proc_age(new_message("28"), state)
    await handlers.proc_height(new_message("178"), state)
    await handlers.proc_weight(new_message("75"), state)
    await handlers.proc_activity(new_message("Moderate"), state)
    await handlers.proc_goal(new_message(goal), state)
    await handlers.proc_level(new_message("Intermediate"), state)


def test_start_asks_for_language():
    state = new_state()
    message = new_message("/start")
    run(handlers.cmd_start(message, state))
    assert answers(message) == [CHOOSE_LANGUAGE_PROMPT]
    assert run(state.get_state()) == ProfileStates.language.state


def test_lose_weight_flow_generates_plan_without_muscle_step():
    """Regression: the original bot crashed (KeyError 'muscle') on this path."""
    state = new_state()
    client, completions = make_fake_client("<b>Workout Plan</b>\nSquat – 3 x 10")

    async def scenario():
        await walk_to_gender(state, goal="Lose Weight")
        message = new_message("Male")
        await handlers.proc_gender(message, state, PlanGenerator(client))
        return message

    message = run(scenario())
    assert answers(message)[0] == t("English", "generating")
    assert answers(message)[-1] == "<b>Workout Plan</b>\nSquat – 3 x 10"
    message.loading.delete.assert_awaited()
    prompt = prompt_of(completions.calls[0])
    assert "Target Muscle: Not applicable" in prompt
    assert "Activity: Moderate" in prompt
    assert run(state.get_state()) is None  # conversation finished


def test_build_muscle_flow_asks_for_muscle_group():
    state = new_state()
    client, completions = make_fake_client()

    async def scenario():
        await walk_to_gender(state, goal="Build Muscle")
        gender_msg = new_message("Male")
        await handlers.proc_gender(gender_msg, state, PlanGenerator(client))
        assert answers(gender_msg) == [t("English", "muscle")]
        assert await state.get_state() == ProfileStates.muscle.state
        muscle_msg = new_message("Chest")
        await handlers.proc_muscle(muscle_msg, state, PlanGenerator(client))
        return muscle_msg

    run(scenario())
    assert "Target Muscle: Chest" in prompt_of(completions.calls[0])


def test_armenian_activity_uses_correct_factor():
    """Regression: the original bot ignored Armenian/Russian activity levels (always 1.2)."""
    state = new_state()
    client, completions = make_fake_client()

    async def scenario():
        await handlers.cmd_start(new_message("/start"), state)
        await handlers.proc_language(new_message("Հայերեն"), state)
        await handlers.proc_age(new_message("28"), state)
        await handlers.proc_height(new_message("178"), state)
        await handlers.proc_weight(new_message("75"), state)
        await handlers.proc_activity(new_message("Շատ ակտիվ"), state)
        await handlers.proc_goal(new_message("Պահպանել"), state)
        await handlers.proc_level(new_message("Միջին"), state)
        await handlers.proc_gender(new_message("Տղամարդ"), state, PlanGenerator(client))

    run(scenario())
    prompt = prompt_of(completions.calls[0])
    assert "Activity: Very Active" in prompt
    assert "Calories: 3282" in prompt  # 1727.5 * 1.9
    assert "Respond ONLY in Armenian" in prompt


def test_invalid_age_keeps_state_and_shows_error():
    state = new_state()

    async def scenario():
        await handlers.cmd_start(new_message("/start"), state)
        await handlers.proc_language(new_message("Русский"), state)
        message = new_message("abc")
        await handlers.proc_age(message, state)
        return message

    message = run(scenario())
    assert answers(message) == [t("Russian", "age_error")]
    assert run(state.get_state()) == ProfileStates.age.state


def test_non_text_message_is_handled():
    state = new_state()

    async def scenario():
        await handlers.cmd_start(new_message("/start"), state)
        await handlers.proc_language(new_message("English"), state)
        message = new_message(None)  # e.g. a sticker
        await handlers.proc_age(message, state)
        return message

    assert answers(run(scenario())) == [t("English", "age_error")]


def test_unknown_option_is_rejected():
    state = new_state()

    async def scenario():
        await handlers.cmd_start(new_message("/start"), state)
        await handlers.proc_language(new_message("English"), state)
        await handlers.proc_age(new_message("28"), state)
        await handlers.proc_height(new_message("178"), state)
        await handlers.proc_weight(new_message("75"), state)
        message = new_message("Couch potato")
        await handlers.proc_activity(message, state)
        return message

    message = run(scenario())
    assert answers(message) == [t("English", "option_error")]
    assert run(state.get_state()) == ProfileStates.activity.state


def test_ai_failure_shows_localized_error():
    state = new_state()
    client, _ = make_fake_client(error=RuntimeError("rate limited"))

    async def scenario():
        await walk_to_gender(state, lang_label="Русский", goal="Поддерживать")
        message = new_message("Женщина")
        await handlers.proc_gender(message, state, PlanGenerator(client))
        return message

    # walk_to_gender sends English labels for activity/level; option_key accepts
    # labels from any language, so this still reaches the gender step.
    message = run(scenario())
    assert answers(message)[-1] == t("Russian", "ai_error")
    message.loading.delete.assert_awaited()


def test_bad_html_is_resent_as_plain_text():
    error = TelegramBadRequest(method=SendMessage(chat_id=1, text="x"), message="can't parse entities")
    message = SimpleNamespace(answer=AsyncMock(side_effect=[error, None]))
    run(handlers.send_long_html(message, "<b>Plan</b> <i>tip"))
    second = message.answer.call_args_list[1]
    assert second.args[0] == "Plan tip"
    assert second.kwargs["parse_mode"] is None


def test_restart_returns_to_language_selection():
    state = new_state()
    message = new_message("🔄 Restart")

    async def scenario():
        await state.set_state(ProfileStates.goal)
        await handlers.restart(message, state)

    run(scenario())
    assert answers(message) == [CHOOSE_LANGUAGE_PROMPT]
    assert run(state.get_state()) == ProfileStates.language.state


def test_dispatcher_wiring(fake_client):
    pytest.importorskip("dotenv")
    from main import build_dispatcher

    client, _ = fake_client
    generator = PlanGenerator(client)
    dp = build_dispatcher(generator)
    assert dp["generator"] is generator


def test_rate_limit_shows_specific_message():
    class RateLimited(Exception):
        code = 429

    state = new_state()
    client, _ = make_fake_client(error=RateLimited("RESOURCE_EXHAUSTED"))

    async def scenario():
        await walk_to_gender(state, lang_label="Հայերեն", goal="Lose Weight")
        message = new_message("Կին")
        await handlers.proc_gender(message, state, PlanGenerator(client))
        return message

    assert answers(run(scenario()))[-1] == t("Armenian", "ai_rate_limit")
