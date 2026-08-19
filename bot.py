"""
Bot de Discord multifunción.

Punto de entrada: configura intents, carga todos los módulos (cogs) de la
carpeta cogs/ y arranca el bot. La lógica de cada funcionalidad vive en su
propio archivo dentro de cogs/.

Variables de entorno:
  DISCORD_TOKEN            (obligatoria) token del bot.
  ENABLE_MESSAGE_CONTENT  (opcional, "true"/"false") activa el intent de
                          contenido de mensajes para logs más detallados.
                          Si lo pones a true, debes activarlo también en el
                          portal de desarrolladores de Discord.

Requiere discord.py 2.x.
"""

import os
import logging

import discord
from discord.ext import commands

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("bot")

# ---- Intents -------------------------------------------------------------- #
intents = discord.Intents.default()
# El intent de miembros (privilegiado) es NECESARIO para bienvenidas y auto-rol.
intents.members = True
# El intent de contenido (privilegiado) es opcional; mejora los logs.
intents.message_content = os.getenv("ENABLE_MESSAGE_CONTENT", "false").lower() == "true"


class TemplateBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents, help_command=None)

    async def setup_hook(self):
        # Carga todos los cogs de la carpeta cogs/
        cogs_dir = os.path.join(os.path.dirname(__file__), "cogs")
        for filename in sorted(os.listdir(cogs_dir)):
            if filename.endswith(".py") and not filename.startswith("_"):
                ext = f"cogs.{filename[:-3]}"
                try:
                    await self.load_extension(ext)
                    log.info("Cog cargado: %s", ext)
                except Exception as e:  # noqa: BLE001
                    log.exception("Error cargando %s: %s", ext, e)

        # Sincroniza los comandos slash con Discord
        synced = await self.tree.sync()
        log.info("Comandos slash sincronizados: %d", len(synced))

    async def on_ready(self):
        log.info("Conectado como %s (ID: %s)", self.user, self.user.id)
        log.info("En %d servidor(es)", len(self.guilds))
        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.watching, name="/setup | /ayuda"
            )
        )


bot = TemplateBot()


@bot.tree.command(name="ayuda", description="Muestra todos los comandos del bot")
async def ayuda(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🤖 Comandos del bot",
        description="Lista de funcionalidades disponibles.",
        color=0x5865F2,
    )
    embed.add_field(
        name="🏗️ Servidor",
        value="`/plantillas` `/preview` `/setup` `/wipe`",
        inline=False,
    )
    embed.add_field(
        name="👋 Bienvenidas",
        value="`/config_bienvenida` `/config_despedida` `/config_autorol`",
        inline=False,
    )
    embed.add_field(
        name="🎭 Roles por reacción",
        value="`/reactionrole` `/reactionrole_quitar`",
        inline=False,
    )
    embed.add_field(
        name="🎫 Tickets",
        value="`/ticketpanel` `/config_tickets`",
        inline=False,
    )
    embed.add_field(
        name="🛡️ Moderación",
        value="`/kick` `/ban` `/timeout` `/clear` `/lock` `/unlock` `/slowmode`",
        inline=False,
    )
    embed.add_field(
        name="📊 Utilidades",
        value="`/ping` `/serverinfo` `/userinfo` `/avatar` `/poll` `/embed` `/anuncio`",
        inline=False,
    )
    embed.add_field(
        name="📋 Logs",
        value="`/config_logs`",
        inline=False,
    )
    embed.add_field(
        name="🎵 Música",
        value="`/play` `/skip` `/pause` `/resume` `/stop` `/queue` `/nowplaying` `/volume` `/leave`",
        inline=False,
    )
    embed.add_field(
        name="🛠️ Creador de servidores",
        value="`/guardar_plantilla` `/plantillas_propias` `/desplegar` `/backup` `/restore` `/crear_canales` `/crear_roles` `/divisor` `/rol_masivo` `/auditoria` `/embellecer`",
        inline=False,
    )
    embed.add_field(
        name="🚪 Onboarding",
        value="`/verificacion`",
        inline=False,
    )
    embed.add_field(
        name="🎮 League of Legends",
        value="`/lol_link` `/lol_unlink` `/lol_list` `/lol_stats` `/lol_canal`",
        inline=False,
    )
    embed.add_field(
        name="✅ Onboarding",
        value="`/verificacion` `/verificacion_auto`",
        inline=False,
    )
    embed.set_footer(text="Casi todos requieren permisos de administrador/moderador.")
    await interaction.response.send_message(embed=embed, ephemeral=True)


if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise SystemExit(
            "Falta el token. Define la variable de entorno DISCORD_TOKEN.\n"
            'Linux/macOS:  export DISCORD_TOKEN="tu_token"\n'
            "Windows:      set DISCORD_TOKEN=tu_token"
        )
    bot.run(token)
