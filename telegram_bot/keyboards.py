"""Reply keyboards. Labels come from ``fitness_coach.i18n``."""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

from fitness_coach.constants import LANGUAGES
from fitness_coach.i18n import LANGUAGE_NATIVE_NAMES, option_labels, restart_label


def _keyboard(labels: list[str]) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=label)] for label in labels],
        resize_keyboard=True,
    )


def language_keyboard() -> ReplyKeyboardMarkup:
    return _keyboard([LANGUAGE_NATIVE_NAMES[lang] for lang in LANGUAGES])


def restart_keyboard(lang: str) -> ReplyKeyboardMarkup:
    return _keyboard([restart_label(lang)])


def options_keyboard(lang: str, category: str) -> ReplyKeyboardMarkup:
    """Keyboard for gender / activity / goal / level / muscle, with Restart."""
    labels = list(option_labels(lang, category).values())
    return _keyboard(labels + [restart_label(lang)])
