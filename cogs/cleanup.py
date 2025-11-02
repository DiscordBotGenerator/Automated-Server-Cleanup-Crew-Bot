import discord
from discord.ext import commands
import asyncio
from datetime import datetime, timedelta

class Cleanup(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name='inactive_channels')
    @commands.has_permissions(manage_channels=True)
    async def inactive_channels(self, ctx, days: int = 30, min_messages: int = 5):
        """Lists channels inactive for a specified number of days."""
        inactive_channels = []
        now = datetime.utcnow()
        for channel in ctx.guild.text_channels:
            try:
                # Fetch messages from the channel
                messages = [message async for message in channel.history(limit=1000, before=now)]

                # Check if there are any messages in the channel
                if not messages:
                    inactive_channels.append(channel)
                    continue

                # Calculate the time difference between the last message and now
                last_message_time = messages[0].created_at
                time_difference = now - last_message_time

                # Check if the time difference exceeds the specified number of days
                if time_difference > timedelta(days=days):
                    inactive_channels.append(channel)

            except discord.errors.Forbidden:
                print(f"Can't read history for channel {channel.name} ({channel.id})")
                await ctx.send(f"I don't have permission to read the history of {channel.mention}.")
                return

        if inactive_channels:
            embed = discord.Embed(title=f'Inactive Channels (>{days} days)', color=discord.Color.red())
            channel_list = '\n'.join([f'{channel.mention} (Last Activity: {messages[0].created_at.strftime("%Y-%m-%d %H:%M:%S UTC") if (messages := [message async for message in channel.history(limit=1, before=datetime.utcnow())]) else "No messages"})' for channel in inactive_channels])
            if not channel_list:
                embed = discord.Embed(title='No Inactive Channels', color=discord.Color.green())
                await ctx.send(embed=embed)
                return
            embed.description = channel_list
            await ctx.send(embed=embed)
        else:
            embed = discord.Embed(title='No Inactive Channels', color=discord.Color.green())
            await ctx.send(embed=embed)

    @commands.command(name='suggest_archive')
    @commands.has_permissions(manage_channels=True)
    async def suggest_archive(self, ctx, channel: discord.TextChannel, days: int = 30):
        """Suggests archiving a channel if it's inactive for a specified number of days."""
        now = datetime.utcnow()
        try:
            messages = [message async for message in channel.history(limit=1000, before=now)]
            if not messages:
                await ctx.send(f'Suggesting archiving {channel.mention} as it has no messages.')
                return
            last_message_time = messages[0].created_at
            time_difference = now - last_message_time

            if time_difference > timedelta(days=days):
                await ctx.send(f'Suggesting archiving {channel.mention} as it has been inactive for over {days} days.')
            else:
                await ctx.send(f'{channel.mention} is not inactive enough to warrant archiving.  Last message was {time_difference.days} days ago, and less than {days} days.')
        except discord.errors.Forbidden:
            await ctx.send(f'I do not have permission to view history for {channel.mention}.')

async def setup(bot):
    await bot.add_cog(Cleanup(bot))
