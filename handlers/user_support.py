from lexicon.lexicon import LEXICON_RU
from storage.storage import tickets, admins, in_chat
from utils.utils import create_new_ticket, get_tickets, get_history
from callbacks.callbacks import TicketsFactory
from keyboards.keyboards import create_inline_kb, tickets_kb, get_main_kb
from states.states import FSMSupport, FSMChat
from datetime import datetime
from aiogram import Router, F, Bot
from aiogram.filters import Command, StateFilter
from aiogram.fsm.state import default_state
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.exceptions import TelegramBadRequest
import logging

router = Router()
logger = logging.getLogger(__name__)

@router.callback_query(F.data == "support", StateFilter(default_state))
async def support_tickets_handler(cb: CallbackQuery):

    await cb.message.edit_text(
        text=LEXICON_RU["tickets"],
        reply_markup=tickets_kb
        )


@router.callback_query(F.data == "new_ticket", StateFilter(default_state))
async def create_ticket_handler(cb: CallbackQuery, bot: Bot):

    new_ticket = create_new_ticket(cb.from_user.id)

    await cb.message.edit_text(
        text=f"{LEXICON_RU["new_ticket"]}{new_ticket}",
        reply_markup=tickets_kb
        )
    
    for uid in admins:
        try:
            await bot.send_message(chat_id=uid, text=f"{LEXICON_RU["support_new_ticket_notification"]} #{new_ticket}")
        except TelegramBadRequest:
            logging.error("no admins in admins list\nAdmins list: %s", admins)


@router.callback_query(F.data == "my_tickets", StateFilter(default_state))
async def my_tickets_handler(cb: CallbackQuery):

    buttons = get_tickets(cb.from_user.id)

    await cb.message.edit_text(
        text=LEXICON_RU["my_tickets"],
        reply_markup=create_inline_kb(3, **buttons, last_btn1="❌Удалить тикет❌", last_btn_callback1="del_ticket", last_btn2="Назад", last_btn_callback2="support")
        )


@router.callback_query(F.data == "del_ticket", StateFilter(default_state))
async def del_ticket_kb_handler(cb: CallbackQuery, state: FSMContext):

    await state.set_state(FSMSupport.del_ticket)
    uid = cb.from_user.id

    if cb.from_user.id in admins:
        uid = None
    buttons = get_tickets(uid)

    await cb.message.edit_text(
        text=LEXICON_RU["del_ticket"],
            reply_markup=create_inline_kb(3, **buttons, last_btn="Назад", last_btn_callback="back_in_delete",)
            )


@router.callback_query(F.data == "back_in_delete")
async def back_in_delete_handler(cb: CallbackQuery, state: FSMContext):

    await state.clear()
    uid = cb.from_user.id

    if uid in admins:
        uid = None
    buttons = get_tickets(uid)

    await cb.message.edit_text(
        text=LEXICON_RU["my_tickets"],
        reply_markup=create_inline_kb(3, **buttons, last_btn1="❌Удалить тикет❌", last_btn_callback1="del_ticket", last_btn2="Назад", last_btn_callback2="start")
        )


@router.callback_query(TicketsFactory.filter(), StateFilter(FSMSupport.del_ticket))
async def want_to_del_ticket_handler(cb: CallbackQuery, callback_data: TicketsFactory, state: FSMContext):

    await state.update_data(ticket=callback_data.user_ticket)

    await cb.message.edit_text(
        text=f"{LEXICON_RU["want_to_delete"]} {callback_data.user_ticket}? \nЕго нельзя будет восстановить",
        reply_markup=create_inline_kb(2, not_delete="Нет! Не хочу", yes_delete="Да, удаляем")
        )


@router.callback_query(F.data == "not_delete", StateFilter(FSMSupport.del_ticket))
async def not_delete(cb: CallbackQuery, state: FSMContext):

    main_kb = get_main_kb()

    await state.clear()

    await cb.message.edit_text(
        text=LEXICON_RU["not_delete"],
        reply_markup=main_kb
        )


@router.callback_query(F.data == "yes_delete", StateFilter(FSMSupport.del_ticket))
async def del_ticket(cb: CallbackQuery, state: FSMContext):

    data = await state.get_data()
    ticket_to_delete = data.get("ticket")
    uid = str(cb.from_user.id)
    main_kb = get_main_kb()

    await state.clear()


    if ticket_to_delete not in tickets:
        await cb.message.edit_text(
            text=LEXICON_RU["something_went_wrong"],
            reply_markup=tickets_kb
            )
        
    elif (uid in tickets[ticket_to_delete]) or (int(uid) in admins):

        del tickets[ticket_to_delete]

        await cb.message.edit_text(
            text=f"{LEXICON_RU["deleted"]} #{ticket_to_delete}",
            reply_markup=main_kb
            )
        
        logger.info("ticket %s deleted", ticket_to_delete)

    else:
        await cb.message.edit_text(
            text=LEXICON_RU["not_user_ticket"],
            reply_markup=tickets_kb
            )
    


@router.callback_query(TicketsFactory.filter(), StateFilter(default_state))
async def start_support_handler(cb: CallbackQuery, callback_data: TicketsFactory, state: FSMContext):

    ticket_now = callback_data.user_ticket
    uid = str(cb.from_user.id)

    if ticket_now not in tickets:
        await cb.message.edit_text(
            text=LEXICON_RU["something_went_wrong"],
            reply_markup=tickets_kb
            )

    elif (uid in tickets[ticket_now]) or (int(uid) in admins):

        await state.set_state(FSMSupport.in_support)
        await state.update_data(ticket_now=ticket_now)
        await cb.message.edit_text(text=LEXICON_RU["/support"])



        if tickets[ticket_now][uid]["questions"]:
            await cb.message.answer(text=LEXICON_RU["history"])

        if tickets[ticket_now][uid]["answers"]:
            await cb.message.answer(text=f"Найдены сообщения от поддержки:\n{'\n\nПоддержка: '.join(tickets[ticket_now][uid]["answers"])}")

    else:
        await cb.message.edit_text(
            text=LEXICON_RU["not_user_ticket"],
            reply_markup=tickets_kb
            )


@router.message(Command("leave"), ~StateFilter(default_state))
async def leave_handler(message: Message, state: FSMContext):

    main_kb = get_main_kb()
    uid = message.from_user.id
    state_now = await state.get_state()

    if state_now == FSMChat.in_chat:
        if uid in in_chat:
            del in_chat[uid]

    await state.clear()
    
    await message.answer(
        text=LEXICON_RU["leave"],
        reply_markup=main_kb
        )


@router.message(Command("history"), StateFilter(FSMSupport.in_support))
async def get_history_handler(message: Message, state: FSMContext):

    data = await state.get_data()
    ticket_now = data.get("ticket_now")   
    await get_history(ticket_now, message, "user", state)
    


@router.message(StateFilter(FSMSupport.in_support))
async def support_handler(message: Message, state: FSMContext, bot: Bot):

    uid = str(message.from_user.id)
    data = await state.get_data()
    ticket_now = data.get("ticket_now")

    if ticket_now not in tickets:
        main_kb = get_main_kb()
        await state.clear()
        await message.answer(
            LEXICON_RU["something_went_wrong"],
            reply_markup=main_kb
            )
        return

    if int(uid) in admins:
        q_or_a = "answers"
        user_type = "Поддержка"
        sended_to = "пользователю"
        uid = [ticket_uid for ticket_uid in tickets[ticket_now].keys()][0]

    else:
        q_or_a = "questions"
        user_type = "Вы"
        sended_to = "в поддержку"

    tickets[ticket_now][uid][q_or_a].append(f"{datetime.now().strftime("%H:%M:%S")}\n {user_type}: {message.text}")
    await message.answer(text=f"Сообщение доставлено {sended_to}✅")

    if uid != str(message.from_user.id):
        await bot.send_message(
            chat_id=uid,
            text=f"{LEXICON_RU["user_notification"]} {ticket_now}\n Сообщение: {message.text}"
            )

