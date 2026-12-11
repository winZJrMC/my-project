"""Unit tests for plugin package discovery under hanny/plugin."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from hanny.plugin import PLUGINS_DIR, discover_plugin_extensions


class PluginDiscoveryTests(unittest.TestCase):
    def test_discovers_builtin_plugins_and_event_modules(self) -> None:
        extensions = discover_plugin_extensions()
        self.assertEqual(
            extensions,
            [
                "hanny.plugin.fun",
                "hanny.plugin.general",
                "hanny.plugin.moderator",
            ],
        )
        for name in ("fun", "general", "moderator"):
            plugin_dir = PLUGINS_DIR / name
            self.assertTrue((plugin_dir / "__init__.py").is_file())
            self.assertTrue((plugin_dir / "events.py").is_file())

    def test_skips_private_and_incomplete_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "_hidden").mkdir()
            (root / "_hidden" / "__init__.py").write_text("", encoding="utf-8")
            (root / "no_init").mkdir()
            (root / "alpha").mkdir()
            (root / "alpha" / "__init__.py").write_text("", encoding="utf-8")
            (root / "not_a_dir.py").write_text("", encoding="utf-8")

            self.assertEqual(
                discover_plugin_extensions(plugins_dir=root, base_package="pkg.plugin"),
                ["pkg.plugin.alpha"],
            )


if __name__ == "__main__":
    unittest.main()
