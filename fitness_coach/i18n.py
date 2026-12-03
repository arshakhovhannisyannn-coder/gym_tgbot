"""Localization: Armenian, English and Russian.

Option labels are the same button texts the original Telegram bot used, so the
bot looks unchanged for existing users.
"""

from __future__ import annotations

from typing import Optional

from fitness_coach.constants import (
    AGE_RANGE,
    DEFAULT_LANGUAGE,
    HEIGHT_RANGE_CM,
    LANGUAGES,
    OPTION_CATEGORIES,
    WEIGHT_RANGE_KG,
)

# Native names shown on the language picker.
LANGUAGE_NATIVE_NAMES = {
    "English": "English",
    "Armenian": "Հայերեն",
    "Russian": "Русский",
}

CHOOSE_LANGUAGE_PROMPT = "Choose language / Ընտրիր լեզուն / Выберите язык"

RESTART_LABELS = {
    "English": "🔄 Restart",
    "Armenian": "🔄 Սկսել նորից",
    "Russian": "🔄 Перезапуск",
}

OPTION_LABELS: dict[str, dict[str, dict[str, str]]] = {
    "English": {
        "gender": {"male": "Male", "female": "Female"},
        "activity": {
            "sedentary": "Sedentary",
            "light": "Light",
            "moderate": "Moderate",
            "active": "Active",
            "very_active": "Very Active",
        },
        "goal": {
            "lose_weight": "Lose Weight",
            "build_muscle": "Build Muscle",
            "maintain": "Maintain",
        },
        "level": {
            "beginner": "Beginner",
            "intermediate": "Intermediate",
            "advanced": "Advanced",
        },
        "muscle": {
            "chest": "Chest",
            "back": "Back",
            "legs": "Legs",
            "arms": "Arms",
            "shoulders": "Shoulders",
        },
    },
    "Armenian": {
        "gender": {"male": "Տղամարդ", "female": "Կին"},
        "activity": {
            "sedentary": "Նստակյաց",
            "light": "Թեթև",
            "moderate": "Միջին",
            "active": "Ակտիվ",
            "very_active": "Շատ ակտիվ",
        },
        "goal": {
            "lose_weight": "Նիհարել",
            "build_muscle": "Մկաններ հավաքել",
            "maintain": "Պահպանել",
        },
        "level": {
            "beginner": "Սկսնակ",
            "intermediate": "Միջին",
            "advanced": "Փորձառու",
        },
        "muscle": {
            "chest": "Կրծքավանդակ",
            "back": "Մեջք",
            "legs": "Ոտքեր",
            "arms": "Ձեռքեր",
            "shoulders": "Ուսեր",
        },
    },
    "Russian": {
        "gender": {"male": "Мужчина", "female": "Женщина"},
        "activity": {
            "sedentary": "Сидячий",
            "light": "Легкий",
            "moderate": "Средний",
            "active": "Активный",
            "very_active": "Очень активный",
        },
        "goal": {
            "lose_weight": "Похудеть",
            "build_muscle": "Набрать массу",
            "maintain": "Поддерживать",
        },
        "level": {
            "beginner": "Новичок",
            "intermediate": "Средний",
            "advanced": "Продвинутый",
        },
        "muscle": {
            "chest": "Грудь",
            "back": "Спина",
            "legs": "Ноги",
            "arms": "Руки",
            "shoulders": "Плечи",
        },
    },
}

TEXTS: dict[str, dict[str, str]] = {
    "English": {
        "choose_language": "Choose your language:",
        "age": "Enter your age:",
        "height": "Enter your height (cm):",
        "weight": "Enter your weight (kg):",
        "activity": "Select your activity level:",
        "goal": "Select your goal:",
        "level": "Select your training level:",
        "gender": "Select your gender:",
        "muscle": "Which muscle group do you want to focus on?",
        "age_error": "Age must be a number between {min} and {max}.",
        "height_error": "Height must be a number between {min} and {max} cm.",
        "weight_error": "Weight must be a number between {min} and {max} kg.",
        "option_error": "Please choose one of the options on the keyboard below.",
        "ai_error": "AI generation failed. Try again later.",
        "ai_rate_limit": "The AI service is busy right now (request limit reached). Please try again in a minute.",
        "ai_timeout": "The AI took too long to answer. Please try again.",
        "ai_auth": "The AI service rejected the API key. Please contact the service owner.",
        "generating": "⏳ Generating your personal fitness plan...",
        # Web app
        "app_title": "AI Fitness Coach",
        "app_subtitle": "Personal workout and nutrition plans powered by Google Gemini.",
        "language_label": "Language",
        "profile_header": "Your profile",
        "age_label": "Age",
        "height_label": "Height (cm)",
        "weight_label": "Weight (kg)",
        "gender_label": "Gender",
        "activity_label": "Activity level",
        "goal_label": "Goal",
        "level_label": "Training level",
        "muscle_label": "Target muscle group",
        "submit": "Generate my plan",
        "targets_header": "Daily targets",
        "calories_label": "Calories",
        "protein_label": "Protein",
        "fat_label": "Fat",
        "carbs_label": "Carbs",
        "workout_header": "Workout plan",
        "nutrition_header": "Nutrition plan",
        "full_plan_header": "Your plan",
        "missing_key": "The GEMINI_API_KEY environment variable is not set, so AI plans "
        "cannot be generated. Your daily targets are shown below.",
        "spinner": "Generating your plan...",
        "disclaimer": "This plan is general guidance, not medical advice.",
    },
    "Armenian": {
        "choose_language": "Ընտրիր քո լեզուն՝",
        "age": "Մուտքագրիր քո տարիքը՝",
        "height": "Մուտքագրիր հասակը (սմ)՝",
        "weight": "Մուտքագրիր քաշը (կգ)՝",
        "activity": "Ընտրիր ակտիվության մակարդակը՝",
        "goal": "Ընտրիր քո նպատակը՝",
        "level": "Ընտրիր մարզման մակարդակը՝",
        "gender": "Ընտրիր սեռը՝",
        "muscle": "Ո՞ր մկանախմբի վրա ես ուզում կենտրոնանալ։",
        "age_error": "Տարիքը պետք է լինի թիվ {min}-ից {max} միջակայքում։",
        "height_error": "Հասակը պետք է լինի թիվ {min}-ից {max} սմ միջակայքում։",
        "weight_error": "Քաշը պետք է լինի թիվ {min}-ից {max} կգ միջակայքում։",
        "option_error": "Խնդրում ենք ընտրել ներքևի կոճակներից մեկը։",
        "ai_error": "AI գեներացիայի սխալ։ Փորձիր կրկին։",
        "ai_rate_limit": "AI ծառայությունը հիմա զբաղված է (հարցումների սահմանաչափը լրացել է)։ Փորձիր մեկ րոպեից։",
        "ai_timeout": "AI-ն չափազանց երկար էր պատասխանում։ Փորձիր կրկին։",
        "ai_auth": "AI ծառայությունը մերժեց API բանալին։ Կապվիր ծառայության սեփականատիրոջ հետ։",
        "generating": "⏳ Ստեղծում եմ քո անհատական ֆիթնես պլանը...",
        # Web app
        "app_title": "AI Ֆիթնես Մարզիչ",
        "app_subtitle": "Անհատական մարզման և սննդի պլաններ՝ Google Gemini-ի օգնությամբ։",
        "language_label": "Լեզու",
        "profile_header": "Քո տվյալները",
        "age_label": "Տարիք",
        "height_label": "Հասակ (սմ)",
        "weight_label": "Քաշ (կգ)",
        "gender_label": "Սեռ",
        "activity_label": "Ակտիվության մակարդակ",
        "goal_label": "Նպատակ",
        "level_label": "Մարզման մակարդակ",
        "muscle_label": "Թիրախային մկանախումբ",
        "submit": "Ստեղծել իմ պլանը",
        "targets_header": "Օրական նորմաներ",
        "calories_label": "Կալորիաներ",
        "protein_label": "Սպիտակուցներ",
        "fat_label": "Ճարպեր",
        "carbs_label": "Ածխաջրեր",
        "workout_header": "Մարզման պլան",
        "nutrition_header": "Սննդի պլան",
        "full_plan_header": "Քո պլանը",
        "missing_key": "GEMINI_API_KEY միջավայրի փոփոխականը սահմանված չէ, ուստի AI պլանը "
        "հնարավոր չէ ստեղծել։ Քո օրական նորմաները ներկայացված են ստորև։",
        "spinner": "Ստեղծում եմ պլանը...",
        "disclaimer": "Այս պլանը ընդհանուր ուղեցույց է և բժշկական խորհուրդ չէ։",
    },
    "Russian": {
        "choose_language": "Выберите язык:",
        "age": "Введите ваш возраст:",
        "height": "Введите ваш рост (см):",
        "weight": "Введите ваш вес (кг):",
        "activity": "Выберите уровень активности:",
        "goal": "Выберите цель:",
        "level": "Выберите уровень подготовки:",
        "gender": "Выберите пол:",
        "muscle": "На какую группу мышц сделать акцент?",
        "age_error": "Возраст должен быть числом от {min} до {max}.",
        "height_error": "Рост должен быть числом от {min} до {max} см.",
        "weight_error": "Вес должен быть числом от {min} до {max} кг.",
        "option_error": "Пожалуйста, выберите один из вариантов на клавиатуре ниже.",
        "ai_error": "Ошибка генерации AI. Попробуйте позже.",
        "ai_rate_limit": "Сервис AI сейчас перегружен (достигнут лимит запросов). Попробуйте через минуту.",
        "ai_timeout": "AI слишком долго отвечал. Попробуйте ещё раз.",
        "ai_auth": "Сервис AI отклонил API-ключ. Свяжитесь с владельцем сервиса.",
        "generating": "⏳ Составляю ваш персональный фитнес-план...",
        # Web app
        "app_title": "AI Фитнес-тренер",
        "app_subtitle": "Персональные планы тренировок и питания на базе Google Gemini.",
        "language_label": "Язык",
        "profile_header": "Ваш профиль",
        "age_label": "Возраст",
        "height_label": "Рост (см)",
        "weight_label": "Вес (кг)",
        "gender_label": "Пол",
        "activity_label": "Уровень активности",
        "goal_label": "Цель",
        "level_label": "Уровень подготовки",
        "muscle_label": "Целевая группа мышц",
        "submit": "Составить мой план",
        "targets_header": "Дневные нормы",
        "calories_label": "Калории",
        "protein_label": "Белки",
        "fat_label": "Жиры",
        "carbs_label": "Углеводы",
        "workout_header": "План тренировок",
        "nutrition_header": "План питания",
        "full_plan_header": "Ваш план",
        "missing_key": "Переменная окружения GEMINI_API_KEY не задана, поэтому AI-план "
        "нельзя сгенерировать. Ваши дневные нормы показаны ниже.",
        "spinner": "Составляю план...",
        "disclaimer": "Этот план носит общий характер и не является медицинской рекомендацией.",
    },
}

_RANGES = {
    "age_error": AGE_RANGE,
    "height_error": HEIGHT_RANGE_CM,
    "weight_error": WEIGHT_RANGE_KG,
}


def normalize_language(language: Optional[str]) -> str:
    """Return a supported language name, falling back to English."""
    return language if language in LANGUAGES else DEFAULT_LANGUAGE


def language_from_label(label: Optional[str]) -> str:
    """Map a language-picker label (e.g. 'Հայերեն') to a language name.

    Unknown input falls back to English, like the original bot.
    """
    for language, native in LANGUAGE_NATIVE_NAMES.items():
        if label in (native, language):
            return language
    return DEFAULT_LANGUAGE


def t(language: str, key: str) -> str:
    """Translated text; error messages get their allowed range filled in."""
    text = TEXTS[normalize_language(language)][key]
    if key in _RANGES:
        low, high = _RANGES[key]
        text = text.format(min=low, max=high)
    return text


def option_labels(language: str, category: str) -> dict[str, str]:
    """Ordered ``{key: label}`` mapping for one option category."""
    labels = OPTION_LABELS[normalize_language(language)][category]
    return {key: labels[key] for key in OPTION_CATEGORIES[category]}


def option_label(language: str, category: str, key: str) -> str:
    return OPTION_LABELS[normalize_language(language)][category][key]


def option_key(category: str, label: Optional[str], language: Optional[str] = None) -> Optional[str]:
    """Map a button label back to its canonical key.

    The user's own language is checked first (Armenian and Russian reuse the
    word for "medium" in two categories, but never inside one category),
    then every other language. Returns None for unknown labels.
    """
    if label is None:
        return None
    label = label.strip()
    first = [normalize_language(language)] if language else []
    for lang in first + [lang for lang in LANGUAGES if lang not in first]:
        for key, text in OPTION_LABELS[lang][category].items():
            if text == label:
                return key
    return None


def restart_label(language: str) -> str:
    return RESTART_LABELS[normalize_language(language)]


def is_restart_label(text: Optional[str]) -> bool:
    return text in RESTART_LABELS.values()
