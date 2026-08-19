"""Sistema de tickets de soporte con botones persistentes."""

import asyncio

import discord
from discord import app_commands
from discord.ext import commands

import config


class TicketCloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Cerrar ticket", style=discord.ButtonStyle.danger,
                       emoji="🔒", custom_id="ticket_close")
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not interaction.user.guild_permissions.manage_channels:
            await interaction.response.send_message(
                "Solo el staff puede cerrar el ticket.", ephemeral=True)
            return
        await interaction.response.send_message("🔒 Cerrando el ticket en 5 segundos…")
        await asyncio.sleep(5)
        try:
            await interaction.channel.delete(reason="Ticket cerrado")
        except discord.HTTPException:
            pass


class TicketPanelView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Abrir ticket", style=discord.ButtonStyle.primary,
                       emoji="🎫", custom_id="ticket_open")
    async def open(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        author = interaction.user

        # Evitar tickets duplicados del mismo usuario
        existing = discord.utils.get(guild.text_channels, name=f"ticket-{author.id}")
        if existing:
            await interaction.response.send_message(
                f"Ya tienes un ticket abierto: {existing.mention}", ephemeral=True)
            return

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            author: discord.PermissionOverwrite(view_channel=True, send_messages=True,
                                                read_message_history=True),
            guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        }
        # Rol de soporte configurado (opcional)
        support_role_id = config.get_value(guild.id, "ticket_role")
        if support_role_id:
            role = guild.get_role(int(support_role_id))
            if role:
                overwrites[role] = discord.PermissionOverwrite(
                    view_channel=True, send_messages=True, read_message_history=True)

        category = interaction.channel.category
        channel = await guild.create_text_channel(
            name=f"ticket-{author.id}", overwrites=overwrites, category=category,
            topic=f"Ticket de {author.display_name}", reason="Nuevo ticket",
        )

        embed = discord.Embed(
            title="🎫 Ticket abierto",
            description=f"Hola {author.mention}, cuéntanos en qué podemos ayudarte. "
                        "Un miembro del staff te atenderá pronto.",
            color=0x3498DB,
        )
        await channel.send(content=author.mention, embed=embed, view=TicketCloseView())
        await interaction.response.send_message(
            f"✅ Tu ticket se ha creado: {channel.mention}", ephemeral=True)


class TicketsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def cog_load(self):
        # Registra las vistas persistentes para que los botones funcionen tras reiniciar
        self.bot.add_view(TicketPanelView())
        self.bot.add_view(TicketCloseView())

    @app_commands.command(name="ticketpanel", description="Publica el panel para abrir tickets")
    @app_commands.describe(canal="Canal donde publicar el panel", titulo="Título", descripcion="Descripción")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def ticketpanel(self, interaction: discord.Interaction, canal: discord.TextChannel,
                          titulo: str = "🎫 Soporte",
                          descripcion: str = "¿Necesitas ayuda? Pulsa el botón para abrir un ticket privado."):
        embed = discord.Embed(title=titulo, description=descripcion, color=0x3498DB)
        await canal.send(embed=embed, view=TicketPanelView())
        await interaction.response.send_message(f"✅ Panel de tickets publicado en {canal.mention}.", ephemeral=True)

    @app_commands.command(name="config_tickets", description="Define el rol de soporte que verá los tickets")
    @app_commands.describe(rol="Rol del equipo de soporte")
    @app_commands.checks.has_permissions(administrator=True)
    async def config_tickets(self, interaction: discord.Interaction, rol: discord.Role):
        config.set_value(interaction.guild_id, "ticket_role", rol.id)
        await interaction.response.send_message(
            f"✅ Rol de soporte configurado: {rol.mention}.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(TicketsCog(bot))
