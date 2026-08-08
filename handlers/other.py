from aiogram import Router, F
from lexicon.lexicon import LEXICON_RU
from aiogram.filters import Command, StateFilter
from aiogram.types import CallbackQuery
from keyboards.keyboards import get_main_kb
from states.states import FSMSupport
from aiogram.fsm.state import default_state

router = Router()

@router.callback_query(F.data == "start")
async def start_callback_handler(cb: CallbackQuery):
    main_kb = await get_main_kb()
    await cb.message.edit_text(
        text=LEXICON_RU["/start"],
        reply_markup=main_kb
        )

@router.callback_query(F.data == "online")
async def online_handler(cb: CallbackQuery):
    await cb.answer()

@router.message(Command("leave", "history"), (StateFilter(default_state, FSMSupport.del_ticket)))
async def command_not_in_support(message):
    await message.answer(text=LEXICON_RU["not_in_support"])

@router.message()
async def any_other_message(message):
    await message.reply(text=LEXICON_RU["DUND"])
