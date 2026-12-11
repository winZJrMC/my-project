"""Server moderation slash commands with permission and hierarchy guards."""

from __future__ import annotations

from datetime import timedelta

import discord
from discord import app_commands
from discord.ext import commands

from .events import setup as setup_events

MAX_CLEAR_MESSAGES = 100
MAX_TIMEOUT_MINUTES = 40320  # Discord API limit: 28 days


class ModerationCog(commands.Cog, name="Quản trị"):
    """Commands for server moderators (clear, timeout, kick, ban)."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @staticmethod
    def _validate_target(
        interaction: discord.Interaction,
        target: discord.Member,
    ) -> str | None:
        """Return an error reason if target cannot be moderated, else None."""
        guild = interaction.guild
        actor = interaction.user
        if guild is None or not isinstance(actor, discord.Member):
            return "Lệnh này chỉ sử dụng được trong server."
        if target.id == actor.id:
            return "Bạn không thể thực hiện hành động này lên chính mình."
        if target.id == guild.owner_id:
            return "Không thể thực hiện hành động này lên chủ server."
        if guild.me and target.top_role >= guild.me.top_role:
            return "Role của thành viên này cao hơn hoặc bằng role cao nhất của bot."
        if actor.id != guild.owner_id and target.top_role >= actor.top_role:
            return "Bạn không thể thao tác với thành viên có role cao hơn hoặc bằng bạn."
        return None

    @app_commands.command(name="clear", description="Xoá hàng loạt tin nhắn trong kênh.")
    @app_commands.describe(amount="Số lượng tin nhắn muốn xoá (1 - 100)")
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(manage_messages=True)
    @app_commands.checks.bot_has_permissions(manage_messages=True)
    async def clear(
        self,
        interaction: discord.Interaction,
        amount: app_commands.Range[int, 1, MAX_CLEAR_MESSAGES],
    ) -> None:
        """Purge up to 100 recent messages from the current text channel."""
        channel = interaction.channel
        if not isinstance(channel, discord.TextChannel):
            await interaction.response.send_message(
                "Lệnh này chỉ hỗ trợ trong kênh văn bản thông thường.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)
        deleted = await channel.purge(limit=amount)
        await interaction.followup.send(
            f"Đã xoá **{len(deleted)}** tin nhắn.",
            ephemeral=True,
        )

    @app_commands.command(name="timeout", description="Tạm khoá chat thành viên trong một khoảng thời gian.")
    @app_commands.describe(
        member="Thành viên cần timeout",
        minutes="Số phút timeout (1 - 40320)",
        reason="Lý do timeout",
    )
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(moderate_members=True)
    @app_commands.checks.bot_has_permissions(moderate_members=True)
    async def timeout(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        minutes: app_commands.Range[int, 1, MAX_TIMEOUT_MINUTES],
        reason: str = "Không có lý do",
    ) -> None:
        """Apply a Discord timeout to a guild member."""
        error = self._validate_target(interaction, member)
        if error is not None:
            await interaction.response.send_message(error, ephemeral=True)
            return

        duration = timedelta(minutes=minutes)
        await member.timeout(duration, reason=reason)
        await interaction.response.send_message(
            f"🔇 Đã timeout {member.mention} trong **{minutes} phút**. Lý do: {reason}"
        )

    @app_commands.command(name="kick", description="Đuổi một thành viên khỏi server.")
    @app_commands.describe(member="Thành viên cần kick", reason="Lý do kick")
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(kick_members=True)
    @app_commands.checks.bot_has_permissions(kick_members=True)
    async def kick(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        reason: str = "Không có lý do",
    ) -> None:
        """Kick a member from the server after hierarchy validation."""
        error = self._validate_target(interaction, member)
        if error is not None:
            await interaction.response.send_message(error, ephemeral=True)
            return

        await member.kick(reason=reason)
        await interaction.response.send_message(
            f"👢 Đã kick **{member}** khỏi server. Lý do: {reason}"
        )

    @app_commands.command(name="ban", description="Cấm một thành viên khỏi server.")
    @app_commands.describe(member="Thành viên cần ban", reason="Lý do ban")
    @app_commands.guild_only()
    @app_commands.checks.has_permissions(ban_members=True)
    @app_commands.checks.bot_has_permissions(ban_members=True)
    async def ban(
        self,
        interaction: discord.Interaction,
        member: discord.Member,
        reason: str = "Không có lý do",
    ) -> None:
        """Ban a member from the server after hierarchy validation."""
        error = self._validate_target(interaction, member)
        if error is not None:
            await interaction.response.send_message(error, ephemeral=True)
            return

        await member.ban(reason=reason)
        await interaction.response.send_message(
            f"🔨 Đã ban **{member}** khỏi server. Lý do: {reason}"
        )


async def setup(bot: commands.Bot) -> None:
    """Register the moderator commands and event listeners."""
    await bot.add_cog(ModerationCog(bot))
    await setup_events(bot)
