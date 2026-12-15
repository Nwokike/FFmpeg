"""Contribution contracts for the plugin harness (stdlib dataclasses only)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ToolContribution:
    """A user-facing studio tool/workspace contribution."""

    id: str
    title: str
    description: str = ""
    icon: str = ""
    group: str = "Tools"
    input_kinds: tuple[str, ...] = ()
    view: str | None = None
    commands: tuple[str, ...] = ()
    capabilities: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ("android", "desktop")
    advanced: bool = False
    experimental: bool = False
    keywords: tuple[str, ...] = ()


@dataclass(frozen=True)
class ScreenContribution:
    """A routable screen/view slot."""

    id: str
    title: str
    group: str = "Screens"
    description: str = ""
    platforms: tuple[str, ...] = ("android", "desktop")


@dataclass(frozen=True)
class PanelContribution:
    """A dockable/supporting panel (inspector, jobs tray, logs, console...)."""

    id: str
    title: str
    slot: str = "inspector"
    description: str = ""
    capabilities: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ("android", "desktop")


@dataclass(frozen=True)
class CommandContribution:
    """A CLI/console command (maps to an engine op or studio action)."""

    name: str
    title: str = ""
    description: str = ""
    aliases: tuple[str, ...] = ()
    usage: str = ""
    op: str | None = None
    capabilities: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ("android", "desktop")


@dataclass(frozen=True)
class ActionContribution:
    """A contextual action exposed in menus/command palette."""

    id: str
    title: str
    icon: str = ""
    description: str = ""
    capabilities: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ("android", "desktop")


@dataclass(frozen=True)
class PresetContribution:
    """Data-only job template/macro (built-in or user JSON)."""

    id: str
    title: str
    tool: str
    description: str = ""
    params: dict[str, Any] = field(default_factory=dict)
    user: bool = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "tool": self.tool,
            "description": self.description,
            "params": dict(self.params),
            "user": self.user,
        }


@dataclass(frozen=True)
class PluginManifest:
    """A group of related contributions."""

    id: str
    name: str
    version: str = "1.0.0"
    description: str = ""
    requires: tuple[str, ...] = ()
    platforms: tuple[str, ...] = ("android", "desktop")
    tools: tuple[ToolContribution, ...] = ()
    screens: tuple[ScreenContribution, ...] = ()
    panels: tuple[PanelContribution, ...] = ()
    commands: tuple[CommandContribution, ...] = ()
    actions: tuple[ActionContribution, ...] = ()
    presets: tuple[PresetContribution, ...] = ()
    builtin: bool = True

    def contributions(self):
        """Yield every contribution in this manifest."""
        yield from self.tools
        yield from self.screens
        yield from self.panels
        yield from self.commands
        yield from self.actions
        yield from self.presets
