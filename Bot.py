
import discord
from discord import app_commands
from discord.ext import commands
import os
import json

TOKEN = os.getenv("DISCORD_TOKEN")
ARQUIVO_MEMORIA = "memoria.json"

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


def carregar_memoria():
    try:
        with open(ARQUIVO_MEMORIA, "r", encoding="utf-8") as arquivo:
            return json.load(arquivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def salvar_memoria(memoria):
    with open(ARQUIVO_MEMORIA, "w", encoding="utf-8") as arquivo:
        json.dump(memoria, arquivo, ensure_ascii=False, indent=4)


@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"AquaBot conectado como {bot.user}")


@bot.tree.command(name="perguntar", description="Faça uma pergunta ao AquaBot")
@app_commands.describe(pergunta="O que você quer perguntar?")
async def perguntar(interaction: discord.Interaction, pergunta: str):
    await interaction.response.send_message(
        f"Você perguntou: **{pergunta}**\n"
        "Ainda estou aprendendo a responder! 🤖"
    )


@bot.tree.command(name="lembrar", description="Peça ao AquaBot para guardar uma informação")
@app_commands.describe(informacao="O que você quer que o AquaBot lembre?")
async def lembrar(interaction: discord.Interaction, informacao: str):
    memoria = carregar_memoria()
    usuario = str(interaction.user.id)

    memoria.setdefault(usuario, [])

    if informacao in memoria[usuario]:
        await interaction.response.send_message(
            "Já tenho essa informação guardada! 🧠",
            ephemeral=True
        )
        return

    if len(memoria[usuario]) >= 30:
        await interaction.response.send_message(
            "Sua memória chegou ao limite de 30 informações.",
            ephemeral=True
        )
        return

    memoria[usuario].append(informacao)
    salvar_memoria(memoria)

    await interaction.response.send_message(
        "Informação guardada com sucesso! 🧠",
        ephemeral=True
    )


@bot.tree.command(name="memorias", description="Veja suas informações guardadas")
async def memorias(interaction: discord.Interaction):
    memoria = carregar_memoria()
    usuario = str(interaction.user.id)
    lista = memoria.get(usuario, [])

    if not lista:
        await interaction.response.send_message(
            "Ainda não tenho informações guardadas sobre você.",
            ephemeral=True
        )
        return

    texto = "\n".join(
        f"**{i + 1}.** {item}" for i, item in enumerate(lista)
    )

    await interaction.response.send_message(
        f"🧠 **Suas memórias:**\n{texto}",
        ephemeral=True
    )


@bot.tree.command(name="esquecer", description="Apague todas as suas memórias")
async def esquecer(interaction: discord.Interaction):
    memoria = carregar_memoria()
    usuario = str(interaction.user.id)

    memoria.pop(usuario, None)
    salvar_memoria(memoria)

    await interaction.response.send_message(
        "Suas memórias foram apagadas! 🧹",
        ephemeral=True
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
