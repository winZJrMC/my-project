"""Configuration loader and validation for the Discord bot."""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from typing import Mapping

_VALID_LOG_LEVELS = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}


@dataclass(frozen=True)
class BotConfig:
    """Validated runtime settings for the Discord bot."""

    token: str
    command_prefix: str = "!"
    guild_id: int | None = None
    log_level: str = "INFO"


def load_config(env: Mapping[str, str] | None = None) -> BotConfig:
    """Load and validate bot configuration from environment variables.

    Args:
        env: Optional mapping to read variables from; defaults to ``os.environ``.

    Raises:
        ValueError: If ``DISCORD_TOKEN`` is missing/placeholder or a setting is invalid.
    """
    source = os.environ if env is None else env

    token = source.get("DISCORD_TOKEN", "").strip()
    if not token or token == "your_bot_token_here":
        raise ValueError(
            "DISCORD_TOKEN chưa được cấu hình. Hãy sao chép .env.example thành .env "
            "và điền token bot từ Discord Developer Portal."
        )

    command_prefix = source.get("COMMAND_PREFIX", "!").strip()
    if not command_prefix:
        raise ValueError("COMMAND_PREFIX không được để trống.")

    raw_guild_id = source.get("GUILD_ID", "").strip()
    guild_id: int | None = None
    if raw_guild_id:
        try:
            guild_id = int(raw_guild_id)
        except ValueError as exc:
            raise ValueError(
                f"GUILD_ID phải là một số nguyên hợp lệ, nhận được: {raw_guild_id!r}"
            ) from exc
        if guild_id <= 0:
            raise ValueError("GUILD_ID phải là số nguyên dương.")

    log_level = source.get("LOG_LEVEL", "INFO").strip().upper() or "INFO"
    if log_level not in _VALID_LOG_LEVELS:
        raise ValueError(
            f"LOG_LEVEL không hợp lệ: {log_level!r}. "
            f"Chọn một trong: {', '.join(sorted(_VALID_LOG_LEVELS))}"
        )

    return BotConfig(
        token=token,
        command_prefix=command_prefix,
        guild_id=guild_id,
        log_level=log_level,
    )


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging formatting and level."""
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logging.basicConfig(
        level=numeric_level,
        format="%(asctime)s | %(levelname)-8s | %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
