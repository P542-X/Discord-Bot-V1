"""Registro de eventos del servidor en un canal de logs."""

import discord
from discord import app_commands
from discord.ext import commands

import config


class LogsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def _channel(self, guild):
        ch_id = config.get_value(guild.id, "log_channel")
        return guild.get_channel(int(ch_id)) if ch_id else None

    @app_commands.command(name="config_logs", description="Configura el canal de logs")
    @app_commands.describe(canal="Canal donde se registrarán los eventos (vacío = desactivar)")
    @app_commands.checks.has_permissions(administrator=True)
    async def config_logs(self, interaction: discord.Interaction, canal: discord.TextChannel = None):
        if canal is None:
            config.delete_value(interaction.guild_id, "log_channel")
            await interaction.response.send_message("✅ Logs desactivados.", ephemeral=True)
            return
        config.set_value(interaction.guild_id, "log_channel", canal.id)
        await interaction.response.send_message(f"✅ Logs configurados en {canal.mention}.", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        ch = self._channel(member.guild)
        if ch:
            e = discord.Embed(description=f"📥 {member.mention} se unió al servidor.", color=0x2ECC71)
            e.set_author(name=str(member), icon_url=member.display_avatar.url)
            await ch.send(embed=e)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        ch = self._channel(member.guild)
        if ch:
            e = discord.Embed(description=f"📤 **{member}** salió del servidor.", color=0xE74C3C)
            await ch.send(embed=e)

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.guild is None or message.author.bot:
            return
        ch = self._channel(message.guild)
        if ch:
            content = message.content or "*(contenido no disponible — activa ENABLE_MESSAGE_CONTENT)*"
            e = discord.Embed(
                description=f"🗑️ Mensaje de {message.author.mention} borrado en {message.channel.mention}:\n{content[:1500]}",
                color=0xE67E22,
            )
            await ch.send(embed=e)

    @commands.Cog.listener()
    async def on_message_edit(self, before, after):
        if before.guild is None or before.author.bot or before.content == after.content:
            return
        ch = self._channel(before.guild)
        if ch:
            e = discord.Embed(
                description=f"✏️ Mensaje de {before.author.mention} editado en {before.channel.mention}",
                color=0xF1C40F,
            )
            if before.content:
                e.add_field(name="Antes", value=before.content[:1000], inline=False)
            if after.content:
                e.add_field(name="Después", value=after.content[:1000], inline=False)
            await ch.send(embed=e)


async def setup(bot):
    await bot.add_cog(LogsCog(bot))
