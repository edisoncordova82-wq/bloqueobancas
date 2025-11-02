import os
from pyrogram import filters

# ID del propietario principal (por defecto 0 si no está definido)
OWNER_ID = int(os.getenv("OWNER_ID", "7884869563"))

# Conjunto mutable de admins, leído desde la variable de entorno ADMINS (IDs separados por coma)
ADMINS = set()
_raw = os.getenv("ADMINS", "0").strip()
if _raw:
    for part in _raw.split(","):
        part = part.strip()
        if part.isdigit():
            ADMINS.add(int(part))

# Función para verificar si un usuario es admin o propietario
def is_admin(user_id: int) -> bool:
    return user_id == OWNER_ID or user_id in ADMINS

# Filtro para todos los admins (incluye propietario)
def _admin_filter(_, __, message):
    return message.from_user and is_admin(message.from_user.id)

admin_filter = filters.create(_admin_filter)

# Filtro exclusivo para el propietario
def _owner_filter(_, __, message):
    return message.from_user and message.from_user.id == OWNER_ID

owner_filter = filters.create(_owner_filter)

# Funciones para modificar la lista de admins
def add_admin(user_id: int):
    ADMINS.add(user_id)

def remove_admin(user_id: int):
    ADMINS.discard(user_id)

def list_admins():
    # Retorna lista con propietario + admins
    return [OWNER_ID] + list(ADMINS)

# ---------------------------------------------------
# NUEVAS FUNCIONES DE COMPATIBILIDAD
# ---------------------------------------------------

def role_of(user_id: int) -> str:
    """Devuelve el rol del usuario según su ID."""
    if user_id == OWNER_ID:
        return "Owner"
    elif user_id in ADMINS:
        return "Admin"
    else:
        return "Usuario"


def get_admin(user_id: int = None):
    """
    Compatibilidad con admin.py:
    - Si se pasa user_id → devuelve un dict con info del admin (simulada).
    - Si no se pasa nada → devuelve lista con IDs de admins.
    """
    if user_id is not None:
        if user_id == OWNER_ID or user_id in ADMINS:
            # Aquí podrías conectar con tu base de datos real si existiera info extra
            return {
                "user_id": user_id,
                "role": role_of(user_id),
                "expires_at": 0  # sin vencimiento (0 = indefinido)
            }
        else:
            return None
    return [OWNER_ID] + list(ADMINS)
