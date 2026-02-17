import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher

from config import BOT_TOKEN
from database import create_db, reset_daily_requests
from handlers import router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
dp.include_router(router)


async def daily_reset():
    while True:
        now = datetime.now()
        tomorrow = now.replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        if now >= tomorrow:
            tomorrow = tomorrow.replace(day=now.day + 1)

        seconds = (tomorrow - now).total_seconds()
        await asyncio.sleep(seconds)
        await reset_daily_requests()
        logger.info("✅ Лимиты сброшены")


async def main():
    logger.info("🚀 Бот запускается...")
    await create_db()
    logger.info("✅ База данных готова")

    asyncio.create_task(daily_reset())

    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ Бот работает 24/7!")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())