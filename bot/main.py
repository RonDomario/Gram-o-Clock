import asyncio
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from utils.logger import set_logger

logger = set_logger("../logs/bot.log")
load_dotenv()

from utils.config import config
from utils.commands import setup_commands
from handlers.router import router

bot = Bot(config.tg_token)
dp = Dispatcher()
dp.include_router(router)

async def main():
    await setup_commands(bot)
    await dp.start_polling(bot)


if __name__ == '__main__':
    logger.info("Bot is active")
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Shutting down... ")
