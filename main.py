"""Telegram bot entry point: ``python main.py``.

Required environment variables (see .env.example):
    TG_TOKEN  - Telegram bot token from @BotFather
    GEMINI_API_KEY - Google AI Studio API key
    GEMINI_MODEL   - optional, Gemini model code (see fitness_coach/ai.py)
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

from fitness_coach.ai import PlanGenerator, create_gemini_client, get_api_key
from telegram_bot.handlers import router


def build_dispatcher(generator: PlanGenerator) -> Dispatcher:
    dp = Dispatcher(storage=MemoryStorage())
    dp["generator"] = generator  # injected into handlers that need the AI
    dp.include_router(router)
    return dp


async def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO)

    tg_token = os.getenv("TG_TOKEN")
    gemini_key = get_api_key()
    missing = [name for name, value in (("TG_TOKEN", tg_token), ("GEMINI_API_KEY", gemini_key)) if not value]
    if missing:
        raise SystemExit(f"Missing environment variable(s): {', '.join(missing)} (see .env.example)")

    bot = Bot(token=tg_token, default=DefaultBotProperties(parse_mode="HTML"))
    dp = build_dispatcher(PlanGenerator(create_gemini_client(gemini_key)))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
