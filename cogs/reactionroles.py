"""Roles por reacción: reacciona a un mensaje para obtener/quitar un rol."""

import discord
from discord import app_commands
from discord.ext import commands

import config


def _emoji_key(emoji: discord.PartialEmoji) -> str:
    """Clave estable para un emoji (unicode o custom)."""
    if emoji.id:
        return str(emoji.id)
    return emoji.name


class ReactionRolesCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def _store(self, gid):
        return config.get_value(gid, "reaction_roles", {})

    @app_commands.command(name="reactionrole", description="Crea un rol por reacción")
    @app_commands.describe(
        canal="Canal donde se publicará el panel",
        rol="Rol que se dará al reaccionar",
        emoji="Emoji con el que reaccionar",
        titulo="Título del panel",
        descripcion="Descripción del panel",
    )
    @app_commands.checks.has_permissions(manage_roles=True)
    async def reactionrole(self, interaction: discord.Interaction,
                           canal: discord.TextChannel, rol: discord.Role,
                           emoji: str, titulo: str = "Roles", descripcion: str = "Reacciona para obtener tu rol."):
        if rol >= interaction.guild.me.top_role:
            await interaction.response.send_message(
                "❌ Ese rol está por encima del mío; no podré asignarlo.", ephemeral=True)
            return

        embed = discord.Embed(title=titulo, description=f"{descripcion}\n\n{emoji} → {rol.mention}",
                              color=0x9B59B6)
        msg = await canal.send(embed=embed)
        try:
            await msg.add_reaction(emoji)
        except discord.HTTPException:
            await interaction.response.send_message(
                "❌ No pude usar ese emoji. Usa un emoji válido del servidor o unicode.", ephemeral=True)
            await msg.delete()
            return

        # Guardar mapping: reaction_roles[message_id][emoji_key] = role_id
        store = self._store(interaction.guild_id)
        partial = discord.PartialEmoji.from_str(emoji)
        store.setdefault(str(msg.id), {})[_emoji_key(partial)] = rol.id
        config.set_value(interaction.guild_id, "reaction_roles", store)

        await interaction.response.send_message(
            f"✅ Panel creado en {canal.mention}. Para añadir más roles al mismo "
            f"panel, vuelve a usar el comando (creará otro panel).", ephemeral=True)

    @app_commands.command(name="reactionrole_quitar", description="Elimina un panel de roles por reacción")
    @app_commands.describe(mensaje_id="ID del mensaje del panel a eliminar del registro")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def reactionrole_quitar(self, interaction: discord.Interaction, mensaje_id: str):
        store = self._store(interaction.guild_id)
        if mensaje_id in store:
            del store[mensaje_id]
            config.set_value(interaction.guild_id, "reaction_roles", store)
            await interaction.response.send_message("✅ Panel eliminado del registro.", ephemeral=True)
        else:
            await interaction.response.send_message("No encontré ese panel.", ephemeral=True)

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload: discord.RawReactionActionEvent):
        await self._handle(payload, add=True)

    @commands.Cog.listener()
    async def on_raw_reaction_remove(self, payload: discord.RawReactionActionEvent):
        await self._handle(payload, add=False)

    async def _handle(self, payload, add: bool):
        if payload.guild_id is None or payload.user_id == self.bot.user.id:
            return
        store = self._store(payload.guild_id)
        mapping = store.get(str(payload.message_id))
        if not mapping:
            return
        role_id = mapping.get(_emoji_key(payload.emoji))
        if not role_id:
            return
        guild = self.bot.get_guild(payload.guild_id)
        if guild is None:
            return
        role = guild.get_role(int(role_id))
        if role is None:
            return
        member = guild.get_member(payload.user_id)
        if member is None:
            try:
                member = await guild.fetch_member(payload.user_id)
            except discord.HTTPException:
                return
        try:
            if add:
                await member.add_roles(role, reason="Rol por reacción")
            else:
                await member.remove_roles(role, reason="Rol por reacción")
        except discord.HTTPException:
            pass


async def setup(bot):
    await bot.add_cog(ReactionRolesCog(bot))
