"""Bienvenidas, despedidas y asignación automática de rol al entrar."""

import discord
from discord import app_commands
from discord.ext import commands

import config


def _format(text: str, member: discord.Member) -> str:
    return (text or "").replace("{user}", member.mention) \
        .replace("{username}", member.display_name) \
        .replace("{server}", member.guild.name) \
        .replace("{count}", str(member.guild.member_count))


class WelcomeCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        gid = member.guild.id

        # Auto-rol
        role_id = config.get_value(gid, "autorole")
        if role_id:
            role = member.guild.get_role(int(role_id))
            if role:
                try:
                    await member.add_roles(role, reason="Auto-rol")
                except discord.HTTPException:
                    pass

        # Mensaje de bienvenida
        ch_id = config.get_value(gid, "welcome_channel")
        if ch_id:
            channel = member.guild.get_channel(int(ch_id))
            if channel:
                msg = config.get_value(gid, "welcome_message",
                                       "¡Bienvenido/a {user} a **{server}**! Ya somos {count} 🎉")
                embed = discord.Embed(description=_format(msg, member), color=0x2ECC71)
                embed.set_thumbnail(url=member.display_avatar.url)
                embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
                try:
                    await channel.send(content=member.mention, embed=embed)
                except discord.HTTPException:
                    pass

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        ch_id = config.get_value(member.guild.id, "goodbye_channel")
        if ch_id:
            channel = member.guild.get_channel(int(ch_id))
            if channel:
                embed = discord.Embed(
                    description=f"👋 **{member.display_name}** ha dejado el servidor.",
                    color=0xE74C3C,
                )
                try:
                    await channel.send(embed=embed)
                except discord.HTTPException:
                    pass

    @app_commands.command(name="config_bienvenida", description="Configura el canal y mensaje de bienvenida")
    @app_commands.describe(
        canal="Canal donde se enviarán las bienvenidas",
        mensaje="Texto. Variables: {user} {username} {server} {count}",
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def config_bienvenida(self, interaction: discord.Interaction,
                                canal: discord.TextChannel, mensaje: str = None):
        config.set_value(interaction.guild_id, "welcome_channel", canal.id)
        if mensaje:
            config.set_value(interaction.guild_id, "welcome_message", mensaje)
        await interaction.response.send_message(
            f"✅ Bienvenidas configuradas en {canal.mention}.", ephemeral=True)

    @app_commands.command(name="config_despedida", description="Configura el canal de despedidas")
    @app_commands.describe(canal="Canal donde se enviarán las despedidas")
    @app_commands.checks.has_permissions(administrator=True)
    async def config_despedida(self, interaction: discord.Interaction, canal: discord.TextChannel):
        config.set_value(interaction.guild_id, "goodbye_channel", canal.id)
        await interaction.response.send_message(
            f"✅ Despedidas configuradas en {canal.mention}.", ephemeral=True)

    @app_commands.command(name="config_autorol", description="Rol que se da automáticamente al entrar")
    @app_commands.describe(rol="Rol a asignar (déjalo vacío para desactivar)")
    @app_commands.checks.has_permissions(administrator=True)
    async def config_autorol(self, interaction: discord.Interaction, rol: discord.Role = None):
        if rol is None:
            config.delete_value(interaction.guild_id, "autorole")
            await interaction.response.send_message("✅ Auto-rol desactivado.", ephemeral=True)
            return
        if rol >= interaction.guild.me.top_role:
            await interaction.response.send_message(
                "❌ Ese rol está por encima del mío. Sube mi rol o elige uno más bajo.", ephemeral=True)
            return
        config.set_value(interaction.guild_id, "autorole", rol.id)
        await interaction.response.send_message(
            f"✅ Auto-rol configurado: {rol.mention}.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(WelcomeCog(bot))
