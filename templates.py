"""
Plantillas de servidor para el comando /setup.

Cada plantilla define roles y categorías con sus canales. Edítalo libremente
para crear las tuyas. Tras cambiar este archivo, reinicia el bot.
"""

# Colores en hexadecimal (enteros)
AZUL = 0x3498DB
VERDE = 0x2ECC71
MORADO = 0x9B59B6
ROJO = 0xE74C3C
NARANJA = 0xE67E22
GRIS = 0x95A5A6
AMARILLO = 0xF1C40F

TEMPLATES = {
    "gaming": {
        "label": "🎮 Gaming / Comunidad",
        "roles": [
            {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
            {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
            {"name": "⭐ VIP", "type": "default", "color": AMARILLO, "hoist": True},
            {"name": "🎮 Miembro", "type": "default", "color": VERDE, "hoist": False},
            {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True},
        ],
        "categories": [
            {"name": "📢 INFORMACIÓN", "staff_only": False, "channels": [
                {"name": "📜・reglas", "type": "text"},
                {"name": "📢・anuncios", "type": "text"},
                {"name": "👋・bienvenida", "type": "text"},
                {"name": "🎫・soporte", "type": "text"},
            ]},
            {"name": "💬 GENERAL", "staff_only": False, "channels": [
                {"name": "💬・general", "type": "text"},
                {"name": "😂・memes", "type": "text"},
                {"name": "📸・clips-y-fotos", "type": "text"},
                {"name": "🤖・comandos", "type": "text"},
            ]},
            {"name": "🎮 JUEGOS", "staff_only": False, "channels": [
                {"name": "🔍・buscar-grupo", "type": "text"},
                {"name": "🏆・logros", "type": "text"},
            ]},
            {"name": "🔊 VOZ", "staff_only": False, "channels": [
                {"name": "🎮 Sala de juego 1", "type": "voice"},
                {"name": "🎮 Sala de juego 2", "type": "voice"},
                {"name": "🎵 Música", "type": "voice"},
                {"name": "💤 AFK", "type": "voice"},
            ]},
            {"name": "🔒 STAFF", "staff_only": True, "channels": [
                {"name": "🛠️・staff-chat", "type": "text"},
                {"name": "📋・logs", "type": "text"},
                {"name": "🔊 Sala staff", "type": "voice"},
            ]},
        ],
    },
    "estudio": {
        "label": "📚 Estudio / Trabajo",
        "roles": [
            {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
            {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
            {"name": "🎓 Estudiante", "type": "default", "color": VERDE, "hoist": False},
            {"name": "👤 Invitado", "type": "default", "color": GRIS, "hoist": False},
            {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True},
        ],
        "categories": [
            {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
                {"name": "📜・reglas", "type": "text"},
                {"name": "📢・anuncios", "type": "text"},
                {"name": "📚・recursos", "type": "text"},
            ]},
            {"name": "✏️ ESTUDIO", "staff_only": False, "channels": [
                {"name": "💬・general", "type": "text"},
                {"name": "❓・dudas", "type": "text"},
                {"name": "📂・material", "type": "text"},
                {"name": "📊・proyectos", "type": "text"},
            ]},
            {"name": "🔊 VOZ", "staff_only": False, "channels": [
                {"name": "📖 Sala de estudio 1", "type": "voice"},
                {"name": "📖 Sala de estudio 2", "type": "voice"},
                {"name": "🤫 Biblioteca silenciosa", "type": "voice"},
                {"name": "☕ Descanso", "type": "voice"},
            ]},
            {"name": "🔒 STAFF", "staff_only": True, "channels": [
                {"name": "🛠️・staff-chat", "type": "text"},
            ]},
        ],
    },
    "amigos": {
        "label": "🍕 Amigos / Casual",
        "roles": [
            {"name": "👑 Admin", "type": "admin", "color": MORADO, "hoist": True},
            {"name": "😎 Amigos", "type": "default", "color": NARANJA, "hoist": False},
            {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True},
        ],
        "categories": [
            {"name": "💬 GENERAL", "staff_only": False, "channels": [
                {"name": "💬・general", "type": "text"},
                {"name": "😂・memes", "type": "text"},
                {"name": "📸・multimedia", "type": "text"},
                {"name": "🎵・música", "type": "text"},
                {"name": "🤖・comandos", "type": "text"},
            ]},
            {"name": "🔊 VOZ", "staff_only": False, "channels": [
                {"name": "🛋️ Hangout", "type": "voice"},
                {"name": "🎮 Gaming", "type": "voice"},
                {"name": "💤 AFK", "type": "voice"},
            ]},
        ],
    },
    "proyecto": {
        "label": "🚀 Proyecto / Marca",
        "roles": [
            {"name": "👑 Fundador", "type": "admin", "color": ROJO, "hoist": True},
            {"name": "🛡️ Equipo", "type": "mod", "color": AZUL, "hoist": True},
            {"name": "🤝 Colaborador", "type": "default", "color": MORADO, "hoist": True},
            {"name": "🌍 Comunidad", "type": "default", "color": VERDE, "hoist": False},
            {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True},
        ],
        "categories": [
            {"name": "📢 PÚBLICO", "staff_only": False, "channels": [
                {"name": "📜・reglas", "type": "text"},
                {"name": "📢・anuncios", "type": "text"},
                {"name": "💬・general", "type": "text"},
                {"name": "💡・feedback", "type": "text"},
                {"name": "🎫・soporte", "type": "text"},
            ]},
            {"name": "🔊 VOZ", "staff_only": False, "channels": [
                {"name": "🎤 Sala general", "type": "voice"},
                {"name": "🎙️ Eventos", "type": "voice"},
            ]},
            {"name": "🔒 EQUIPO", "staff_only": True, "channels": [
                {"name": "🛠️・equipo", "type": "text"},
                {"name": "📊・tareas", "type": "text"},
                {"name": "📋・logs", "type": "text"},
                {"name": "🔊 Reuniones", "type": "voice"},
            ]},
        ],
    },
}


try:
    from templates_extra import EXTRA_TEMPLATES
    TEMPLATES.update(EXTRA_TEMPLATES)
except Exception:
    pass
