"""Plugin harness package.

A small, dependency-free contribution system: tools, screens, panels,
commands, actions and presets are registered in a registry. Built-in
contributions are bundled Python manifests; user "plugins" are data-only
presets/macros (JSON) — no code execution or downloads.
"""

from plugins.loader import PluginHarness, load_preset_directory
from plugins.manifest import (
    ActionContribution,
    CommandContribution,
    PanelContribution,
    PluginManifest,
    PresetContribution,
    ScreenContribution,
    ToolContribution,
)
from plugins.registry import (
    CapabilityReport,
    ContributionRegistry,
    RegistryError,
    ValidationError,
)
from plugins.runtime import get_harness, reset_harness

__all__ = [
    "ActionContribution",
    "CapabilityReport",
    "CommandContribution",
    "ContributionRegistry",
    "PanelContribution",
    "PluginHarness",
    "PluginManifest",
    "PresetContribution",
    "RegistryError",
    "ScreenContribution",
    "ToolContribution",
    "ValidationError",
    "get_harness",
    "load_preset_directory",
    "reset_harness",
]
