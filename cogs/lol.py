"""Seguimiento de partidas de League of Legends con la API de Riot.

Publica las estadísticas de cada partida nueva de las cuentas vinculadas.
Requiere la variable de entorno RIOT_API_KEY.
"""

import os
import io
import asyncio

import aiohttp
import discord
from discord import app_commands
from discord.ext import commands, tasks

import config
import lol_image

# Región (lo que conoce el usuario) -> clúster regional de la API
REGION_CLUSTER = {
    "euw": "europe", "eune": "europe", "tr": "europe", "ru": "europe",
    "na": "americas", "br": "americas", "lan": "americas", "las": "americas", "oce": "americas",
    "kr": "asia", "jp": "asia",
}
REGION_CHOICES = [
    app_commands.Choice(name="EUW", value="euw"),
    app_commands.Choice(name="EUNE", value="eune"),
    app_commands.Choice(name="NA", value="na"),
    app_commands.Choice(name="KR", value="kr"),
    app_commands.Choice(name="BR", value="br"),
    app_commands.Choice(name="LAN", value="lan"),
    app_commands.Choice(name="LAS", value="las"),
    app_commands.Choice(name="TR", value="tr"),
    app_commands.Choice(name="RU", value="ru"),
    app_commands.Choice(name="JP", value="jp"),
    app_commands.Choice(name="OCE", value="oce"),
]

QUEUES = {
    420: "Ranked Solo/Duo", 440: "Ranked Flex", 430: "Normal Blind",
    400: "Normal Draft", 450: "ARAM", 700: "Clash", 1700: "Arena",
    1900: "URF", 900: "ARURF",
}


class LolCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.api_key = os.getenv("RIOT_API_KEY")
        self.session = None
        self.ddragon_version = None
        self._icon_cache = {}

    async def cog_load(self):
        self.session = aiohttp.ClientSession()
        try:
            async with self.session.get("https://ddragon.leagueoflegends.com/api/versions.json") as r:
                if r.status == 200:
                    versions = await r.json()
                    self.ddragon_version = versions[0]
        except Exception:  # noqa: BLE001
            pass
        self.poll.start()

    async def cog_unload(self):
        self.poll.cancel()
        if self.session:
            await self.session.close()

    async def _get(self, url):
        if not self.api_key:
            return None
        try:
            async with self.session.get(url, headers={"X-Riot-Token": self.api_key}) as resp:
                if resp.status == 200:
                    return await resp.json()
        except Exception:  # noqa: BLE001
            pass
        return None

    async def _wrong_channel(self, interaction):
        """Si hay un canal de LoL configurado y no es este, avisa y bloquea."""
        ch_id = config.get_value(interaction.guild_id, "lol_channel")
        if ch_id and interaction.channel_id != int(ch_id):
            await interaction.response.send_message(
                f"Usa los comandos de LoL en <#{ch_id}>.", ephemeral=True)
            return True
        return False

    def _scoreboard(self, info, my_puuid):
        E = "\u001b"
        parts = info.get("participants", [])

        def name_of(p):
            return p.get("riotIdGameName") or p.get("summonerName") or "?"

        def kfmt(n):
            return f"{n / 1000:.1f}k" if n >= 1000 else str(n)

        def row(p):
            mark = ">" if p["puuid"] == my_puuid else " "
            champ = (p.get("championName", "?"))[:9]
            nm = name_of(p)[:10]
            kda = f"{p['kills']}/{p['deaths']}/{p['assists']}"
            cs = p.get("totalMinionsKilled", 0) + p.get("neutralMinionsKilled", 0)
            dmg = kfmt(p.get("totalDamageDealtToChampions", 0))
            gold = kfmt(p.get("goldEarned", 0))
            vis = p.get("visionScore", 0)
            line = f"{mark} {champ:<9} {nm:<10} {kda:<8} {cs:<3} {dmg:<5} {gold:<5} {vis}"
            if p["puuid"] == my_puuid:
                return f"{E}[1;33m{line}{E}[0m"
            return line

        def team(team_id, label, color):
            ps = [p for p in parts if p.get("teamId") == team_id]
            if not ps:
                return ""
            res = f"{E}[1;32mVICTORIA{E}[0m" if ps[0]["win"] else f"{E}[1;31mDERROTA{E}[0m"
            head = f"{E}[1;{color}m{label}{E}[0m  {res}"
            cols = (f"{E}[2;37m  {'CAMPEON':<9} {'JUGADOR':<10} {'KDA':<8} "
                    f"{'CS':<3} {'DMG':<5} {'ORO':<5} VIS{E}[0m")
            return head + "\n" + cols + "\n" + "\n".join(row(p) for p in ps)

        return team(100, "EQUIPO AZUL", 34) + "\n\n" + team(200, "EQUIPO ROJO", 31)

    async def _gather_icons(self, parts):
        if not self.ddragon_version:
            return {}
        out = {}
        for p in parts:
            c = p.get("championName")
            if not c or c in out:
                continue
            if c in self._icon_cache:
                out[c] = self._icon_cache[c]
                continue
            url = f"https://ddragon.leagueoflegends.com/cdn/{self.ddragon_version}/img/champion/{c}.png"
            try:
                async with self.session.get(url) as r:
                    if r.status == 200:
                        b = await r.read()
                        self._icon_cache[c] = b
                        out[c] = b
            except Exception:  # noqa: BLE001
                pass
        return out

    async def _gather_ranks(self, guild_id, parts, queue_id=None, platform="euw1"):
        """Devuelve dict puuid -> 'Gold II 45LP' para todos los jugadores de la partida."""
        LEAGUE_REGION = {
            "euw": "euw1", "eune": "eun1", "tr": "tr1", "ru": "ru1",
            "na": "na1", "br": "br1", "lan": "la1", "las": "la2",
            "kr": "kr", "jp": "jp1", "oce": "oc1",
        }
        # región de los vinculados (para los desconocidos usamos el platform de la partida)
        accounts = config.get_value(guild_id, "lol_accounts", []) if guild_id else []
        puuid_to_region = {
            a["puuid"]: LEAGUE_REGION.get(a.get("region", ""), a.get("region", "euw1"))
            for a in accounts
        }

        def pick_entry(data):
            solo = next((e for e in data if e.get("queueType") == "RANKED_SOLO_5x5"), None)
            flex = next((e for e in data if e.get("queueType") == "RANKED_FLEX_SR"), None)
            if queue_id == 420:
                return solo
            elif queue_id == 440:
                return flex
            else:
                def elo(e):
                    tiers = ["IRON","BRONZE","SILVER","GOLD","PLATINUM","EMERALD","DIAMOND","MASTER","GRANDMASTER","CHALLENGER"]
                    ranks_order = ["IV","III","II","I"]
                    t = tiers.index(e.get("tier","IRON")) if e.get("tier") in tiers else 0
                    r = ranks_order.index(e.get("rank","IV")) if e.get("rank") in ranks_order else 0
                    return t * 400 + r * 100 + e.get("leaguePoints", 0)
                candidates = [e for e in [solo, flex] if e]
                return max(candidates, key=elo) if candidates else None

        ranks = {}
        for p in parts:
            puuid = p.get("puuid")
            if not puuid:
                continue
            # usar región vinculada si existe, si no la plataforma de la partida
            region = puuid_to_region.get(puuid, platform)
            url = f"https://{region}.api.riotgames.com/lol/league/v4/entries/by-puuid/{puuid}"
            try:
                data = await self._get(url)
                if not data:
                    continue
                entry = pick_entry(data)
                if entry:
                    tier = entry.get("tier", "").capitalize()
                    rank = entry.get("rank", "")
                    lp = entry.get("leaguePoints", 0)
                    ranks[puuid] = f"{tier} {rank} {lp}LP"
            except Exception:
                pass
            await asyncio.sleep(0.05)  # pequeña pausa para no saturar
        return ranks

    async def _render(self, match, puuid, riot_id, guild_id=None):
        """Devuelve (file, embed): intenta imagen; si falla, embed de texto."""
        try:
            info = match.get("info", {})
            icons = await self._gather_icons(info.get("participants", []))
            queue_id = info.get("queueId")
            # plataforma de la partida (ej: "EUW1" -> "euw1")
            platform = info.get("platformId", "EUW1").lower()
            ranks = await self._gather_ranks(guild_id, info.get("participants", []), queue_id, platform)
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(None, lol_image.build_image, info, puuid, riot_id, icons, ranks)
            return discord.File(io.BytesIO(data), filename="partida.png"), None
        except Exception:  # noqa: BLE001
            return None, self._build_embed(match, puuid, riot_id)

    def _build_embed(self, match, puuid, riot_id):
        info = match.get("info", {})
        me = next((p for p in info.get("participants", []) if p["puuid"] == puuid), None)
        if not me:
            return None
        win = me["win"]
        champ = me.get("championName", "?")
        dur = info.get("gameDuration", 0)
        embed = discord.Embed(
            title=f"{'🟢 VICTORIA' if win else '🔴 DERROTA'}  ·  {champ}",
            description=f"```ansi\n{self._scoreboard(info, puuid)}\n```",
            color=0x2ECC71 if win else 0xE74C3C,
        )
        icon = (f"https://ddragon.leagueoflegends.com/cdn/{self.ddragon_version}/img/champion/{champ}.png"
                if self.ddragon_version else None)
        embed.set_author(name=riot_id, icon_url=icon)
        embed.set_footer(text=f"{QUEUES.get(info.get('queueId'), 'Partida')}  ·  {dur // 60} min")
        return embed

    async def _resolve(self, cluster, name, tag):
        return await self._get(
            f"https://{cluster}.api.riotgames.com/riot/account/v1/accounts/by-riot-id/{name}/{tag}")

    async def _last_match_id(self, cluster, puuid):
        ids = await self._get(
            f"https://{cluster}.api.riotgames.com/lol/match/v5/matches/by-puuid/{puuid}/ids?count=1")
        return ids[0] if ids else None

    # ---- comandos ---------------------------------------------------- #
    @app_commands.command(name="lol_link", description="Vincula una cuenta de LoL para seguir sus partidas")
    @app_commands.describe(riotid="Tu Riot ID, ej: Nombre#EUW", region="Tu región", canal="Canal donde publicar")
    @app_commands.choices(region=REGION_CHOICES)
    async def lol_link(self, interaction: discord.Interaction, riotid: str,
                       region: app_commands.Choice[str], canal: discord.TextChannel):
        if await self._wrong_channel(interaction):
            return
        if not self.api_key:
            await interaction.response.send_message(
                "Falta la clave de Riot (RIOT_API_KEY) en el servidor del bot.", ephemeral=True)
            return
        if "#" not in riotid:
            await interaction.response.send_message(
                "El Riot ID debe ser `Nombre#TAG`, ej: `Faker#KR1`.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        name, tag = riotid.rsplit("#", 1)
        cluster = REGION_CLUSTER[region.value]
        acc = await self._resolve(cluster, name.strip(), tag.strip())
        if not acc:
            await interaction.followup.send(
                "No encontré esa cuenta. Revisa el Riot ID y la región.", ephemeral=True)
            return
        puuid = acc["puuid"]
        last = await self._last_match_id(cluster, puuid)
        accounts = config.get_value(interaction.guild_id, "lol_accounts", [])
        accounts = [x for x in accounts if x["puuid"] != puuid]
        accounts.append({
            "puuid": puuid, "riot_id": f"{acc['gameName']}#{acc['tagLine']}",
            "region": region.value, "cluster": cluster,
            "channel_id": canal.id, "last_match": last,
        })
        config.set_value(interaction.guild_id, "lol_accounts", accounts)
        await interaction.followup.send(
            f"✅ Vinculada **{acc['gameName']}#{acc['tagLine']}**. "
            f"Publicaré sus partidas nuevas en {canal.mention}.", ephemeral=True)

    @app_commands.command(name="lol_unlink", description="Deja de seguir una cuenta de LoL")
    @app_commands.describe(riotid="El Riot ID que vinculaste")
    async def lol_unlink(self, interaction: discord.Interaction, riotid: str):
        if await self._wrong_channel(interaction):
            return
        accounts = config.get_value(interaction.guild_id, "lol_accounts", [])
        nuevos = [x for x in accounts if x["riot_id"].lower() != riotid.lower()]
        if len(nuevos) == len(accounts):
            await interaction.response.send_message("No tenía esa cuenta vinculada.", ephemeral=True)
            return
        config.set_value(interaction.guild_id, "lol_accounts", nuevos)
        await interaction.response.send_message(f"✅ Dejé de seguir **{riotid}**.", ephemeral=True)

    @app_commands.command(name="lol_list", description="Lista las cuentas de LoL que se siguen")
    async def lol_list(self, interaction: discord.Interaction):
        if await self._wrong_channel(interaction):
            return
        accounts = config.get_value(interaction.guild_id, "lol_accounts", [])
        if not accounts:
            await interaction.response.send_message("No hay cuentas vinculadas. Usa `/lol_link`.", ephemeral=True)
            return
        lines = [f"• **{a['riot_id']}** ({a['region'].upper()}) → <#{a['channel_id']}>" for a in accounts]
        await interaction.response.send_message(
            embed=discord.Embed(title="🎮 Cuentas de LoL seguidas", description="\n".join(lines), color=0x5865F2),
            ephemeral=True)

    @app_commands.command(name="lol_stats", description="Muestra la última partida de una cuenta (para probar)")
    @app_commands.describe(riotid="Riot ID, ej: Nombre#EUW", region="Región")
    @app_commands.choices(region=REGION_CHOICES)
    async def lol_stats(self, interaction: discord.Interaction, riotid: str, region: app_commands.Choice[str]):
        if await self._wrong_channel(interaction):
            return
        if not self.api_key:
            await interaction.response.send_message("Falta la clave de Riot en el servidor del bot.", ephemeral=True)
            return
        if "#" not in riotid:
            await interaction.response.send_message("Formato: `Nombre#TAG`.", ephemeral=True)
            return
        await interaction.response.defer(thinking=True)
        name, tag = riotid.rsplit("#", 1)
        cluster = REGION_CLUSTER[region.value]
        acc = await self._resolve(cluster, name.strip(), tag.strip())
        if not acc:
            await interaction.followup.send("No encontré esa cuenta.")
            return
        last = await self._last_match_id(cluster, acc["puuid"])
        if not last:
            await interaction.followup.send("Esa cuenta no tiene partidas recientes.")
            return
        match = await self._get(f"https://{cluster}.api.riotgames.com/lol/match/v5/matches/{last}")
        if not match:
            await interaction.followup.send("No pude leer la partida.")
            return
        file, embed = await self._render(match, acc["puuid"], f"{acc['gameName']}#{acc['tagLine']}", interaction.guild_id)
        if file:
            await interaction.followup.send(file=file)
        elif embed:
            await interaction.followup.send(embed=embed)
        else:
            await interaction.followup.send("No pude leer la partida.")

    @app_commands.command(name="lol_canal", description="Define el canal donde se pueden usar los comandos de LoL")
    @app_commands.describe(canal="Canal permitido (vacío = permitir en todos)")
    @app_commands.checks.has_permissions(administrator=True)
    async def lol_canal(self, interaction: discord.Interaction, canal: discord.TextChannel = None):
        if canal is None:
            config.delete_value(interaction.guild_id, "lol_channel")
            await interaction.response.send_message(
                "✅ Comandos de LoL permitidos en todos los canales.", ephemeral=True)
        else:
            config.set_value(interaction.guild_id, "lol_channel", canal.id)
            await interaction.response.send_message(
                f"✅ Los comandos de LoL solo se podrán usar en {canal.mention}.", ephemeral=True)

    # ---- bucle de sondeo --------------------------------------------- #
    @tasks.loop(minutes=3)
    async def poll(self):
        if not self.api_key:
            return
        for guild in self.bot.guilds:
            accounts = config.get_value(guild.id, "lol_accounts", [])
            if not accounts:
                continue
            changed = False
            for a in accounts:
                latest = await self._last_match_id(a["cluster"], a["puuid"])
                if not latest or latest == a.get("last_match"):
                    continue
                a["last_match"] = latest
                changed = True
                match = await self._get(
                    f"https://{a['cluster']}.api.riotgames.com/lol/match/v5/matches/{latest}")
                if not match:
                    continue
                channel = guild.get_channel(a["channel_id"])
                if channel:
                    file, embed = await self._render(match, a["puuid"], a["riot_id"], guild.id)
                    try:
                        if file:
                            await channel.send(file=file)
                        elif embed:
                            await channel.send(embed=embed)
                    except discord.HTTPException:
                        pass
                await asyncio.sleep(1)
            if changed:
                config.set_value(guild.id, "lol_accounts", accounts)

    @poll.before_loop
    async def before_poll(self):
        await self.bot.wait_until_ready()

    async def cog_app_command_error(self, interaction: discord.Interaction, error):
        msg = ("Necesitas permiso de Gestionar servidor."
               if isinstance(error, app_commands.MissingPermissions) else f"Error: {error}")
        if interaction.response.is_done():
            await interaction.followup.send(msg, ephemeral=True)
        else:
            await interaction.response.send_message(msg, ephemeral=True)


async def setup(bot):
    await bot.add_cog(LolCog(bot))
