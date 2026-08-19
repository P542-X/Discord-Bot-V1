"""Plantillas tematicas extra."""
AZUL=0x3498DB; VERDE=0x2ECC71; MORADO=0x9B59B6; ROJO=0xE74C3C
NARANJA=0xE67E22; GRIS=0x95A5A6; AMARILLO=0xF1C40F
ROSA=0xE91E63; CIAN=0x1ABC9C; DORADO=0xF39C12

EXTRA_TEMPLATES = {
    "anime": {"label": "🌸 Anime / Manga", "roles": [
        {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
        {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "⭐ Otaku VIP", "type": "default", "color": ROSA, "hoist": True},
        {"name": "🌸 Miembro", "type": "default", "color": MORADO, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
            {"name": "📜・reglas", "type": "text"}, {"name": "📢・anuncios", "type": "text"}]},
        {"name": "🌸 ANIME", "staff_only": False, "channels": [
            {"name": "💬・general", "type": "text"}, {"name": "📺・temporada-actual", "type": "text"},
            {"name": "📖・manga", "type": "text"}, {"name": "⚠️・spoilers", "type": "text"},
            {"name": "🎨・fanart", "type": "text"}, {"name": "💡・recomendaciones", "type": "text"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [
            {"name": "🍿 Watch party", "type": "voice"}, {"name": "🎵 Música", "type": "voice"},
            {"name": "💤 AFK", "type": "voice"}]},
        {"name": "🔒 STAFF", "staff_only": True, "channels": [{"name": "🛠️・staff", "type": "text"}]}]},
    "arte": {"label": "🎨 Arte / Creativo", "roles": [
        {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
        {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "🎨 Artista", "type": "default", "color": NARANJA, "hoist": True},
        {"name": "👤 Miembro", "type": "default", "color": VERDE, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
            {"name": "📜・reglas", "type": "text"}, {"name": "📢・anuncios", "type": "text"}]},
        {"name": "🖼️ GALERÍA", "staff_only": False, "channels": [
            {"name": "🎨・ilustración", "type": "text"}, {"name": "✏️・sketches", "type": "text"},
            {"name": "🧊・3d", "type": "text"}, {"name": "👾・pixel-art", "type": "text"},
            {"name": "📷・fotografía", "type": "text"}]},
        {"name": "💬 COMUNIDAD", "staff_only": False, "channels": [
            {"name": "💬・general", "type": "text"}, {"name": "💡・feedback", "type": "text"},
            {"name": "📚・recursos", "type": "text"}, {"name": "🏆・retos", "type": "text"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [
            {"name": "🎨 Estudio 1", "type": "voice"}, {"name": "🎨 Estudio 2", "type": "voice"}]},
        {"name": "🔒 STAFF", "staff_only": True, "channels": [{"name": "🛠️・staff", "type": "text"}]}]},
    "musica": {"label": "🎵 Música", "roles": [
        {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
        {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "🎚️ Productor", "type": "default", "color": MORADO, "hoist": True},
        {"name": "🎧 Oyente", "type": "default", "color": CIAN, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
            {"name": "📜・reglas", "type": "text"}, {"name": "📢・anuncios", "type": "text"}]},
        {"name": "🎵 MÚSICA", "staff_only": False, "channels": [
            {"name": "💬・general", "type": "text"}, {"name": "🎶・comparte-tu-música", "type": "text"},
            {"name": "💡・recomendaciones", "type": "text"}, {"name": "🎚️・producción", "type": "text"},
            {"name": "🤝・colaboraciones", "type": "text"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [
            {"name": "🎧 Escucha 1", "type": "voice"}, {"name": "🎤 Jam session", "type": "voice"},
            {"name": "🤖 Música bot", "type": "voice"}]},
        {"name": "🔒 STAFF", "staff_only": True, "channels": [{"name": "🛠️・staff", "type": "text"}]}]},
    "cripto": {"label": "₿ Cripto / Trading", "roles": [
        {"name": "👑 Admin", "type": "admin", "color": ROJO, "hoist": True},
        {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "💎 VIP", "type": "default", "color": DORADO, "hoist": True},
        {"name": "📈 Miembro", "type": "default", "color": VERDE, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
            {"name": "📜・reglas", "type": "text"}, {"name": "📢・anuncios", "type": "text"},
            {"name": "⚠️・aviso-riesgo", "type": "text"}]},
        {"name": "📊 MERCADOS", "staff_only": False, "channels": [
            {"name": "💬・general", "type": "text"}, {"name": "📈・análisis", "type": "text"},
            {"name": "📰・noticias", "type": "text"}, {"name": "📊・charts", "type": "text"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [
            {"name": "📊 Sala mercados", "type": "voice"}, {"name": "💬 General", "type": "voice"}]},
        {"name": "🔒 STAFF", "staff_only": True, "channels": [{"name": "🛠️・staff", "type": "text"}]}]},
    "negocio": {"label": "💼 Negocio / Empresa", "roles": [
        {"name": "👑 Dirección", "type": "admin", "color": ROJO, "hoist": True},
        {"name": "🛡️ Equipo", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "🤝 Colaborador", "type": "default", "color": MORADO, "hoist": True},
        {"name": "👤 Cliente", "type": "default", "color": VERDE, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📢 PÚBLICO", "staff_only": False, "channels": [
            {"name": "📢・anuncios", "type": "text"}, {"name": "💬・general", "type": "text"},
            {"name": "🎫・soporte", "type": "text"}, {"name": "💡・feedback", "type": "text"}]},
        {"name": "📁 TRABAJO", "staff_only": True, "channels": [
            {"name": "📋・proyectos", "type": "text"}, {"name": "✅・tareas", "type": "text"},
            {"name": "💭・ideas", "type": "text"}, {"name": "🔊 Reuniones", "type": "voice"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [{"name": "🎤 Sala general", "type": "voice"}]}]},
    "rol": {"label": "⚔️ Rol / RPG", "roles": [
        {"name": "📖 Narrador", "type": "admin", "color": DORADO, "hoist": True},
        {"name": "🛡️ Moderador", "type": "mod", "color": AZUL, "hoist": True},
        {"name": "⚔️ Jugador", "type": "default", "color": VERDE, "hoist": True},
        {"name": "👁️ Espectador", "type": "default", "color": GRIS, "hoist": False},
        {"name": "🤖 Bots", "type": "default", "color": GRIS, "hoist": True}], "categories": [
        {"name": "📌 INFORMACIÓN", "staff_only": False, "channels": [
            {"name": "📜・reglas", "type": "text"}, {"name": "📖・lore", "type": "text"},
            {"name": "📝・fichas", "type": "text"}]},
        {"name": "⚔️ PARTIDA", "staff_only": False, "channels": [
            {"name": "🎭・narración", "type": "text"}, {"name": "⚡・acciones", "type": "text"},
            {"name": "🎲・dados", "type": "text"}, {"name": "💬・off-rol", "type": "text"}]},
        {"name": "🔊 VOZ", "staff_only": False, "channels": [
            {"name": "🎲 Mesa 1", "type": "voice"}, {"name": "🎲 Mesa 2", "type": "voice"},
            {"name": "🎵 Ambiente", "type": "voice"}]},
        {"name": "🔒 STAFF", "staff_only": True, "channels": [{"name": "🛠️・narradores", "type": "text"}]}]},
}
