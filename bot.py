import os
import discord
from discord.ext import commands, tasks
from datetime import datetime
import pytz
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()
TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

# Países y zonas horarias
COUNTRIES = {
    "🇪🇸 España": "Europe/Madrid",
    "🇲🇽 México": "America/Mexico_City",
    "🇦🇷 Argentina": "America/Argentina/Buenos_Aires",
    "🇨🇴 Colombia": "America/Bogota",
    "🇺🇾 Uruguay": "America/Montevideo",
    "🇻🇪 Venezuela": "America/Caracas",
    "🇵🇪 Perú": "America/Lima",
}

CATEGORY_NAME = "🕒 Horarios"


# 🔥 Obtener hora
def get_time(tz_name: str) -> str:
    tz = pytz.timezone(tz_name)
    return datetime.now(tz).strftime("%H:%M")


# 🔥 Crear lista ordenada por hora (de mayor a menor)
def get_sorted_countries():
    data = []

    for country, tz in COUNTRIES.items():
        now = datetime.now(pytz.timezone(tz))

        time_str = now.strftime("%H:%M")
        hour_value = int(now.strftime("%H"))

        data.append((country, tz, time_str, hour_value))

    # ordenar de más a menos hora
    data.sort(key=lambda x: x[3], reverse=True)

    return data


@bot.event
async def on_ready():
    print(f"Conectado como {bot.user}")
    await setup_channels()

    if not update_time.is_running():
        update_time.start()


async def setup_channels():
    for guild in bot.guilds:

        category = discord.utils.get(guild.categories, name=CATEGORY_NAME)

        # 🔥 evitar duplicados
        if category:
            await category.delete()

        category = await guild.create_category(CATEGORY_NAME)

        # 🔥 usar lista ordenada
        sorted_data = get_sorted_countries()

        for country, tz, time_str, _ in sorted_data:

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(
                    connect=False,
                    speak=False,
                    view_channel=True
                )
            }

            await guild.create_voice_channel(
                name=f"{country} | {time_str}",
                category=category,
                overwrites=overwrites
            )


@tasks.loop(minutes=1)
async def update_time():

    for guild in bot.guilds:

        category = discord.utils.get(guild.categories, name=CATEGORY_NAME)
        if not category:
            continue

        for channel in category.voice_channels:

            for country, tz in COUNTRIES.items():

                if channel.name.startswith(country):
                    new_name = f"{country} | {get_time(tz)}"

                    if channel.name != new_name:
                        await channel.edit(name=new_name)

                    break


bot.run(TOKEN)