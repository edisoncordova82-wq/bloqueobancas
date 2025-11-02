import os, json, time
from typing import Dict, Any

DATA_DIR = "data"
DB_FILE = os.path.join(DATA_DIR, "users.json")

def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)

def _load() -> Dict[str, Any]:
    _ensure()
    with open(DB_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def _save(data: Dict[str, Any]) -> None:
    _ensure()
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_user(uid: int) -> Dict[str, Any]:
    data = _load()
    return data.get(str(uid), {})

def upsert_user(uid: int, **fields) -> Dict[str, Any]:
    data = _load()
    u = data.get(str(uid), {})
    u.setdefault("credits", 0)
    u.setdefault("vip_until", 0)  # epoch seconds
    u.setdefault("created_at", int(time.time()))
    u.update(fields)
    data[str(uid)] = u
    _save(data)
    return u
