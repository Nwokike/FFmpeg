"""Contribution registry, validation and capability gating."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

from plugins.manifest import (
    ActionContribution,
    CommandContribution,
    PanelContribution,
    PluginManifest,
    PresetContribution,
    ScreenContribution,
    ToolContribution,
)

_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_.-]*$")
_CAPABILITY_PREFIXES = {
    "encoder",
    "decoder",
    "filter",
    "bitstream_filter",
    "format",
    "protocol",
    "device",
    "capacity",
    "any_encoder",
    "any_decoder",
}
_SLOTS = {"inspector", "jobs", "logs", "status", "console", "sidebar", "toolbar"}


class RegistryError(RuntimeError):
    """Base error for contribution registration/query problems."""


class ValidationError(RegistryError):
    """A manifest or contribution failed structural validation."""


@dataclass(frozen=True)
class CapabilityReport:
    """Result of checking symbolic capability requirements against a probe."""

    available: bool
    missing: tuple[str, ...] = ()
    reasons: tuple[str, ...] = ()

    def __bool__(self) -> bool:
        return self.available


def _probe_get(probe: Any, name: str, default=()):
    if probe is None:
        return default
    if isinstance(probe, dict):
        return probe.get(name, default)
    return getattr(probe, name, default)


def _valid_capability(req: str) -> bool:
    if not isinstance(req, str) or ":" not in req:
        return False
    prefix, value = req.split(":", 1)
    return prefix in _CAPABILITY_PREFIXES and bool(value.strip())


def validate_manifest(manifest: PluginManifest) -> list[str]:
    """Structural validation; returns a list of human-readable errors."""
    errors: list[str] = []
    if not isinstance(manifest, PluginManifest):
        return ["manifest must be a PluginManifest"]
    if not manifest.id or not _ID_RE.match(manifest.id):
        errors.append(f"invalid manifest id: {manifest.id!r}")
    if not manifest.name:
        errors.append("manifest name is required")
    if not manifest.platforms:
        errors.append("manifest platforms must not be empty")

    seen: set[tuple[str, str]] = {("manifest", manifest.id)}
    for item in manifest.contributions():
        kind = _contribution_kind(item)
        ident = getattr(item, "id", None) or getattr(item, "name", None)
        if not ident:
            errors.append(f"{kind} missing id/name")
            continue
        if kind != "preset" and not _ID_RE.match(str(ident)):
            errors.append(f"invalid {kind} id: {ident!r}")
        key = (kind, str(ident))
        if key in seen:
            errors.append(f"duplicate {kind} id in {manifest.id}: {ident}")
        seen.add(key)
        if kind == "tool":
            for cap in item.capabilities:
                if not _valid_capability(cap):
                    errors.append(f"tool {item.id}: invalid capability {cap!r}")  # noqa: PERF401
            for cmd in item.commands:
                if not isinstance(cmd, str) or not cmd:
                    errors.append(f"tool {item.id}: invalid command name")  # noqa: PERF401
        elif kind == "command":
            for cap in item.capabilities:
                if not _valid_capability(cap):
                    errors.append(f"command {item.name}: invalid capability {cap!r}")  # noqa: PERF401
            if not item.name:
                errors.append("command name is required")
        elif kind == "panel":
            if item.slot not in _SLOTS:
                errors.append(f"panel {item.id}: invalid slot {item.slot!r}")
            for cap in item.capabilities:
                if not _valid_capability(cap):
                    errors.append(f"panel {item.id}: invalid capability {cap!r}")  # noqa: PERF401
        elif kind == "action":
            for cap in item.capabilities:
                if not _valid_capability(cap):
                    errors.append(f"action {item.id}: invalid capability {cap!r}")  # noqa: PERF401
        elif kind == "preset" and not item.tool:
            errors.append(f"preset {item.id}: tool is required")
    return errors


def _contribution_kind(item: Any) -> str:
    if isinstance(item, ToolContribution):
        return "tool"
    if isinstance(item, ScreenContribution):
        return "screen"
    if isinstance(item, PanelContribution):
        return "panel"
    if isinstance(item, CommandContribution):
        return "command"
    if isinstance(item, ActionContribution):
        return "action"
    if isinstance(item, PresetContribution):
        return "preset"
    raise ValidationError(f"unknown contribution type: {type(item).__name__}")


def _probe_names(probe: Any, attr: str) -> set[str]:
    value = _probe_get(probe, attr, ())
    try:
        return {str(v) for v in value}
    except TypeError:
        return set()


def requirement_reason(req: str, probe: Any) -> str | None:
    """None when satisfied; otherwise a short honest reason."""
    if not _valid_capability(req):
        return f"invalid capability requirement {req!r}"
    prefix, value = req.split(":", 1)
    value = value.strip()
    if prefix == "encoder":
        ok = value in _probe_names(probe, "encoders")
    elif prefix == "decoder":
        ok = value in _probe_names(probe, "decoders")
    elif prefix == "filter":
        ok = value in _probe_names(probe, "filters")
    elif prefix == "bitstream_filter":
        ok = value in _probe_names(probe, "bitstream_filters")
    elif prefix == "format":
        ok = value in _probe_names(probe, "formats")
    elif prefix == "device":
        ok = value in _probe_names(probe, "hw_devices")
    elif prefix == "protocol":
        protocol_probe = _probe_get(probe, "protocol_probe", {}) or {}
        ok = protocol_probe.get(value) == "present"
    elif prefix == "capacity":
        if value == "gif":
            ok = bool(_probe_get(probe, "gif_ok", False))
        elif value == "hls":
            ok = bool(_probe_get(probe, "hls_ok", False))
        elif value == "dash":
            ok = bool(_probe_get(probe, "dash_ok", False))
        elif value == "https":
            ok = bool(_probe_get(probe, "https_ok", False))
        elif value == "network":
            ok = bool(_probe_get(probe, "network_ok", False))
        elif value == "hardware":
            ok = bool(_probe_names(probe, "hw_devices"))
        else:
            return f"unknown capacity {value!r}"
    elif prefix in ("any_encoder", "any_decoder"):
        if prefix == "any_encoder":
            if value == "video":
                ok = bool(_probe_get(probe, "video_encoder_picks", ()))
            elif value == "audio":
                ok = bool(_probe_get(probe, "audio_encoder_picks", ()))
            else:
                encoders = _probe_names(probe, "encoders")
                types = _probe_get(probe, "codec_types", {}) or {}
                ok = any(types.get(name) == value for name in encoders)
        else:
            decoders = _probe_names(probe, "decoders")
            if value == "any":
                ok = bool(decoders)
            else:
                types = _probe_get(probe, "codec_types", {}) or {}
                ok = any(types.get(name) == value for name in decoders)
    else:  # pragma: no cover - guarded by _valid_capability
        return f"unknown capability prefix {prefix!r}"
    return None if ok else f"this build lacks {prefix} {value!r}"


def capability_report(requirements, probe: Any) -> CapabilityReport:
    missing: list[str] = []
    reasons: list[str] = []
    for req in requirements or ():
        reason = requirement_reason(str(req), probe)
        if reason is not None:
            missing.append(str(req))
            reasons.append(f"{req}: {reason}")
    return CapabilityReport(not missing, tuple(missing), tuple(reasons))


class ContributionRegistry:
    """In-memory registry of plugin contributions."""

    def __init__(self) -> None:
        self._manifests: dict[str, PluginManifest] = {}
        self._tools: dict[str, ToolContribution] = {}
        self._screens: dict[str, ScreenContribution] = {}
        self._panels: dict[str, PanelContribution] = {}
        self._commands: dict[str, CommandContribution] = {}
        self._command_aliases: dict[str, str] = {}
        self._actions: dict[str, ActionContribution] = {}
        self._presets: dict[str, PresetContribution] = {}

    # ── registration ────────────────────────────────────────────────────
    def register_manifest(self, manifest: PluginManifest) -> None:
        errors = validate_manifest(manifest)
        if errors:
            raise ValidationError("; ".join(errors))
        if manifest.id in self._manifests:
            raise RegistryError(f"manifest already registered: {manifest.id}")
        # Check cross-manifest collisions before mutating anything.
        for tool in manifest.tools:
            self._ensure_free("tool", self._tools, tool.id)
            for cmd in tool.commands:
                self._ensure_command_free(cmd, owner_tool=tool.id)
        for screen in manifest.screens:
            self._ensure_free("screen", self._screens, screen.id)
        for panel in manifest.panels:
            self._ensure_free("panel", self._panels, panel.id)
        for action in manifest.actions:
            self._ensure_free("action", self._actions, action.id)
        for preset in manifest.presets:
            self._ensure_free("preset", self._presets, preset.id)
        for command in manifest.commands:
            self._ensure_command_free(command.name, aliases=command.aliases)

        self._manifests[manifest.id] = manifest
        for tool in manifest.tools:
            self._tools[tool.id] = tool
        for screen in manifest.screens:
            self._screens[screen.id] = screen
        for panel in manifest.panels:
            self._panels[panel.id] = panel
        for action in manifest.actions:
            self._actions[action.id] = action
        for preset in manifest.presets:
            self._presets[preset.id] = preset
        for command in manifest.commands:
            self._register_command(command)

    def _ensure_free(self, kind: str, table: dict, ident: str) -> None:
        if ident in table:
            raise RegistryError(f"{kind} id already registered: {ident}")

    def _ensure_command_free(self, name: str, *, aliases=(), owner_tool: str | None = None) -> None:
        if name in self._commands or name in self._command_aliases:
            raise RegistryError(f"command already registered: {name}")
        for alias in aliases or ():
            if alias in self._commands or alias in self._command_aliases:
                raise RegistryError(f"command alias already registered: {alias}")
        if owner_tool is not None and (name in self._commands or name in self._command_aliases):
            raise RegistryError(f"command name already registered: {name}")

    def _register_command(self, command: CommandContribution) -> None:
        self._commands[command.name] = command
        for alias in command.aliases:
            self._command_aliases[alias] = command.name

    def unregister_manifest(self, manifest_id: str) -> None:
        manifest = self._manifests.get(manifest_id)
        if manifest is None:
            return
        for tool in manifest.tools:
            self._tools.pop(tool.id, None)
        for screen in manifest.screens:
            self._screens.pop(screen.id, None)
        for panel in manifest.panels:
            self._panels.pop(panel.id, None)
        for action in manifest.actions:
            self._actions.pop(action.id, None)
        for preset in manifest.presets:
            self._presets.pop(preset.id, None)
        for command in manifest.commands:
            self._commands.pop(command.name, None)
            for alias in command.aliases:
                self._command_aliases.pop(alias, None)
        self._manifests.pop(manifest_id, None)

    def add_preset(self, preset: PresetContribution) -> None:
        errors = validate_manifest(
            PluginManifest(id="preset-check", name="preset-check", presets=(preset,))
        )
        if errors:
            raise ValidationError("; ".join(errors))
        self._ensure_free("preset", self._presets, preset.id)
        self._presets[preset.id] = preset

    def remove_preset(self, preset_id: str) -> bool:
        return self._presets.pop(preset_id, None) is not None

    # ── queries ─────────────────────────────────────────────────────────
    def manifests(self) -> list[PluginManifest]:
        return [self._manifests[key] for key in sorted(self._manifests)]

    def tools(self) -> list[ToolContribution]:
        return [self._tools[key] for key in sorted(self._tools)]

    def tool(self, tool_id: str) -> ToolContribution | None:
        return self._tools.get(tool_id)

    def screens(self) -> list[ScreenContribution]:
        return [self._screens[key] for key in sorted(self._screens)]

    def screen(self, screen_id: str) -> ScreenContribution | None:
        return self._screens.get(screen_id)

    def panels(self) -> list[PanelContribution]:
        return [self._panels[key] for key in sorted(self._panels)]

    def panel(self, panel_id: str) -> PanelContribution | None:
        return self._panels.get(panel_id)

    def commands(self) -> list[CommandContribution]:
        return [self._commands[key] for key in sorted(self._commands)]

    def command(self, name: str) -> CommandContribution | None:
        direct = self._commands.get(name)
        if direct is not None:
            return direct
        canonical = self._command_aliases.get(name)
        return self._commands.get(canonical) if canonical else None

    def actions(self) -> list[ActionContribution]:
        return [self._actions[key] for key in sorted(self._actions)]

    def action(self, action_id: str) -> ActionContribution | None:
        return self._actions.get(action_id)

    def presets(self, *, user_only: bool = False) -> list[PresetContribution]:
        items = [self._presets[key] for key in sorted(self._presets)]
        if user_only:
            items = [p for p in items if p.user]
        return items

    def export_presets(self) -> list[dict[str, Any]]:
        return [preset.to_dict() for preset in self.presets()]

    # ── capability-aware queries ────────────────────────────────────────
    def report(self, item: Any, probe: Any) -> CapabilityReport:
        return capability_report(getattr(item, "capabilities", ()) or (), probe)

    def tools_for_kind(
        self,
        kind: str | None = None,
        *,
        probe: Any = None,
        platform: str | None = None,
        include_unavailable: bool = False,
    ) -> list[ToolContribution]:
        result: list[ToolContribution] = []
        for tool in self.tools():
            if kind and tool.input_kinds and kind not in tool.input_kinds:
                continue
            if platform and platform not in tool.platforms:
                continue
            if probe is not None:
                report = self.report(tool, probe)
                if not report.available and not include_unavailable:
                    continue
            result.append(tool)
        return result

    def unavailable_tools(self, probe: Any) -> list[tuple[ToolContribution, CapabilityReport]]:
        out: list[tuple[ToolContribution, CapabilityReport]] = []
        for tool in self.tools():
            report = self.report(tool, probe)
            if not report.available:
                out.append((tool, report))
        return out

    def commands_with_availability(
        self, probe: Any
    ) -> list[tuple[CommandContribution, CapabilityReport]]:
        return [(cmd, self.report(cmd, probe)) for cmd in self.commands()]

    def search(self, query: str) -> list[ToolContribution]:
        needle = (query or "").strip().lower()
        if not needle:
            return self.tools()
        matched: list[ToolContribution] = []
        for tool in self.tools():
            haystack = " ".join(
                (tool.id, tool.title, tool.description, tool.group, *tool.keywords)
            ).lower()
            if needle in haystack:
                matched.append(tool)
        return matched
