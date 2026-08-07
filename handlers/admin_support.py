from lexicon.lexicon import LEXICON_RU
from storage.storage import users, tickets, admins
from utils.utils import get_tickets, get_history
from callbacks.callbacks import TicketsFactory
from keyboards.keyboards import create_inline_kb
from states.states import FSMSupport
from aiogram import Router, F
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import default_state
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message



router = Router()
router.message.filter(F.from_user.id.in_(admins))
router.callback_query.filter(F.from_user.id.in_(admins))


@router.callback_query(F.data == "support", StateFilter(default_state))
async def admin_tickets_handler(cb: CallbackQuery):
    buttons = get_tickets()
    await cb.message.edit_text(
        text=LEXICON_RU["admin_tickets"],
        reply_markup=create_inline_kb(3, **buttons, last_btn1="❌Удалить тикет❌", last_btn_callback1="del_ticket", last_btn2="Назад", last_btn_callback2="start")
        )


@router.callback_query(TicketsFactory.filter(), StateFilter(default_state))
async def admin_ticket_text_handler(cb: CallbackQuery, callback_data: TicketsFactory, state: FSMContext):
    await state.set_state(FSMSupport.in_support)
    await state.update_data(ticket_now=callback_data.user_ticket)
    await get_history(callback_data.user_ticket, cb, "admin")


