import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta, timezone
import asyncio
import json
import os

WARNINGS_FILE = "warnings.json"
RANKS_FILE = "ranks.json"
CREATOR_ID = 1425556590161039370

def load_warnings():
    if not os.path.exists(WARNINGS_FILE):
        return {}
    try:
        with open(WARNINGS_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_warnings(warnings):
    with open(WARNINGS_FILE, "w") as f:
        json.dump(warnings, f, indent=4)

def load_ranks():
    if not os.path.exists(RANKS_FILE):
        return {"devil": [], "mystic": []}
    try:
        with open(RANKS_FILE, "r") as f:
            return json.load(f)
    except:
        return {"devil": [], "mystic": []}

def save_ranks(ranks):
    with open(RANKS_FILE, "w") as f:
        json.dump(ranks, f, indent=4)

async def check_perm(interaction, min_level):
    # 1 = Mystic, 2 = Devil, 3 = Creator
    if interaction.user.id == CREATOR_ID: return True
    
    ranks = load_ranks()
    user_level = 0
    if interaction.user.id in ranks.get("devil", []): user_level = 2
    elif interaction.user.id in ranks.get("mystic", []): user_level = 1
    
    if user_level >= min_level: return True
    
    req = "Mystic" if min_level == 1 else "Devil"
    await interaction.response.send_message(embed=mod_embed("❌ Access Denied", f"You need **{req}** rank or higher.", 0xE74C3C), ephemeral=True)
    return False

def mod_embed(title, description, color=0x9B59B6):
    e = discord.Embed(title=title, description=description, color=color, timestamp=datetime.now(timezone(timedelta(hours=3, minutes=30))))
    e.set_footer(text="Es Bot | Moderation")
    return e

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # ── RANK MANAGEMENT (Creator Only) ────────────
    @app_commands.command(name="setrank", description="Manage bot ranks (Creator Only)")
    @app_commands.choices(rank=[
        app_commands.Choice(name="Devil (High Perms)", value="devil"),
        app_commands.Choice(name="Mystic (Medium Perms)", value="mystic"),
        app_commands.Choice(name="Remove Rank", value="remove")
    ])
    async def setrank(self, interaction: discord.Interaction, member: discord.Member, rank: str):
        if interaction.user.id != CREATOR_ID:
            return await interaction.response.send_message("❌ Only the Creator can use this.", ephemeral=True)
        
        data = load_ranks()
        if member.id in data.get("devil", []): data["devil"].remove(member.id)
        if member.id in data.get("mystic", []): data["mystic"].remove(member.id)

        if rank != "remove":
            if rank not in data: data[rank] = []
            data[rank].append(member.id)
            await interaction.response.send_message(embed=mod_embed("👑 Rank Updated", f"**{member.mention}** is now a **{rank.title()}**.", 0xF1C40F))
        else:
            await interaction.response.send_message(embed=mod_embed("👑 Rank Removed", f"Removed ranks from **{member.mention}**.", 0xF1C40F))
        save_ranks(data)

    # ── BAN ──────────────────────────────────────
    @app_commands.command(name="ban", description="Ban a member from the server")
    @app_commands.describe(member="Member to ban", reason="Reason for ban", delete_days="Delete messages (days)")
    async def ban(self, interaction: discord.Interaction, member: discord.Member,
                  reason: str = "No reason provided", delete_days: int = 0):
        if not await check_perm(interaction, 2): return # Devil+
        if member.top_role >= interaction.user.top_role:
            return await interaction.response.send_message(
                embed=mod_embed("❌ Permission Error", "You can't ban someone with equal or higher role.", 0xE74C3C), ephemeral=True)
        try:
            await member.send(embed=mod_embed("🔨 You've Been Banned",
                f"You were banned from **{interaction.guild.name}**\n**Reason:** {reason}", 0xE74C3C))
        except Exception: pass
        await member.ban(reason=f"{interaction.user} | {reason}", delete_message_days=delete_days)
        await interaction.response.send_message(embed=mod_embed(
            "🔨 Member Banned",
            f"**User:** {member.mention} (`{member}`)\n**Reason:** {reason}\n**Moderator:** {interaction.user.mention}"
        ))

    # ── UNBAN ─────────────────────────────────────
    @app_commands.command(name="unban", description="Unban a user by ID")
    @app_commands.describe(user_id="User ID to unban", reason="Reason")
    async def unban(self, interaction: discord.Interaction, user_id: str, reason: str = "No reason provided"):
        if not await check_perm(interaction, 2): return # Devil+
        try:
            user = await self.bot.fetch_user(int(user_id))
            await interaction.guild.unban(user, reason=reason)
            await interaction.response.send_message(embed=mod_embed(
                "✅ Member Unbanned",
                f"**User:** `{user}`\n**Reason:** {reason}\n**Moderator:** {interaction.user.mention}", 0x2ECC71
            ))
        except Exception as e:
            await interaction.response.send_message(
                embed=mod_embed("❌ Error", f"Could not unban: {e}", 0xE74C3C), ephemeral=True)

    # ── KICK ──────────────────────────────────────
    @app_commands.command(name="kick", description="Kick a member from the server")
    @app_commands.describe(member="Member to kick", reason="Reason for kick")
    async def kick(self, interaction: discord.Interaction, member: discord.Member,
                   reason: str = "No reason provided"):
        if not await check_perm(interaction, 2): return # Devil+
        if member.top_role >= interaction.user.top_role:
            return await interaction.response.send_message(
                embed=mod_embed("❌ Permission Error", "You can't kick someone with equal or higher role.", 0xE74C3C), ephemeral=True)
        try:
            await member.send(embed=mod_embed("👢 You've Been Kicked",
                f"You were kicked from **{interaction.guild.name}**\n**Reason:** {reason}", 0xF39C12))
        except Exception: pass
        await member.kick(reason=f"{interaction.user} | {reason}")
        await interaction.response.send_message(embed=mod_embed(
            "👢 Member Kicked",
            f"**User:** {member.mention} (`{member}`)\n**Reason:** {reason}\n**Moderator:** {interaction.user.mention}"
        ))

    # ── TIMEOUT / MUTE ────────────────────────────
    @app_commands.command(name="timeout", description="Timeout (mute) a member")
    @app_commands.describe(member="Member to timeout", duration="Duration in minutes", reason="Reason")
    async def timeout(self, interaction: discord.Interaction, member: discord.Member,
                      duration: int = 10, reason: str = "No reason provided"):
        if not await check_perm(interaction, 1): return # Mystic+
        until = datetime.now(timezone.utc) + timedelta(minutes=duration)
        await member.timeout(until, reason=reason)
        await interaction.response.send_message(embed=mod_embed(
            "⏱️ Member Timed Out",
            f"**User:** {member.mention}\n**Duration:** {duration} minutes\n**Reason:** {reason}\n**Moderator:** {interaction.user.mention}"
        ))

    # ── UNTIMEOUT ─────────────────────────────────
    @app_commands.command(name="untimeout", description="Remove timeout from a member")
    async def untimeout(self, interaction: discord.Interaction, member: discord.Member):
        if not await check_perm(interaction, 1): return # Mystic+
        await member.timeout(None)
        await interaction.response.send_message(embed=mod_embed(
            "✅ Timeout Removed", f"**User:** {member.mention}\n**Moderator:** {interaction.user.mention}", 0x2ECC71))

    # ── CLEAR ─────────────────────────────────────
    @app_commands.command(name="clear", description="Delete messages in bulk")
    @app_commands.describe(amount="Number of messages to delete (1-100)")
    async def clear(self, interaction: discord.Interaction, amount: int):
        if not await check_perm(interaction, 1): return # Mystic+
        if not 1 <= amount <= 100:
            return await interaction.response.send_message(
                embed=mod_embed("❌ Invalid Amount", "Amount must be between 1 and 100.", 0xE74C3C), ephemeral=True)
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        msg = await interaction.followup.send(embed=mod_embed(
            "🧹 Messages Cleared",
            f"Deleted **{len(deleted)}** messages.\n**Channel:** {interaction.channel.mention}", 0x2ECC71
        ))
        await asyncio.sleep(4)
        await msg.delete()

    # ── WARN ──────────────────────────────────────
    @app_commands.command(name="warn", description="Warn a member")
    @app_commands.describe(member="Member to warn", reason="Reason for warning")
    async def warn(self, interaction: discord.Interaction, member: discord.Member,
                   reason: str = "No reason provided"):
        if not await check_perm(interaction, 1): return # Mystic+
        warnings = load_warnings()
        gid = str(interaction.guild.id)
        uid = str(member.id)

        if gid not in warnings: warnings[gid] = {}
        if uid not in warnings[gid]: warnings[gid][uid] = []

        warnings[gid][uid].append({
            "mod": interaction.user.name,
            "reason": reason,
            "date": datetime.now(timezone(timedelta(hours=3, minutes=30))).strftime("%Y-%m-%d %H:%M:%S")
        })
        save_warnings(warnings)
        
        count = len(warnings[gid][uid])

        try:
            await member.send(embed=mod_embed("⚠️ Warning Received",
                f"You received a warning in **{interaction.guild.name}**\n**Reason:** {reason}\n**Total Warnings:** {count}", 0xF1C40F))
        except Exception: pass
        await interaction.response.send_message(embed=mod_embed(
            "⚠️ Member Warned",
            f"**User:** {member.mention}\n**Reason:** {reason}\n**Moderator:** {interaction.user.mention}\n**Total Warnings:** {count}", 0xF1C40F
        ))

    # ── WARNINGS ──────────────────────────────────
    @app_commands.command(name="warnings", description="View a member's warnings")
    @app_commands.describe(member="Member to check")
    async def warnings(self, interaction: discord.Interaction, member: discord.Member):
        if not await check_perm(interaction, 1): return # Mystic+
        warnings = load_warnings()
        gid = str(interaction.guild.id)
        uid = str(member.id)
        user_warnings = warnings.get(gid, {}).get(uid, [])
        
        if not user_warnings:
            return await interaction.response.send_message(embed=mod_embed("⚠️ Warnings", f"{member.mention} has no warnings.", 0x2ECC71))
        
        desc = ""
        for i, w in enumerate(user_warnings, 1):
            desc += f"**{i}.** `{w['date']}` - **{w['mod']}**: {w['reason']}\n"
            
        e = mod_embed(f"⚠️ Warnings for {member.display_name}", desc[:4096], 0xF1C40F)
        await interaction.response.send_message(embed=e)

    # ── LOCK / UNLOCK CHANNEL ─────────────────────
    @app_commands.command(name="lock", description="Lock the current channel")
    async def lock(self, interaction: discord.Interaction):
        if not await check_perm(interaction, 2): return # Devil+
        overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = False
        await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
        await interaction.response.send_message(embed=mod_embed("🔒 Channel Locked",
            f"{interaction.channel.mention} has been locked.\n**Moderator:** {interaction.user.mention}"))

    @app_commands.command(name="unlock", description="Unlock the current channel")
    async def unlock(self, interaction: discord.Interaction):
        if not await check_perm(interaction, 2): return # Devil+
        overwrite = interaction.channel.overwrites_for(interaction.guild.default_role)
        overwrite.send_messages = True
        await interaction.channel.set_permissions(interaction.guild.default_role, overwrite=overwrite)
        await interaction.response.send_message(embed=mod_embed("🔓 Channel Unlocked",
            f"{interaction.channel.mention} has been unlocked.\n**Moderator:** {interaction.user.mention}", 0x2ECC71))

    # ── SLOWMODE ──────────────────────────────────
    @app_commands.command(name="slowmode", description="Set slowmode in current channel")
    @app_commands.describe(seconds="Slowmode delay in seconds (0 to disable)")
    async def slowmode(self, interaction: discord.Interaction, seconds: int):
        if not await check_perm(interaction, 2): return # Devil+
        await interaction.channel.edit(slowmode_delay=seconds)
        status = f"Set to **{seconds}s**" if seconds > 0 else "**Disabled**"
        await interaction.response.send_message(embed=mod_embed(
            "🐢 Slowmode Updated", f"Slowmode in {interaction.channel.mention}: {status}", 0x3498DB))

    # ── NICK ──────────────────────────────────────
    @app_commands.command(name="nick", description="Change a member's nickname")
    @app_commands.describe(member="Target member", nickname="New nickname (leave blank to reset)")
    async def nick(self, interaction: discord.Interaction, member: discord.Member,
                   nickname: str = None):
        if not await check_perm(interaction, 1): return # Mystic+
        old = member.display_name
        await member.edit(nick=nickname)
        await interaction.response.send_message(embed=mod_embed(
            "✏️ Nickname Changed",
            f"**User:** {member.mention}\n**Before:** {old}\n**After:** {nickname or member.name}", 0x3498DB
        ))

    # ── ROLE ──────────────────────────────────────
    @app_commands.command(name="role", description="Add or remove a role from a member")
    @app_commands.describe(member="Target member", role="Role to add/remove")
    async def role(self, interaction: discord.Interaction, member: discord.Member, role: discord.Role):
        if not await check_perm(interaction, 2): return # Devil+
        if role in member.roles:
            await member.remove_roles(role)
            action = f"Removed **{role.mention}** from {member.mention}"
            color = 0xE74C3C
        else:
            await member.add_roles(role)
            action = f"Added **{role.mention}** to {member.mention}"
            color = 0x2ECC71
        await interaction.response.send_message(embed=mod_embed("🎭 Role Updated", action, color))


async def setup(bot):
    await bot.add_cog(Moderation(bot))