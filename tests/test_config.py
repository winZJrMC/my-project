"""Unit tests for configuration loading and logging setup."""

from __future__ import annotations

import unittest

from hanny.config import BotConfig, load_config


class LoadConfigTests(unittest.TestCase):
    def test_load_valid_config_defaults(self) -> None:
        config = load_config({"DISCORD_TOKEN": "secret-token-123"})
        self.assertEqual(
            config,
            BotConfig(
                token="secret-token-123",
                command_prefix="!",
                guild_id=None,
                log_level="INFO",
            ),
        )

    def test_load_valid_config_with_all_fields(self) -> None:
        config = load_config(
            {
                "DISCORD_TOKEN": "  secret-token-123  ",
                "COMMAND_PREFIX": "?",
                "GUILD_ID": "123456789012345678",
                "LOG_LEVEL": "debug",
            }
        )
        self.assertEqual(config.token, "secret-token-123")
        self.assertEqual(config.command_prefix, "?")
        self.assertEqual(config.guild_id, 123456789012345678)
        self.assertEqual(config.log_level, "DEBUG")

    def test_missing_or_placeholder_token_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_config({})
        with self.assertRaises(ValueError):
            load_config({"DISCORD_TOKEN": "your_bot_token_here"})

    def test_empty_prefix_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_config({"DISCORD_TOKEN": "abc", "COMMAND_PREFIX": "   "})

    def test_invalid_guild_id_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_config({"DISCORD_TOKEN": "abc", "GUILD_ID": "not-a-number"})
        with self.assertRaises(ValueError):
            load_config({"DISCORD_TOKEN": "abc", "GUILD_ID": "-5"})

    def test_invalid_log_level_raises(self) -> None:
        with self.assertRaises(ValueError):
            load_config({"DISCORD_TOKEN": "abc", "LOG_LEVEL": "TRACE"})


if __name__ == "__main__":
    unittest.main()
