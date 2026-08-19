# 🐧 Desplegar en Linux (paso a paso)

Dos opciones: **automática** (script) o **manual**. Ambas dejan el bot corriendo 24/7
con systemd, arrancando solo al encender el servidor y reiniciándose si se cae.
Probado en Ubuntu/Debian.

---

## ✅ Antes de empezar

Necesitas el **TOKEN** del bot y haber activado el **Server Members Intent** en
https://discord.com/developers/applications → tu app → Bot → Privileged Gateway Intents.

---

## Opción A — Instalador automático (recomendada)

1. Sube la carpeta `discord-bot` al servidor:
   ```bash
   scp -r discord-bot usuario@TU_IP:/tmp/discord-bot
   ```
2. Entra por SSH y ejecuta el instalador:
   ```bash
   cd /tmp/discord-bot
   sudo bash install.sh
   ```
3. Pon tu token y arranca:
   ```bash
   sudo nano /opt/discord-bot/.env          # escribe tu DISCORD_TOKEN
   sudo systemctl enable --now discord-bot
   ```
4. Comprueba que funciona:
   ```bash
   sudo journalctl -u discord-bot -f        # deberías ver "Conectado como ..."
   ```

¡Listo! Salta a la sección "Comandos del día a día".

---

## Opción B — Manual

```bash
# 1. Dependencias
sudo apt update && sudo apt install -y python3 python3-venv python3-pip

# 2. Usuario dedicado y carpeta
sudo useradd --system --create-home --shell /usr/sbin/nologin discordbot
sudo mkdir -p /opt/discord-bot
sudo cp -r /tmp/discord-bot/* /opt/discord-bot/
sudo chown -R discordbot:discordbot /opt/discord-bot

# 3. Entorno virtual + dependencias
cd /opt/discord-bot
sudo -u discordbot python3 -m venv venv
sudo -u discordbot venv/bin/pip install -r requirements.txt

# 4. Token (protegido)
sudo cp .env.example .env
sudo nano .env                               # escribe tu DISCORD_TOKEN
sudo chown discordbot:discordbot .env
sudo chmod 600 .env

# 5. Servicio systemd
sudo cp discord-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now discord-bot
```

---

## 🔧 Comandos del día a día

```bash
sudo systemctl status discord-bot      # estado
sudo systemctl restart discord-bot     # reiniciar (tras editar templates.py)
sudo systemctl stop discord-bot        # parar
sudo journalctl -u discord-bot -f      # logs en vivo
sudo journalctl -u discord-bot -n 50   # últimas 50 líneas
```

## 🔄 Actualizar el bot

Copia los archivos nuevos a `/opt/discord-bot` (sin pisar `.env` ni `config.json`) y:
```bash
sudo systemctl restart discord-bot
```

---

## ❓ Problemas comunes

- **`PrivilegedIntentsRequired` al arrancar** → activa el *Server Members Intent*
  (y *Message Content* si pusiste `ENABLE_MESSAGE_CONTENT=true`) en el portal de Discord.
- **El bot no asigna roles** → su rol debe estar **por encima** de esos roles, y necesita
  permiso de *Gestionar roles* (o Administrador).
- **Los comandos slash no aparecen** → espera 1-2 min tras el primer arranque y recarga
  Discord; deben sincronizarse automáticamente.
- **No tengo servidor propio** → sirve cualquier VPS barato, o plataformas como Railway/Fly.io.
  La idea es la misma: instalar `requirements.txt` y ejecutar `bot.py` con el token en el entorno.
