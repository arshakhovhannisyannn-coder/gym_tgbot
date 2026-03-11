from aiogram.fsm.state import State, StatesGroup


class ProfileStates(StatesGroup):
    language = State()
    age = State()
    height = State()
    weight = State()
    activity = State()
    goal = State()
    level = State()
    gender = State()
    muscle = State()
    processing = State()