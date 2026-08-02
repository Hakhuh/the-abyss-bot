from database.db import load_database, save_database

async def on_startup():
    load_database()

async def on_shutdown():
    save_database()