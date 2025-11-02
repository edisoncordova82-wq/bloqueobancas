from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton

IMAGE_URL = "https://i.pinimg.com/1200x/94/f2/3c/94f23c352d1d859c518844fc08186c8d.jpg"

WELCOME = (
    "👋 <b>Bienvenido/a, {mention}</b>\n\n"
    "➣ <b>Servicios:</b>\n\n"
    "• <i>Bloqueo Agora</i>\n"
    "• <i>Bloqueo Interbank</i>\n"
    "• <i>Bloqueo Bcp</i>\n\n"
    "➣ <b>Horarios: L-S 8AM-7PM</b>\n"
    "➣ <b>Tiempo: 20-30 min</b>\n\n"
    "➣ <b>Formatos</b>:\n\n"
    "• <code>/agora NUMERO</code>\n"
    "• <code>/ibk NUMERO</code>\n"
    "• <code>/bcp NUMERO</code>\n\n"
    "<i>NUMERO de 9 digitos | 1 credito por bloqueo</i>\n"
)

def main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Comandos", callback_data="open_cmds")],
            [InlineKeyboardButton("Adquirir créditos", callback_data="open_buy")],
            [InlineKeyboardButton("Fundador", url="https://t.me/elmonstruope")],
        ]
    )

def back_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("⬅️ Volver", callback_data="back_home")]
        ]
    )

@Client.on_message(filters.command("start"))
async def start_handler(client, message):
    await client.send_photo(
        chat_id=message.chat.id,
        photo=IMAGE_URL,                         # URL directa a imagen
        caption=WELCOME.format(mention=message.from_user.mention),
        parse_mode=ParseMode.HTML,
        reply_markup=main_keyboard()
    )

@Client.on_callback_query()
async def on_cb(client, cq):
    data = cq.data or ""
    # siempre responde el callback para quitar el spinner
    await cq.answer()

    if data == "open_cmds":
        text = (
            "📜 <b>Comandos disponibles</b>\n\n"
            "• <code>/agora 999888777</code>\n"
            "• <code>/ibk 999888777</code>\n"
            "• <code>/bcp 999888777</code>\n\n"
            
            "• <code>/agora dni 44443333</code>\n"
            "• <code>/ibk dni 44443333</code>\n"
            "• <code>/bcp dni 44443333</code>\n\n"
            
            "• <code>/agora NAME|APE|APE2</code>\n"
            "• <code>/ibk NAME|APE|APE2</code>\n"
            "• <code>/bcp NAME|APE|APE2</code>\n\n"
            
            "<i>Cada bloqueo consume 1 crédito.</i>"
        )
        # como el mensaje original es una FOTO, edita la CAPTION
        await cq.edit_message_caption(
            caption=text,
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard()
        )  # también puedes usar cq.message.edit_caption(...)
    elif data == "open_buy":
        text = (
            "💳 <b>Adquirir créditos</b>\n\n"
            "• <i>01 credito - S/ 10.00</i>\n"
            "• <i>05 credito - S/ 45.00</i>\n"
            "• <i>10 credito - S/ 90.00</i>\n"
            "• <i>20 credito - S/ 170.00</i>\n"
            "• <i>30 credito - S/ 340.00</i>\n\n"
            
            "• <b>Metodos:</b> <code>Yape/Plin/Transferencia</code>\n"
            "• <i>Envíanos comprobante al soporte</i>."
        )
        await cq.edit_message_caption(
            caption=text,
            parse_mode=ParseMode.HTML,
            reply_markup=back_keyboard()
        )
    elif data == "back_home":
        # volver a la pantalla inicial
        await cq.edit_message_caption(
            caption=WELCOME.format(mention=cq.from_user.mention),
            parse_mode=ParseMode.HTML,
            reply_markup=main_keyboard()
        )



