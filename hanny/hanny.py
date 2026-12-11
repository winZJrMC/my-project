"""Application entrypoint for running the Hanny Discord bot."""

from __future__ import annotations

import logging
import sys
from pathlib import Path

if __package__ in (None, ""):
    # Allow running directly via `python3 hanny/hanny.py` from the repo root.
    _PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
    if _PROJECT_ROOT not in sys.path:
        sys.path.insert(0, _PROJECT_ROOT)

from dotenv import load_dotenv

from hanny.client import DiscordBot
from hanny.config import configure_logging, load_config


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
    logger.info("Đang khởi động Hanny Discord Bot...")

    bot = DiscordBot(config)
    bot.run(config.token, log_handler=None)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
