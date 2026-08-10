from storage.storage import users, tickets, in_chat, online
from lexicon.lexicon import LEXICON_RU
from callbacks.callbacks import TicketsFactory
from config.config import load_config
from aiogram import Bot
import aiohttp
import logging
import aiomcrcon
import asyncio

config = load_config()

domain = config.RCON.domain
rcon_port = config.RCON.rcon_port
rcon_pass = config.RCON.rcon_pass

logger = logging.getLogger(__name__)

def new_user(uid):
    uid = str(uid)
    if uid not in users:
        users[uid] = {}
    logger.info("new user in bot, user id: %s", uid)
    

def create_new_ticket(uid):
    uid = str(uid)
    new_ticket = str(int(list(tickets.keys())[-1]) + 1) if tickets else "1"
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
    

async def get_history(ticket_now: str, update, user_type: str):
    uid = [ticket_uid for ticket_uid in tickets[ticket_now].keys()][0]
    questions = tickets[ticket_now][uid]["questions"]
    answers = tickets[ticket_now][uid]["answers"]
    history = questions + answers
    if user_type == "admin":
        await update.message.edit_text(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")
    else:
        await update.answer(text=f"{LEXICON_RU["show_history"]}\n\n{"\n\n".join(sorted(history))}")


async def get_online():
    if online:
        return online["online_now"]
    
    url = f"https://api.mcsrvstat.us/3/{domain}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                result = await response.json()
        online_now = result["players"]["online"]
        max_online = result["players"]["max"]

    except Exception as e:
        logger.error("Error when connected to %s. \n%s", url, e)
        online_now = 0
        max_online = 0

    online["online_now"] = f"{online_now}/{max_online}"
    return online["online_now"]


async def send_command(command: str):
    try:
        async with aiomcrcon.Client(domain, rcon_port, rcon_pass) as client:
        
            resp, _ = await client.send_cmd(command)
            logger.info("sended command to server %s. Command: %s", domain, command)
            return resp
        
    except Exception as e:
            
            logger.error("error when sending command %s to server %s.\nError: %s", command, domain, e)
            return False


async def rcon_connect():
    global rcon
    try:
        rcon = aiomcrcon.Client(domain, rcon_port, rcon_pass)
        await rcon.connect()
    except aiomcrcon.RCONConnectionError as e:
        logger.error("Error when connecting to rcon\nError: %s", e)


async def chat_poll(bot: Bot):

    await rcon_connect()
    
    while True:
        try:
            resp, _ = await rcon.send_cmd("chatpull")
            if resp:
                for msg in resp.split("\n"):
                    if msg and in_chat:
                        for uid in in_chat.keys():
                            await bot.send_message(chat_id=uid, text=msg)
        except Exception as e:
            logger.error("Error when sending command\nError: %s", e)
            await rcon_connect()

        await asyncio.sleep(10)
