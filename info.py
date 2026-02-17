import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import json
import os

RANKS_FILE = "ranks.json"
LEVELS_FILE = "levels.json"
CREATOR_ID = 1425556590161039370

def modern_embed(title=None, description=None, color=0x5865F2):
    e = discord.Embed(title=title, description=description, color=color, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30))))
    e.set_footer(text="Es Bot")
    return e

class Info(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _userinfo_logic(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        user = await self.bot.fetch_user(member.id) # Fetch for banner
        
        rank = "Undefined"
        if member.id == CREATOR_ID:
            rank = "Creator"
        elif os.path.exists(RANKS_FILE):
            try:
                with open(RANKS_FILE, "r") as f:
                    data = json.load(f)
                if member.id in data.get("devil", []): rank = "Devil"
                elif member.id in data.get("mystic", []): rank = "Mystic"
            except: pass

        e = discord.Embed(description=f"## 👤 {member.mention}", color=member.color if member.color.value != 0 else 0x5865F2)
        e.set_author(name=f"{member.name}", icon_url=member.display_avatar.url)
        e.set_thumbnail(url=member.display_avatar.url)
        if user.banner:
            e.set_image(url=user.banner.url)

        e.add_field(name="📂 Identity", value=f"> **ID:** `{member.id}`\n> **Rank:** `{rank}`\n> **Bot:** `{'Yes' if member.bot else 'No'}`", inline=True)
        e.add_field(name="📅 Timeline", value=f"> **Created:** <t:{int(member.created_at.timestamp())}:R>\n> **Joined:** <t:{int(member.joined_at.timestamp())}:R>", inline=True)
        
        roles = [r.mention for r in member.roles[1:]]
        roles_display = " ".join(roles[:5]) + (f" (+{len(roles)-5} more)" if len(roles) > 5 else "") if roles else "No roles"
        
        e.add_field(name="🛡️ Profile", value=f"> **Top Role:** {member.top_role.mention}\n> **Roles:** {roles_display}", inline=False)
        
        e.set_footer(text=f"Requested by {interaction.user.name}", icon_url=interaction.user.display_avatar.url)
        e.timestamp = datetime.now(timezone(timedelta(hours=3, minutes=30)))
        await interaction.response.send_message(embed=e, ephemeral=True)

    # ── USER INFO ─────────────────────────────────
    @app_commands.command(name="userinfo", description="Get detailed info about a user")
    @app_commands.describe(member="Member to get info about")
    async def userinfo(self, interaction: discord.Interaction, member: discord.Member = None):
        await self._userinfo_logic(interaction, member)

    @app_commands.command(name="whois", description="Get detailed info about a user (Alias)")
    @app_commands.describe(member="Member to get info about")
    async def whois(self, interaction: discord.Interaction, member: discord.Member = None):
        await self._userinfo_logic(interaction, member)

    # ── SERVER INFO ───────────────────────────────
    @app_commands.command(name="serverinfo", description="Get detailed server information")
    async def serverinfo(self, interaction: discord.Interaction):
        g = interaction.guild
        if not g:
            await interaction.response.send_message("This command can only be used in a server.", ephemeral=True)
            return
        e = discord.Embed(description=f"## 🌐 {g.name}", color=0x5865F2)
        if g.icon: e.set_thumbnail(url=g.icon.url)
        if g.banner: e.set_image(url=g.banner.url)

        e.add_field(name="📊 Statistics", value=f"```yml\nMembers:  {g.member_count}\nRoles:    {len(g.roles)}\nChannels: {len(g.channels)}\nEmojis:   {len(g.emojis)}\n```", inline=False)
        
        e.add_field(name="👑 Ownership", value=f"> **Owner:** {g.owner.mention}\n> **Created:** <t:{int(g.created_at.timestamp())}:R>", inline=True)
        e.add_field(name="🚀 Status", value=f"> **Boosts:** Level {g.premium_tier} ({g.premium_subscription_count})\n> **Security:** {str(g.verification_level).title()}", inline=True)
        
        e.set_footer(text=f"ID: {g.id}")
        e.timestamp = datetime.now(timezone(timedelta(hours=3, minutes=30)))
        await interaction.response.send_message(embed=e, ephemeral=True)

    # ── DASHBOARD ─────────────────────────────────
    @app_commands.command(name="dashboard", description="Show live server statistics")
    async def dashboard(self, interaction: discord.Interaction):
        g = interaction.guild
        bots = sum(1 for m in g.members if m.bot)
        humans = g.member_count - bots

        e = modern_embed(title=f"📊 {g.name} Dashboard")
        if g.icon: e.set_thumbnail(url=g.icon.url)
        if g.banner: e.set_image(url=g.banner.url)
        
        e.add_field(name="👥 Population", value=f"> **Total:** `{g.member_count}`\n> **Humans:** `{humans}`\n> **Bots:** `{bots}`", inline=True)
        e.add_field(name="💬 Channels", value=f"> **Text:** `{len(g.text_channels)}`\n> **Voice:** `{len(g.voice_channels)}`\n> **Categories:** `{len(g.categories)}`", inline=True)
        e.add_field(name="🛡️ Security", value=f"> **Level:** `{str(g.verification_level).title()}`\n> **Roles:** `{len(g.roles)}`\n> **Emojis:** `{len(g.emojis)}`", inline=True)
        e.add_field(name="🚀 Boost Status", value=f"> **Tier:** `{g.premium_tier}`\n> **Boosts:** `{g.premium_subscription_count}`", inline=True)
        
        await interaction.response.send_message(embed=e, ephemeral=True)

    # ── ROLE INFO ─────────────────────────────────
    @app_commands.command(name="roleinfo", description="Get detailed info about a role")
    @app_commands.describe(role="The role to get info about")
    async def roleinfo(self, interaction: discord.Interaction, role: discord.Role):
        e = modern_embed(description=f"## 🎭 {role.mention}")
        e.color = role.color if role.color.value != 0 else 0x2B2D31
        
        e.add_field(name="📂 Details", value=f"> **ID:** `{role.id}`\n> **Color:** `{str(role.color).upper()}`\n> **Members:** `{len(role.members)}`", inline=True)
        e.add_field(name="⚙️ Settings", value=f"> **Hoisted:** `{'Yes' if role.hoist else 'No'}`\n> **Mentionable:** `{'Yes' if role.mentionable else 'No'}`\n> **Created:** <t:{int(role.created_at.timestamp())}:R>", inline=True)

        permissions = [perm.replace('_', ' ').title() for perm, value in role.permissions if value]
        perm_str = ", ".join(permissions) if permissions else "No specific permissions"
        if len(perm_str) > 1024:
            perm_str = f"{len(permissions)} permissions - too many to list."

        e.add_field(name=f"🔐 Permissions ({len(permissions)})", value=f"```{perm_str}```", inline=False)
        await interaction.response.send_message(embed=e, ephemeral=True)

    # ── AVATAR ────────────────────────────────────
    @app_commands.command(name="avatar", description="Get a user's avatar")
    @app_commands.describe(member="Target member")
    async def avatar(self, interaction: discord.Interaction, member: discord.Member = None):
        member = member or interaction.user
        e = modern_embed(title=f"🖼️ {member.display_name}'s Avatar")
        e.set_image(url=member.display_avatar.with_size(1024).url)
        await interaction.response.send_message(embed=e)

    # ── PING ──────────────────────────────────────
    @app_commands.command(name="ping", description="Check the bot's latency")
    async def ping(self, interaction: discord.Interaction):
        start = datetime.now()
        await interaction.response.defer()
        end = datetime.now()
        
        api_ms = round((end - start).total_seconds() * 1000)
        ws_ms = round(self.bot.latency * 1000)
        
        color = 0x2ECC71 if ws_ms < 100 else 0xF1C40F if ws_ms < 200 else 0xE74C3C
        
        e = modern_embed(title="📶 Connection Metrics", color=color)
        e.add_field(name="📡 Gateway (WS)", value=f"```yaml\n{ws_ms} ms\n```", inline=True)
        e.add_field(name="⚡ REST API", value=f"```yaml\n{api_ms} ms\n```", inline=True)
        
        await interaction.followup.send(embed=e)

    # ── LEADERBOARD ───────────────────────────────
    @app_commands.command(name="top", description="Show the top 5 most active users")
    async def top(self, interaction: discord.Interaction):
        if not os.path.exists(LEVELS_FILE):
            return await interaction.response.send_message(embed=modern_embed(title="🏆 Leaderboard", description="No activity recorded yet.", color=0xE74C3C), ephemeral=True)
            
        with open(LEVELS_FILE, "r") as f: data = json.load(f)
        
        sorted_data = sorted(data.items(), key=lambda x: x[1], reverse=True)[:5]
        
        desc = ""
        for i, (uid, count) in enumerate(sorted_data, 1):
            rank_emoji = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"][i-1]
            member = interaction.guild.get_member(int(uid))
            name = member.mention if member else f"Unknown ({uid})"
            desc += f"> {rank_emoji} **{name}** • `{count} msgs`\n"
            
        e = modern_embed(title="🏆 Server Leaderboard")
        e.description = f"## 📊 Top 5 Active Users\n{desc}"
        e.color = 0xF1C40F
        await interaction.response.send_message(embed=e)

    # ── HELP ──────────────────────────────────────
    @app_commands.command(name="help", description="Show all available commands")
    async def help(self, interaction: discord.Interaction):
        e = discord.Embed(title="⚡ Command Center", description="> *Select a category below to view commands.*", color=0x2B2D31)
        e.set_thumbnail(url=self.bot.user.display_avatar.url)

        e.add_field(name="🛡️ Moderation", inline=False, value=">>> `ban` `unban` `kick` `warn` `warnings`\n`timeout` `untimeout` `clear`\n`lock` `unlock` `slowmode` `nick` `role`")
        e.add_field(name="ℹ️ Information", inline=False, value=">>> `userinfo` `whois` `serverinfo` `dashboard`\n`roleinfo` `avatar` `ping` `help` `top`")
        e.add_field(name="⚙️ Utility", inline=False, value=">>> `announce` `embed` `poll`")
        
        e.set_footer(text="Es Bot")
        e.timestamp = datetime.now(timezone(timedelta(hours=3, minutes=30)))
        await interaction.response.send_message(embed=e)


async def setup(bot):
    await bot.add_cog(Info(bot))