"""Onboarding: verificacion con boton."""
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
import config


class VerifyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verificarme", style=discord.ButtonStyle.success, emoji="✅", custom_id="verify_button")
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        role_id = config.get_value(interaction.guild.id, "verify_role")
        if not role_id:
            await interaction.response.send_message("Verificacion no configurada.", ephemeral=True)
            return
        role = interaction.guild.get_role(int(role_id))
        if not role:
            await interaction.response.send_message("El rol ya no existe.", ephemeral=True)
            return
        if role in interaction.user.roles:
            await interaction.response.send_message("Ya estas verificado. ✅", ephemeral=True)
            return
        try:
            await interaction.user.add_roles(role, reason="Verificacion")
            await interaction.response.send_message("✅ Verificado! Ya tienes acceso.", ephemeral=True)
        except discord.HTTPException:
            await interaction.response.send_message("No pude darte el rol (permisos).", ephemeral=True)


class OnboardingCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        self.bot.add_view(VerifyView())

    @app_commands.command(name="verificacion", description="Publica un panel de verificacion (canal ya existente)")
    @app_commands.describe(canal="Canal", rol="Rol al verificarse", titulo="Titulo", descripcion="Texto")
    @app_commands.checks.has_permissions(administrator=True)
    async def verificacion(self, interaction: discord.Interaction, canal: discord.TextChannel,
                           rol: discord.Role, titulo: str = "✅ Verificacion",
                           descripcion: str = "Pulsa el boton para verificarte y acceder al servidor."):
        if rol >= interaction.guild.me.top_role:
            await interaction.response.send_message("Ese rol esta por encima del mio.", ephemeral=True)
            return
        config.set_value(interaction.guild_id, "verify_role", rol.id)
        await canal.send(embed=discord.Embed(title=titulo, description=descripcion, color=0x2ECC71), view=VerifyView())
        await interaction.response.send_message(f"✅ Panel publicado en {canal.mention}.", ephemeral=True)

    @app_commands.command(name="verificacion_auto", description="Crea el canal de verificacion y configura TODO automaticamente")
    @app_commands.describe(rol="Rol al verificarse (vacio = crea 'Verificado')", incluir_actuales="Dar el rol a los miembros actuales")
    @app_commands.checks.has_permissions(administrator=True)
    async def verificacion_auto(self, interaction: discord.Interaction, rol: discord.Role = None, incluir_actuales: bool = True):
        await interaction.response.defer(ephemeral=True, thinking=True)
        guild = interaction.guild
        if rol is None:
            rol = await guild.create_role(name="✅ Verificado", reason="Verificacion auto")
        if rol >= guild.me.top_role:
            await interaction.followup.send("El rol esta por encima del mio; sube mi rol.", ephemeral=True)
            return
        try:
            ep = guild.default_role.permissions
            ep.view_channel = False
            await guild.default_role.edit(permissions=ep, reason="Gating")
            rp = rol.permissions
            rp.view_channel = True
            await rol.edit(permissions=rp, reason="Gating")
        except discord.Forbidden:
            await interaction.followup.send("No pude editar permisos (necesito Admin y mi rol arriba).", ephemeral=True)
            return
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=False, read_message_history=True),
            rol: discord.PermissionOverwrite(view_channel=False),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        }
        canal = await guild.create_text_channel("✅・verificación", overwrites=overwrites, reason="Verificacion auto")
        config.set_value(guild.id, "verify_role", rol.id)
        await canal.send(embed=discord.Embed(title="✅ Verificacion",
            description="Bienvenido/a! Pulsa el boton para verificarte y acceder al servidor.", color=0x2ECC71),
            view=VerifyView())
        dados = 0
        if incluir_actuales:
            for m in guild.members:
                if not m.bot and rol not in m.roles:
                    try:
                        await m.add_roles(rol, reason="Verificacion existente")
                        dados += 1
                        await asyncio.sleep(0.2)
                    except discord.HTTPException:
                        pass
        await interaction.followup.send(
            f"✅ Verificacion lista! Canal: {canal.mention} - Rol: {rol.mention}. Verificados existentes: {dados}.",
            ephemeral=True)

    async def cog_app_command_error(self, interaction: discord.Interaction, error):
        msg = "Necesitas ser admin." if isinstance(error, app_commands.MissingPermissions) else f"Error: {error}"
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)


async def setup(bot):
    await bot.add_cog(OnboardingCog(bot))
