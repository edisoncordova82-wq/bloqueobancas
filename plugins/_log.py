import os
from typing import Optional
from pyrogram import Client

_LOG = os.getenv("LOG_GROUP_ID", "-1003241709723").strip()

def _parse_chat(value: str) -> Optional[int | str]:
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return value  # allow usernames like @mygroup (si el bot es admin/miembro)

async def log_to_group(client: Client, text: str) -> bool:
    chat = _parse_chat(_LOG)
    if not chat:
        return False
    try:
        await client.send_message(chat_id=chat, text=text)
        return True
    except Exception:
        return False
