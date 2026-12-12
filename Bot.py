

import discord
from discord import app_commands
from discord.ext import commands
import os

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"AquaBot conectado como {bot.user}")

@bot.tree.command(
    name="perguntar",
    description="Faça uma pergunta ao AquaBot"
)
@app_commands.describe(pergunta="O que você quer perguntar?")
async def perguntar(interaction: discord.Interaction, pergunta: str):
    await interaction.response.send_message(
        f"Você perguntou: **{pergunta}**\n"
        "Ainda estou aprendendo a responder! 🤖"
    )

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    mencionado = bot.user in message.mentions

    respondeu_ao_bot = (
        message.reference is not None
        and message.reference.resolved is not None
        and message.reference.resolved.author.id == bot.user.id
    )

    if mencionado or respondeu_ao_bot:
        await message.reply(
            f"Oi, {message.author.mention}! "
            "Estou aqui! 🤖 Ainda estou aprendendo a responder."
        )

    await bot.process_commands(message)

bot.run(TOKEN)
