import time
import asyncio
from aiogram.filters import Filter
from aiogram.types import Message
from utils.rate_limits import *
from redis_client import redis_

class Cooldown(Filter):
    async def __call__(self, msg: Message) -> bool:
        user_id = msg.from_user.id
        mute_key = f"mute:{user_id}"
        mute_timestamp = redis_.get(mute_key)
        now = time.time()
        if mute_timestamp and float(mute_timestamp) > now:
            print(f"user is muted {mute_timestamp}")
            return False
        rate_key = f"rate:{user_id}"
        while True:
            oldest = redis_.lindex(rate_key, 0)
            if not oldest:
                break
            if float(oldest) > now - MESSAGE_WINDOW:
                break
            redis_.lpop(rate_key)
        count = redis_.llen(rate_key)
        print(rate_key)
        if count >= MESSAGE_LIMIT:
            redis_.setex(mute_key, MUTE_DURATION, now + MUTE_DURATION)
            redis_.delete(rate_key)
            reply = await msg.answer(f"You have been muted for {MUTE_DURATION} seconds because you sent too many messages")
            await asyncio.sleep(5)
            await reply.delete()
            return False
        redis_.rpush(rate_key, now)
        if count == 0:
            redis_.expire(rate_key, MESSAGE_WINDOW)
        return True