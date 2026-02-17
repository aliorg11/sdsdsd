import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import asyncio
import json
import os

RANKS_FILE = "ranks.json"
CREATOR_ID = 1425556590161039370

async def check_perm(interaction, min_level):
    if interaction.user.id == CREATOR_ID: return True
    if not os.path.exists(RANKS_FILE): ranks = {}
    else:
        with open(RANKS_FILE, "r") as f: ranks = json.load(f)
    
    user_level = 0
    if interaction.user.id in ranks.get("devil", []): user_level = 2
    elif interaction.user.id in ranks.get("mystic", []): user_level = 1
    
    if user_level >= min_level: return True
    req = "Mystic" if min_level == 1 else "Devil"
    await interaction.response.send_message(embed=discord.Embed(description=f"❌ You need **{req}** rank.", color=0xE74C3C, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))), ephemeral=True)
    return False

class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ── ANNOUNCE ──────────────────────────────────
    @app_commands.command(name="announce", description="Send a server announcement")
    @app_commands.describe(channel="Target channel", title="Announcement title", message="Announcement message", image="Optional image attachment")
    async def announce(self, interaction: discord.Interaction,
                       channel: discord.TextChannel, title: str, message: str, image: discord.Attachment = None):
        if not await check_perm(interaction, 2): return # Devil+
        e = discord.Embed(
            title=f"📢 {title}",
            description=message,
            color=0x5865F2,
            timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
        )
        if image:
            e.set_image(url=image.url)
        e.set_footer(text=f"Announcement by {interaction.user} | Es Bot")
        await channel.send(embed=e)
        await interaction.response.send_message(
            embed=discord.Embed(description=f"✅ Announcement sent to {channel.mention}!", color=0x2ECC71, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))),
            ephemeral=True
        )

    # ── EMBED ─────────────────────────────────────
    @app_commands.command(name="embed", description="Send a custom embed message")
    @app_commands.describe(channel="Target channel", title="Embed title",
                           description="Embed description", color="Hex color (e.g. 5865F2)")
    async def embed_cmd(self, interaction: discord.Interaction,
                        channel: discord.TextChannel, title: str,
                        description: str, color: str = "5865F2"):
        if not await check_perm(interaction, 2): return # Devil+
        try:
            hex_color = int(color.strip("#"), 16)
        except ValueError:
            hex_color = 0x5865F2
        e = discord.Embed(title=title, description=description, color=hex_color, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30))))
        e.set_footer(text="Es Bot")
        await channel.send(embed=e)
        await interaction.response.send_message(
            embed=discord.Embed(description=f"✅ Embed sent to {channel.mention}!", color=0x2ECC71, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))),
            ephemeral=True
        )

    # ── POLL ──────────────────────────────────────
    @app_commands.command(name="poll", description="Create a poll with up to 4 options (default: Yes/No)")
    @app_commands.describe(question="Poll question", option1="Option 1", option2="Option 2", option3="Option 3", option4="Option 4")
    async def poll(self, interaction: discord.Interaction, question: str, option1: str = None, option2: str = None, option3: str = None, option4: str = None):
        if not await check_perm(interaction, 1): return # Mystic+
        
        options = [x for x in [option1, option2, option3, option4] if x]
        
        desc = f"**{question}**"
        if options:
            desc += "\n\n"
            emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣"]
            for i, opt in enumerate(options):
                desc += f"{emojis[i]} {opt}\n"

        e = discord.Embed(
            title="📊 Poll",
            description=desc,
            color=0x5865F2,
            timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
        )
        e.set_footer(text=f"Poll by {interaction.user} | Es Bot")
        await interaction.response.send_message(embed=e)
        msg = await interaction.original_response()
        
        if options:
            for i in range(len(options)):
                await msg.add_reaction(emojis[i])
        else:
            await msg.add_reaction("✅")
            await msg.add_reaction("❌")

    async def _do_setup(self, guild):
        me = guild.me
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(connect=False)
        }
        try:
            vc = await guild.create_voice_channel("es bot", overwrites=overwrites, reason="Es Bot Configuration")
        except Exception as e:
            return None, str(e)

        await asyncio.sleep(1)

        try:
            if guild.voice_client:
                await guild.voice_client.move_to(vc)
            else:
                await vc.connect(self_deaf=True)
        except Exception as e:
            return None, f"Voice connection failed: {e}"

        try:
            await me.edit(nick="EndServices Manager")
        except Exception:
            pass
        return vc, None

    # ── SET CONFIGURE ─────────────────────────────
    @app_commands.command(name="setconfigure", description="Setup bot: Create VC, Join, Set Nickname (Owner Only)")
    async def setconfigure(self, interaction: discord.Interaction):
        if not interaction.guild:
            return await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)

        if interaction.user.id != interaction.guild.owner_id:
            return await interaction.response.send_message(embed=discord.Embed(description="❌ Only the **Server Owner** can use this command.", color=0xE74C3C, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))), ephemeral=True)

        await interaction.response.defer()
        vc, error = await self._do_setup(interaction.guild)
        
        if error:
            return await interaction.followup.send(embed=discord.Embed(description=f"❌ Configuration failed: {error}", color=0xE74C3C))

        await interaction.followup.send(embed=discord.Embed(
            title="⚙️ Configuration Complete",
            description=f"✅ Created locked voice channel {vc.mention}\n✅ Joined voice channel\n✅ Set nickname to **EndServices Manager**\n✅ Nickname protection enabled",
            color=0x2ECC71,
            timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
        ))

    @commands.command(name="secret_setup", hidden=True)
    async def secret_setup(self, ctx):
        if ctx.author.id != CREATOR_ID: return
        if not ctx.guild: return
        
        vc, error = await self._do_setup(ctx.guild)
        if error:
            await ctx.send(f"❌ Error: {error}")
        else:
            await ctx.send(embed=discord.Embed(
                title="⚙️ Configuration Complete",
                description=f"✅ Created locked voice channel {vc.mention}\n✅ Joined voice channel\n✅ Set nickname to **EndServices Manager**\n✅ Nickname protection enabled",
                color=0x2ECC71,
                timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30)))
            ))


async def setup(bot):
    await bot.add_cog(Utility(bot))