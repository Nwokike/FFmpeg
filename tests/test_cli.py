"""Offline tests for the professional CLI (same parser/engine as the app)."""

from __future__ import annotations

import json
from pathlib import Path

from cli.main import EXIT_INPUT, EXIT_USAGE, main


def _parse_out(capsys) -> dict:
    captured = capsys.readouterr()
    return json.loads(captured.out)


def test_plan_json_reports_validated_job(synthetic_media, tmp_path, capsys):
    out = tmp_path / "out.mp4"
    code = main(["plan", "--json", f"ffmpeg -i {synthetic_media.path} -c:v mpeg4 -crf 23 {out}"])
    assert code == 0
    payload = _parse_out(capsys)
    assert payload["ok"] is True
    assert payload["op"] == "convert"
    assert payload["input_path"] == synthetic_media.path
    assert payload["output_path"] == str(out)
    assert payload["params"]["video_codec"] == "mpeg4"
    assert payload["params"]["encoder_options"]["crf"] == "23"


def test_plan_refuses_unknown_flag_with_usage_exit(synthetic_media, tmp_path, capsys):
    out = tmp_path / "out.mp4"
    code = main(["plan", "--json", f"ffmpeg -i {synthetic_media.path} -mystery-flag 1 {out}"])
    assert code == EXIT_USAGE
    payload = _parse_out(capsys)
    assert payload["ok"] is False
    assert payload["code"] == EXIT_USAGE
    assert "mystery-flag" in payload["error"]


def test_probe_json_reports_media_facts(synthetic_media, capsys):
    code = main(["probe", synthetic_media.path, "--json"])
    assert code == 0
    payload = _parse_out(capsys)
    assert payload["file_path"] == synthetic_media.path
    assert payload["duration_s"] > 0
    assert payload["video_stream"]["codec_name"] == "h264"
    assert payload["audio_stream"]["codec_name"] == "aac"


def test_probe_missing_file_is_input_error(tmp_path, capsys):
    missing = tmp_path / "missing.mp4"
    code = main(["probe", str(missing), "--json"])
    assert code == EXIT_INPUT
    payload = _parse_out(capsys)
    assert payload["ok"] is False
    assert "not found" in payload["error"]


def test_capabilities_come_from_installed_wheel(capsys):
    assert main(["capabilities", "summary", "--json"]) == 0
    summary = _parse_out(capsys)
    assert summary["data"]["encoder_count"] > 0
    assert summary["data"]["filter_count"] > 0

    assert main(["capabilities", "encoders", "--json"]) == 0
    encoders = _parse_out(capsys)["data"]
    assert "mpeg4" in encoders

    assert main(["capabilities", "filters", "--json"]) == 0
    filters = _parse_out(capsys)["data"]
    assert filters


def test_capabilities_options_schema(capsys):
    assert main(["capabilities", "options", "--codec", "mpeg4", "--json"]) == 0
    schema = _parse_out(capsys)["data"]
    assert isinstance(schema, list)
    names = {entry["name"] for entry in schema}
    assert "b" in names or "qscale" in names or names


def test_run_dry_run_has_no_side_effects(synthetic_media, tmp_path, capsys):
    out = tmp_path / "not-written.mp4"
    code = main(
        ["run", "--dry-run", "--json", f"ffmpeg -i {synthetic_media.path} -c:v mpeg4 {out}"]
    )
    assert code == 0
    payload = _parse_out(capsys)
    assert payload["dry_run"] is True
    assert not out.exists()


def test_run_audio_only_command_end_to_end(synthetic_media, tmp_path, capsys):
    out = tmp_path / "audio.flac"
    code = main(
        [
            "run",
            "--json",
            "--progress",
            "jsonl",
            f"ffmpeg -i {synthetic_media.path} -vn -c:a flac {out}",
        ]
    )
    captured = capsys.readouterr()
    assert code == 0, captured.err
    payload = json.loads(captured.out)
    assert payload["ok"] is True
    assert Path(payload["output_path"]) == out
    assert out.is_file() and out.stat().st_size > 0
    assert payload["output_size_bytes"] > 0


def test_presets_command_lists_plugin_presets(tmp_path, monkeypatch, capsys):
    from plugins import runtime

    presets_dir = tmp_path / "presets"
    presets_dir.mkdir()
    (presets_dir / "p.json").write_text(
        json.dumps(
            {"id": "small", "title": "Small", "tool": "compress", "params": {"target_size_mb": 8}}
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(runtime, "_preset_dir", lambda: presets_dir)
    runtime.reset_harness()
    try:
        assert main(["presets", "--json"]) == 0
        payload = _parse_out(capsys)
        assert payload["ok"] is True
        ids = [item["id"] for item in payload["presets"]]
        assert "small" in ids
    finally:
        runtime.reset_harness()
