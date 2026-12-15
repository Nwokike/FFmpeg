"""Explicit built-in loader + safe data-only user preset loader."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from plugins.builtin import builtin_manifests
from plugins.manifest import PluginManifest, PresetContribution
from plugins.registry import ContributionRegistry, ValidationError

logger = logging.getLogger(__name__)

_PRESET_FIELDS = {"id", "title", "tool", "description", "params"}
_MAX_PRESET_BYTES = 512 * 1024


def _safe_load_json(path: Path) -> Any:
    if path.stat().st_size > _MAX_PRESET_BYTES:
        raise ValidationError(f"preset file too large: {path.name}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationError(f"{path.name}: {exc}") from exc


def _preset_from_dict(data: Any, *, source: str, user: bool = True) -> PresetContribution:
    if not isinstance(data, dict):
        raise ValidationError(f"{source}: preset must be an object")
    unknown = set(data) - _PRESET_FIELDS
    if unknown:
        raise ValidationError(f"{source}: unknown preset fields: {sorted(unknown)}")
    pid = data.get("id")
    title = data.get("title")
    tool = data.get("tool")
    params = data.get("params", {})
    description = data.get("description", "")
    if not isinstance(pid, str) or not pid.strip():
        raise ValidationError(f"{source}: preset id is required")
    if not isinstance(title, str) or not title.strip():
        raise ValidationError(f"{source}: preset title is required")
    if not isinstance(tool, str) or not tool.strip():
        raise ValidationError(f"{source}: preset tool is required")
    if not isinstance(params, dict):
        raise ValidationError(f"{source}: preset params must be an object")
    if not isinstance(description, str):
        raise ValidationError(f"{source}: preset description must be a string")
    if not all(isinstance(k, str) for k in params):
        raise ValidationError(f"{source}: preset params keys must be strings")
    return PresetContribution(
        id=pid.strip(),
        title=title.strip(),
        tool=tool.strip(),
        description=description,
        params=dict(params),
        user=user,
    )


def load_preset_directory(directory: str | Path) -> list[PresetContribution]:
    """Load user preset/macro JSON files (data only, never code)."""
    root = Path(directory)
    if not root.is_dir():
        return []
    presets: list[PresetContribution] = []
    for path in sorted(root.glob("*.json")):
        if not path.is_file():
            continue
        try:
            data = _safe_load_json(path)
        except ValidationError as exc:
            logger.warning("ignoring preset file %s: %s", path.name, exc)
            continue
        entries = data if isinstance(data, list) else [data]
        for index, entry in enumerate(entries):
            try:
                presets.append(_preset_from_dict(entry, source=f"{path.name}[{index}]"))
            except ValidationError as exc:
                logger.warning("ignoring preset: %s", exc)
    return presets


class PluginHarness:
    """Small facade over the registry with explicit built-in activation."""

    def __init__(self, registry: ContributionRegistry | None = None) -> None:
        self.registry = registry if registry is not None else ContributionRegistry()
        self._loaded = False
        self._active: set[str] = set()
        self._probe: Any = None

    def load_builtins(self) -> PluginHarness:
        if not self._loaded:
            for manifest in builtin_manifests():
                self.registry.register_manifest(manifest)
            self._loaded = True
        return self

    def register(self, manifest: PluginManifest) -> None:
        self.registry.register_manifest(manifest)

    def register_user_presets(self, directory: str | Path) -> int:
        count = 0
        for preset in load_preset_directory(directory):
            try:
                self.registry.add_preset(preset)
                count += 1
            except Exception as exc:
                logger.warning("ignoring preset %s: %s", preset.id, exc)
        return count

    def validate(self, probe: Any) -> dict[str, Any]:
        """Evaluate all capability-gated contributions against a live probe."""
        self._probe = probe
        report = {
            "tools": {tool.id: self.registry.report(tool, probe) for tool in self.registry.tools()},
            "commands": {
                cmd.name: self.registry.report(cmd, probe) for cmd in self.registry.commands()
            },
            "panels": {
                panel.id: self.registry.report(panel, probe) for panel in self.registry.panels()
            },
        }
        return report

    def activate(self, manifest_id: str) -> bool:
        if manifest_id not in {m.id for m in self.registry.manifests()}:
            return False
        self._active.add(manifest_id)
        return True

    def dispose(self, manifest_id: str) -> bool:
        if manifest_id not in self._active:
            return False
        self._active.discard(manifest_id)
        return True

    def active_manifests(self) -> list[str]:
        return sorted(self._active)
