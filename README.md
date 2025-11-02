# Bot de ejemplo (Pyrogram)
Este es un arreglo mínimo y funcional con los comandos solicitados: `/start`, `/me`, `/cmds`, `/buy`, `/bcp`, `/ibk`.

## Cómo ejecutar
1) Crea un archivo `.env` junto a `bot.py` con:
```
API_ID=123456
API_HASH=tu_api_hash
BOT_TOKEN=tu_bot_token
```
2) Instala dependencias:
```
pip install -r requirements.txt
```
3) Ejecuta:
```
python bot.py
```

> **Nota:** Los comandos `/bcp` y `/ibk` están en modo demostración: validan el formato y responden sin consultar ninguna fuente externa.


## Admin

Para activar comandos de administración, agrega al `.env`:

```
OWNER_ID=123456789       # tu user_id numérico de Telegram
ADMINS=1111,2222,3333   # (opcional) ids adicionales separados por coma
```

**Comandos (solo admin):**
- `/setvip <días> [user_id]` (o por reply) — asigna VIP por N días.
- `/delvip [user_id]` (o por reply) — quita VIP.
- `/addcredits <monto> [user_id]` (o por reply) — suma/resta créditos (usa negativo para restar).
- `/setcredits <monto> [user_id]` (o por reply) — fija créditos a un valor exacto.
- `/getuser [user_id]` (o por reply) — muestra registro del usuario en `data/users.json`.

> Si no pasas `user_id`, el bot aplica la acción al usuario del mensaje al que respondes (reply). Si no hay reply, aplica al autor del comando.


## /dni (consulta con proveedor externo)

El comando `/dni <dni>` valida formato y **solo** consulta un servicio externo si configuras:
```
XDATA_BASE_URL=https://xdataperu.com    # EJEMPLO — REEMPLAZA con la URL/base correcta
XDATA_API_KEY=tu_api_key                # Proporcionada por el proveedor
```
**Importante:** Debes contar con **autorización legal**, cumplir los **Términos del proveedor** y con la normativa de protección de datos aplicable. 
El ejemplo de código para la llamada HTTP está **comentado** hasta que tengas la documentación y endpoints oficiales.


## /dni usando @H1perData_Bot (puente con cuenta de usuario)

Para que tu bot consulte a **@H1perData_Bot**, Telegram **no permite bot→bot** directo.
Solución: usar una **cuenta de usuario** (user session) como puente.

1) En `.env` agrega tu sesión de usuario (string):
```
USER_SESSION_STRING=xxxxxxxxxxxxxxxx
HYPERDATA_BOT=H1perData_Bot      # opcional, por si cambia el usuario
```
2) El comando `/dni <dni>` enviará el DNI a @H1perData_Bot desde tu cuenta de usuario y retornará **texto** con la respuesta.

> Cumple siempre términos, privacidad y leyes locales. Si el bot tercero no responde a solo el DNI, adapta el texto enviado (p. ej., `/dni 12345678`).


## /dni via @H1perData_Bot (bridge con cuenta de usuario)
Variables necesarias en `.env`:
```
API_ID=...
API_HASH=...
BOT_TOKEN=...

USER_SESSION_STRING=tu_string_de_sesion   # sesión de USUARIO (no del bot)
HYPERDATA_BOT=H1perData_Bot               # opcional
OWNER_ID=123456789
ADMINS=
```
Flujo:
1) `/dni 12345678` → el bot usa tu cuenta de usuario para enviar el DNI a @H1perData_Bot.
2) Lee la última respuesta **en texto** y la devuelve al chat.
Si no hay sesión configurada o no hay respuesta del tercero, mostrará “No puedo confirmar.”


## Generar USER_SESSION_STRING

1) Instala dependencias mínimas:
   ```bash
   pip install pyrogram tgcrypto
   ```
2) Ejecuta:
   ```bash
   python generate_session.py
   ```
3) Ingresa tu `API_ID` y `API_HASH`. Inicia sesión con tu número/código (y 2FA si aplica).
4) Copia el `SESSION STRING` impreso al final en tu `.env` como:
   ```
   USER_SESSION_STRING=<pega_todo_el_string>
   ```

## Verificar puente
Usa el comando:
```
/bridge_status
```
- ✅ Si está OK verás el usuario puente.
- ❌ Si falta `USER_SESSION_STRING` o no inicia, mostrará el motivo.


## Log a grupo para /bcp y /ibk

Define en `.env` el grupo de logs (el bot debe estar dentro del grupo y con permisos):
```
LOG_GROUP_ID=-1001234567890   # id del supergrupo o @username del grupo
```
Cada vez que un usuario use `/bcp <dni>` o `/ibk <dni>`, el bot enviará al grupo:
`El dni <dni> fue enviado por <user_id> , PENDIENTE`.


## /sendm (solo admin)

Enviar mensaje directo a un usuario (por reply o por id):
- **Uso:** `/sendm <user_id> [texto]`
- Si no das texto, enviará: `Bloqueo Existoso` (exactamente como lo pediste).
