import discord
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import json
import os

LEVELS_FILE = "levels.json"

def load_levels():
    if not os.path.exists(LEVELS_FILE): return {}
    try:
        with open(LEVELS_FILE, "r") as f: return json.load(f)
    except: return {}

def save_levels(data):
    with open(LEVELS_FILE, "w") as f: json.dump(data, f, indent=4)

class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        channel = member.guild.system_channel
        if not channel: return
        e = discord.Embed(
            title="👋 Welcome!",
            description=(
                f"Hey {member.mention}, welcome to **{member.guild.name}**!\n"
                f"You are member **#{member.guild.member_count}**.\n\n"
                "Make sure to read the rules and enjoy your stay!"
            ),
            color=0x5865F2,
            timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
        )
        e.set_thumbnail(url=member.display_avatar.url)
        e.set_footer(text="Es Bot v2.0")
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        channel = member.guild.system_channel
        if not channel: return
        e = discord.Embed(
            title="👋 Goodbye!",
            description=f"**{member}** has left the server. We now have **{member.guild.member_count}** members.",
            color=0xE74C3C,
            timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
        )
        e.set_thumbnail(url=member.display_avatar.url)
        e.set_footer(text="Es Bot v2.0")
        await channel.send(embed=e)

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        pass  # Slash commands handle their own errors

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild: return
        
        data = load_levels()
        uid = str(message.author.id)
        
        data[uid] = data.get(uid, 0) + 1
        save_levels(data)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        # Nickname Guard: Revert changes to bot's nickname
        if after.id == self.bot.user.id:
            target_nick = "EndServices Manager"
            if after.nick != target_nick:
                try:
                    await after.edit(nick=target_nick)
                except:
                    pass


async def setup(bot):
    await bot.add_cog(Events(bot))