from database.db import load_database, save_database
from keyboards.keyboards import menu
from aiogram import Bot
from aiogram.types import BotCommandScopeAllPrivateChats
import asyncio

async def on_startup(bot: Bot):
    await bot.set_my_commands(commands=menu,
                              scope=BotCommandScopeAllPrivateChats())
    load_database()

async def save_every_five_minutes():
    while True:
        await asyncio.sleep(300)
        save_database()

async def on_shutdown(bot: Bot):
    await bot.set_my_commands(commands=[],
                              scope=BotCommandScopeAllPrivateChats())
    save_database()