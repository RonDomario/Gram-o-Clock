from aiogram import Router
from aiogram.types import Message, ReplyKeyboardMarkup, ReplyKeyboardRemove, KeyboardButton
from aiogram.filters import Command
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from models.user import User
from models.base import ASession
from utils.filters import Cooldown
from redis_client import redis_
from sqlalchemy.future import select

router = Router()


class Form(StatesGroup):
    enter_passphrase = State()
    confirm_unlink = State()


async def get_user(telegram_id: int) -> User:
    async with ASession() as session:
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        user = result.scalars().first()
    return user


async def link_user(msg: Message):
    passphrase = msg.text
    username, _ = passphrase.split("@")
    user_id = msg.from_user.id
    async with ASession() as session:
        result = await session.execute(select(User).where(User.username == username))
        user = result.scalars().first()
        user.telegram_id = user_id
        await session.commit()


def passphrase_exists(passphrase: str) -> bool:
    if not "@" in passphrase:
        return False
    username, _ = passphrase.split("@")
    passphrase_key = f"passphrase:{username}"
    passphrase_value = redis_.get(passphrase_key)
    if not passphrase_value or passphrase_value != passphrase.encode():
        return False
    else:
        redis_.delete(passphrase_key)
        return True


def delete_user(user: User) -> None:
    return


@router.message(Command("start", "link"), Cooldown())
async def start_link(msg: Message, state: FSMContext):
    await state.clear()
    user_exists = await get_user(msg.from_user.id)
    if user_exists:
        await msg.answer("Your account has already been linked")
        return
    await msg.answer("Enter the passphrase")
    await state.set_state(Form.enter_passphrase)


@router.message(Form.enter_passphrase)
async def enter_passphrase(msg: Message, state: FSMContext):
    passphrase = msg.text
    if passphrase_exists(passphrase):
        await link_user(msg)
        await msg.answer("Your account has been successfully linked")
    else:
        await msg.answer("Incorrect passphrase")
    await state.clear()


@router.message(Command("unlink"))
async def unlink(msg: Message, state: FSMContext):
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Yes"), KeyboardButton(text="No")]])
    await msg.answer("Are you sure you want to unlink you account?", reply_markup=kb)
    await state.set_state(Form.confirm_unlink)


@router.message(Form.confirm_unlink)
async def confirm_unlink(msg: Message, state: FSMContext):
    if msg.text.lower() == "yes":
        user = get_user(msg.from_user.id)
        delete_user(user)
        await msg.answer("Your account has been unlinked", reply_markup=ReplyKeyboardRemove())
    else:
        await msg.answer("Process cancelled", reply_markup=ReplyKeyboardRemove())
    await state.clear()
