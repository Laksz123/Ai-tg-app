import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from config import TELEGRAM_BOT_TOKEN
from handlers import start, models, profile, subscription, admin, support

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def main():
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "your_telegram_bot_token_here":
        logger.error("TELEGRAM_BOT_TOKEN не установлен в .env файле!")
        return

    bot = Bot(token=TELEGRAM_BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.include_router(start.router)
    dp.include_router(models.router)
    dp.include_router(profile.router)
    dp.include_router(subscription.router)
    dp.include_router(admin.router)
    dp.include_router(support.router)

    logger.info("Бот запущен и готов к работе!")

    try:
        await dp.start_polling(bot, skip_updates=True)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")
