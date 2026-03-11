import os
import logging
import asyncio

from aiogram.client.default import DefaultBotProperties
from dotenv import load_dotenv
from groq import Groq

from aiogram import Bot, Dispatcher, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.filters import Command

from states import ProfileStates
from prompts import TEXTS, build_prompt
from keyboards import (
    language_keyboard,
    activity_keyboard,
    goal_keyboard,
    level_keyboard,
    gender_keyboard,
    muscle_keyboard,
    restart_keyboard,
)

# ================= LOAD ENV =================

load_dotenv()

TG_TOKEN = os.getenv("TG_TOKEN")
GROQ_KEY = os.getenv("GROQ_KEY")

if not TG_TOKEN or not GROQ_KEY:
    raise ValueError("TG_TOKEN and GROQ_KEY must be set in .env file")

# ================= LOGGING =================

logging.basicConfig(level=logging.INFO)

# ================= INIT =================

bot = Bot(
    token=TG_TOKEN,
    default=DefaultBotProperties(parse_mode="HTML")
)

dp = Dispatcher(storage=MemoryStorage())
client = Groq(api_key=GROQ_KEY)

# ================= CALORIES =================

ACTIVITY_FACTORS = {
    "Sedentary": 1.2,
    "Light": 1.375,
    "Moderate": 1.55,
    "Active": 1.725,
    "Very Active": 1.9,
}


def calculate_calories_and_macros(age, height, weight, gender, activity):

    if gender.lower().startswith(("m", "м", "տ")):
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    tdee = bmr * ACTIVITY_FACTORS.get(activity, 1.2)

    protein = weight * 2
    fats = weight * 0.8
    carbs = (tdee - (protein * 4 + fats * 9)) / 4

    return round(tdee), round(protein), round(fats), round(carbs)


# ================= AI =================

def generate_plan(prompt: str) -> str:

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {"role": "system", "content": "You are an elite professional fitness coach."},
            {"role": "user", "content": prompt},
        ],
    )

    return completion.choices[0].message.content.strip()


# ================= START =================

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):

    await state.clear()

    await message.answer(
        "Choose language / Ընտրիր լեզուն / Выберите язык",
        reply_markup=language_keyboard(),
    )

    await state.set_state(ProfileStates.language)


# ================= HELP =================

@dp.message(Command("help"))
async def help_cmd(message: types.Message):

    text = """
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

    await message.answer(text)


# ================= ABOUT =================

@dp.message(Command("about"))
async def about_cmd(message: types.Message):

    text = """
🏋️ <b>AI Fitness Coach</b>

AI powered training & nutrition planner.

Features:
✔ Personalized workouts  
✔ Nutrition planning  
✔ AI generated training program  

Made with ❤️ using:
• Aiogram
• Groq AI
"""

    await message.answer(text)


# ================= RESTART =================

@dp.message(lambda m: m.text in ["🔄 Restart", "🔄 Սկսել նորից", "🔄 Перезапуск"])
async def restart(message: types.Message, state: FSMContext):

    await state.clear()

    await message.answer(
        "Choose language / Ընտրիր լեզուն / Выберите язык",
        reply_markup=language_keyboard(),
    )

    await state.set_state(ProfileStates.language)


# ================= LANGUAGE =================

@dp.message(ProfileStates.language)
async def proc_language(message: types.Message, state: FSMContext):

    language_map = {
        "English": "English",
        "Հայերեն": "Armenian",
        "Русский": "Russian",
    }

    lang = language_map.get(message.text, "English")

    await state.update_data(language=lang)

    await message.answer(
        TEXTS[lang]["age"],
        reply_markup=types.ReplyKeyboardRemove(),
    )

    await state.set_state(ProfileStates.age)


# ================= AGE =================

@dp.message(ProfileStates.age)
async def proc_age(message: types.Message, state: FSMContext):

    data = await state.get_data()
    lang = data["language"]

    if not message.text.isdigit():
        return await message.answer(TEXTS[lang]["age_error"])

    await state.update_data(age=int(message.text))

    await message.answer(TEXTS[lang]["height"])

    await state.set_state(ProfileStates.height)


# ================= HEIGHT =================

@dp.message(ProfileStates.height)
async def proc_height(message: types.Message, state: FSMContext):

    data = await state.get_data()
    lang = data["language"]

    if not message.text.isdigit():
        return await message.answer(TEXTS[lang]["height_error"])

    await state.update_data(height=int(message.text))

    await message.answer(TEXTS[lang]["weight"])

    await state.set_state(ProfileStates.weight)


# ================= WEIGHT =================

@dp.message(ProfileStates.weight)
async def proc_weight(message: types.Message, state: FSMContext):

    data = await state.get_data()
    lang = data["language"]

    if not message.text.isdigit():
        return await message.answer(TEXTS[lang]["weight_error"])

    await state.update_data(weight=int(message.text))

    await message.answer(
        TEXTS[lang]["activity"],
        reply_markup=activity_keyboard(lang),
    )

    await state.set_state(ProfileStates.activity)


# ================= ACTIVITY =================

@dp.message(ProfileStates.activity)
async def proc_activity(message: types.Message, state: FSMContext):

    await state.update_data(activity=message.text)

    data = await state.get_data()
    lang = data["language"]

    await message.answer(
        TEXTS[lang]["goal"],
        reply_markup=goal_keyboard(lang),
    )

    await state.set_state(ProfileStates.goal)


# ================= GOAL =================

@dp.message(ProfileStates.goal)
async def proc_goal(message: types.Message, state: FSMContext):

    await state.update_data(goal=message.text)

    data = await state.get_data()
    lang = data["language"]

    await message.answer(
        TEXTS[lang]["level"],
        reply_markup=level_keyboard(lang),
    )

    await state.set_state(ProfileStates.level)


# ================= LEVEL =================

@dp.message(ProfileStates.level)
async def proc_level(message: types.Message, state: FSMContext):

    await state.update_data(level=message.text)

    data = await state.get_data()
    lang = data["language"]

    await message.answer(
        TEXTS[lang]["gender"],
        reply_markup=gender_keyboard(lang),
    )

    await state.set_state(ProfileStates.gender)


# ================= GENDER =================

@dp.message(ProfileStates.gender)
async def proc_gender(message: types.Message, state: FSMContext):

    await state.update_data(gender=message.text)
    data = await state.get_data()
    lang = data["language"]

    goal = data["goal"]

    # Goals where muscle selection is NOT needed
    skip_muscle = [
        "Lose Weight", "Նիհարել", "Похудеть",
        "Maintain", "Պահպանել", "Поддерживать"
    ]

    if goal in skip_muscle:

        calories, protein, fats, carbs = calculate_calories_and_macros(
            data["age"],
            data["height"],
            data["weight"],
            data["gender"],
            data["activity"],
        )

        prompt = build_prompt(data, calories, protein, fats, carbs)

        loading = await message.answer("⏳ Generating your plan...")

        try:
            result = generate_plan(prompt)
        except Exception as e:
            logging.error(e)
            return await message.answer(TEXTS[lang]["ai_error"])

        await loading.delete()

        await message.answer(
            result,
            reply_markup=restart_keyboard(lang)
        )

        await state.clear()
        return

    # If goal is Build Muscle → ask muscle group
    await message.answer(
        TEXTS[lang]["muscle"],
        reply_markup=muscle_keyboard(lang),
    )

    await state.set_state(ProfileStates.muscle)
# ================= FINAL =================

@dp.message(ProfileStates.muscle)
async def proc_muscle(message: types.Message, state: FSMContext):

    await state.update_data(muscle=message.text)

    data = await state.get_data()
    lang = data["language"]

    loading = await message.answer("⏳ Generating your personal fitness plan...")

    calories, protein, fats, carbs = calculate_calories_and_macros(
        data["age"],
        data["height"],
        data["weight"],
        data["gender"],
        data["activity"],
    )

    prompt = build_prompt(data, calories, protein, fats, carbs)

    try:
        result = generate_plan(prompt)

    except Exception as e:
        logging.error(e)
        return await message.answer(TEXTS[lang]["ai_error"])

    await loading.delete()

    await message.answer(
        result,
        reply_markup=restart_keyboard(lang)
    )

    await state.clear()


# ================= RUN =================

async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())