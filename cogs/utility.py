"""Utilidades varias: info, encuestas, embeds, anuncios."""

import discord
from discord import app_commands
from discord.ext import commands

NUMBER_EMOJIS = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣", "9️⃣", "🔟"]


class UtilityCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ping", description="Muestra la latencia del bot")
    async def ping(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            f"🏓 Pong! Latencia: **{round(self.bot.latency * 1000)} ms**", ephemeral=True)

    @app_commands.command(name="serverinfo", description="Información del servidor")
    async def serverinfo(self, interaction: discord.Interaction):
        g = interaction.guild
        embed = discord.Embed(title=g.name, color=0x5865F2)
        if g.icon:
            embed.set_thumbnail(url=g.icon.url)
        embed.add_field(name="👑 Dueño", value=g.owner.mention if g.owner else "?", inline=True)
        embed.add_field(name="👥 Miembros", value=str(g.member_count), inline=True)
        embed.add_field(name="📅 Creado", value=discord.utils.format_dt(g.created_at, "D"), inline=True)
        embed.add_field(name="💬 Canales texto", value=str(len(g.text_channels)), inline=True)
        embed.add_field(name="🔊 Canales voz", value=str(len(g.voice_channels)), inline=True)
        embed.add_field(name="🎭 Roles", value=str(len(g.roles)), inline=True)
        embed.add_field(name="😀 Emojis", value=str(len(g.emojis)), inline=True)
        embed.add_field(name="🚀 Boosts", value=str(g.premium_subscription_count), inline=True)
        embed.set_footer(text=f"ID: {g.id}")
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="Información de un usuario")
    @app_commands.describe(miembro="Usuario (vacío = tú)")
    async def userinfo(self, interaction: discord.Interaction, miembro: discord.Member = None):
        m = miembro or interaction.user
        embed = discord.Embed(title=str(m), color=m.color)
        embed.set_thumbnail(url=m.display_avatar.url)
        embed.add_field(name="🆔 ID", value=str(m.id), inline=True)
        embed.add_field(name="📅 Cuenta creada", value=discord.utils.format_dt(m.created_at, "D"), inline=True)
        if m.joined_at:
            embed.add_field(name="📥 Se unió", value=discord.utils.format_dt(m.joined_at, "D"), inline=True)
        roles = [r.mention for r in m.roles if not r.is_default()]
        embed.add_field(name=f"🎭 Roles ({len(roles)})",
                        value=" ".join(roles) if roles else "Ninguno", inline=False)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="avatar", description="Muestra el avatar de un usuario")
    @app_commands.describe(miembro="Usuario (vacío = tú)")
    async def avatar(self, interaction: discord.Interaction, miembro: discord.Member = None):
        m = miembro or interaction.user
        embed = discord.Embed(title=f"Avatar de {m.display_name}", color=0x5865F2)
        embed.set_image(url=m.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="poll", description="Crea una encuesta con hasta 10 opciones")
    @app_commands.describe(pregunta="La pregunta", opciones="Opciones separadas por ; (punto y coma)")
    async def poll(self, interaction: discord.Interaction, pregunta: str, opciones: str):
        items = [o.strip() for o in opciones.split(";") if o.strip()]
        if len(items) < 2:
            await interaction.response.send_message("Pon al menos 2 opciones separadas por `;`.", ephemeral=True)
            return
        if len(items) > 10:
            await interaction.response.send_message("Máximo 10 opciones.", ephemeral=True)
            return
        desc = "\n".join(f"{NUMBER_EMOJIS[i]} {opt}" for i, opt in enumerate(items))
        embed = discord.Embed(title=f"📊 {pregunta}", description=desc, color=0xF1C40F)
        embed.set_footer(text=f"Encuesta de {interaction.user.display_name}")
        await interaction.response.send_message(embed=embed)
        msg = await interaction.original_response()
        for i in range(len(items)):
            await msg.add_reaction(NUMBER_EMOJIS[i])

    @app_commands.command(name="embed", description="Publica un mensaje embed personalizado")
    @app_commands.describe(titulo="Título", descripcion="Texto", color="Color hex, ej: #5865F2",
                           canal="Canal destino (vacío = aquí)")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def embed(self, interaction: discord.Interaction, titulo: str, descripcion: str,
                    color: str = "#5865F2", canal: discord.TextChannel = None):
        try:
            col = discord.Colour(int(color.lstrip("#"), 16))
        except ValueError:
            col = discord.Colour(0x5865F2)
        target = canal or interaction.channel
        await target.send(embed=discord.Embed(title=titulo, description=descripcion, color=col))
        await interaction.response.send_message(f"✅ Embed publicado en {target.mention}.", ephemeral=True)

    @app_commands.command(name="anuncio", description="Publica un anuncio destacado")
    @app_commands.describe(canal="Canal", titulo="Título", mensaje="Contenido", mencionar="¿Mencionar @everyone?")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def anuncio(self, interaction: discord.Interaction, canal: discord.TextChannel,
                      titulo: str, mensaje: str, mencionar: bool = False):
        embed = discord.Embed(title=f"📢 {titulo}", description=mensaje, color=0xE67E22)
        embed.set_footer(text=f"Anuncio de {interaction.user.display_name}")
        content = "@everyone" if mencionar else None
        await canal.send(content=content, embed=embed,
                         allowed_mentions=discord.AllowedMentions(everyone=mencionar))
        await interaction.response.send_message(f"✅ Anuncio publicado en {canal.mention}.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(UtilityCog(bot))
