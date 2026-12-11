from os import getenv

import socketio
from fastapi import HTTPException
from fastapi.concurrency import run_in_threadpool

import database
from utils import get_current_user, require_staff

STAFF_ROOM = "staff"

sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=[getenv('CLIENT_HOST')],
    client_manager=socketio.AsyncRedisManager(getenv("REDIS_URL", "redis://localhost:6379"),),
)


def authorize_staff(token: str) -> None:
    with database.SessionLocal() as db:
        user = get_current_user(token=token, db=db)
        require_staff(user=user)


@sio.event
async def connect(sid, environ, auth):
    token = auth.get("token") if isinstance(auth, dict) else None

    if not isinstance(token, str) or not token.strip():
        return False

    try:
        await run_in_threadpool(authorize_staff, token.strip())
    except HTTPException:
        return False

    await sio.enter_room(sid, STAFF_ROOM)