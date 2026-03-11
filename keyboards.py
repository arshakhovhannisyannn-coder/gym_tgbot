from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def restart_text(lang):
    texts = {
        "English": "🔄 Restart",
        "Armenian": "🔄 Սկսել նորից",
        "Russian": "🔄 Перезапуск",
    }
    return texts[lang]


# -------- RESTART KEYBOARD --------

def restart_keyboard(lang):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=restart_text(lang))]],
        resize_keyboard=True
    )


# -------- LANGUAGE --------

def language_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="English")],
            [KeyboardButton(text="Հայերեն")],
            [KeyboardButton(text="Русский")],
        ],
        resize_keyboard=True
    )


# -------- ADD RESTART --------

def add_restart(kb, lang):
    kb.keyboard.append([KeyboardButton(text=restart_text(lang))])
    return kb


# -------- ACTIVITY --------

def activity_keyboard(lang):

    buttons = {
        "English": ["Sedentary", "Light", "Moderate", "Active", "Very Active"],
        "Armenian": ["Նստակյաց", "Թեթև", "Միջին", "Ակտիվ", "Շատ ակտիվ"],
        "Russian": ["Сидячий", "Легкий", "Средний", "Активный", "Очень активный"],
    }

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons[lang]],
        resize_keyboard=True
    )

    return add_restart(kb, lang)


# -------- GOAL --------

def goal_keyboard(lang):

    buttons = {
        "English": ["Lose Weight", "Build Muscle", "Maintain"],
        "Armenian": ["Նիհարել", "Մկաններ հավաքել", "Պահպանել"],
        "Russian": ["Похудеть", "Набрать массу", "Поддерживать"],
    }

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons[lang]],
        resize_keyboard=True
    )

    return add_restart(kb, lang)


# -------- LEVEL --------

def level_keyboard(lang):

    buttons = {
        "English": ["Beginner", "Intermediate", "Advanced"],
        "Armenian": ["Սկսնակ", "Միջին", "Փորձառու"],
        "Russian": ["Новичок", "Средний", "Продвинутый"],
    }

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons[lang]],
        resize_keyboard=True
    )

    return add_restart(kb, lang)


# -------- GENDER --------

def gender_keyboard(lang):

    buttons = {
        "English": ["Male", "Female"],
        "Armenian": ["Տղամարդ", "Կին"],
        "Russian": ["Мужчина", "Женщина"],
    }

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons[lang]],
        resize_keyboard=True
    )

    return add_restart(kb, lang)


# -------- MUSCLE --------

def muscle_keyboard(lang):

    buttons = {
        "English": ["Chest", "Back", "Legs", "Arms", "Shoulders"],
        "Armenian": ["Կրծքավանդակ", "Մեջք", "Ոտքեր", "Ձեռքեր", "Ուսեր"],
        "Russian": ["Грудь", "Спина", "Ноги", "Руки", "Плечи"],
    }

    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=b)] for b in buttons[lang]],
        resize_keyboard=True
    )

    return add_restart(kb, lang)