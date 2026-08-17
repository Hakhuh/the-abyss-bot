from aiogram import Bot, Dispatcher
from config.config import load_config
from utils.utils import chat_poll, get_online
from handlers import user, other, lifecycle, user_support, admin_support, admin
from middleware.middleware import MaxTicketsMiddleware, MaxMessagesMiddleware, IsInDatabase
import asyncio
import logging


async def main():

    config = load_config()

    logging.basicConfig(
        level=config.log.log_level,
        format=config.log.format
        )

    bot = Bot(token=config.bot.token)
    dp = Dispatcher(storage=config.bot.storage)

    dp.startup.register(lifecycle.on_startup)
    dp.shutdown.register(lifecycle.on_shutdown)

    dp.include_router(admin.router)
    dp.include_router(admin_support.router)
    dp.include_router(user_support.router)
    dp.include_router(user.router)
    dp.include_router(other.router)

    dp.update.outer_middleware(IsInDatabase())
    user_support.router.callback_query.outer_middleware(MaxTicketsMiddleware())
    user.router.message.outer_middleware(MaxMessagesMiddleware())

    tasks = [
        asyncio.create_task(chat_poll(bot)),
        asyncio.create_task(get_online()),
        asyncio.create_task(lifecycle.save_every_five_minutes())
        ]
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass