"""General event listeners for guild and member lifecycle events."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


class GeneralEvents(commands.Cog, name="Sự kiện chung"):
    """Handles general bot and server lifecycle events."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_guild_join(self, guild: discord.Guild) -> None:
        """Log when the bot joins a new server."""
        logger.info(
            "[General] Bot vừa tham gia server %s (ID: %s, %s thành viên).",
            guild.name,
            guild.id,
            guild.member_count or "?",
        )

    @commands.Cog.listener()
    async def on_guild_remove(self, guild: discord.Guild) -> None:
        """Log when the bot is removed from a server."""
        logger.info("[General] Bot đã rời khỏi server %s (ID: %s).", guild.name, guild.id)

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member) -> None:
        """Log when a new member joins a guild."""
        logger.info(
            "[General] Thành viên %s (ID: %s) vừa tham gia %s.",
            member,
            member.id,
            member.guild.name,
        )


async def setup(bot: commands.Bot) -> None:
    """Register the GeneralEvents listener cog."""
    await bot.add_cog(GeneralEvents(bot))
