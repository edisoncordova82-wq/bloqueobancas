import os
from pyrogram import Client, filters
from pyrogram.enums import ParseMode
from config import API_ID, API_HASH, BOT_TOKEN
from plugins._auth import owner_filter, add_admin, remove_admin, list_admins

# -----------------------------
# Crear la instancia del bot
# -----------------------------
app = Client(
    "Bancas",
    api_id=API_ID,
    api_hash=API_HASH,
    bot_token=BOT_TOKEN,
    parse_mode=ParseMode.DISABLED,
    plugins={"root": "plugins"},
)

# -----------------------------
# HANDLERS DE COMANDOS ADMIN
# -----------------------------
from plugins._auth import admin_filter, owner_filter, add_admin, remove_admin, list_admins

# Ejemplo: comando solo para propietario
@app.on_message(owner_filter & filters.command("addadmin"))
async def cmd_add_admin(client, message):
    print("Comando addadmin recibido")
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("Responde a un mensaje del usuario que quieres hacer admin.")
        print("No respondió a mensaje válido")
        return
    user_id = message.reply_to_message.from_user.id
    add_admin(user_id)
    await message.reply_text(f"Usuario {user_id} añadido como admin ✅")
    print(f"Usuario {user_id} añadido")


@app.on_message(owner_filter & filters.command("removeadmin"))
async def cmd_remove_admin(client, message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        await message.reply_text("Responde al mensaje del admin que quieres quitar.")
        return
    user_id = message.reply_to_message.from_user.id
    remove_admin(user_id)
    await message.reply_text(f"Usuario {user_id} eliminado de admins ❌")

# Ejemplo: comando para todos los admins
@app.on_message(admin_filter & filters.command("listadmins"))
async def cmd_list_admins(client, message):
    admins = ", ".join(str(a) for a in list_admins())
    await message.reply_text(f"Admins actuales: {admins}")


# -----------------------------
# INICIAR EL BOT
# -----------------------------
if __name__ == "__main__":
    os.system("cls" if os.name == "nt" else "clear")
    print("🤖 Bot iniciado listo para bajar bancas…")
    app.run()
