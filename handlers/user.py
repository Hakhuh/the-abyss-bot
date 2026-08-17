from lexicon.lexicon import LEXICON_RU
from storage.storage import in_chat
from keyboards.keyboards import get_main_kb
from states.states import FSMChat
from utils.utils import send_command
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import default_state
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from urlextract import URLExtract
import re
import json

ext = URLExtract()
router = Router()


@router.message(Command("start"), StateFilter(default_state))
async def start_handler(message: Message):

    main_kb = get_main_kb()

    await message.answer(
        LEXICON_RU["/start"],
        reply_markup=main_kb
        )

@router.message(Command("help"), StateFilter(default_state))
async def help_handler(message: Message):

    main_kb = get_main_kb()

    await message.answer(
        text=LEXICON_RU["/help"],
        reply_markup=main_kb
        )

@router.callback_query(F.data == "chat")
async def chat_handler(cb: CallbackQuery, state: FSMContext):

    await state.set_state(FSMChat.in_chat)
    await cb.message.edit_text(text=LEXICON_RU["in_chat"])

    in_chat[cb.from_user.id] = True

@router.message(StateFilter(FSMChat.in_chat))
async def send_message_to_server(message: Message):

    resp = False
    in_chat[message.from_user.id] = True
    name = message.from_user.username

    if not name:
        name = message.from_user.first_name

    if message.text:
        text = re.sub(r'\u00a7.', '', message.text)
        if ext.has_urls(text):
            await message.answer(LEXICON_RU["no_urls"])
            return

        message_to_chat = json.dumps({"text": f"[{name}]: {text}"}, ensure_ascii=False)
        
        resp = await send_command(f'tellraw @a {message_to_chat}')

    else:
        await message.answer(LEXICON_RU["incorrect_msg_chat"])
        return
    
    if resp is False:
        await message.answer(LEXICON_RU["chat_down"])
        return
    
    await message.answer(LEXICON_RU["chat_succesfull"])
