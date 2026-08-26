import asyncio
from collections import deque

import discord
import yt_dlp
from discord import app_commands
from discord.ext import commands

YTDL_OPTS = {
    "format": "251/140/bestaudio", "noplaylist": True, "quiet": True,
    "no_warnings": True, "default_search": "ytsearch",
    "nocheckcertificate": True,
    "proxy": "http://127.0.0.1:40001",
    "extractor_args": {"youtube": {"player_client": ["mweb"]}},
    "remote_components": "ejs:github",
    "outtmpl": "/tmp/yt_%(id)s.%(ext)s",
    "compat_opts": {"no-youtube-channel-redirect"},
}
FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}
ytdl = yt_dlp.YoutubeDL(YTDL_OPTS)

class MusicCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queues = {}
        self.now = {}
        self.volumes = {}

    def queue(self, gid):
        return self.queues.setdefault(gid, deque())

    async def _extract(self, query):
        def run():
            return ytdl.extract_info(query, download=True)
        data = await self.bot.loop.run_in_executor(None, run)
        if data and "entries" in data:
            data = data["entries"][0]
        return data

    async def _play_next(self, guild, announce=True):
        vc = guild.voice_client
        if not vc:
            return
        q = self.queue(guild.id)
        if not q:
            self.now.pop(guild.id, None)
            return
        track = q.popleft()
        try:
            data = await self._extract(track["webpage_url"])
            import glob
            vid_id = data.get("id", "")
            files = glob.glob(f"/tmp/yt_{vid_id}.*") if vid_id else []
            stream_url = files[0] if files else data.get("url", "")
        except Exception:
            self.bot.loop.create_task(self._play_next(guild, announce))
            return
        vol = self.volumes.get(guild.id, 0.5)
        ffmpeg_opts = FFMPEG_OPTS if stream_url.startswith("http") else {"options": "-vn"}
        source = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(stream_url, **ffmpeg_opts), volume=vol)
        self.now[guild.id] = track
        def after(err):
            import os
            try: os.remove(stream_url)
            except Exception: pass
            asyncio.run_coroutine_threadsafe(self._play_next(guild), self.bot.loop)
        vc.play(source, after=after)

    @app_commands.command(name="play", description="Reproduce una canción de YouTube")
    @app_commands.describe(busqueda="Nombre o URL de la canción")
    async def play(self, interaction: discord.Interaction, busqueda: str):
        if not interaction.user.voice:
            await interaction.response.send_message("Únete a un canal de voz primero.", ephemeral=True)
            return
        await interaction.response.defer()
        vc = interaction.guild.voice_client
        if vc is None:
            vc = await interaction.user.voice.channel.connect()
        elif interaction.user.voice.channel != vc.channel:
            await vc.move_to(interaction.user.voice.channel)
        try:
            data = await self._extract(busqueda)
        except Exception as e:
            await interaction.followup.send(f"No encontré nada: `{e}`")
            return
        track = {"title": data.get("title","?"), "webpage_url": data.get("webpage_url") or busqueda,
                 "requester": interaction.user.mention}
        if vc.is_playing() or vc.is_paused():
            self.queue(interaction.guild_id).append(track)
            await interaction.followup.send(f"➕ Añadido: **{track['title']}**")
        else:
            self.queue(interaction.guild_id).appendleft(track)
            await self._play_next(interaction.guild, announce=False)
            await interaction.followup.send(f"▶️ Reproduciendo: **{track['title']}**")

    @app_commands.command(name="skip", description="Salta la canción actual")
    async def skip(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc or not vc.is_playing():
            await interaction.response.send_message("No hay nada reproduciéndose.", ephemeral=True)
            return
        vc.stop()
        await interaction.response.send_message("⏭️ Saltada.")

    @app_commands.command(name="pause", description="Pausa la reproducción")
    async def pause(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc or not vc.is_playing():
            await interaction.response.send_message("No hay nada reproduciéndose.", ephemeral=True)
            return
        vc.pause()
        await interaction.response.send_message("⏸️ Pausado.")

    @app_commands.command(name="resume", description="Reanuda la reproducción")
    async def resume(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc or not vc.is_paused():
            await interaction.response.send_message("No está pausado.", ephemeral=True)
            return
        vc.resume()
        await interaction.response.send_message("▶️ Reanudado.")

    @app_commands.command(name="stop", description="Para la música y limpia la cola")
    async def stop(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc:
            await interaction.response.send_message("No estoy en ningún canal.", ephemeral=True)
            return
        self.queue(interaction.guild_id).clear()
        vc.stop()
        await interaction.response.send_message("⏹️ Parado.")

    @app_commands.command(name="leave", description="Desconecta el bot del canal de voz")
    async def leave(self, interaction: discord.Interaction):
        vc = interaction.guild.voice_client
        if not vc:
            await interaction.response.send_message("No estoy en ningún canal.", ephemeral=True)
            return
        self.queue(interaction.guild_id).clear()
        await vc.disconnect()
        await interaction.response.send_message("👋 Desconectado.")

    @app_commands.command(name="queue", description="Muestra la cola de canciones")
    async def queue_cmd(self, interaction: discord.Interaction):
        q = list(self.queue(interaction.guild_id))
        now = self.now.get(interaction.guild_id)
        desc = f"**Ahora:** {now['title']}\n\n" if now else ""
        desc += "\n".join(f"`{i+1}.` {t['title']}" for i,t in enumerate(q[:10])) if q else "*Cola vacía*"
        embed = discord.Embed(title="🎵 Cola", description=desc, color=0x1DB954)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="nowplaying", description="Muestra la canción actual")
    async def nowplaying(self, interaction: discord.Interaction):
        now = self.now.get(interaction.guild_id)
        if not now:
            await interaction.response.send_message("No hay nada reproduciéndose.", ephemeral=True)
            return
        embed = discord.Embed(title="🎵 Ahora reproduciendo",
                              description=f"**{now['title']}**\nPedida por {now['requester']}",
                              color=0x1DB954)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="volume", description="Cambia el volumen (0-100)")
    @app_commands.describe(vol="Volumen entre 0 y 100")
    async def volume(self, interaction: discord.Interaction, vol: int):
        vc = interaction.guild.voice_client
        if not vc:
            await interaction.response.send_message("No estoy en ningún canal.", ephemeral=True)
            return
        self.volumes[interaction.guild_id] = max(0, min(100, vol)) / 100
        if vc.source:
            vc.source.volume = self.volumes[interaction.guild_id]
        await interaction.response.send_message(f"🔊 Volumen: {vol}%")

async def setup(bot):
    await bot.add_cog(MusicCog(bot))
