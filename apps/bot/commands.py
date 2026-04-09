import asyncio

from apps.bot.bot import run_bot


def run_bot_command() -> None:
    asyncio.run(run_bot())
