import os
import re
import html
import asyncio
from typing import Optional, Tuple, Dict, Any

from pyrogram import Client, filters
from pyrogram.enums import ParseMode

from ._log import log_to_group  # debe ser async def

# ID del admin desde entorno (o hardcodea un entero si prefieres)
ADMIN_CHAT_ID: int = int(os.getenv("ADMIN_CHAT_ID", "0"))

# ----------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------
_DIGITS = re.compile(r"\D+")
_NAME_CHARS = re.compile(r"[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ\s'-]+")

def only_digits(s: Optional[str]) -> str:
    """Deja solo dígitos."""
    return _DIGITS.sub("", s or "")

def clean_name(s: str) -> str:
    """
    Limpia un componente de nombre: permite letras (incl. tildes), espacios,
    guion/apóstrofo; colapsa espacios y capitaliza.
    """
    s = _NAME_CHARS.sub("", s or "").strip()
    s = re.sub(r"\s+", " ", s)
    if not s:
        return s
    # Capitalización simple respetando tildes
    return " ".join(w[:1].upper() + w[1:].lower() for w in s.split(" "))

def parse_bcp_args(arg_text: str) -> Tuple[Optional[str], Optional[Dict[str, Any]], Optional[str]]:
    """
    Intenta interpretar el argumento del comando BCP.
    Devuelve: (modo, data, error)
      - modo ∈ {"phone", "dni", "name"} o None si no reconocible
      - data: dict con los campos del modo
      - error: mensaje de error para el usuario (si aplica)
    """
    if not arg_text:
        return None, None, "Uso: <code>/bcp &lt;número&gt;</code> | <code>/bcp &lt;DNI&gt;</code> | <code>/bcp NOMBRE|APELLIDO|APELLIDO2</code>"

    # 1) /bcp dni 12345678
    if arg_text.lower().startswith("dni"):
        rest = arg_text[3:].strip()
        dni = only_digits(rest)
        if not dni:
            return None, None, "Formato DNI: <code>/bcp 12345678</code>"
        if len(dni) != 8:
            return None, None, "DNI inválido: debe tener <b>8 dígitos</b>."
        return "dni", {"dni": dni}, None

    # 2) /bcp NOMBRE|APELLIDO|APELLIDO2
    if "|" in arg_text:
        parts = [p.strip() for p in arg_text.split("|")]
        if len(parts) < 2:
            return None, None, "Formato nombre: <code>/bcp NOMBRE|APELLIDO|APELLIDO2</code>"
        nombre = clean_name(parts[0])
        ap1 = clean_name(parts[1])
        ap2 = clean_name(parts[2]) if len(parts) >= 3 else ""
        if not nombre or not ap1:
            return None, None, "Proporciona al menos <b>Nombre</b> y <b>Primer apellido</b>."
        return "name", {"nombre": nombre, "ap1": ap1, "ap2": ap2}, None

    # 3) /bcp 999999999  (teléfono)
    phone = only_digits(arg_text)
    if not phone:
        return None, None, "Uso: <code>/bcp &lt;número&gt;</code> | <code>/bcp dni &lt;DNI&gt;</code> | <code>/bcp NOMBRE|APELLIDO|APELLIDO2</code>"
    if len(phone) < 9:
        return None, None, "Número inválido: mínimo <b>9 dígitos</b>."
    return "phone", {"phone": phone}, None

async def notify_admin(client: Client, text: str) -> None:
    """
    Envía el aviso al admin con parseo HTML; si falla o no hay ADMIN_CHAT_ID,
    cae al logger de grupo/canal.
    """
    if ADMIN_CHAT_ID:
        try:
            await client.send_message(
                ADMIN_CHAT_ID,
                text,
                parse_mode=ParseMode.HTML,
                disable_web_page_preview=True,
            )
            return
        except Exception:
            pass  # admin sin chat con el bot, bloqueado, etc.

    try:
        await log_to_group(client, text)  # ideal: renderiza HTML internamente
    except Exception:
        pass

async def delayed_confirmation(
    client: Client,
    chat_id: int,
    reply_to_message_id: Optional[int],
    resumen: str,
) -> None:
    """
    Espera 15 minutos y envía confirmación.
    Nota: si el bot se reinicia, la tarea se pierde (usar job queue persistente en prod).
    """
    try:
        await asyncio.sleep(15 * 60)  # 15 minutos
        await client.send_message(
            chat_id,
            (
                "✅ ¡Tu solicitud de <b>BCP</b> fue procesada por el sistema!\n"
                f"<i>{html.escape(resumen)}</i>"
            ),
            parse_mode=ParseMode.HTML,
            reply_to_message_id=reply_to_message_id,
        )
    except Exception:
        pass

# ----------------------------------------------------------------------
# Handler principal
# ----------------------------------------------------------------------
@Client.on_message(filters.command("bcp"))
async def bcp_handler(client: Client, message):
    """
    Admite tres variantes:
      • /bcp 999999999
      • /bcp dni 12345678
      • /bcp NOMBRE|APELLIDO|APELLIDO2
    """
    parts = message.text.split(maxsplit=1)
    arg_text = parts[1] if len(parts) > 1 else ""

    modo, data, error = parse_bcp_args(arg_text)
    if error:
        await message.reply_text(error, parse_mode=ParseMode.HTML, quote=True)
        return

    # 1) Confirmación inmediata al usuario (según modo)
    if modo == "phone":
        resumen = f"Número {data['phone']}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>BCP</b> con número "
            f"<code>{html.escape(data['phone'])}</code> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )
    elif modo == "dni":
        resumen = f"DNI {data['dni']}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>BCP</b> con DNI "
            f"<code>{html.escape(data['dni'])}</code> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )
    else:  # name
        nombre = data['nombre']; ap1 = data['ap1']; ap2 = data['ap2']
        full = f"{nombre} {ap1}" + (f" {ap2}" if ap2 else "")
        resumen = f"Nombre {full}"
        user_msg = (
            "✅ ¡Tu solicitud de <b>BCP</b> para "
            f"<b>{html.escape(full)}</b> está siendo procesada! "
            "Serás notificado cuando sea completada."
        )

    sent = await message.reply_text(user_msg, parse_mode=ParseMode.HTML, quote=True)

    # 2) Aviso al admin / log
    user = message.from_user
    first = html.escape(user.first_name) if (user and user.first_name) else "Desconocido"
    username = f"@{user.username}" if (user and user.username) else "(sin username)"
    username = html.escape(username)
    user_id = user.id if user else "N/A"
    chat_id = message.chat.id
    msg_id = message.id

    # Construir bloque de detalles según modo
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
        "<b>📨 Nueva solicitud BCP</b>\n"
        f"- Modo: <code>{modo}</code>\n"
        f"{detalle}"
        f"- Usuario: {first} {username}\n"
        f"- User ID: <code>{user_id}</code>\n"
    )
    await notify_admin(client, admin_text)

    # 3) Programar la confirmación a los 15 minutos
    asyncio.create_task(
        delayed_confirmation(
            client=client,
            chat_id=message.chat.id,
            reply_to_message_id=sent.id if sent else None,
            resumen=resumen,
        )
    )

