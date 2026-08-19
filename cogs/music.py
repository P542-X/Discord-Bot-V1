import asyncio
import sqlite3
from collections import deque

import discord
from discord import app_commands
from discord.ext import commands

FFMPEG_OPTS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}

FIREFOX_COOKIES_DB = "/home/paulo/snap/firefox/common/.mozilla/firefox//tmp/firefox_cookies.sqlite"


def get_firefox_cookies():
    conn = sqlite3.connect(FIREFOX_COOKIES_DB)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT host, path, isSecure, expiry, name, value FROM moz_cookies "
        "WHERE (host LIKE '%youtube%' OR host LIKE '%google%') AND expiry > 0"
    )
    cookies = []
    for host, path, secure, expiry, name, value in cursor.fetchall():
        exp = int(expiry)
        if exp > 9999999999:
            exp = exp // 1000000
        cookies.append({
            "name": name, "value": str(value),
            "domain": host, "path": path,
            "secure": bool(secure),
            "sameSite": "Lax",
            "expires": exp
        })
    conn.close()
    return cookies


async def extract_youtube_url(query: str):
    from playwright.async_api import async_playwright

    if not query.startswith("http"):
        search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
    else:
        search_url = query

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=True,
            args=["--autoplay-policy=no-user-gesture-required", "--no-sandbox"]
        )
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        try:
            await context.add_cookies(get_firefox_cookies())
        except Exception:
            pass

        page = await context.new_page()
        audio_urls = []
        title = query
        webpage_url = search_url

        async def intercept(request):
            url = request.url
            if "googlevideo.com/videoplayback" in url and "mime=audio" in url:
                audio_urls.append(url)

        page.on("request", intercept)

        try:
            if "results?search_query" in search_url:
                await page.goto(search_url, timeout=20000)
                await asyncio.sleep(2)
                first = await page.query_selector("ytd-video-renderer a#video-title")
                if first:
                    title = await first.get_attribute("title") or query
                    href = await first.get_attribute("href") or ""
                    webpage_url = "https://www.youtube.com" + href
                    await first.click()
                else:
                    await browser.close()
                    return None
            else:
                await page.goto(search_url, timeout=20000)
                title = await page.title()

            await asyncio.sleep(4)
            await page.keyboard.press("k")
            await asyncio.sleep(8)

        except Exception as e:
            print(f"[Music] Playwright error: {e}")
            await browser.close()
            return None

        await browser.close()

        if audio_urls:
            best = max(audio_urls, key=lambda u: len(u))
            return {"url": best, "title": title, "webpage_url": webpage_url}
        return None


class MusicCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.queues = {}
        self.now = {}
        self.volumes = {}

    def queue(self, gid):
        return self.queues.setdefault(gid, deque())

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
            data = await extract_youtube_url(track["webpage_url"])
            if not data:
                self.bot.loop.create_task(self._play_next(guild, announce))
                return
            stream_url = data["url"]
        except Exception as e:
            print(f"[Music] Error: {e}")
            self.bot.loop.create_task(self._play_next(guild, announce))
            return
        vol = self.volumes.get(guild.id, 0.5)
        source = discord.PCMVolumeTransformer(
            discord.FFmpegPCMAudio(stream_url, **FFMPEG_OPTS), volume=vol)
        self.now[guild.id] = track

        def after(err):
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

        await interaction.followup.send(f"🔍 Buscando: **{busqueda}**... (puede tardar ~15s)")
        try:
            data = await extract_youtube_url(busqueda)
        except Exception as e:
            await interaction.edit_original_response(content=f"❌ Error: `{e}`")
            return

        if not data:
            await interaction.edit_original_response(content="❌ No encontré nada.")
            return

        track = {"title": data["title"], "webpage_url": data["webpage_url"],
                 "requester": interaction.user.mention}

        if vc.is_playing() or vc.is_paused():
            self.queue(interaction.guild_id).append(track)
            await interaction.edit_original_response(content=f"➕ Añadido: **{track['title']}**")
        else:
            vol = self.volumes.get(interaction.guild_id, 0.5)
            source = discord.PCMVolumeTransformer(
                discord.FFmpegPCMAudio(data["url"], **FFMPEG_OPTS), volume=vol)
            self.now[interaction.guild_id] = track

            def after(err):
                asyncio.run_coroutine_threadsafe(
                    self._play_next(interaction.guild), self.bot.loop)

            vc.play(source, after=after)
            await interaction.edit_original_response(content=f"▶️ Reproduciendo: **{track['title']}**")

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
        desc += "\n".join(f"`{i+1}.` {t['title']}" for i, t in enumerate(q[:10])) if q else "*Cola vacía*"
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