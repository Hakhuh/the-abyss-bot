from storage.storage import users, tickets, in_chat, online
from keyboards.keyboards import get_main_kb
from lexicon.lexicon import LEXICON_RU
from callbacks.callbacks import TicketsFactory
from config.config import load_config
from aiogram import Bot
from aiogram.fsm.context import FSMContext
import logging
import aiomcrcon
import asyncio
import re

config = load_config()

domain = config.RCON.domain
rcon_port = config.RCON.rcon_port
rcon_pass = config.RCON.rcon_pass
rcon_lock = asyncio.Lock()
rcon = None

logger = logging.getLogger(__name__)

def new_user(uid):

    uid = str(uid)
    if uid not in users:
        users[uid] = {}

    logger.info("new user in bot, user id: %s", uid)
    

def create_new_ticket(uid):

    uid = str(uid)
    new_ticket = str(int(list(tickets.keys())[-1]) + 1) if tickets else "1"

    tickets[new_ticket] = {}
    tickets[new_ticket][uid] = {}
    tickets[new_ticket][uid]["questions"] = []
    tickets[new_ticket][uid]["answers"] = []

    logger.info("new ticket created, ticket: %s", new_ticket)
    return new_ticket


def get_tickets(uid = None):

    if uid:
        uid = str(uid)
        buttons = {TicketsFactory(user_ticket=str(ticket)).pack(): f"#{ticket}" for ticket in tickets if uid in tickets[ticket]}
        return buttons
    
    else:
        buttons = {TicketsFactory(user_ticket=str(ticket)).pack(): f"#{ticket}" for ticket in tickets}
        return buttons
    

async def get_history(ticket_now: str, update, user_type: str, state: FSMContext = None):

    if ticket_now not in tickets:

        main_kb = get_main_kb()

        if state:
            await state.clear()

        if user_type == "admin":
            await update.message.answer(
                text=LEXICON_RU["something_went_wrong"],
                reply_markup=main_kb
                )
            
        else:
            await update.answer(
                text=LEXICON_RU["something_went_wrong"],
                reply_markup=main_kb
                )
            
        return


    uid = [ticket_uid for ticket_uid in tickets[ticket_now].keys()][0]
    questions = tickets[ticket_now][uid]["questions"]
    answers = tickets[ticket_now][uid]["answers"]
    history = questions + answers

    if user_type == "admin":
        await update.message.edit_text(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")

    else:
        await update.answer(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")



async def rcon_connect():

    global rcon

    try:
        rcon = aiomcrcon.Client(domain, rcon_port, rcon_pass)
        await rcon.connect()

    except Exception as e:
        logger.error("Error when connecting to rcon\nError: %s", e)


async def send_command(command: str):

    global rcon
    async with rcon_lock:

        if not rcon:
            await rcon_connect()
        if not rcon:
            return False
        

        try:
            resp, _ = await rcon.send_cmd(command)
            logger.info("sended command to server %s. Command: %s", domain, command)
            return resp
            
        except Exception as e:
            logger.error("error when sending command %s to server %s.\nError: %s", command, domain, e)
            rcon = None
            return False


async def chat_poll(bot: Bot):
    
    while True:
        try:
            resp = await send_command("chatpull")
            if resp:
                for msg in resp.split("\n"):
                    if msg and in_chat:
                        for uid in list(in_chat.keys()):                     
                            await bot.send_message(chat_id=uid, text=msg)
                            

        except Exception as e:
            logger.error("Error when sending command\nError: %s", e)
            await asyncio.sleep(5)

        await asyncio.sleep(10)


async def get_online():

    while True:

        try:
            resp = await send_command("list")

            if resp:
                resp = re.sub(r'\u00a7.', '', resp)
                online_now = resp[resp.index("ас ") + 3:resp.index(" из")]
                max_online = resp[resp.index("из ") + 3:resp.index(" иг")]

            else:
                online_now = 0
                max_online = 0

        except Exception as e:
            logger.error("Error when getting online\nError: %s", e)
            online_now = 0
            max_online = 0


        online["online_now"] = f"{online_now}/{max_online}"
        await asyncio.sleep(40)

