"""Fun and interactive slash commands built with Components v2."""

from __future__ import annotations

import random

import discord
from discord import app_commands, ui
from discord.ext import commands

from hanny.ui import build_notice_view, send_notice, send_v2
from hanny.utils import (
    POLL_NUMBER_EMOJIS,
    DiceRollResult,
    format_poll_results,
    parse_and_roll_dice,
    parse_poll_options,
    parse_separated_items,
)

from .events import setup as setup_events


def _disable_action_rows(view: ui.LayoutView) -> None:
    """Disable every interactive button inside a LayoutView."""
    for item in view.walk_children():
        if isinstance(item, ui.Button) and item.style != discord.ButtonStyle.link:
            item.disabled = True


class RollLayoutView(ui.LayoutView):
    """Interactive Components v2 layout for dice rolling with a re-roll button."""

    def __init__(
        self,
        *,
        author_id: int,
        expression: str,
        initial_result: DiceRollResult,
        timeout: float = 180.0,
    ) -> None:
        super().__init__(timeout=timeout)
        self.author_id = author_id
        self.expression = expression
        self.message: discord.Message | None = None

        self._body = ui.TextDisplay(self._render_body(initial_result))
        reroll_button = ui.Button(
            label="Tung lại",
            emoji="🎲",
            style=discord.ButtonStyle.primary,
        )
        reroll_button.callback = self._on_reroll

        self.add_item(
            ui.Container(
                self._body,
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.ActionRow(reroll_button),
                accent_colour=discord.Colour.green(),
            )
        )

    @staticmethod
    def _render_body(result: DiceRollResult) -> str:
        rolls_display = ", ".join(str(value) for value in result.rolls)
        return (
            f"### 🎲 Tung {result.count}d{result.sides}\n"
            f"Kết quả từng viên: `{rolls_display}`\n"
            f"**Tổng: {result.total}**"
        )

    async def _on_reroll(self, interaction: discord.Interaction) -> None:
        if interaction.user.id != self.author_id:
            await send_notice(
                interaction,
                "Chỉ người gọi lệnh mới có thể tung lại.",
                accent_colour=discord.Colour.orange(),
                ephemeral=True,
            )
            return

        result = parse_and_roll_dice(self.expression)
        self._body.content = self._render_body(result)
        await interaction.response.edit_message(view=self)

    async def on_timeout(self) -> None:
        _disable_action_rows(self)
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class ChooseLayoutView(ui.LayoutView):
    """Interactive Components v2 layout for picking a random option."""

    def __init__(
        self,
        *,
        author_id: int,
        items: list[str],
        timeout: float = 180.0,
    ) -> None:
        super().__init__(timeout=timeout)
        self.author_id = author_id
        self.items = items
        self.message: discord.Message | None = None

        self._body = ui.TextDisplay(self._render_body(random.choice(items)))
        repick_button = ui.Button(
            label="Chọn lại",
            emoji="🎯",
            style=discord.ButtonStyle.secondary,
        )
        repick_button.callback = self._on_repick

        self.add_item(
            ui.Container(
                self._body,
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                ui.ActionRow(repick_button),
                accent_colour=discord.Colour.purple(),
            )
        )

    def _render_body(self, picked: str) -> str:
        return (
            f"### 🎯 Kết quả chọn ngẫu nhiên\n"
            f"Trong **{len(self.items)}** lựa chọn, mình chọn: **{picked}**"
        )

    async def _on_repick(self, interaction: discord.Interaction) -> None:
        if interaction.user.id != self.author_id:
            await send_notice(
                interaction,
                "Chỉ người gọi lệnh mới có thể chọn lại.",
                accent_colour=discord.Colour.orange(),
                ephemeral=True,
            )
            return

        self._body.content = self._render_body(random.choice(self.items))
        await interaction.response.edit_message(view=self)

    async def on_timeout(self) -> None:
        _disable_action_rows(self)
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


class PollOptionButton(ui.Button["PollLayoutView"]):
    """Button representing a single selectable option inside a Components v2 poll."""

    def __init__(self, option_index: int, label: str) -> None:
        trimmed_label = f"{label[:77]}..." if len(label) > 80 else label
        super().__init__(
            label=trimmed_label,
            emoji=POLL_NUMBER_EMOJIS[option_index],
            style=discord.ButtonStyle.secondary,
        )
        self.option_index = option_index

    async def callback(self, interaction: discord.Interaction) -> None:
        assert self.view is not None
        await self.view.toggle_vote(interaction, self.option_index)


class PollLayoutView(ui.LayoutView):
    """Interactive Components v2 poll with live vote bars and button controls."""

    def __init__(
        self,
        *,
        question: str,
        options: list[str],
        author_name: str,
        timeout: float = 900.0,
    ) -> None:
        super().__init__(timeout=timeout)
        self.question = question
        self.options = options
        self.author_name = author_name
        self.votes_by_user: dict[int, int] = {}
        self.message: discord.Message | None = None

        self._results_text = ui.TextDisplay(self._render_results())
        self._footer_text = ui.TextDisplay(self._render_footer())

        rows: list[ui.ActionRow[PollLayoutView]] = []
        for start in range(0, len(options), 5):
            buttons = [
                PollOptionButton(idx, options[idx])
                for idx in range(start, min(start + 5, len(options)))
            ]
            rows.append(ui.ActionRow(*buttons))

        self.add_item(
            ui.Container(
                ui.TextDisplay(f"## 📊 {question}"),
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                self._results_text,
                ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small),
                *rows,
                self._footer_text,
                accent_colour=discord.Colour.orange(),
            )
        )

    def _render_results(self) -> str:
        return format_poll_results(self.options, self.votes_by_user)

    def _render_footer(self) -> str:
        return f"-# Tạo bởi {self.author_name} • Tổng số phiếu: {len(self.votes_by_user)}"

    async def toggle_vote(
        self,
        interaction: discord.Interaction,
        option_index: int,
    ) -> None:
        user_id = interaction.user.id
        if self.votes_by_user.get(user_id) == option_index:
            del self.votes_by_user[user_id]
        else:
            self.votes_by_user[user_id] = option_index

        self._results_text.content = self._render_results()
        self._footer_text.content = self._render_footer()
        await interaction.response.edit_message(view=self)

    async def on_timeout(self) -> None:
        _disable_action_rows(self)
        self._footer_text.content = (
            f"-# Tạo bởi {self.author_name} • Đã đóng bình chọn ({len(self.votes_by_user)} phiếu)"
        )
        if self.message is not None:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass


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
        """Roll NdM dice and display a Components v2 card with re-roll support."""
        try:
            result = parse_and_roll_dice(dice)
        except ValueError as exc:
            await send_notice(
                interaction,
                str(exc),
                title="Biểu thức xúc xắc không hợp lệ",
                accent_colour=discord.Colour.red(),
                ephemeral=True,
            )
            return

        view = RollLayoutView(
            author_id=interaction.user.id,
            expression=dice,
            initial_result=result,
        )
        await send_v2(interaction, view)
        view.message = await interaction.original_response()

    @app_commands.command(name="choose", description="Chọn ngẫu nhiên một phương án.")
    @app_commands.describe(options="Các lựa chọn, ngăn cách bởi dấu phẩy (,)")
    async def choose(
        self,
        interaction: discord.Interaction,
        options: str,
    ) -> None:
        """Pick one random choice from a comma-separated list in Components v2."""
        items = parse_separated_items(options, separator=",")
        if len(items) < 2:
            await send_notice(
                interaction,
                "Hãy nhập ít nhất 2 lựa chọn ngăn cách bằng dấu phẩy (`,`).",
                title="Thiếu lựa chọn",
                accent_colour=discord.Colour.red(),
                ephemeral=True,
            )
            return

        view = ChooseLayoutView(author_id=interaction.user.id, items=items)
        await send_v2(interaction, view)
        view.message = await interaction.original_response()

    @app_commands.command(name="poll", description="Tạo bình chọn nhanh bằng nút bấm Components v2.")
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
        """Create an interactive Components v2 button poll with up to 10 options."""
        try:
            parsed_options = parse_poll_options(options)
        except ValueError as exc:
            await send_notice(
                interaction,
                str(exc),
                title="Không thể tạo bình chọn",
                accent_colour=discord.Colour.red(),
                ephemeral=True,
            )
            return

        view = PollLayoutView(
            question=question,
            options=parsed_options,
            author_name=interaction.user.display_name,
        )
        await send_v2(interaction, view)
        view.message = await interaction.original_response()


async def setup(bot: commands.Bot) -> None:
    """Register the fun commands and event listeners."""
    await bot.add_cog(FunCog(bot))
    await setup_events(bot)
