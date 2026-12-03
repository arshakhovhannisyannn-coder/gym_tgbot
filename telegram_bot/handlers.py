"""aiogram 3 handlers.

The conversation flow is the same as in the original bot:
/start -> language -> age -> height -> weight -> activity -> goal -> level
-> gender -> (muscle group, only for "Build Muscle") -> AI plan.

The plan generator is injected by the dispatcher (``dp["generator"]``), so the
handlers can be tested with a fake generator.
"""

from __future__ import annotations

import contextlib
import logging
from typing import Callable

from aiogram import F, Router, types
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State

from fitness_coach.ai import AIGenerationError, PlanGenerator
from fitness_coach.i18n import (
    CHOOSE_LANGUAGE_PROMPT,
    RESTART_LABELS,
    language_from_label,
    option_key,
    t,
)
from fitness_coach.models import UserProfile, needs_muscle_group
from fitness_coach.prompts import FORMAT_HTML
from fitness_coach.service import acreate_plan
from fitness_coach.validation import ValidationError, parse_age, parse_height, parse_weight
from telegram_bot.formatting import split_message, strip_html
from telegram_bot.keyboards import language_keyboard, options_keyboard, restart_keyboard
from telegram_bot.states import ProfileStates

logger = logging.getLogger(__name__)
router = Router(name="fitness_coach")

HELP_TEXT = """
🤖 <b>Fitness Coach Bot</b>

This bot creates:
• Personal workout plan
• Nutrition plan
• Calories & macros

Commands:
/start - start bot
/help - help
/about - about bot
"""

ABOUT_TEXT = """
🏋️ <b>AI Fitness Coach</b>

AI powered training & nutrition planner.

Features:
✔ Personalized workouts
✔ Nutrition planning
✔ AI generated training program

Made with ❤️ using:
• Aiogram
• Google Gemini
"""


# ---------------------------------------------------------------- commands


async def ask_language(message: types.Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(CHOOSE_LANGUAGE_PROMPT, reply_markup=language_keyboard())
    await state.set_state(ProfileStates.language)


@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext) -> None:
    await ask_language(message, state)


@router.message(Command("help"))
async def cmd_help(message: types.Message) -> None:
    await message.answer(HELP_TEXT)


@router.message(Command("about"))
async def cmd_about(message: types.Message) -> None:
    await message.answer(ABOUT_TEXT)


# Registered before the state handlers so Restart works at any step.
@router.message(F.text.in_(set(RESTART_LABELS.values())))
async def restart(message: types.Message, state: FSMContext) -> None:
    await ask_language(message, state)


# ---------------------------------------------------------------- language


@router.message(ProfileStates.language)
async def proc_language(message: types.Message, state: FSMContext) -> None:
    lang = language_from_label(message.text)
    await state.update_data(language=lang)
    await message.answer(t(lang, "age"), reply_markup=types.ReplyKeyboardRemove())
    await state.set_state(ProfileStates.age)


# ---------------------------------------------------------------- numbers


async def _language(state: FSMContext) -> str:
    data = await state.get_data()
    return data.get("language", "English")


async def _number_step(
    message: types.Message,
    state: FSMContext,
    field: str,
    parser: Callable[[str], float],
    next_prompt: str,
    next_state: State,
    next_category: str | None = None,
) -> None:
    lang = await _language(state)
    try:
        value = parser(message.text)
    except ValidationError as error:
        await message.answer(t(lang, error.message_key))
        return

    await state.update_data(**{field: value})
    markup = (
        options_keyboard(lang, next_category)
        if next_category
        else types.ReplyKeyboardRemove()
    )
    await message.answer(t(lang, next_prompt), reply_markup=markup)
    await state.set_state(next_state)


@router.message(ProfileStates.age)
async def proc_age(message: types.Message, state: FSMContext) -> None:
    await _number_step(message, state, "age", parse_age, "height", ProfileStates.height)


@router.message(ProfileStates.height)
async def proc_height(message: types.Message, state: FSMContext) -> None:
    await _number_step(message, state, "height", parse_height, "weight", ProfileStates.weight)


@router.message(ProfileStates.weight)
async def proc_weight(message: types.Message, state: FSMContext) -> None:
    await _number_step(
        message, state, "weight", parse_weight, "activity", ProfileStates.activity, "activity"
    )


# ---------------------------------------------------------------- options


async def _read_option(message: types.Message, state: FSMContext, category: str) -> str | None:
    """Return the canonical option key, or re-show the keyboard and return None."""
    lang = await _language(state)
    key = option_key(category, message.text, lang)
    if key is None:
        await message.answer(t(lang, "option_error"), reply_markup=options_keyboard(lang, category))
    return key


async def _option_step(
    message: types.Message,
    state: FSMContext,
    category: str,
    next_category: str,
    next_state: State,
) -> None:
    key = await _read_option(message, state, category)
    if key is None:
        return
    await state.update_data(**{category: key})
    lang = await _language(state)
    await message.answer(t(lang, next_category), reply_markup=options_keyboard(lang, next_category))
    await state.set_state(next_state)


@router.message(ProfileStates.activity)
async def proc_activity(message: types.Message, state: FSMContext) -> None:
    await _option_step(message, state, "activity", "goal", ProfileStates.goal)


@router.message(ProfileStates.goal)
async def proc_goal(message: types.Message, state: FSMContext) -> None:
    await _option_step(message, state, "goal", "level", ProfileStates.level)


@router.message(ProfileStates.level)
async def proc_level(message: types.Message, state: FSMContext) -> None:
    await _option_step(message, state, "level", "gender", ProfileStates.gender)


@router.message(ProfileStates.gender)
async def proc_gender(
    message: types.Message, state: FSMContext, generator: PlanGenerator
) -> None:
    key = await _read_option(message, state, "gender")
    if key is None:
        return
    await state.update_data(gender=key)
    data = await state.get_data()

    if needs_muscle_group(data["goal"]):
        lang = data["language"]
        await message.answer(t(lang, "muscle"), reply_markup=options_keyboard(lang, "muscle"))
        await state.set_state(ProfileStates.muscle)
        return

    await _generate_and_send(message, state, generator)


@router.message(ProfileStates.muscle)
async def proc_muscle(
    message: types.Message, state: FSMContext, generator: PlanGenerator
) -> None:
    key = await _read_option(message, state, "muscle")
    if key is None:
        return
    await state.update_data(muscle=key)
    await _generate_and_send(message, state, generator)


# ---------------------------------------------------------------- AI plan


def profile_from_data(data: dict) -> UserProfile:
    return UserProfile(
        language=data["language"],
        age=data["age"],
        height_cm=data["height"],
        weight_kg=data["weight"],
        gender=data["gender"],
        activity=data["activity"],
        goal=data["goal"],
        level=data["level"],
        muscle=data.get("muscle"),
    )


async def send_long_html(message: types.Message, text: str, reply_markup=None) -> None:
    """Send an AI answer, splitting it at Telegram's 4096-character limit.

    If Telegram rejects the model's HTML, the chunk is resent as plain text.
    """
    chunks = split_message(text)
    for index, chunk in enumerate(chunks):
        markup = reply_markup if index == len(chunks) - 1 else None
        try:
            await message.answer(chunk, reply_markup=markup)
        except TelegramBadRequest:
            logger.warning("Telegram rejected the HTML; resending as plain text")
            await message.answer(strip_html(chunk), reply_markup=markup, parse_mode=None)


async def _generate_and_send(
    message: types.Message, state: FSMContext, generator: PlanGenerator
) -> None:
    data = await state.get_data()
    lang = data["language"]
    loading = await message.answer(t(lang, "generating"), reply_markup=types.ReplyKeyboardRemove())

    try:
        plan = await acreate_plan(profile_from_data(data), generator, FORMAT_HTML)
    except AIGenerationError as error:
        await message.answer(t(lang, error.kind), reply_markup=restart_keyboard(lang))
        await state.clear()
        return
    finally:
        with contextlib.suppress(Exception):
            await loading.delete()

    await send_long_html(message, plan.text, reply_markup=restart_keyboard(lang))
    await state.clear()
