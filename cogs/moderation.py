"""Comandos de moderación."""

import datetime

import discord
from discord import app_commands
from discord.ext import commands


class ModerationCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="kick", description="Expulsa a un miembro")
    @app_commands.describe(miembro="Miembro a expulsar", razon="Motivo")
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(self, interaction: discord.Interaction, miembro: discord.Member, razon: str = "Sin motivo"):
        if miembro.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            await interaction.response.send_message("No puedes expulsar a alguien con rol igual o superior.", ephemeral=True)
            return
        await miembro.kick(reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(f"👢 **{miembro}** expulsado. Motivo: {razon}")

    @app_commands.command(name="ban", description="Banea a un miembro")
    @app_commands.describe(miembro="Miembro a banear", razon="Motivo")
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(self, interaction: discord.Interaction, miembro: discord.Member, razon: str = "Sin motivo"):
        if miembro.top_role >= interaction.user.top_role and interaction.user != interaction.guild.owner:
            await interaction.response.send_message("No puedes banear a alguien con rol igual o superior.", ephemeral=True)
            return
        await miembro.ban(reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(f"🔨 **{miembro}** baneado. Motivo: {razon}")

    @app_commands.command(name="timeout", description="Aísla a un miembro durante X minutos")
    @app_commands.describe(miembro="Miembro", minutos="Duración en minutos (0 para quitar)", razon="Motivo")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def timeout(self, interaction: discord.Interaction, miembro: discord.Member,
                      minutos: int, razon: str = "Sin motivo"):
        if minutos <= 0:
            await miembro.timeout(None, reason="Timeout retirado")
            await interaction.response.send_message(f"✅ Timeout retirado a **{miembro}**.")
            return
        until = datetime.timedelta(minutes=minutos)
        await miembro.timeout(until, reason=f"{interaction.user}: {razon}")
        await interaction.response.send_message(f"⏳ **{miembro}** aislado {minutos} min. Motivo: {razon}")

    @app_commands.command(name="clear", description="Borra los últimos N mensajes del canal")
    @app_commands.describe(cantidad="Número de mensajes a borrar (1-100)")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def clear(self, interaction: discord.Interaction, cantidad: app_commands.Range[int, 1, 100]):
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=cantidad)
        await interaction.followup.send(f"🧹 {len(deleted)} mensajes borrados.", ephemeral=True)

    @app_commands.command(name="lock", description="Bloquea el canal (nadie puede escribir)")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def lock(self, interaction: discord.Interaction):
        overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = False
        await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
        await interaction.response.send_message("🔒 Canal bloqueado.")

    @app_commands.command(name="unlock", description="Desbloquea el canal")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def unlock(self, interaction: discord.Interaction):
        overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = None
        await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
        await interaction.response.send_message("🔓 Canal desbloqueado.")

    @app_commands.command(name="slowmode", description="Activa el modo lento del canal")
    @app_commands.describe(segundos="Segundos entre mensajes (0 para desactivar, máx 21600)")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def slowmode(self, interaction: discord.Interaction, segundos: app_commands.Range[int, 0, 21600]):
        await interaction.channel.edit(slowmode_delay=segundos)
        if segundos == 0:
            await interaction.response.send_message("✅ Modo lento desactivado.")
        else:
            await interaction.response.send_message(f"🐌 Modo lento: {segundos}s entre mensajes.")

    async def cog_app_command_error(self, interaction: discord.Interaction, error):
        if isinstance(error, app_commands.MissingPermissions):
            msg = "No tienes permisos para usar este comando."
        elif isinstance(error, app_commands.errors.CommandInvokeError) and isinstance(error.original, discord.Forbidden):
            msg = "No tengo permisos suficientes para hacer eso (revisa mi rol)."
        else:
            msg = f"Error: {error}"
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)


async def setup(bot):
    await bot.add_cog(ModerationCog(bot))
