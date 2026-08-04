from dotenv import load_dotenv
from dataclasses import dataclass
from aiogram.fsm.storage.memory import MemoryStorage
import os

@dataclass
class log():
    log_level: str
    format: str

@dataclass
class TgBot():
    token: str
    storage: MemoryStorage
    admins: str

@dataclass
class Config():
    bot: TgBot
    log: log

def load_config():
    load_dotenv()

    
    return Config(
        TgBot(
            token=os.getenv("token"),
            storage=MemoryStorage(),
            admins=[os.getenv("admin_ids")]
            ),
        log(
            log_level="INFO",
            format="#%(levelname)-8s [%(asctime)s] %(filename)s:%(lineno)d - %(name)s - %(message)s"
            )
        
        )