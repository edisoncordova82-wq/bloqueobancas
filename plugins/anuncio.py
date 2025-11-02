import asyncio
from pyrogram import Client, filters
from pyrogram.types import Message
from pyrogram.errors import FloodWait
from ._auth import owner_filter          # ← solo owner
from ._store import _load                # carga users.json

# ✅ Compatibilidad Pyrogram v1/v2
try:
    from pyrogram.enums import ParseMode
    SAFE_PARSE_MODE = ParseMode.HTML
except Exception:
    SAFE_PARSE_MODE = "HTML"


def _all_user_ids() -> list[int]:
    """Devuelve lista de user_ids (enteros) desde users.json."""
    data = _load() or {}
    uids = []
    for k in data.keys():
        try:
            uids.append(int(k))
        except Exception:
            pass
    return uids


@Client.on_message(filters.command("anuncio") & owner_filter)  # ← solo owner
async def send_announcement(client: Client, message: Message):
    """
    /anuncio <texto>
    o en reply a un mensaje: (responder y enviar /anuncio)
    Envía texto o copia el mensaje respondido a todos los usuarios registrados.
    Solo OWNER.
    """
    # Soporta texto o caption
    text_src = (message.text or message.caption or "").strip()
    parts = text_src.split(maxsplit=1) if text_src else []
    payload = parts[1].strip() if len(parts) >= 2 else ""

    # Modo reply: copiar el mensaje original
    reply = message.reply_to_message

    if not reply and not payload:
        return await message.reply_text(
            "Uso:\n"
            "• <code>/anuncio &lt;texto&gt;</code>\n"
            "• O responde a un mensaje con <code>/anuncio</code> para reenviarlo.",
            parse_mode=SAFE_PARSE_MODE,
            quote=True
        )

    user_ids = _all_user_ids()
    if not user_ids:
        return await message.reply_text(
            "⚠️ No hay usuarios registrados en la base de datos.",
            parse_mode=SAFE_PARSE_MODE
        )

    await message.reply_text(
        f"📢 Enviando anuncio a <b>{len(user_ids)}</b> usuarios...",
        parse_mode=SAFE_PARSE_MODE
    )

    enviados = 0
    fallidos = 0

    for uid in user_ids:
        try:
            if reply:
                await client.copy_message(
                    chat_id=uid,
                    from_chat_id=reply.chat.id,
                    message_id=reply.id
                )
            else:
                await client.send_message(uid, payload, parse_mode=SAFE_PARSE_MODE)

            enviados += 1
            await asyncio.sleep(0.25)  # anti-flood
        except FloodWait as fw:
            await asyncio.sleep(int(getattr(fw, "value", 1)) or 1)
            try:
                if reply:
                    await client.copy_message(
                        chat_id=uid,
                        from_chat_id=reply.chat.id,
                        message_id=reply.id
                    )
                else:
                    await client.send_message(uid, payload, parse_mode=SAFE_PARSE_MODE)
                enviados += 1
            except Exception:
                fallidos += 1
        except Exception:
            fallidos += 1

    await message.reply_text(
        f"✅ Anuncio enviado a <b>{enviados}</b> usuarios.\n"
        f"⚠️ Fallidos: {fallidos}",
        parse_mode=SAFE_PARSE_MODE
    )
