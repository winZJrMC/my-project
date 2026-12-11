"""Plugin discovery helpers for Hanny."""

from __future__ import annotations

from pathlib import Path

PLUGINS_DIR = Path(__file__).resolve().parent


def discover_plugin_extensions(
    plugins_dir: Path = PLUGINS_DIR,
    base_package: str = "hanny.plugin",
) -> list[str]:
    """Return sorted extension module names for every valid plugin subpackage.

    A plugin is any non-private subdirectory inside ``plugins_dir`` that
    contains an ``__init__.py`` file.
    """
    if not plugins_dir.is_dir():
        return []

    extensions: list[str] = []
    for entry in sorted(plugins_dir.iterdir(), key=lambda path: path.name):
        if not entry.is_dir() or entry.name.startswith("_"):
            continue
        if (entry / "__init__.py").is_file():
            extensions.append(f"{base_package}.{entry.name}")
    return extensions
