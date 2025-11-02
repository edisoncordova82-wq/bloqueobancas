import os, asyncio
from pyrogram import Client

_API_ID = int(os.getenv("API_ID", "0"))
_API_HASH = os.getenv("API_HASH", "")
_USER_SESSION = os.getenv("USER_SESSION_STRING", "").strip()

_user_client: Client | None = None

async def get_user_client() -> Client | None:
    """Devuelve (y empieza) un Client de usuario si USER_SESSION_STRING está configurado."""
    global _user_client
    if not (_API_ID and _API_HASH and _USER_SESSION):
        return None
    if _user_client is None:
        _user_client = Client(
            name="user-bridge",
            api_id=_API_ID,
            api_hash=_API_HASH,
            session_string=_USER_SESSION,
            workdir=None,  # usa tmp actual
        )
        await _user_client.start()
    return _user_client
