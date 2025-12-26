from aiogram import Bot
from aiogram.types import BotCommand
import logging

logger = logging.getLogger("../logs/bot.log")

all_commands = {"/next": "What's the next task?",
                "/link": "Link your Gram'o'Clock account to Telegram",
                "/unlink": "Delete your Gram'o'Clock account"}


async def setup_commands(bot: Bot):
    menu_commands = [BotCommand(command=c, description=d) for c, d in all_commands.items()]
    try:
        await bot.set_my_commands(menu_commands)
    except Exception as e:
        logger.error(f"Couldn't create bot commands. {type(e).__name__}: {e}")
