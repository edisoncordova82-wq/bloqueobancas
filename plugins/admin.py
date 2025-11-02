import time
import html
from datetime import datetime
from pyrogram import Client, filters
from pyrogram.types import Message
from ._auth import is_admin, role_of, get_admin
from ._store import get_user, upsert_user

# ✅ Compatibilidad con Pyrogram v1/v2
try:
    from pyrogram.enums import ParseMode
    SAFE_PARSE_MODE = ParseMode.HTML  # Pyrogram v2
except Exception:
    SAFE_PARSE_MODE = "HTML"          # Pyrogram v1


def _target_user_id(message: Message, maybe_id: str | None):
    """Determina el ID objetivo."""
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    if maybe_id and maybe_id.isdigit():
        return int(maybe_id)
    return message.from_user.id

def _fmt_ts(ts: int | str) -> str:
    """Convierte epoch -> 'YYYY-MM-DD HH:MM' o '—' si no aplica."""
    try:
        ts = int(ts)
        if ts <= 0:
            return "—"
        return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return "—"


@Client.on_message(filters.command("addcrd"))
async def addcredits_handler(client, message: Message):
    """Agrega créditos a un usuario."""
    if not is_admin(message.from_user.id):
        return await message.reply_text("[✖️] ¿Qué chucha quieres? No tienes permiso para hacer esto.")

    parts = message.text.split()
    if len(parts) < 2:
        return await message.reply_text(
            "Uso: /addcrd <monto> (por reply o con ID: /addcrd <monto> <user_id>)",
            quote=True
        )

    try:
        amount = int(parts[1])
        if amount <= 0:
            return await message.reply_text("El monto debe ser un número positivo.", quote=True)
    except ValueError:
        return await message.reply_text("Monto inválido.", quote=True)

    uid = _target_user_id(message, parts[2] if len(parts) >= 3 else None)
    u = get_user(uid)
    cur = int(u.get("credits", 0))
    newv = max(0, cur + amount)
    upsert_user(uid, credits=newv)

    await message.reply_text(
        f"✅ Créditos de <code>{uid}</code>: {cur} → {newv} (+{amount})",
        parse_mode=SAFE_PARSE_MODE
    )


@Client.on_message(filters.command("decrd"))
async def decrease_credits_handler(client, message: Message):
    """Resta créditos a un usuario."""
    if not is_admin(message.from_user.id):
        return await message.reply_text("[✖️] ¿Qué chucha quieres? No tienes permiso para hacer esto.")

    parts = message.text.split()
    if len(parts) < 2:
        return await message.reply_text(
            "Uso: /decrd <monto> (por reply o con ID: /decrd <monto> <user_id>)",
            quote=True
        )

    try:
        value = int(parts[1])
        if value <= 0:
            return await message.reply_text("El monto debe ser un número positivo.", quote=True)
    except ValueError:
        return await message.reply_text("Monto inválido.", quote=True)

    uid = _target_user_id(message, parts[2] if len(parts) >= 3 else None)
    u = get_user(uid)
    cur = int(u.get("credits", 0))
    newv = max(0, cur - value)
    upsert_user(uid, credits=newv)

    await message.reply_text(
        f"✅ Créditos de <code>{uid}</code>: {cur} → {newv} (−{value})",
        parse_mode=SAFE_PARSE_MODE
    )


@Client.on_message(filters.command("info"))
async def getuser_handler(client, message: Message):
    """
    Muestra información COMPLETA del usuario:
    NOMBRE, USER, ID, CRÉDITOS, ROL, VENCE (rol), REGISTRADO.
    """
    if not is_admin(message.from_user.id):
        return await message.reply_text("[✖️] ¿Qué chucha quieres? No tienes permiso para hacer esto.")

    parts = message.text.split()
    uid = _target_user_id(message, parts[1] if len(parts) >= 2 else None)

    # Carga registro local (credits, created_at, etc.)
    u = get_user(uid)
    if not u:
        return await message.reply_text(f"No hay registro para <code>{uid}</code>.", parse_mode=SAFE_PARSE_MODE)

    credits = int(u.get("credits", 0))
    created_txt = _fmt_ts(u.get("created_at", 0))

    # Rol y vencimiento del rol (si Admin con expiración)
    rol = role_of(uid)  # "Owner" | "Admin" | "Usuario"
    vence_ts = 0
    if rol == "Admin":
        a = get_admin(uid)
        vence_ts = int(a.get("expires_at", 0)) if a else 0
    vence_txt = _fmt_ts(vence_ts)

    # Traer datos de Telegram del usuario consultado (para nombre/username)
    try:
        tg_user = await client.get_users(uid)
        first = html.escape(tg_user.first_name or "")
        last = html.escape(tg_user.last_name or "")
        nombre = (first + " " + last).strip() or "Usuario"
        username = tg_user.username
    except Exception:
        nombre = "Usuario"
        username = None

    user_link = f'<a href="tg://user?id={uid}">{nombre}</a>'
    username_disp = f"@{html.escape(username)}" if username else "—"

    text = (
        "👤 <b>#OpsitelBloqueo - Perfil</b>\n\n"
        f"<b>➣ Nombre:</b> {user_link}\n"
        f"<b>➣ User:</b> {username_disp}\n"
        f"<b>➣ ID:</b> <code>{uid}</code>\n"
        f"<b>➣ Creditos:</b> <code>{credits}</code>\n"
        f"<b>➣ Rol:</b> {rol}\n"
        f"<b>➣ Vence:</b> {vence_txt}\n"
        f"<b>➣ Registrado:</b> <code>{created_txt}</code>\n"
    )
    await message.reply_text(text, parse_mode=SAFE_PARSE_MODE)