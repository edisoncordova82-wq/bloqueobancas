from pyrogram import Client, filters
from pyrogram.types import Message
from ._auth import is_admin

DEFAULT_TEXT = "Bloqueo Existoso"  # se respeta la frase exacta que pediste

def _target_user_id(message: Message, maybe_id: str | None):
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    if maybe_id and maybe_id.isdigit():
        return int(maybe_id)
    return None

@Client.on_message(filters.command("sendm"))
async def sendm_handler(client, message: Message):
    if not is_admin(message.from_user.id):
        return await message.reply_text("[✖️] ¿Qué chucha quieres? No tienes permiso para hacer esto.")
    parts = message.text.split(maxsplit=2)
    # target: reply o primer arg
    target = _target_user_id(message, parts[1] if len(parts) >= 2 else None)
    if not target:
        return await message.reply_text("Uso: /sendm <user_id> [texto] o responde a un usuario con /sendm.", quote=True)
    text = parts[2] if len(parts) >= 3 else DEFAULT_TEXT
    try:
        await client.send_message(chat_id=target, text=text)
        await message.reply_text(f"✅ Mensaje enviado a `{target}`.")
    except Exception as e:
        await message.reply_text(f"⚠️ No se pudo enviar el mensaje a {target}: {e}")