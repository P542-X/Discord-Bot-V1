"""Herramientas para creadores de servidores."""
import io
import json
import asyncio
import discord
from discord import app_commands
from discord.ext import commands
import config


def snapshot(guild):
    data = {"roles": [], "categories": []}
    for role in reversed(guild.roles):
        if role.is_default() or role.managed:
            continue
        data["roles"].append({
            "name": role.name, "color": role.color.value,
            "hoist": role.hoist, "permissions": role.permissions.value,
        })
    for category in guild.categories:
        cat = {"name": category.name, "channels": []}
        for ch in category.channels:
            cat["channels"].append({
                "name": ch.name,
                "type": "voice" if isinstance(ch, discord.VoiceChannel) else "text",
            })
        data["categories"].append(cat)
    return data


async def deploy(guild, data):
    created = {"roles": 0, "categories": 0, "channels": 0}
    for r in data.get("roles", []):
        try:
            await guild.create_role(
                name=r["name"], colour=discord.Colour(r.get("color", 0)),
                hoist=r.get("hoist", False),
                permissions=discord.Permissions(r.get("permissions", 0)),
                reason="Despliegue")
            created["roles"] += 1
            await asyncio.sleep(0.2)
        except discord.HTTPException:
            pass
    for cat in data.get("categories", []):
        try:
            category = await guild.create_category(cat["name"], reason="Despliegue")
            created["categories"] += 1
        except discord.HTTPException:
            continue
        for ch in cat.get("channels", []):
            try:
                if ch["type"] == "voice":
                    await guild.create_voice_channel(ch["name"], category=category)
                else:
                    await guild.create_text_channel(ch["name"], category=category)
                created["channels"] += 1
                await asyncio.sleep(0.2)
            except discord.HTTPException:
                pass
    return created


class ServerToolsCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="guardar_plantilla", description="Guarda este servidor como plantilla reutilizable")
    @app_commands.describe(nombre="Nombre para tu plantilla")
    @app_commands.checks.has_permissions(administrator=True)
    async def guardar_plantilla(self, interaction: discord.Interaction, nombre: str):
        data = snapshot(interaction.guild)
        templates = config.get_value("global", "custom_templates", {})
        templates[nombre.lower()] = {"label": nombre, **data}
        config.set_value("global", "custom_templates", templates)
        n_ch = sum(len(c["channels"]) for c in data["categories"])
        await interaction.response.send_message(
            f"💾 Plantilla **{nombre}** guardada: {len(data['roles'])} roles, "
            f"{len(data['categories'])} categorias y {n_ch} canales.", ephemeral=True)

    @app_commands.command(name="plantillas_propias", description="Lista tus plantillas guardadas")
    async def plantillas_propias(self, interaction: discord.Interaction):
        templates = config.get_value("global", "custom_templates", {})
        if not templates:
            await interaction.response.send_message(
                "No tienes plantillas. Crea una con /guardar_plantilla.", ephemeral=True)
            return
        lines = []
        for key, t in templates.items():
            n_ch = sum(len(c["channels"]) for c in t.get("categories", []))
            lines.append(f"- **{t.get('label', key)}** (`{key}`) - {len(t.get('roles', []))} roles, {n_ch} canales")
        await interaction.response.send_message(
            embed=discord.Embed(title="💾 Tus plantillas", description="\n".join(lines), color=0x5865F2),
            ephemeral=True)

    @app_commands.command(name="desplegar", description="Despliega una plantilla guardada en este servidor")
    @app_commands.describe(nombre="Clave de la plantilla (ver /plantillas_propias)")
    @app_commands.checks.has_permissions(administrator=True)
    async def desplegar(self, interaction: discord.Interaction, nombre: str):
        templates = config.get_value("global", "custom_templates", {})
        t = templates.get(nombre.lower())
        if not t:
            await interaction.response.send_message("No encontre esa plantilla.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        created = await deploy(interaction.guild, t)
        await interaction.followup.send(
            f"🚀 Desplegado: {created['roles']} roles, {created['categories']} categorias y {created['channels']} canales.",
            ephemeral=True)

    @app_commands.command(name="backup", description="Exporta la estructura del servidor a un .json")
    @app_commands.checks.has_permissions(administrator=True)
    async def backup(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True, thinking=True)
        data = snapshot(interaction.guild)
        payload = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        file = discord.File(io.BytesIO(payload), filename=f"backup-{interaction.guild.id}.json")
        await interaction.followup.send("📦 Backup de la estructura:", file=file, ephemeral=True)

    @app_commands.command(name="restore", description="Restaura la estructura desde un backup")
    @app_commands.describe(archivo="El archivo .json de /backup")
    @app_commands.checks.has_permissions(administrator=True)
    async def restore(self, interaction: discord.Interaction, archivo: discord.Attachment):
        await interaction.response.defer(ephemeral=True, thinking=True)
        try:
            raw = await archivo.read()
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            await interaction.followup.send("No pude leer el archivo (.json invalido).", ephemeral=True)
            return
        created = await deploy(interaction.guild, data)
        await interaction.followup.send(
            f"♻️ Restaurado: {created['roles']} roles, {created['categories']} categorias y {created['channels']} canales.",
            ephemeral=True)

    @app_commands.command(name="crear_canales", description="Crea varios canales de una lista")
    @app_commands.describe(lista="Coma. Para voz usa 'voz:Nombre'. Ej: general, voz:Sala 1", categoria="Categoria nueva opcional")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def crear_canales(self, interaction: discord.Interaction, lista: str, categoria: str = None):
        await interaction.response.defer(ephemeral=True, thinking=True)
        cat = await interaction.guild.create_category(categoria) if categoria else None
        items = [x.strip() for x in lista.replace("\n", ",").split(",") if x.strip()]
        n = 0
        for item in items:
            try:
                if item.lower().startswith("voz:"):
                    await interaction.guild.create_voice_channel(item[4:].strip(), category=cat)
                else:
                    await interaction.guild.create_text_channel(item, category=cat)
                n += 1
                await asyncio.sleep(0.3)
            except discord.HTTPException:
                pass
        await interaction.followup.send(f"✅ {n} canales creados.", ephemeral=True)

    @app_commands.command(name="crear_roles", description="Crea varios roles de una lista")
    @app_commands.describe(lista="Nombres separados por coma")
    @app_commands.checks.has_permissions(manage_roles=True)
    async def crear_roles(self, interaction: discord.Interaction, lista: str):
        await interaction.response.defer(ephemeral=True, thinking=True)
        items = [x.strip() for x in lista.replace("\n", ",").split(",") if x.strip()]
        n = 0
        for name in items:
            try:
                await interaction.guild.create_role(name=name, reason="Masivo")
                n += 1
                await asyncio.sleep(0.3)
            except discord.HTTPException:
                pass
        await interaction.followup.send(f"✅ {n} roles creados.", ephemeral=True)

    @app_commands.command(name="divisor", description="Crea una categoria divisoria decorativa")
    @app_commands.describe(texto="Texto del divisor")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def divisor(self, interaction: discord.Interaction, texto: str):
        nombre = f"▬▬▬ {texto.upper()} ▬▬▬"
        await interaction.guild.create_category(nombre)
        await interaction.response.send_message(f"➗ Divisor creado: **{nombre}**", ephemeral=True)

    @app_commands.command(name="rol_masivo", description="Da o quita un rol a TODOS los miembros")
    @app_commands.describe(rol="El rol", accion="Que hacer")
    @app_commands.choices(accion=[
        app_commands.Choice(name="Dar a todos", value="dar"),
        app_commands.Choice(name="Quitar a todos", value="quitar"),
    ])
    @app_commands.checks.has_permissions(administrator=True)
    async def rol_masivo(self, interaction: discord.Interaction, rol: discord.Role, accion: app_commands.Choice[str]):
        if rol >= interaction.guild.me.top_role:
            await interaction.response.send_message("Ese rol esta por encima del mio.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        n = 0
        for member in interaction.guild.members:
            try:
                if accion.value == "dar" and rol not in member.roles:
                    await member.add_roles(rol, reason="Rol masivo"); n += 1
                elif accion.value == "quitar" and rol in member.roles:
                    await member.remove_roles(rol, reason="Rol masivo"); n += 1
                await asyncio.sleep(0.2)
            except discord.HTTPException:
                pass
        verbo = "anadido a" if accion.value == "dar" else "quitado de"
        await interaction.followup.send(f"✅ Rol {verbo} {n} miembros.", ephemeral=True)

    @app_commands.command(name="auditoria", description="Muestra que roles tienen permisos peligrosos")
    @app_commands.checks.has_permissions(administrator=True)
    async def auditoria(self, interaction: discord.Interaction):
        peligrosos = [
            ("administrator", "Administrador"), ("manage_guild", "Gestionar servidor"),
            ("manage_roles", "Gestionar roles"), ("manage_channels", "Gestionar canales"),
            ("ban_members", "Banear"), ("kick_members", "Expulsar"),
            ("mention_everyone", "Mencionar everyone"), ("manage_webhooks", "Webhooks"),
        ]
        lines = []
        for role in reversed(interaction.guild.roles):
            if role.is_default():
                continue
            perms = [label for attr, label in peligrosos if getattr(role.permissions, attr)]
            if perms:
                lines.append(f"**{role.name}** -> {', '.join(perms)}")
        desc = "\n".join(lines) or "Ningun rol tiene permisos peligrosos."
        await interaction.response.send_message(
            embed=discord.Embed(title="🔍 Auditoria de permisos", description=desc[:4000], color=0xE67E22),
            ephemeral=True)

    async def cog_app_command_error(self, interaction: discord.Interaction, error):
        msg = "No tienes permisos." if isinstance(error, app_commands.MissingPermissions) else f"Error: {error}"
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)


async def setup(bot):
    await bot.add_cog(ServerToolsCog(bot))
