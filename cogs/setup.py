"""Creación de servidores a partir de plantillas."""

import asyncio

import discord
from discord import app_commands
from discord.ext import commands

from templates import TEMPLATES


def build_permissions(role_type: str) -> discord.Permissions:
    if role_type == "admin":
        return discord.Permissions(administrator=True)
    if role_type == "mod":
        return discord.Permissions(
            manage_messages=True, kick_members=True, ban_members=True,
            mute_members=True, move_members=True, manage_nicknames=True,
            read_message_history=True,
        )
    return discord.Permissions.none()


def stylize_text_channel(name: str) -> str:
    """Primera letra en mayuscula sans-serif Unicode (idempotente)."""
    if any(0x1D5A0 <= ord(c) <= 0x1D5B9 for c in name):
        return name
    chars = list(name)
    for i, c in enumerate(chars):
        if c.isascii() and c.isalpha():
            chars[i] = chr(0x1D5A0 + (ord(c.upper()) - ord("A")))
            break
    return "".join(chars)


PLANTILLA_CHOICES = [
    app_commands.Choice(name=data["label"], value=key)
    for key, data in TEMPLATES.items()
]


class SetupCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="plantillas", description="Muestra las plantillas disponibles")
    async def plantillas(self, interaction: discord.Interaction):
        embed = discord.Embed(
            title="📋 Plantillas disponibles",
            description="Usa `/preview` para ver el detalle o `/setup` para crearla.",
            color=0x5865F2,
        )
        for key, data in TEMPLATES.items():
            n_roles = len(data["roles"])
            n_cats = len(data["categories"])
            n_chs = sum(len(c["channels"]) for c in data["categories"])
            embed.add_field(
                name=data["label"],
                value=f"`{key}` · {n_roles} roles · {n_cats} categorías · {n_chs} canales",
                inline=False,
            )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="preview", description="Muestra lo que se creará sin tocar el servidor")
    @app_commands.describe(plantilla="La plantilla que quieres previsualizar")
    @app_commands.choices(plantilla=PLANTILLA_CHOICES)
    async def preview(self, interaction: discord.Interaction, plantilla: app_commands.Choice[str]):
        data = TEMPLATES[plantilla.value]
        embed = discord.Embed(title=f"Vista previa · {data['label']}", color=0x5865F2)
        embed.add_field(name="Roles", value="\n".join(f"• {r['name']}" for r in data["roles"]), inline=False)
        for cat in data["categories"]:
            lock = " 🔒" if cat.get("staff_only") else ""
            chans = "\n".join(
                f"{'🔊' if ch['type'] == 'voice' else '＃'} {ch['name']}" for ch in cat["channels"]
            )
            embed.add_field(name=f"{cat['name']}{lock}", value=chans or "—", inline=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="setup", description="Crea la estructura completa del servidor")
    @app_commands.describe(plantilla="La plantilla que quieres aplicar")
    @app_commands.choices(plantilla=PLANTILLA_CHOICES)
    @app_commands.checks.has_permissions(administrator=True)
    async def setup(self, interaction: discord.Interaction, plantilla: app_commands.Choice[str]):
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message("Esto solo funciona dentro de un servidor.", ephemeral=True)
            return

        await interaction.response.defer(ephemeral=True, thinking=True)
        data = TEMPLATES[plantilla.value]
        created_roles, staff_roles = {}, []

        for r in data["roles"]:
            try:
                role = await guild.create_role(
                    name=r["name"],
                    colour=discord.Colour(r["color"]) if r.get("color") else discord.Colour.default(),
                    hoist=r.get("hoist", False),
                    permissions=build_permissions(r["type"]),
                    reason="Setup automático del bot",
                )
            except discord.Forbidden:
                await interaction.followup.send(
                    "❌ No tengo permisos. Dame el rol de **Administrador** y coloca mi rol "
                    "**por encima** de los demás en la lista de roles.",
                    ephemeral=True,
                )
                return
            created_roles[r["name"]] = role
            if r["type"] in ("admin", "mod"):
                staff_roles.append(role)

        for cat in data["categories"]:
            overwrites = {}
            if cat.get("staff_only"):
                overwrites = {guild.default_role: discord.PermissionOverwrite(view_channel=False)}
                for sr in staff_roles:
                    overwrites[sr] = discord.PermissionOverwrite(view_channel=True)
            category = await guild.create_category(cat["name"], overwrites=overwrites, reason="Setup del bot")
            for ch in cat["channels"]:
                if ch["type"] == "voice":
                    await guild.create_voice_channel(ch["name"], category=category)
                else:
                    await guild.create_text_channel(stylize_text_channel(ch["name"]), category=category)
                await asyncio.sleep(0.3)

        n_chs = sum(len(c["channels"]) for c in data["categories"])
        await interaction.followup.send(
            f"✅ **{data['label']}** creada: {len(created_roles)} roles, "
            f"{len(data['categories'])} categorías y {n_chs} canales.",
            ephemeral=True,
        )

    @setup.error
    async def setup_error(self, interaction: discord.Interaction, error):
        msg = ("Necesitas ser **Administrador** para usar este comando."
               if isinstance(error, app_commands.MissingPermissions)
               else f"Ocurrió un error: {error}")
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)

    @app_commands.command(name="wipe", description="Borra canales y roles personalizados (¡cuidado!)")
    @app_commands.describe(confirmar="Marca True para confirmar. No se puede deshacer.")
    @app_commands.checks.has_permissions(administrator=True)
    async def wipe(self, interaction: discord.Interaction, confirmar: bool = False):
        if not confirmar:
            await interaction.response.send_message(
                "⚠️ Esto eliminará todos los canales y roles personalizados. "
                "Ejecuta `/wipe confirmar:True` para confirmar.",
                ephemeral=True,
            )
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        guild = interaction.guild
        for channel in list(guild.channels):
            try:
                await channel.delete(reason="Wipe por administrador")
                await asyncio.sleep(0.3)
            except discord.HTTPException:
                pass
        me = guild.me
        for role in list(guild.roles):
            if role.is_default() or role.managed or role >= me.top_role:
                continue
            try:
                await role.delete(reason="Wipe por administrador")
                await asyncio.sleep(0.3)
            except discord.HTTPException:
                pass
        await interaction.followup.send("🧹 Servidor limpiado.", ephemeral=True)


    @app_commands.command(name="embellecer", description="Pone mayuscula inicial bonita a los canales de texto")
    @app_commands.checks.has_permissions(administrator=True)
    async def embellecer(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        cambiados = 0
        for ch in interaction.guild.text_channels:
            nuevo = stylize_text_channel(ch.name)
            if nuevo != ch.name:
                try:
                    await ch.edit(name=nuevo, reason="Formato")
                    cambiados += 1
                    await asyncio.sleep(0.5)
                except discord.HTTPException:
                    pass
        await interaction.followup.send(f"✨ Listo: {cambiados} canal(es) actualizados.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(SetupCog(bot))
