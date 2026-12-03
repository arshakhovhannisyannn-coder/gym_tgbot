# AI Fitness Coach – Telegram Bot & Streamlit Web App

[![Tests](https://github.com/arshakhovhannisyannn-coder/gym_tgbot/actions/workflows/tests.yml/badge.svg)](https://github.com/arshakhovhannisyannn-coder/gym_tgbot/actions/workflows/tests.yml)

A multilingual (Armenian, English, Russian) AI fitness coach with two interfaces that share the same business logic:

1. **Telegram bot** ([@ArmSportCoachBot](https://t.me/ArmSportCoachBot)), built with aiogram 3
2. **Streamlit web app**, a browser form with the same questionnaire and the same plans

Both interfaces collect a short profile, calculate daily calorie and macronutrient targets, and use **Google Gemini** (a Flash model through the Gemini Developer API) to generate a personalized workout plan and nutrition plan in the user's language.

> The plans are general guidance, not medical advice.

## Features

**Shared**
- Armenian, English and Russian interface and AI answers
- Profile: age, height, weight, gender, activity level, fitness goal, training level, plus a target muscle group when the goal is *Build Muscle*
- Daily calories (Mifflin–St Jeor BMR × activity factor) and macros (protein 2 g/kg, fat 0.8 g/kg, the remaining calories from carbs)
- AI workout plan (5 exercises with sets × reps and a tip) and nutrition plan (breakfast, lunch, dinner, snack)
- Input validation with clear, localized error messages
- Clear, localized messages when the AI key is missing, the request limit is reached, the request times out or the key is rejected (the SDK retries temporary errors automatically)

**Telegram bot**
- Step-by-step conversation with reply keyboards and a Restart button at every step
- `/start`, `/help`, `/about`
- Long answers are split to fit Telegram's message limit; if the AI's HTML is invalid, the plan is resent as plain text
- The AI call runs off the event loop, so one user's request does not block the others

**Streamlit web app**
- One-page form with a language switcher
- Daily targets shown as metric cards
- Workout and nutrition plans in separate tabs
- Without a Gemini key it still shows the calculated targets and explains why the AI plan is missing

## Architecture

```
            ┌──────────────────┐      ┌──────────────────────┐
            │  Telegram bot    │      │  Streamlit web app   │
            │  telegram_bot/   │      │  streamlit_app.py    │
            └────────┬─────────┘      └──────────┬───────────┘
                     │                           │
                     └──────────┬────────────────┘
                                ▼
                    ┌───────────────────────┐
                    │  fitness_coach/        │  shared business logic
                    │  validation, i18n,     │
                    │  calculations, prompts │
                    │  service, ai           │
                    └──────────┬────────────┘
                               ▼
              Google Gemini Developer API (google-genai)
```

The business logic has no dependency on Telegram or Streamlit. Options are stored as language-independent keys (for example `very_active`) and translated only for display, so the same calculation runs whatever language the user picks.

### AI model

The default model is `gemini-3.6-flash`, a stable Flash model from the [Gemini model list](https://ai.google.dev/gemini-api/docs/models). Change it with `GEMINI_MODEL`, for example to a Flash-Lite model for lower cost. Temperature is left at the model default, as Google recommends for Gemini 3 models.

## Repository structure

```
.
├── main.py                    # Telegram bot entry point
├── streamlit_app.py           # Streamlit entry point
├── fitness_coach/             # Shared business logic
│   ├── ai.py                  # Gemini client, PlanGenerator, error handling
│   ├── calculations.py        # BMR, TDEE, macros
│   ├── constants.py           # Option keys, activity factors, input ranges
│   ├── i18n.py                # Armenian / English / Russian texts and labels
│   ├── models.py              # UserProfile
│   ├── prompts.py             # Prompt builder (HTML for Telegram, Markdown for web)
│   ├── service.py             # create_plan(): calculation + prompt + AI
│   └── validation.py          # Age / height / weight validation
├── telegram_bot/
│   ├── handlers.py            # aiogram 3 router and FSM flow
│   ├── keyboards.py
│   ├── formatting.py          # Message splitting, HTML fallback
│   └── states.py
├── tests/                     # pytest suite (AI calls are mocked)
├── .github/workflows/tests.yml
├── .streamlit/config.toml
├── docs/screenshots/
├── requirements.txt
├── requirements-dev.txt
└── .env.example
```

## Configuration

| Variable   | Used by          | Description                                          |
|------------|------------------|------------------------------------------------------|
| `TG_TOKEN` | Telegram bot | Bot token from [@BotFather](https://t.me/BotFather)  |
| `GEMINI_API_KEY` | Both interfaces | API key from [Google AI Studio](https://aistudio.google.com/apikey) |
| `GEMINI_MODEL` | Both (optional) | Gemini model code. Default: `gemini-3.6-flash` |
| `GEMINI_THINKING_LEVEL` | Both (optional) | `minimal`, `low`, `medium`, `high` or `default`. Default: `low`, for faster answers |

Copy `.env.example` to `.env` and fill in your values. `.env` is ignored by git, so never commit real keys. For Streamlit Community Cloud, add `GEMINI_API_KEY` under the app's **Secrets** instead.

## Local setup

Requires Python 3.11 or newer.

```bash
git clone https://github.com/arshakhovhannisyannn-coder/gym_tgbot.git
cd gym_tgbot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then edit .env
```

### Run the Telegram bot

```bash
python main.py
```

### Run the Streamlit app

```bash
streamlit run streamlit_app.py
```

Then open the address Streamlit prints (usually http://localhost:8501).

After pulling new code, stop Streamlit (Ctrl+C) and start it again: a running Streamlit server keeps already-imported modules such as `fitness_coach` in memory, so it can keep showing old texts until it restarts.

### Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest -v
```

The tests use a fake AI client, so they need no API keys and make no network calls. GitHub Actions runs them on every push and pull request (Python 3.11 and 3.12).

## Screenshots

_Screenshots coming soon._ They will be added to [`docs/screenshots/`](docs/screenshots/).

| Telegram bot | Streamlit app |
|--------------|---------------|
| _Language selection – placeholder_ | _Profile form – placeholder_ |
| _Generated plan – placeholder_ | _Targets and plan tabs – placeholder_ |

## Tech stack

Python · aiogram 3 · Telegram Bot API · Google Gemini API (google-genai) · Streamlit · pytest · GitHub Actions

## Notes

- Conversation state uses aiogram's `MemoryStorage`, so an unfinished questionnaire is lost if the bot restarts.
- The calorie target is maintenance calories (TDEE) for every goal, as in the original bot. The AI plan takes the goal into account.
