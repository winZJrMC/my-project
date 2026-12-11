"""Fun plugin event listeners."""

from __future__ import annotations

import logging

import discord
from discord.ext import commands

logger = logging.getLogger(__name__)


class FunEvents(commands.Cog, name="Sự kiện giải trí"):
    """Handles events related to interactive and fun Components v2 features."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.Cog.listener()
    async def on_interaction(self, interaction: discord.Interaction) -> None:
        """Log component interactions routed through fun plugin views."""
        if interaction.type is discord.InteractionType.component:
            logger.debug(
                "[Fun] Component interaction from %s (ID: %s).",
                interaction.user,
                interaction.user.id,
            )


async def setup(bot: commands.Bot) -> None:
    """Register the FunEvents listener cog."""
    await bot.add_cog(FunEvents(bot))
