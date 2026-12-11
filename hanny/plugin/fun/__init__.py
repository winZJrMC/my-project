"""Fun and interactive slash commands."""

from __future__ import annotations

import random

import discord
from discord import app_commands
from discord.ext import commands

from hanny.utils import (
    POLL_NUMBER_EMOJIS,
    format_poll_lines,
    parse_and_roll_dice,
    parse_poll_options,
    parse_separated_items,
)

from .events import setup as setup_events


class FunCog(commands.Cog, name="Giải trí"):
    """Entertainment commands such as dice rolling, random choice, and polls."""

    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="roll", description="Tung xúc xắc (ví dụ: 1d6, 2d20).")
    @app_commands.describe(dice="Biểu thức xúc xắc theo dạng NdM (mặc định: 1d6)")
    async def roll(
        self,
        interaction: discord.Interaction,
        dice: str = "1d6",
    ) -> None:
        """Roll NdM dice and display individual rolls plus total."""
        try:
            result = parse_and_roll_dice(dice)
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return

        rolls_display = ", ".join(str(value) for value in result.rolls)
        embed = discord.Embed(
            title=f"🎲 Tung {result.count}d{result.sides}",
            description=f"Kết quả từng viên: `{rolls_display}`\n**Tổng: {result.total}**",
            color=discord.Color.green(),
        )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="choose", description="Chọn ngẫu nhiên một phương án.")
    @app_commands.describe(options="Các lựa chọn, ngăn cách bởi dấu phẩy (,)")
    async def choose(
        self,
        interaction: discord.Interaction,
        options: str,
    ) -> None:
        """Pick one random choice from a comma-separated list."""
        items = parse_separated_items(options, separator=",")
        if len(items) < 2:
            await interaction.response.send_message(
                "Hãy nhập ít nhất 2 lựa chọn ngăn cách bằng dấu phẩy (`,`).",
                ephemeral=True,
            )
            return

        picked = random.choice(items)
        await interaction.response.send_message(
            f"🎯 Trong các lựa chọn ({len(items)}), mình chọn: **{picked}**"
        )

    @app_commands.command(name="poll", description="Tạo bình chọn nhanh bằng reaction.")
    @app_commands.describe(
        question="Câu hỏi bình chọn",
        options="Các lựa chọn, ngăn cách bằng dấu phẩy (,) hoặc gạch đứng (|)",
    )
    async def poll(
        self,
        interaction: discord.Interaction,
        question: str,
        options: str,
    ) -> None:
        """Create a reaction-based poll embed with up to 10 options."""
        try:
            parsed_options = parse_poll_options(options)
        except ValueError as exc:
            await interaction.response.send_message(str(exc), ephemeral=True)
            return

        embed = discord.Embed(
            title=f"📊 {question}",
            description=format_poll_lines(parsed_options),
            color=discord.Color.orange(),
        )
        embed.set_footer(text=f"Tạo bởi {interaction.user.display_name}")

        await interaction.response.send_message(embed=embed)
        message = await interaction.original_response()
        for idx in range(len(parsed_options)):
            await message.add_reaction(POLL_NUMBER_EMOJIS[idx])


async def setup(bot: commands.Bot) -> None:
    """Register the fun commands and event listeners."""
    await bot.add_cog(FunCog(bot))
    await setup_events(bot)
