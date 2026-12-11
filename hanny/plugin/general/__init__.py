"""General utility slash and prefix commands."""

from __future__ import annotations

import discord
from discord import app_commands
from discord.ext import commands

from .events import setup as setup_events


class GeneralCog(commands.Cog, name="Chung"):
    """Basic informational commands such as ping, help, and profile info."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.hybrid_command(name="ping", description="Kiểm tra độ trễ kết nối của bot.")
    async def ping(self, ctx: commands.Context[commands.Bot]) -> None:
        """Report current Discord WebSocket latency in milliseconds."""
        latency_ms = round(self.bot.latency * 1000)
        await ctx.reply(f"Pong! Độ trễ hiện tại: **{latency_ms}ms**")

    @app_commands.command(name="help", description="Xem danh sách các lệnh của bot.")
    async def help_command(self, interaction: discord.Interaction) -> None:
        """Display an embed summarizing all registered slash commands."""
        embed = discord.Embed(
            title="Danh sách lệnh",
            description="Dưới đây là các slash command hiện có:",
            color=discord.Color.blurple(),
        )
        for cmd in sorted(self.bot.tree.get_commands(), key=lambda c: c.name):
            embed.add_field(
                name=f"/{cmd.name}",
                value=cmd.description or "Không có mô tả",
                inline=False,
            )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="avatar", description="Xem ảnh đại diện của một thành viên.")
    @app_commands.describe(member="Thành viên muốn xem avatar (mặc định là chính bạn)")
    async def avatar(
        self,
        interaction: discord.Interaction,
        member: discord.User | None = None,
    ) -> None:
        """Send a high-resolution embed with the target user's avatar."""
        target = member or interaction.user
        embed = discord.Embed(
            title=f"Avatar của {target.display_name}",
            color=discord.Color.blue(),
        )
        embed.set_image(url=target.display_avatar.url)
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="userinfo", description="Xem thông tin chi tiết của thành viên.")
    @app_commands.describe(member="Thành viên cần xem thông tin (mặc định là chính bạn)")
    async def userinfo(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        """Show account metadata and server roles for a user or member."""
        target: discord.User | discord.Member = member or interaction.user
        embed = discord.Embed(
            title=f"Thông tin: {target.display_name}",
            color=discord.Color.teal(),
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        embed.add_field(name="Tên tài khoản", value=str(target), inline=True)
        embed.add_field(name="ID", value=str(target.id), inline=True)
        embed.add_field(
            name="Ngày tạo tài khoản",
            value=discord.utils.format_dt(target.created_at, style="F"),
            inline=False,
        )

        if isinstance(target, discord.Member):
            if target.joined_at is not None:
                embed.add_field(
                    name="Ngày vào server",
                    value=discord.utils.format_dt(target.joined_at, style="F"),
                    inline=False,
                )
            roles = [
                role.mention
                for role in reversed(target.roles)
                if not role.is_default()
            ]
            roles_text = ", ".join(roles[:10]) if roles else "Không có"
            if len(roles) > 10:
                roles_text += f" (+{len(roles) - 10} role khác)"
            embed.add_field(name="Roles", value=roles_text, inline=False)

        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="serverinfo", description="Xem thông tin của server hiện tại.")
    @app_commands.guild_only()
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        """Display statistics and metadata for the current guild."""
        guild = interaction.guild
        if guild is None:
            await interaction.response.send_message(
                "Lệnh này chỉ dùng được trong server.",
                ephemeral=True,
            )
            return

        embed = discord.Embed(
            title=f"Thông tin server: {guild.name}",
            color=discord.Color.gold(),
        )
        if guild.icon is not None:
            embed.set_thumbnail(url=guild.icon.url)
        embed.add_field(name="ID", value=str(guild.id), inline=True)
        embed.add_field(name="Thành viên", value=str(guild.member_count or "?"), inline=True)
        embed.add_field(name="Boost Level", value=str(guild.premium_tier), inline=True)
        if guild.owner is not None:
            embed.add_field(name="Chủ server", value=guild.owner.mention, inline=True)
        embed.add_field(
            name="Ngày tạo",
            value=discord.utils.format_dt(guild.created_at, style="F"),
            inline=False,
        )
        await interaction.response.send_message(embed=embed)


async def setup(bot: commands.Bot) -> None:
    """Register the general commands and event listeners."""
    await bot.add_cog(GeneralCog(bot))
    await setup_events(bot)
