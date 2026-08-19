# 🤖 Bot multifunción de Discord

Bot modular que monta servidores con plantillas **y** añade bienvenidas, roles por
reacción, tickets, moderación, utilidades y logs. Todo por comandos slash (`/`).

> ⚠️ Un bot de Discord **no puede crear servidores nuevos** por la API (límite de la
> plataforma). El flujo es: creas un servidor vacío → invitas el bot → `/setup`.

---

## ✨ Funcionalidades

| Categoría | Comandos |
|---|---|
| 🏗️ **Servidor** | `/plantillas` `/preview` `/setup` `/wipe` |
| 👋 **Bienvenidas** | `/config_bienvenida` `/config_despedida` `/config_autorol` |
| 🎭 **Roles por reacción** | `/reactionrole` `/reactionrole_quitar` |
| 🎫 **Tickets** | `/ticketpanel` `/config_tickets` |
| 🛡️ **Moderación** | `/kick` `/ban` `/timeout` `/clear` `/lock` `/unlock` `/slowmode` |
| 📊 **Utilidades** | `/ping` `/serverinfo` `/userinfo` `/avatar` `/poll` `/embed` `/anuncio` |
| 📋 **Logs** | `/config_logs` |
| ❓ **Ayuda** | `/ayuda` |

En los mensajes de bienvenida puedes usar variables: `{user}`, `{username}`, `{server}`, `{count}`.

---

## 📁 Estructura del proyecto

```
discord-bot/
├── bot.py                # arranque y carga de módulos
├── config.py             # ajustes por servidor (config.json)
├── templates.py          # plantillas de /setup (edítalas a tu gusto)
├── cogs/                 # cada funcionalidad en su módulo
│   ├── setup.py
│   ├── welcome.py
│   ├── reactionroles.py
│   ├── tickets.py
│   ├── moderation.py
│   ├── utility.py
│   └── logs.py
├── requirements.txt
├── .env.example          # plantilla de variables (token)
├── install.sh            # instalador automático para Linux
├── discord-bot.service   # servicio systemd
├── README.md
└── DESPLIEGUE_LINUX.md   # guía paso a paso
```

---

## 🚀 Puesta en marcha (resumen)

1. **Crea la aplicación/bot** en https://discord.com/developers/applications
   y copia el **TOKEN**.
2. En **Bot → Privileged Gateway Intents**, activa **Server Members Intent**
   (necesario para bienvenidas y auto-rol). Activa **Message Content Intent** solo
   si quieres logs con el texto de los mensajes.
3. En **OAuth2 → URL Generator**: scopes `bot` + `applications.commands`,
   permisos **Administrator** (recomendado). Abre la URL y añade el bot a tu servidor.
4. Despliega en Linux: ver **DESPLIEGUE_LINUX.md** (o ejecuta `sudo bash install.sh`).
5. En Discord, usa `/setup`, `/ayuda`, etc.

> El rol del bot debe estar **por encima** de los roles que gestiona (arrástralo arriba
> en Ajustes del servidor → Roles).

---

## 🛠️ Personalizar

- **Plantillas**: edita `templates.py` (nombres, emojis, colores, roles y canales).
- **Mensajes/colores** de cada función: dentro del cog correspondiente en `cogs/`.
- Tras cualquier cambio: `sudo systemctl restart discord-bot`.
