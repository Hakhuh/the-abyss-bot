from lexicon.lexicon import LEXICON_RU
from storage.storage import users, tickets, admins
from keyboards.keyboards import create_inline_kb, get_main_kb
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import default_state
from aiogram.types import CallbackQuery, Message


router = Router()


@router.message(Command("start"), StateFilter(default_state))
async def start_handler(message: Message):
    main_kb = await get_main_kb()
    await message.answer(
        LEXICON_RU["/start"],
        reply_markup=main_kb
        )

@router.message(Command("help"), StateFilter(default_state))
async def help_handler(message: Message):
    main_kb = await get_main_kb()
    await message.answer(
        text=LEXICON_RU["/help"],
        reply_markup=main_kb
        )


