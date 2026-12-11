"""General utility slash and hybrid commands built with Components v2."""

from __future__ import annotations

import discord
from discord import app_commands, ui
from discord.ext import commands

from hanny.ui import build_notice_view, reply_v2, send_notice, send_v2

from .events import setup as setup_events


class GeneralCog(commands.Cog, name="Chung"):
    """Basic informational commands such as ping, help, and profile info."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @commands.hybrid_command(name="ping", description="Kiểm tra độ trễ kết nối của bot.")
    async def ping(self, ctx: commands.Context[commands.Bot]) -> None:
        """Report current Discord WebSocket latency in a Components v2 card."""
        latency_ms = round(self.bot.latency * 1000)
        view = build_notice_view(
            f"Độ trễ hiện tại: **{latency_ms}ms**",
            title="🏓 Pong!",
            accent_colour=discord.Colour.green(),
        )
        await reply_v2(ctx, view)

    @app_commands.command(name="help", description="Xem danh sách các lệnh của bot.")
    async def help_command(self, interaction: discord.Interaction) -> None:
        """Display a Components v2 summary of all registered slash commands."""
        commands_list = sorted(self.bot.tree.get_commands(), key=lambda cmd: cmd.name)
        lines = [
            f"- **/{cmd.name}** — {cmd.description or 'Không có mô tả'}"
            for cmd in commands_list
        ]
        commands_text = "\n".join(lines) if lines else "Chưa có lệnh nào được đăng ký."

        view = ui.LayoutView(timeout=180.0)
        view.add_item(
            ui.Container(
                ui.TextDisplay("## 📖 Danh sách lệnh\nDưới đây là các slash command hiện có:"),
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.TextDisplay(commands_text),
                accent_colour=discord.Colour.blurple(),
            )
        )
        await send_v2(interaction, view, ephemeral=True)

    @app_commands.command(name="avatar", description="Xem ảnh đại diện của một thành viên.")
    @app_commands.describe(member="Thành viên muốn xem avatar (mặc định là chính bạn)")
    async def avatar(
        self,
        interaction: discord.Interaction,
        member: discord.User | None = None,
    ) -> None:
        """Send a Components v2 media gallery with the target user's avatar."""
        target = member or interaction.user
        avatar_url = target.display_avatar.url

        view = ui.LayoutView(timeout=180.0)
        view.add_item(
            ui.Container(
                ui.TextDisplay(f"### 🖼️ Avatar của {target.display_name}"),
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.MediaGallery(
                    discord.MediaGalleryItem(
                        media=avatar_url,
                        description=f"Avatar của {target.display_name}",
                    )
                ),
                ui.ActionRow(
                    ui.Button(
                        label="Mở ảnh gốc",
                        style=discord.ButtonStyle.link,
                        url=avatar_url,
                    )
                ),
                accent_colour=discord.Colour.blue(),
            )
        )
        await send_v2(interaction, view)

    @app_commands.command(name="userinfo", description="Xem thông tin chi tiết của thành viên.")
    @app_commands.describe(member="Thành viên cần xem thông tin (mặc định là chính bạn)")
    async def userinfo(
        self,
        interaction: discord.Interaction,
        member: discord.Member | None = None,
    ) -> None:
        """Show account metadata and server roles using a Components v2 Section card."""
        target: discord.User | discord.Member = member or interaction.user
        details: list[str] = [
            f"**Ngày tạo tài khoản:** {discord.utils.format_dt(target.created_at, style='F')}"
        ]

        if isinstance(target, discord.Member):
            if target.joined_at is not None:
                details.append(
                    f"**Ngày vào server:** {discord.utils.format_dt(target.joined_at, style='F')}"
                )
            roles = [
                role.mention
                for role in reversed(target.roles)
                if not role.is_default()
            ]
            roles_text = ", ".join(roles[:10]) if roles else "Không có"
            if len(roles) > 10:
                roles_text += f" (+{len(roles) - 10} role khác)"
            details.append(f"**Roles:** {roles_text}")

        view = ui.LayoutView(timeout=180.0)
        view.add_item(
            ui.Container(
                ui.Section(
                    ui.TextDisplay(f"## 👤 {target.display_name}"),
                    ui.TextDisplay(f"**Tên tài khoản:** `{target}`\n**ID:** `{target.id}`"),
                    accessory=ui.Thumbnail(
                        target.display_avatar.url,
                        description=f"Avatar của {target.display_name}",
                    ),
                ),
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.TextDisplay("\n".join(details)),
                accent_colour=discord.Colour.teal(),
            )
        )
        await send_v2(interaction, view)

    @app_commands.command(name="serverinfo", description="Xem thông tin của server hiện tại.")
    @app_commands.guild_only()
    async def serverinfo(self, interaction: discord.Interaction) -> None:
        """Display statistics and metadata for the current guild in Components v2."""
        guild = interaction.guild
        if guild is None:
            await send_notice(
                interaction,
                "Lệnh này chỉ dùng được trong server.",
                title="Không hợp lệ",
                accent_colour=discord.Colour.red(),
                ephemeral=True,
            )
            return

        header: ui.Section | ui.TextDisplay
        if guild.icon is not None:
            header = ui.Section(
                ui.TextDisplay(f"## 🏰 {guild.name}"),
                ui.TextDisplay(f"**ID:** `{guild.id}`"),
                accessory=ui.Thumbnail(
                    guild.icon.url,
                    description=f"Biểu tượng của {guild.name}",
                ),
            )
        else:
            header = ui.TextDisplay(f"## 🏰 {guild.name}\n**ID:** `{guild.id}`")

        stats = [
            f"**Thành viên:** {guild.member_count or '?'}",
            f"**Boost Level:** {guild.premium_tier}",
        ]
        if guild.owner is not None:
            stats.append(f"**Chủ server:** {guild.owner.mention}")
        stats.append(
            f"**Ngày tạo:** {discord.utils.format_dt(guild.created_at, style='F')}"
        )

        view = ui.LayoutView(timeout=180.0)
        view.add_item(
            ui.Container(
                header,
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.TextDisplay("\n".join(stats)),
                accent_colour=discord.Colour.gold(),
            )
        )
        await send_v2(interaction, view)


async def setup(bot: commands.Bot) -> None:
    """Register the general commands and event listeners."""
    await bot.add_cog(GeneralCog(bot))
    await setup_events(bot)
