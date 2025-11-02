import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')

# Check if the cogs directory exists, and create it if it doesn't
cogs_dir = './cogs'
if not os.path.exists(cogs_dir):
    os.makedirs(cogs_dir)

intents = discord.Intents.default()
intents.members = True  # Enable member-related events
intents.message_content = True  # Enable message content intent

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name} ({bot.user.id})')
    await load_extensions()
    print('Extensions loaded.')

async def load_extensions():
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py'):
            try:
                await bot.load_extension(f'cogs.{filename[:-3]}')
            except Exception as e:
                print(f'Failed to load extension {filename[:-3]}.', file=sys.stderr)
                traceback.print_exc()


@bot.command()
async def reload(ctx, extension):
    try:
        await bot.unload_extension(f'cogs.{extension}')
        await bot.load_extension(f'cogs.{extension}')
        await ctx.send(f'Extension {extension} reloaded.')
    except Exception as e:
        await ctx.send(f'Error reloading extension: {e}')

import sys
import traceback

async def main():
    async with bot:
        try:
            await bot.start(DISCORD_TOKEN)
        except discord.errors.LoginFailure as e:
            print(f"Error: {e}\nMake sure your bot token is valid and stored in a .env file.")
            sys.exit(1) # Exit with an error code

if __name__ == "__main__":
    asyncio.run(main())
