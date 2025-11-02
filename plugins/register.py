from pyrogram import Client, filters
from ._store import upsert_user, get_user

@Client.on_message(filters.command("register"))
async def register_handler(client, message):
    uid = message.from_user.id
    u = get_user(uid)
    if u:
        await message.reply_text("⚠️ Ya estas registrado wbn.")
        return
    u = upsert_user(uid)  # usa valores por defecto
    await message.reply_text("✅ Registro completado. Usa /me para ver tu estado.")
