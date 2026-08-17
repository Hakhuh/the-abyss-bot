from aiogram import Router, F
from aiogram.fsm.state import default_state
from aiogram.types import Message
from aiogram.filters import Command, CommandObject
from lexicon.lexicon import LEXICON_RU
from storage.storage import admins
from utils.utils import send_command
import re

router = Router()
router.message.filter(F.from_user.id.in_(admins))
router.callback_query.filter(F.from_user.id.in_(admins))


@router.message(Command("command"))
async def send_command_to_server(message: Message, command: CommandObject):

    if command.args is None:
        await message.answer(text=LEXICON_RU["command_is_none"])

    else:

        cmd_to_serv = command.args
        resp = await send_command(cmd_to_serv)

        if resp is False:
            await message.answer(text=LEXICON_RU["command_down"])
            resp = LEXICON_RU["no_answer"]
            
        else:
            await message.answer(text=LEXICON_RU["command_succesfull"])

        resp = re.sub(r'\u00a7.', '', resp)

        if resp:
            await message.answer(text=resp)
        else:
            await message.answer(text=LEXICON_RU["no_answer"])