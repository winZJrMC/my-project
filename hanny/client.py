"""Core Discord bot client setup, plugin loading, and global error handling."""

from __future__ import annotations

import logging

import discord
from discord import app_commands
from discord.ext import commands

from hanny.config import BotConfig
from hanny.plugin import discover_plugin_extensions
from hanny.ui import build_notice_view, reply_v2, send_notice

logger = logging.getLogger(__name__)


class DiscordBot(commands.Bot):
    """Custom Discord bot with automatic plugin discovery and slash command syncing."""

    def __init__(self, config: BotConfig) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True

        super().__init__(
            command_prefix=commands.when_mentioned_or(config.command_prefix),
            intents=intents,
            help_command=None,
        )
        self.config = config
        self.tree.on_error = self.on_app_command_error

    async def setup_hook(self) -> None:
        """Load all plugins and synchronize application (slash) commands."""
        await self._load_plugins()

        if self.config.guild_id is not None:
            guild = discord.Object(id=self.config.guild_id)
            self.tree.copy_global_to(guild=guild)
            synced = await self.tree.sync(guild=guild)
            logger.info(
                "Đã đồng bộ %d slash command tới guild %s.",
                len(synced),
                self.config.guild_id,
            )
        else:
            synced = await self.tree.sync()
            logger.info("Đã đồng bộ %d slash command toàn cầu.", len(synced))

    async def _load_plugins(self) -> None:
        """Discover and load every plugin package inside ``hanny/plugin``."""
        for extension in discover_plugin_extensions():
            await self.load_extension(extension)
            logger.info("Đã tải plugin: %s", extension)

    async def on_ready(self) -> None:
        """Log connection info and set bot activity status."""
        if self.user is None:
            return
        logger.info(
            "Bot đã đăng nhập với tên %s (ID: %s) | Đang ở %d server.",
            self.user,
            self.user.id,
            len(self.guilds),
        )
        activity = discord.Activity(
            type=discord.ActivityType.listening,
            name="/help",
        )
        await self.change_presence(status=discord.Status.online, activity=activity)

    async def on_command_error(
        self,
        ctx: commands.Context[DiscordBot],
        error: commands.CommandError,
    ) -> None:
        """Handle prefix command errors cleanly using Components v2 layouts."""
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingPermissions):
            message = "Bạn không có quyền sử dụng lệnh này."
        elif isinstance(error, commands.BotMissingPermissions):
            message = "Bot thiếu quyền để thực hiện lệnh này."
        elif isinstance(error, commands.UserInputError):
            message = f"Tham số không hợp lệ: {error}"
        else:
            logger.exception("Lỗi ở prefix command %s: %s", ctx.command, error)
            message = "Đã xảy ra lỗi khi xử lý lệnh."

        view = build_notice_view(
            message,
            title="Không thể thực hiện lệnh",
            accent_colour=discord.Colour.red(),
        )
        await reply_v2(ctx, view, delete_after=10)

    async def on_app_command_error(
        self,
        interaction: discord.Interaction,
        error: app_commands.AppCommandError,
    ) -> None:
        """Handle slash command errors consistently using Components v2 layouts."""
        message = self._format_app_error(error)
        if message is None:
            logger.exception("Lỗi không mong muốn ở slash command: %s", error)
            message = "Đã xảy ra lỗi nội bộ khi thực hiện lệnh."

        await send_notice(
            interaction,
            message,
            title="Lỗi thực thi lệnh",
            accent_colour=discord.Colour.red(),
            ephemeral=True,
        )

    @staticmethod
    def _format_app_error(error: app_commands.AppCommandError) -> str | None:
        if isinstance(error, app_commands.MissingPermissions):
            return "Bạn không có đủ quyền hạn để dùng lệnh này."
        if isinstance(error, app_commands.BotMissingPermissions):
            return "Bot không có đủ quyền hạn để thực hiện hành động này."
        if isinstance(error, app_commands.CommandOnCooldown):
            return f"Lệnh đang hồi chiêu, thử lại sau {error.retry_after:.1f} giây."
        if isinstance(error, app_commands.CheckFailure):
            return "Bạn không đáp ứng điều kiện để dùng lệnh này."
        return None
