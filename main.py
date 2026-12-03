"""Telegram bot entry point: ``python main.py``.

Required environment variables (see .env.example):
    TG_TOKEN  - Telegram bot token from @BotFather
    GROQ_KEY  - Groq API key
"""

import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

from fitness_coach.ai import PlanGenerator, create_groq_client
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
    groq_key = os.getenv("GROQ_KEY")
    if not tg_token or not groq_key:
        raise SystemExit("TG_TOKEN and GROQ_KEY must be set (see .env.example)")

    bot = Bot(token=tg_token, default=DefaultBotProperties(parse_mode="HTML"))
    dp = build_dispatcher(PlanGenerator(create_groq_client(groq_key)))
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
