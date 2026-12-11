"""Fun plugin event listeners (e.g., reaction tracking for polls)."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


class FunEvents(commands.Cog, name="Sự kiện giải trí"):
    """Handles events related to interactive and fun commands."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_raw_reaction_add(
        self,
        payload: discord.RawReactionActionEvent,
    ) -> None:
        """Track user reactions while ignoring the bot's own reactions."""
        if self.bot.user is not None and payload.user_id == self.bot.user.id:
            return
        logger.debug(
            "[Fun] User %s reacted %s on message %s.",
            payload.user_id,
            payload.emoji,
            payload.message_id,
        )


async def setup(bot: commands.Bot) -> None:
    """Register the FunEvents listener cog."""
    await bot.add_cog(FunEvents(bot))
