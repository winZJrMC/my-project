"""Application entrypoint for running the Discord bot."""

from __future__ import annotations

import logging
import sys

from dotenv import load_dotenv

from bot.client import DiscordBot
from bot.config import configure_logging, load_config


def main() -> int:
    """Load environment configuration and start the Discord bot."""
    load_dotenv()

    try:
        config = load_config()
    except ValueError as exc:
        print(f"Lỗi cấu hình: {exc}", file=sys.stderr)
        return 1

    configure_logging(config.log_level)
    logger = logging.getLogger(__name__)
    logger.info("Đang khởi động Discord Bot...")

    bot = DiscordBot(config)
    bot.run(config.token, log_handler=None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
