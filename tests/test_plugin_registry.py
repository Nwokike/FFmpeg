"""Plugin-harness registry tests (no Flet page needed)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from plugins import (
    CommandContribution,
    ContributionRegistry,
    PluginHarness,
    PluginManifest,
    PresetContribution,
    RegistryError,
    ToolContribution,
    ValidationError,
    load_preset_directory,
)
from plugins.builtin import builtin_manifests
from plugins.registry import capability_report, requirement_reason, validate_manifest

ROOT = Path(__file__).resolve().parents[1]


def _probe(**overrides):
    base = {
        "encoders": {"libx264": "video", "aac": "audio"},
        "decoders": {"h264": "video", "aac": "audio"},
        "filters": {"scale", "overlay"},
        "formats": {"mp4", "mkv"},
        "bitstream_filters": {"h264_mp4toannexb"},
        "hw_devices": set(),
        "protocol_probe": {"https": "present", "http": "present"},
        "video_encoder_picks": ["libx264"],
        "audio_encoder_picks": ["aac"],
        "codec_types": {"libx264": "video", "aac": "audio", "h264": "video"},
        "gif_ok": True,
        "hls_ok": True,
        "dash_ok": False,
        "https_ok": True,
        "network_ok": True,
    }
    base.update(overrides)
    return base


def test_builtin_manifests_cover_current_routes_and_ops():
    manifests = builtin_manifests()
    assert len(manifests) == 1
    manifest = manifests[0]
    assert validate_manifest(manifest) == []
    screen_ids = {s.id for s in manifest.screens}
    for expected in (
        "dashboard",
        "convert",
        "compress",
        "cut",
        "extract",
        "filters",
        "audio",
        "probe",
        "capture",
        "streams",
        "join",
        "terminal",
        "engine_info",
        "history",
        "settings",
        "result",
    ):
        assert expected in screen_ids
    tool_ids = {t.id for t in manifest.tools}
    for expected in (
        "convert",
        "compress",
        "cut",
        "join",
        "extract",
        "filters",
        "audio",
        "probe",
        "capture",
        "streams",
        "terminal",
    ):
        assert expected in tool_ids
    command_ops = {c.op for c in manifest.commands if c.op}
    for expected in (
        "convert",
        "compress",
        "cut",
        "extract_audio",
        "extract_frames",
        "extract_subtitles",
        "record",
        "concat",
        "remux",
        "create_gif",
        "mux_subs",
        "burn_subs",
        "attachments",
        "thumbnail_sheet",
    ):
        assert expected in command_ops
    # Tool manifests derive media kinds from the single constants source.
    from core.constants import TOOL_MEDIA_KINDS

    for tool in manifest.tools:
        expected = TOOL_MEDIA_KINDS.get(tool.id)
        if expected is not None:
            assert set(tool.input_kinds) == set(expected)


def test_register_validate_query_and_duplicates():
    registry = ContributionRegistry()
    manifest = PluginManifest(
        id="test.demo",
        name="Demo",
        tools=(
            ToolContribution(
                id="demo_tool",
                title="Demo Tool",
                group="Test",
                input_kinds=("video",),
                view="convert",
                commands=("demo",),
                capabilities=("encoder:libx264",),
                keywords=("sample",),
            ),
        ),
        screens=(),
        commands=(
            CommandContribution(
                name="demo",
                title="Demo",
                aliases=("dm",),
                op="convert",
                capabilities=("encoder:libx264",),
            ),
        ),
        panels=(),
    )
    registry.register_manifest(manifest)
    assert registry.tool("demo_tool").title == "Demo Tool"
    assert registry.command("dm").name == "demo"
    assert registry.search("sample")[0].id == "demo_tool"
    assert [t.id for t in registry.tools_for_kind("video", probe=_probe())] == ["demo_tool"]
    assert registry.tools_for_kind("audio", probe=_probe()) == []

    with pytest.raises(RegistryError):
        registry.register_manifest(manifest)

    bad = PluginManifest(
        id="test.bad",
        name="Bad",
        tools=(ToolContribution(id="demo_tool", title="Clash"),),
    )
    with pytest.raises(RegistryError):
        registry.register_manifest(bad)

    registry.unregister_manifest("test.demo")
    assert registry.tool("demo_tool") is None
    assert registry.command("dm") is None


def test_validation_rejects_bad_ids_capabilities_slots_and_duplicates():
    manifest = PluginManifest(
        id="Bad Manifest!",
        name="",
        tools=(
            ToolContribution(id="ok", title="OK", capabilities=("bogus",)),
            ToolContribution(id="ok", title="Dup"),
        ),
        panels=(__import__("plugins").PanelContribution(id="p", title="P", slot="nowhere"),),
    )
    errors = validate_manifest(manifest)
    joined = "\n".join(errors)
    assert "invalid manifest id" in joined
    assert "manifest name is required" in joined
    assert "duplicate tool id" in joined
    assert "invalid capability" in joined
    assert "invalid slot" in joined
    with pytest.raises(ValidationError):
        ContributionRegistry().register_manifest(manifest)


def test_capability_gating_uses_probe_shape_no_hardcoded_codec_list():
    probe = _probe()
    assert capability_report(("encoder:libx264", "filter:scale", "protocol:https"), probe).available
    report = capability_report(
        ("encoder:libvpx", "filter:blur", "format:mp4", "capacity:gif"), probe
    )
    assert not report.available
    assert report.missing == ("encoder:libvpx", "filter:blur")
    assert any("libvpx" in r for r in report.reasons)

    assert capability_report(("any_encoder:video", "dash" and "capacity:dash"), probe).missing == (
        "capacity:dash",
    )
    assert capability_report(("any_encoder:audio", "any_encoder:nope"), probe).missing == (
        "any_encoder:nope",
    )
    assert requirement_reason("decoder:h264", probe) is None
    assert requirement_reason("bitstream_filter:h264_mp4toannexb", probe) is None
    assert requirement_reason("device:cuda", probe) is not None


def test_tool_availability_and_unavailable_reporting():
    registry = ContributionRegistry()
    registry.register_manifest(
        PluginManifest(
            id="test.gated",
            name="Gated",
            tools=(
                ToolContribution(
                    id="needs_h265",
                    title="H265",
                    capabilities=("encoder:libx265",),
                ),
                ToolContribution(
                    id="free",
                    title="Free",
                ),
            ),
        )
    )
    probe = _probe()
    available = [t.id for t in registry.tools_for_kind(probe=probe)]
    assert available == ["free"]
    all_tools = [t.id for t in registry.tools_for_kind(probe=probe, include_unavailable=True)]
    assert all_tools == ["free", "needs_h265"]
    missing = registry.unavailable_tools(probe)
    assert [t.id for t, _ in missing] == ["needs_h265"]
    assert missing[0][1].missing == ("encoder:libx265",)


def test_user_presets_are_data_only_and_validated(tmp_path):
    good = {
        "id": "whatsapp",
        "title": "WhatsApp 16MB",
        "tool": "compress",
        "description": "Target limit",
        "params": {"target_size_mb": 16.0},
    }
    (tmp_path / "good.json").write_text(json.dumps(good), encoding="utf-8")
    (tmp_path / "multi.json").write_text(
        json.dumps(
            [
                {"id": "web1080", "title": "Web 1080p", "tool": "convert", "params": {"crf": 28}},
                {"id": "bad", "title": "Bad", "tool": "convert", "params": "oops"},
            ]
        ),
        encoding="utf-8",
    )
    (tmp_path / "unknown.json").write_text(
        json.dumps({**good, "id": "badfield", "evil": "code"}), encoding="utf-8"
    )
    (tmp_path / "broken.json").write_text("{not json", encoding="utf-8")

    presets = load_preset_directory(tmp_path)
    assert {p.id for p in presets} == {"whatsapp", "web1080"}
    assert all(p.user for p in presets)

    harness = PluginHarness().load_builtins()
    assert harness.register_user_presets(tmp_path) == 2
    assert "whatsapp" in {p.id for p in harness.registry.presets(user_only=True)}
    exported = harness.registry.export_presets()
    assert any(p["id"] == "whatsapp" and p["params"]["target_size_mb"] == 16.0 for p in exported)
    assert harness.registry.remove_preset("whatsapp") is True
    assert harness.registry.remove_preset("whatsapp") is False


def test_harness_lifecycle_and_validate():
    harness = PluginHarness().load_builtins()
    probe = _probe()
    report = harness.validate(probe)
    assert set(report) == {"tools", "commands", "panels"}
    assert all(item.available for item in report["tools"].values())
    assert harness.activate("builtin.studio") is True
    assert harness.active_manifests() == ["builtin.studio"]
    assert harness.activate("missing") is False
    assert harness.dispose("builtin.studio") is True
    assert harness.dispose("builtin.studio") is False

    custom = PluginManifest(
        id="user.macros",
        name="User Macros",
        presets=(PresetContribution(id="user.p1", title="P1", tool="convert", params={"crf": 24}),),
    )
    harness.register(custom)
    assert "user.macros" in {m.id for m in harness.registry.manifests()}


def test_builtin_screens_cover_shell_active_views():
    from app_shell import ACTIVE_VIEWS

    registry = ContributionRegistry()
    for manifest in builtin_manifests():
        registry.register_manifest(manifest)
    screen_ids = {s.id for s in registry.screens()}
    # dashboard is a shell mode (Home/Jobs/Settings tabs); every other active
    # view must have a declared screen contribution.
    assert ACTIVE_VIEWS - {"dashboard"} <= screen_ids


def test_builtin_command_ops_equal_job_dispatch_ops():
    import threading

    from core.state import Job, state
    from services.engine_service import EngineService
    from services.job_dispatch import _build_job_dispatch

    registry = ContributionRegistry()
    for manifest in builtin_manifests():
        registry.register_manifest(manifest)
    declared = {c.op for c in registry.commands() if c.op}
    dispatch = _build_job_dispatch(
        EngineService(),
        state,
        Job(op="convert", input_path="x", output_path="y"),
        None,
        threading.Event(),
    )
    assert declared == set(dispatch)


def test_runtime_harness_singleton_loads_user_presets(tmp_path, monkeypatch):
    from plugins import runtime

    presets = tmp_path / "presets"
    presets.mkdir()
    (presets / "custom.json").write_text(
        json.dumps(
            {
                "id": "my_preset",
                "title": "My Preset",
                "tool": "convert",
                "params": {"crf": 27},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(runtime, "_preset_dir", lambda: presets)
    runtime.reset_harness()
    try:
        harness = runtime.get_harness()
        assert harness.registry.tool("convert") is not None
        assert "my_preset" in {p.id for p in harness.registry.presets(user_only=True)}
        assert runtime.get_harness() is harness
    finally:
        runtime.reset_harness()
