import os

class Config:
    def __init__(self):
        DATABASE_USER = os.getenv("DATABASE_USER")
        DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD")
        DATABASE_HOST = os.getenv("DATABASE_HOST")
        DATABASE_NAME = os.getenv("DATABASE_NAME")
        self.tg_token = os.getenv("TELEGRAM_TOKEN")
        self.database_url = f"mysql+aiomysql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}/{DATABASE_NAME}"

config = Config()
