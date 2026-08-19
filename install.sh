#!/usr/bin/env bash
#
# Instalador del bot de Discord para Linux (Ubuntu/Debian).
# Ejecutar con sudo desde la carpeta del bot:  sudo bash install.sh
#
set -euo pipefail

INSTALL_DIR="/opt/discord-bot"
SERVICE_USER="discordbot"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "==> Instalando dependencias del sistema..."
if command -v apt >/dev/null 2>&1; then
    apt update
    apt install -y python3 python3-venv python3-pip
else
    echo "Este script asume apt (Ubuntu/Debian). Instala python3, python3-venv y python3-pip manualmente."
fi

echo "==> Creando usuario de sistema '$SERVICE_USER' (si no existe)..."
if ! id "$SERVICE_USER" >/dev/null 2>&1; then
    useradd --system --create-home --shell /usr/sbin/nologin "$SERVICE_USER"
fi

echo "==> Copiando archivos a $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"
# Copia todo menos el venv y el config local
rsync -a --exclude 'venv' --exclude '__pycache__' --exclude 'config.json' "$SRC_DIR"/ "$INSTALL_DIR"/
chown -R "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR"

echo "==> Creando entorno virtual e instalando paquetes..."
sudo -u "$SERVICE_USER" python3 -m venv "$INSTALL_DIR/venv"
sudo -u "$SERVICE_USER" "$INSTALL_DIR/venv/bin/pip" install --upgrade pip
sudo -u "$SERVICE_USER" "$INSTALL_DIR/venv/bin/pip" install -r "$INSTALL_DIR/requirements.txt"

echo "==> Preparando archivo .env..."
if [ ! -f "$INSTALL_DIR/.env" ]; then
    cp "$INSTALL_DIR/.env.example" "$INSTALL_DIR/.env"
    chown "$SERVICE_USER:$SERVICE_USER" "$INSTALL_DIR/.env"
    chmod 600 "$INSTALL_DIR/.env"
    echo "    -> Edita $INSTALL_DIR/.env y pon tu DISCORD_TOKEN."
fi

echo "==> Instalando servicio systemd..."
cp "$INSTALL_DIR/discord-bot.service" /etc/systemd/system/discord-bot.service
systemctl daemon-reload

echo ""
echo "============================================================"
echo " Instalacion casi lista. Solo faltan 2 pasos:"
echo ""
echo " 1) Edita el token:    sudo nano $INSTALL_DIR/.env"
echo " 2) Arranca el bot:    sudo systemctl enable --now discord-bot"
echo ""
echo " Ver logs en vivo:     sudo journalctl -u discord-bot -f"
echo "============================================================"
