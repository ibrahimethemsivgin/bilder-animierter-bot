import discord
from discord.ext import commands
import requests
from io import BytesIO

# Bot tokenini buraya yapıştır
TOKEN = ""

# Intentler
intents = discord.Intents.default()
intents.message_content = True

# Bot oluştur
bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

@bot.event
async def on_ready():
    print(f"{bot.user} olarak giriş yapıldı!")

# Test komutu
@bot.command()
async def test(ctx):
    await ctx.send("Komut çalışıyor 🚀")

# Rastgele görsel komutu
@bot.command()
async def resim(ctx):
    try:
        await ctx.send("Görsel hazırlanıyor...")

        image_url = "https://picsum.photos/1024"

        response = requests.get(image_url, timeout=10)

        if response.status_code == 200:
            file = discord.File(
                BytesIO(response.content),
                filename="gorsel.jpg"
            )

            await ctx.send(
                "İşte görsel 😎",
                file=file
            )
        else:
            await ctx.send(
                f"Hata oluştu. HTTP Kodu: {response.status_code}"
            )

    except Exception as e:
        await ctx.send(f"Hata: {e}")

# Botu başlat
bot.run(TOKEN)