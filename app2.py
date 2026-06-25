import os
import asyncio
import urllib.parse
import discord
import requests
from io import BytesIO
from discord.ext import commands

# Bot tokenini buraya yapıştır
TOKEN = os.getenv("DISCORD_TOKEN", "")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; DiscordBot/1.0)"}


def turkce_cevir(metin: str) -> str:
    """Ücretsiz çeviri — Türkçe kelimeyi İngilizceye çevirir (AI arama için)."""
    try:
        response = requests.get(
            "https://translate.googleapis.com/translate_a/single",
            params={
                "client": "gtx",
                "sl": "tr",
                "tl": "en",
                "dt": "t",
                "q": metin,
            },
            headers=HEADERS,
            timeout=10,
        )
        response.raise_for_status()
        return response.json()[0][0][0]
    except Exception:
        return metin


def ai_gorsel_olustur(terim: str) -> tuple[bytes | None, str, str]:
    """
    Ücretsiz AI ile görsel üretir (Pollinations.ai).
    (görsel_bytes, hata, kullanilan_prompt) döner.
    """
    ingilizce = turkce_cevir(terim)
    prompt = f"realistic high quality photograph of {ingilizce}, detailed, natural lighting"
    encoded = urllib.parse.quote(prompt)

    url = (
        f"https://image.pollinations.ai/prompt/{encoded}"
        f"?width=1024&height=768&nologo=true&enhance=true"
    )

    try:
        response = requests.get(url, headers=HEADERS, timeout=90)
        if response.status_code != 200:
            return None, f"AI görsel üretilemedi (HTTP {response.status_code})", prompt

        if len(response.content) < 1000:
            return None, "AI boş veya geçersiz görsel döndürdü.", prompt

        return response.content, "", prompt

    except requests.Timeout:
        return None, "AI çok uzun sürdü, tekrar dene.", prompt
    except requests.RequestException as e:
        return None, f"Bağlantı hatası: {e}", prompt


@bot.event
async def on_ready():
    print(f"{bot.user} hazır! `!bul elma` yazarak dene.")


@bot.command(name="bul")
async def bul(ctx: commands.Context, *, terim: str = None):
    """
    Ücretsiz AI ile görsel üretir.
    Örnek: !bul elma  |  !bul armut  |  !bul kedi
    """
    if not terim or not terim.strip():
        await ctx.send("Kullanım: `!bul elma` veya `!bul istanbul manzara`")
        return

    terim = terim.strip()
    bekleme = await ctx.send(f"**{terim}** için ücretsiz AI ile görsel hazırlanıyor... (10-30 sn sürebilir)")

    try:
        image_data, hata, prompt = await asyncio.to_thread(ai_gorsel_olustur, terim)

        if hata or not image_data:
            await bekleme.edit(content=f"Hata: {hata or 'Görsel oluşturulamadı.'}")
            return

        dosya = discord.File(BytesIO(image_data), filename="gorsel.jpg")
        await bekleme.delete()
        await ctx.send(
            f"**{terim}** görseli hazır (ücretsiz AI)\nPrompt: `{prompt}`",
            file=dosya,
        )

    except Exception as e:
        await bekleme.edit(content=f"Bir hata oluştu: {e}")


@bot.command(name="yardim", aliases=["komutlar"])
async def yardim_cmd(ctx):
    await ctx.send(
        "**Ücretsiz AI Görsel Botu**\n\n"
        "`!bul <kelime>` — AI ile görsel üretir (API key gerekmez)\n\n"
        "Örnekler:\n"
        "• `!bul elma`\n"
        "• `!bul armut`\n"
        "• `!bul kedi`\n"
        "• `!bul gün batımı`\n\n"
        "Görsel hazırlanması 10-30 saniye sürebilir."
    )


if __name__ == "__main__":
    bot.run(TOKEN)