"""
Configuración persistente por servidor (guild), guardada en config.json.

Guarda ajustes como el canal de bienvenida, el auto-rol, el canal de logs,
los roles por reacción, etc. Es un almacén sencillo basado en JSON, suficiente
para un bot pequeño/mediano.
"""

import json
import os
import threading

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.json")
_lock = threading.Lock()


def _load() -> dict:
    if not os.path.exists(CONFIG_PATH):
        return {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}


def _save(data: dict) -> None:
    tmp = CONFIG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, CONFIG_PATH)  # escritura atómica


def get_guild(guild_id) -> dict:
    """Devuelve el diccionario de config de un servidor (vacío si no existe)."""
    return _load().get(str(guild_id), {})


def get_value(guild_id, key, default=None):
    return get_guild(guild_id).get(key, default)


def set_value(guild_id, key, value) -> None:
    with _lock:
        data = _load()
        data.setdefault(str(guild_id), {})[key] = value
        _save(data)


def delete_value(guild_id, key) -> None:
    with _lock:
        data = _load()
        gid = str(guild_id)
        if gid in data and key in data[gid]:
            del data[gid][key]
            _save(data)
