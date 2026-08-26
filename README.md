# 🤖 Discord Bot Multifunción

Bot modular para Discord con plantillas de servidor, moderación, música, seguimiento de partidas de League of Legends y mucho más. Todo por comandos slash (`/`).

> ⚠️ Un bot de Discord **no puede crear servidores nuevos** por la API. El flujo es: creas un servidor vacío → invitas el bot → `/setup`.

---

## ✨ Funcionalidades

| Categoría | Comandos |
|---|---|
| 🏗️ **Servidor** | `/plantillas` `/preview` `/setup` `/wipe` `/embellecer` |
| 👋 **Bienvenidas** | `/config_bienvenida` `/config_despedida` `/config_autorol` |
| 🎭 **Roles por reacción** | `/reactionrole` `/reactionrole_quitar` |
| 🎫 **Tickets** | `/ticketpanel` `/config_tickets` |
| 🛡️ **Moderación** | `/kick` `/ban` `/timeout` `/clear` `/lock` `/unlock` `/slowmode` |
| 📊 **Utilidades** | `/ping` `/serverinfo` `/userinfo` `/avatar` `/poll` `/embed` `/anuncio` |
| 📋 **Logs** | `/config_logs` |
| 🎵 **Música** | `/play` `/skip` `/pause` `/resume` `/stop` `/leave` `/queue` `/nowplaying` `/volume` |
| 🎮 **League of Legends** | `/lol_link` `/lol_unlink` `/lol_list` `/lol_stats` `/lol_canal` |
| 🧰 **Creador de servidores** | `/guardar_plantilla` `/plantillas_propias` `/desplegar` `/backup` `/restore` `/crear_canales` `/crear_roles` `/divisor` `/rol_masivo` `/auditoria` |
| ✅ **Onboarding** | `/verificacion` `/verificacion_auto` |
| ❓ **Ayuda** | `/ayuda` |

---

## 🎵 Sistema de música

La música usa **YouTube** a través de:
- **Cloudflare WARP** como proxy para evitar bloqueos de IP
- **PO Token automático** generado por [bgutil-ytdlp-pot-provider](https://github.com/Brainicism/bgutil-ytdlp-pot-provider)
- **yt-dlp** con cliente `mweb`
- **Deno** para resolver los JS challenges de YouTube

Los archivos de audio se descargan temporalmente en `/tmp` y se borran automáticamente al terminar la canción.

---

## 🎮 League of Legends

El bot sondea cada 3 minutos las partidas de los jugadores vinculados y publica automáticamente un marcador visual (imagen PNG estilo hextech) con:
- Los 10 jugadores, dos equipos, campeón, KDA, daño, oro
- Rango actual de cada jugador (Solo/Duo o Flex según el tipo de cola)
- Icono del campeón
- Requiere API key de Riot Games

---

## 📁 Estructura del proyecto

```
discord-bot/
├── bot.py                # arranque y carga de módulos
├── config.py             # ajustes por servidor (config.json)
├── lol_image.py          # generador de imágenes del marcador de LoL
├── templates.py          # plantillas de /setup
├── templates_extra.py    # plantillas adicionales
├── cogs/
│   ├── setup.py
│   ├── welcome.py
│   ├── reactionroles.py
│   ├── tickets.py
│   ├── moderation.py
│   ├── utility.py
│   ├── logs.py
│   ├── music.py          # música con yt-dlp + WARP + PO Token
│   ├── lol.py            # seguimiento de partidas de LoL
│   ├── servertools.py
│   └── onboarding.py
├── requirements.txt
├── .env.example
├── install.sh
├── discord-bot.service
├── README.md
└── DESPLIEGUE_LINUX.md
```

---

## 🚀 Instalación

### Requisitos

- Python 3.10+
- FFmpeg
- Node.js 18+
- Deno
- Cloudflare WARP (`cloudflare-warp`)
- [bgutil-ytdlp-pot-provider](https://github.com/Brainicism/bgutil-ytdlp-pot-provider) (servidor de PO Token para música)

### Pasos

```bash
git clone https://github.com/P542-X/Discord-Bot-V1.git
cd Discord-Bot-V1
cp .env.example .env
# Edita .env con tu token de Discord y API key de Riot
pip install -r requirements.txt
python bot.py
```

Para despliegue completo en Linux con systemd, consulta [`DESPLIEGUE_LINUX.md`](DESPLIEGUE_LINUX.md).

### Variables de entorno

```env
DISCORD_TOKEN=tu_token_aqui
RIOT_API_KEY=tu_api_key_aqui        # opcional, solo para LoL
ENABLE_MESSAGE_CONTENT=false
```

### Servicios adicionales para música

```bash
# 1. Instalar y conectar Cloudflare WARP
warp-cli registration new
warp-cli mode proxy
warp-cli proxy port 40001
warp-cli connect

# 2. Arrancar el servidor de PO Token
cd ~/bgutil-ytdlp-pot-provider/server
node build/main.js &
```

---

## 🔧 Mantenimiento de la música

El sistema de música puede romperse cuando YouTube actualiza su sistema antibot (cada pocas semanas/meses). Cuando eso ocurra, actualiza los componentes:

```bash
# Actualizar yt-dlp
sudo /opt/discord-bot/venv/bin/pip install -U yt-dlp

# Actualizar bgutil (servidor de PO Token)
cd ~/bgutil-ytdlp-pot-provider/server
git pull
npm install
npx tsc
sudo systemctl restart bgutil-pot

# Reiniciar el bot
sudo systemctl restart discord-bot
```

---

## 📄 Licencia

MIT © 2026 [P542-X](https://github.com/P542-X)
