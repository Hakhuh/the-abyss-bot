from lexicon.lexicon import LEXICON_RU
from storage.storage import users, tickets
from utils.utils import create_new_ticket, get_tickets
from callbacks.callbacks import TicketsFactory
from keyboards.keyboards import create_inline_kb, tickets_kb, main_kb
from states.states import FSMSupport
from datetime import datetime
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import default_state
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message


router = Router()

@router.callback_query(F.data == "support", StateFilter(default_state))
async def support_tickets_handler(cb: CallbackQuery):
    await cb.message.edit_text(
        text=LEXICON_RU["tickets"],
        reply_markup=tickets_kb
        )


@router.callback_query(F.data == "new_ticket", StateFilter(default_state))
async def create_ticket_handler(cb: CallbackQuery):
    new_ticket = create_new_ticket(cb.from_user.id)
    await cb.message.edit_text(
        text=f"{LEXICON_RU["new_ticket"]}{new_ticket}",
        reply_markup=tickets_kb
        )


@router.callback_query(F.data == "my_tickets", StateFilter(default_state))
async def my_tickets_handler(cb: CallbackQuery):
    buttons = get_tickets(cb.from_user.id)
    await cb.message.edit_text(
        text=LEXICON_RU["my_tickets"],
        reply_markup=create_inline_kb(3, **buttons)
        )


@router.callback_query(TicketsFactory.filter(), StateFilter(default_state))
async def start_support_handler(cb: CallbackQuery, callback_data: TicketsFactory, state: FSMContext):
    await state.set_state(FSMSupport.in_support)
    await state.update_data(ticket_now=callback_data.user_ticket)
    await cb.message.edit_text(text=LEXICON_RU["/support"])
    uid = str(cb.from_user.id)
    ticket_now = callback_data.user_ticket   
    if tickets[ticket_now][uid]["questions"]:
        await cb.message.answer(text=LEXICON_RU["history"])
    if tickets[ticket_now][uid]["answers"]:
        await cb.message.answer(text=f"Найдены сообщения от поддержки:\n{'\n\nПоддержка: '.join(tickets[ticket_now][uid]["answers"])}")


@router.message(Command("leave"), StateFilter(FSMSupport.in_support))
async def leave_support_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text=LEXICON_RU["leave_support"],
        reply_markup=main_kb
        )


@router.message(Command("history"), StateFilter(FSMSupport.in_support))
async def get_history_handler(message: Message, state: FSMContext):
    uid = str(message.from_user.id)
    data = await state.get_data()
    ticket_now = data.get("ticket_now")   
    questions = tickets[ticket_now][uid]["questions"]
    answers = tickets[ticket_now][uid]["answers"]
    history = questions + answers
    await message.answer(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")
    


@router.message(StateFilter(FSMSupport.in_support))
async def support_handler(message: Message, state: FSMContext):
    uid = str(message.from_user.id)
    data = await state.get_data()
    ticket_now = data.get("ticket_now")
    tickets[ticket_now][uid]["questions"].append(f"{datetime.now().strftime("%H:%M:%S")}\n Вы: {message.text}")
    await message.answer(text="Сообщение доставлено в поддержку✅")  

