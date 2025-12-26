from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession, create_async_engine
from os import getenv
from dotenv import load_dotenv

load_dotenv()

class Base(DeclarativeBase):
    pass


DATABASE_USER = getenv("DATABASE_USER")
DATABASE_PASSWORD = getenv("DATABASE_PASSWORD")
DATABASE_HOST = getenv("DATABASE_HOST")
DATABASE_NAME = getenv("DATABASE_NAME")

async_url = f"mysql+aiomysql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}/{DATABASE_NAME}"
sync_url = f"mysql+pymysql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}/{DATABASE_NAME}"
async_engine = create_async_engine(async_url)
sync_engine = create_engine(sync_url)
ASession = async_sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)
SSession = sessionmaker(bind=sync_engine)

def create_tables():
    Base.metadata.create_all(sync_engine)
