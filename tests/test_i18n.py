import pytest

from fitness_coach.constants import LANGUAGES, OPTION_CATEGORIES
from fitness_coach.i18n import (
    OPTION_LABELS,
    TEXTS,
    is_restart_label,
    language_from_label,
    option_key,
    option_labels,
    restart_label,
    t,
)


def test_all_languages_have_the_same_text_keys():
    english = set(TEXTS["English"])
    for lang in LANGUAGES:
        assert set(TEXTS[lang]) == english, lang


@pytest.mark.parametrize("lang", LANGUAGES)
def test_every_option_has_a_label(lang):
    for category, keys in OPTION_CATEGORIES.items():
        labels = OPTION_LABELS[lang][category]
        assert set(labels) == set(keys)
        assert all(label.strip() for label in labels.values())


@pytest.mark.parametrize("lang", LANGUAGES)
def test_labels_are_unique_within_a_category(lang):
    for category in OPTION_CATEGORIES:
        values = list(OPTION_LABELS[lang][category].values())
        assert len(values) == len(set(values)), (lang, category)


@pytest.mark.parametrize("lang", LANGUAGES)
def test_label_round_trip(lang):
    for category in OPTION_CATEGORIES:
        for key, label in option_labels(lang, category).items():
            assert option_key(category, label, lang) == key


def test_original_button_labels_are_preserved():
    assert option_key("goal", "Lose Weight") == "lose_weight"
    assert option_key("goal", "Մկաններ հավաքել") == "build_muscle"
    assert option_key("activity", "Очень активный") == "very_active"
    assert option_key("gender", "Տղամարդ") == "male"


def test_shared_word_resolves_by_category():
    # "Միջին" / "Средний" mean "medium" both as an activity and as a level.
    assert option_key("activity", "Միջին", "Armenian") == "moderate"
    assert option_key("level", "Միջին", "Armenian") == "intermediate"
    assert option_key("activity", "Средний", "Russian") == "moderate"
    assert option_key("level", "Средний", "Russian") == "intermediate"


def test_unknown_option_returns_none():
    assert option_key("goal", "Become an astronaut") is None
    assert option_key("goal", None) is None


def test_language_picker():
    assert language_from_label("Հայերեն") == "Armenian"
    assert language_from_label("Русский") == "Russian"
    assert language_from_label("English") == "English"
    assert language_from_label("Deutsch") == "English"  # original fallback
    assert language_from_label(None) == "English"


def test_error_messages_include_ranges():
    assert "10" in t("English", "age_error") and "100" in t("English", "age_error")
    assert "250" in t("Russian", "height_error")
    assert "300" in t("Armenian", "weight_error")


def test_restart_labels():
    for lang in LANGUAGES:
        assert is_restart_label(restart_label(lang))
    assert not is_restart_label("Restart")
