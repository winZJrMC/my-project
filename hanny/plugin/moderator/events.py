"""Moderator event listeners for logging and handling moderation-related events."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


class ModeratorEvents(commands.Cog, name="Sự kiện quản trị"):
    """Handles all moderation-related Discord gateway events."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_member_ban(
        self,
        guild: discord.Guild,
        user: discord.User | discord.Member,
    ) -> None:
        """Log when a user is banned from a guild."""
        logger.info("[Moderator] %s (ID: %s) đã bị ban khỏi %s.", user, user.id, guild.name)

    @commands.Cog.listener()
    async def on_member_unban(
        self,
        guild: discord.Guild,
        user: discord.User,
    ) -> None:
        """Log when a user is unbanned from a guild."""
        logger.info("[Moderator] %s (ID: %s) đã được gỡ ban ở %s.", user, user.id, guild.name)

    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member) -> None:
        """Log when a member leaves or is kicked from a guild."""
        logger.info(
            "[Moderator] %s (ID: %s) đã rời hoặc bị kick khỏi %s.",
            member,
            member.id,
            member.guild.name,
        )

    @commands.Cog.listener()
    async def on_member_update(
        self,
        before: discord.Member,
        after: discord.Member,
    ) -> None:
        """Log timeout changes applied to or removed from a guild member."""
        if before.timed_out_until == after.timed_out_until:
            return

        if after.timed_out_until is not None:
            logger.info(
                "[Moderator] %s (ID: %s) bị timeout đến %s trong %s.",
                after,
                after.id,
                after.timed_out_until.isoformat(),
                after.guild.name,
            )
        else:
            logger.info(
                "[Moderator] %s (ID: %s) đã hết hoặc được gỡ timeout trong %s.",
                after,
                after.id,
                after.guild.name,
            )

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message) -> None:
        """Log deleted user messages inside guilds."""
        if message.guild is None or message.author.bot:
            return
        logger.debug(
            "[Moderator] Tin nhắn của %s đã bị xoá tại #%s (%s).",
            message.author,
            message.channel,
            message.guild.name,
        )

    @commands.Cog.listener()
    async def on_bulk_message_delete(self, messages: list[discord.Message]) -> None:
        """Log bulk message deletion events."""
        if not messages:
            return
        sample = messages[0]
        guild_name = sample.guild.name if sample.guild else "DM"
        logger.info(
            "[Moderator] Đã xoá hàng loạt %d tin nhắn tại #%s (%s).",
            len(messages),
            sample.channel,
            guild_name,
        )


async def setup(bot: commands.Bot) -> None:
    """Register the ModeratorEvents listener cog."""
    await bot.add_cog(ModeratorEvents(bot))
