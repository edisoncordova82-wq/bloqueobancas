import os
import re
import html
import asyncio
from typing import Optional, Tuple, Dict, Any

from pyrogram import Client, filters
from pyrogram.enums import ParseMode

from ._log import log_to_group  # debe ser async def

# ID del admin (o hardcodea un entero)
ADMIN_CHAT_ID: int = int(os.getenv("ADMIN_CHAT_ID", "0"))

# ---------------------- Utilidades ----------------------
_DIGITS = re.compile(r"\D+")
_NAME_CHARS = re.compile(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+")

def only_digits(s: Optional[str]) -> str:
    return _DIGITS.sub("", s or "")

def clean_name(s: str) -> str:
    """Permite letras (con tildes), espacios, guion y apóstrofo; capitaliza."""
    s = _NAME_CHARS.sub("", s or "").strip()
    s = re.sub(r"\s+", " ", s)
    if not s:
        return s
    return " ".join(w[:1].upper() + w[1:].lower() for w in s.split(" "))

def parse_agora_args(arg_text: str) -> Tuple[Optional[str], Optional[Dict[str, Any]], Optional[str]]:
    """
    Interpreta argumentos del comando AGORA.
    Devuelve (modo, data, error):
      - modo ∈ {"phone","dni","name"} o None
      - data: dict con campos según modo
      - error: mensaje HTML para el usuario (si aplica)
    """
    if not arg_text:
        return None, None, ("Uso: <code>/agora &lt;número&gt;</code> | "
                            "<code>/agora dni &lt;DNI&gt;</code> | "
                            "<code>/agora NOMBRE|APELLIDO|APELLIDO2</code>")

    # /agora dni 12345678
    if arg_text.lower().startswith("dni"):
        rest = arg_text[3:].strip()
        dni = only_digits(rest)
        if not dni:
            return None, None, "Formato DNI: <code>/agora dni 12345678</code>"
        if len(dni) != 8:
            return None, None, "DNI inválido: debe tener <b>8 dígitos</b>."
        return "dni", {"dni": dni}, None

    # /agora NOMBRE|APELLIDO|APELLIDO2
    if "|" in arg_text:
        parts = [p.strip() for p in arg_text.split("|")]
        if len(parts) < 2:
            return None, None, "Formato nombre: <code>/agora NOMBRE|APELLIDO|APELLIDO2</code>"
        nombre = clean_name(parts[0])
        ap1 = clean_name(parts[1])
        ap2 = clean_name(parts[2]) if len(parts) >= 3 else ""
        if not nombre or not ap1:
            return None, None, "Proporciona al menos <b>Nombre</b> y <b>Primer apellido</b>."
        return "name", {"nombre": nombre, "ap1": ap1, "ap2": ap2}, None

    # /agora 999999999 (teléfono)
    phone = only_digits(arg_text)
    if not phone:
        return None, None, ("Uso: <code>/agora &lt;número&gt;</code> | "
                            "<code>/agora dni &lt;DNI&gt;</code> | "
                            "<code>/agora NOMBRE|APELLIDO|APELLIDO2</code>")
    if len(phone) < 9:
        return None, None, "Número inválido: mínimo <b>9 dígitos</b>."
    return "phone", {"phone": phone}, None


async def notify_admin(client: Client, text: str) -> None:
    """Envía aviso al admin en HTML; si falla, cae al logger."""
    if ADMIN_CHAT_ID:
        try:
            await client.send_message(
                ADMIN_CHAT_ID, text,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            return
        except Exception:
            pass
    try:
        await log_to_group(client, text)
    except Exception:
        pass


async def delayed_confirmation(
    client: Client,
    chat_id: int,
    reply_to_message_id: Optional[int],
    resumen: str,
) -> None:
    """Espera 15 min y envía confirmación."""
    try:
        await asyncio.sleep(15 * 60)
        await client.send_message(
            chat_id,
            "✅ ¡Tu solicitud de <b>AGORA</b> fue procesada por el sistema!\n"
            f"<i>{html.escape(resumen)}</i>",
            parse_mode=ParseMode.HTML,
            reply_to_message_id=reply_to_message_id,
        )
    except Exception:
        pass

# ---------------------- Handler ----------------------
@Client.on_message(filters.command("agora"))
async def agora_handler(client: Client, message):
    """
    Admite:
      • /agora 999999999
      • /agora dni 12345678
      • /agora NOMBRE|APELLIDO|APELLIDO2
    """
    parts = message.text.split(maxsplit=1)
    arg_text = parts[1] if len(parts) > 1 else ""

    modo, data, error = parse_agora_args(arg_text)
    if error:
        await message.reply_text(error, parse_mode=ParseMode.HTML, quote=True)
        return

    # Mensaje al usuario + resumen para la confirmación diferida
    if modo == "phone":
        resumen = f"Número {data['phone']}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>AGORA</b> con número "
            f"<code>{html.escape(data['phone'])}</code> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )
    elif modo == "dni":
        resumen = f"DNI {data['dni']}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>AGORA</b> con DNI "
            f"<code>{html.escape(data['dni'])}</code> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )
    else:  # name
        nombre = data['nombre']; ap1 = data['ap1']; ap2 = data['ap2']
        full = f"{nombre} {ap1}" + (f" {ap2}" if ap2 else "")
        resumen = f"Nombre {full}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>AGORA</b> para "
            f"<b>{html.escape(full)}</b> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )

    sent = await message.reply_text(user_msg, parse_mode=ParseMode.HTML, quote=True)

    # Aviso al admin / log
    user = message.from_user
    first = html.escape(user.first_name) if (user and user.first_name) else "Desconocido"
    username = f"@{user.username}" if (user and user.username) else "(sin username)"
    username = html.escape(username)
    user_id = user.id if user else "N/A"
    chat_id = message.chat.id
    msg_id = message.id

    if modo == "phone":
        detalle = f"- Número: <code>{html.escape(data['phone'])}</code>\n"
    elif modo == "dni":
        detalle = f"- DNI: <code>{html.escape(data['dni'])}</code>\n"
    else:
        detalle = (
            f"- Nombre: <b>{html.escape(data['nombre'])}</b>\n"
            f"- Apellido 1: <b>{html.escape(data['ap1'])}</b>\n"
            + (f"- Apellido 2: <b>{html.escape(data['ap2'])}</b>\n" if data['ap2'] else "")
        )

    admin_text = (
        "<b>📨 Nueva solicitud AGORA</b>\n"
        f"- Modo: <code>{modo}</code>\n"
        f"{detalle}"
        f"- Usuario: {first} {username}\n"
        f"- User ID: <code>{user_id}</code>\n"
    )
    await notify_admin(client, admin_text)

    # Confirmación diferida (15 min)
    asyncio.create_task(
        delayed_confirmation(
            client=client,
            chat_id=message.chat.id,
            reply_to_message_id=sent.id if sent else None,
            resumen=resumen,
        )
    )
