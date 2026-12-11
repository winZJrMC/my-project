"""Shared Discord Components v2 layout builders and response helpers."""

from __future__ import annotations

from typing import Any

import discord
from discord import ui
from discord.ext import commands


def build_notice_view(
    message: str,
    *,
    title: str | None = None,
    accent_colour: discord.Colour | None = None,
    timeout: float | None = 180.0,
) -> ui.LayoutView:
    """Build a compact Components v2 LayoutView for notices, confirmations, and errors."""
    view = ui.LayoutView(timeout=timeout)
    items: list[ui.Item[Any]] = []
    if title:
        items.append(ui.TextDisplay(f"### {title}"))
        items.append(ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small))
    items.append(ui.TextDisplay(message))

    view.add_item(ui.Container(*items, accent_colour=accent_colour))
    return view


async def send_v2(
    interaction: discord.Interaction,
    view: ui.LayoutView,
    *,
    ephemeral: bool = False,
) -> discord.Message | None:
    """Send a Components v2 LayoutView via interaction response or followup."""
    if interaction.response.is_done():
        return await interaction.followup.send(view=view, ephemeral=ephemeral, wait=True)
    await interaction.response.send_message(view=view, ephemeral=ephemeral)
    return None


async def send_notice(
    interaction: discord.Interaction,
    message: str,
    *,
    title: str | None = None,
    accent_colour: discord.Colour | None = None,
    ephemeral: bool = True,
) -> None:
    """Send a formatted Components v2 notice card to an interaction."""
    view = build_notice_view(
        message,
        title=title,
        accent_colour=accent_colour,
    )
    await send_v2(interaction, view, ephemeral=ephemeral)


async def reply_v2(
    ctx: commands.Context[Any],
    view: ui.LayoutView,
    *,
    delete_after: float | None = None,
) -> discord.Message:
    """Reply to a prefix or hybrid command context using only a Components v2 LayoutView."""
    return await ctx.reply(view=view, delete_after=delete_after)
