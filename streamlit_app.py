"""Streamlit web interface: ``streamlit run streamlit_app.py``.

Uses the same business logic as the Telegram bot (``fitness_coach``).
The Gemini key is read from the GEMINI_API_KEY environment variable or from
Streamlit secrets (.streamlit/secrets.toml); GEMINI_MODEL is optional.
"""

from __future__ import annotations

import os
from typing import Optional

import streamlit as st
from dotenv import load_dotenv

from fitness_coach.ai import AIGenerationError, PlanGenerator, create_gemini_client, get_model_name
from fitness_coach.constants import (
    AGE_RANGE,
    HEIGHT_RANGE_CM,
    LANGUAGES,
    OPTION_CATEGORIES,
    WEIGHT_RANGE_KG,
)
from fitness_coach.i18n import LANGUAGE_NATIVE_NAMES, option_label, t
from fitness_coach.models import UserProfile, needs_muscle_group
from fitness_coach.prompts import FORMAT_MARKDOWN, split_sections
from fitness_coach.service import create_plan, targets_for
from fitness_coach.validation import ValidationError, parse_age, parse_height, parse_weight

load_dotenv()

st.set_page_config(page_title="AI Fitness Coach", page_icon="🏋️", layout="centered")

st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background: rgba(76, 139, 245, 0.08);
        border: 1px solid rgba(76, 139, 245, 0.25);
        border-radius: 12px;
        padding: 12px 16px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def get_secret(name: str) -> Optional[str]:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        return st.secrets.get(name) or None
    except Exception:  # no secrets.toml present
        return None


@st.cache_resource(show_spinner=False)
def get_generator(api_key: str, model: str) -> PlanGenerator:
    return PlanGenerator(create_gemini_client(api_key), model)


def option_select(lang: str, category: str, label_key: str, horizontal: bool = False) -> str:
    keys = list(OPTION_CATEGORIES[category])
    format_func = lambda key: option_label(lang, category, key)  # noqa: E731
    if horizontal:
        return st.radio(t(lang, label_key), keys, format_func=format_func, horizontal=True, key=category)
    return st.selectbox(t(lang, label_key), keys, format_func=format_func, key=category)


# ---------------------------------------------------------------- sidebar

with st.sidebar:
    lang = st.selectbox(
        "🌐 Language / Լեզու / Язык",
        LANGUAGES,
        format_func=lambda name: LANGUAGE_NATIVE_NAMES[name],
        key="language",
    )
    st.caption(t(lang, "disclaimer"))

st.title(f"🏋️ {t(lang, 'app_title')}")
st.write(t(lang, "app_subtitle"))

# ---------------------------------------------------------------- form

st.subheader(t(lang, "profile_header"))

col1, col2, col3 = st.columns(3)
with col1:
    age = st.number_input(
        t(lang, "age_label"), min_value=AGE_RANGE[0], max_value=AGE_RANGE[1], value=28, step=1
    )
with col2:
    height = st.number_input(
        t(lang, "height_label"),
        min_value=float(HEIGHT_RANGE_CM[0]),
        max_value=float(HEIGHT_RANGE_CM[1]),
        value=175.0,
        step=1.0,
    )
with col3:
    weight = st.number_input(
        t(lang, "weight_label"),
        min_value=float(WEIGHT_RANGE_KG[0]),
        max_value=float(WEIGHT_RANGE_KG[1]),
        value=75.0,
        step=0.5,
    )

gender = option_select(lang, "gender", "gender_label", horizontal=True)

col4, col5 = st.columns(2)
with col4:
    activity = option_select(lang, "activity", "activity_label")
    level = option_select(lang, "level", "level_label")
with col5:
    goal = option_select(lang, "goal", "goal_label")
    muscle = option_select(lang, "muscle", "muscle_label") if needs_muscle_group(goal) else None

submitted = st.button(t(lang, "submit"), type="primary")

# ---------------------------------------------------------------- results

if submitted:
    try:
        profile = UserProfile(
            language=lang,
            age=parse_age(age),
            height_cm=parse_height(height),
            weight_kg=parse_weight(weight),
            gender=gender,
            activity=activity,
            goal=goal,
            level=level,
            muscle=muscle,
        )
    except ValidationError as error:
        st.error(t(lang, error.message_key))
        st.stop()

    st.session_state["targets"] = targets_for(profile)
    st.session_state["plan_text"] = None
    st.session_state["plan_error"] = None

    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        st.session_state["plan_error"] = "missing_key"
    else:
        with st.spinner(t(lang, "spinner")):
            try:
                model = get_secret("GEMINI_MODEL") or get_model_name()
                plan = create_plan(profile, get_generator(api_key, model), FORMAT_MARKDOWN)
                st.session_state["plan_text"] = plan.text
            except AIGenerationError as error:
                st.session_state["plan_error"] = error.kind

targets = st.session_state.get("targets")
if targets:
    st.subheader(t(lang, "targets_header"))
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(t(lang, "calories_label"), f"{targets.calories} kcal")
    m2.metric(t(lang, "protein_label"), f"{targets.protein_g} g")
    m3.metric(t(lang, "fat_label"), f"{targets.fat_g} g")
    m4.metric(t(lang, "carbs_label"), f"{targets.carbs_g} g")

    error_key = st.session_state.get("plan_error")
    if error_key == "missing_key":
        st.warning(t(lang, "missing_key"))
    elif error_key:
        st.error(t(lang, error_key))

    plan_text = st.session_state.get("plan_text")
    if plan_text:
        intro, workout, nutrition = split_sections(plan_text)
        if workout and nutrition:
            if intro:
                st.markdown(intro)
            tab_workout, tab_nutrition = st.tabs(
                [f"💪 {t(lang, 'workout_header')}", f"🥗 {t(lang, 'nutrition_header')}"]
            )
            tab_workout.markdown(workout)
            tab_nutrition.markdown(nutrition)
        else:
            st.subheader(t(lang, "full_plan_header"))
            st.markdown(intro)
