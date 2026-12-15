"""Process-wide plugin harness singleton (bundled built-ins + user presets)."""

from __future__ import annotations

import logging
from pathlib import Path

from plugins.loader import PluginHarness

logger = logging.getLogger(__name__)

_HARNESS: PluginHarness | None = None


def _preset_dir() -> Path:
    from core.storage_paths import get_data_dir

    return get_data_dir() / "presets"


def get_harness(*, refresh: bool = False, preset_dir: str | Path | None = None) -> PluginHarness:
    """Return the loaded harness (built-ins + JSON presets from app data)."""
    global _HARNESS
    if _HARNESS is not None and not refresh:
        return _HARNESS
    harness = PluginHarness().load_builtins()
    directory = Path(preset_dir) if preset_dir is not None else _preset_dir()
    try:
        harness.register_user_presets(directory)
    except Exception as exc:  # presets are optional; never block startup
        logger.warning("User preset load skipped (%s): %s", directory, exc)
    _HARNESS = harness
    return harness


def reset_harness() -> None:
    """Drop the singleton (tests / hot-reload boundary)."""
    global _HARNESS
    _HARNESS = None
