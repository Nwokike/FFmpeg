"""Manifest + inventory + parity-gate tests (no Android build required)."""

from __future__ import annotations

import copy
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
MANIFEST_PATH = ROOT / "packaging" / "engine_manifest.json"


def _load_script(name: str):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


engine_manifest = _load_script("engine_manifest")
check_engine_parity = _load_script("check_engine_parity")


def _manifest() -> dict:
    return engine_manifest.load_manifest(MANIFEST_PATH)


def _base_inventory(manifest: dict) -> dict:
    media = engine_manifest.media_configure_tokens(manifest)
    backend = engine_manifest.normalize_configure_tokens(
        manifest["platform_backends"]["desktop_linux"]["configure_tokens"]
    )
    return {
        "schema": 1,
        "av_version": manifest["engine"]["av_version"],
        "ffmpeg_version_info": manifest["engine"]["ffmpeg_version"],
        "library_versions": {
            "libavcodec": [63, 1, 102],
            "libavformat": [63, 1, 102],
            "libavutil": [61, 1, 102],
        },
        "configure_tokens": sorted(set(media) | set(backend)),
        "codecs": {
            "all": ["mpeg4", "aac", "h264"],
            "encoders": ["mpeg4", "aac", "libx264"],
            "decoders": ["h264", "aac", "mpeg4"],
        },
        "formats": ["mp4", "matroska", "mp3"],
        "filters": ["scale", "overlay", "loudnorm"],
        "bitstream_filters": ["h264_mp4toannexb"],
        "options": {
            "encoders": {
                "libx264": ["b", "crf", "preset"],
                "mpeg4": ["b", "qscale"],
            }
        },
    }


def test_manifest_is_valid_and_self_consistent():
    manifest = _manifest()
    assert engine_manifest.validate_manifest(manifest) == []
    assert len(engine_manifest.manifest_hash(manifest)) == 64
    assert manifest["engine"]["ffmpeg_version"] == "9.0.2"
    assert manifest["engine"]["av_version"] == "19.0.2"
    assert manifest["source_of_truth"]["builder"] == "PyAV-Org/pyav-ffmpeg"
    names = {pkg["name"] for pkg in manifest["packages"]}
    for expected in ("gnutls", "libsvtav1", "libvmaf", "x264", "x265", "opus", "webp"):
        assert expected in names
    media_tokens = " ".join(manifest["media_policy"]["configure_tokens"])
    for forbidden in ("--enable-libaom", "--enable-mbedtls", "--enable-libfreetype"):
        assert forbidden not in media_tokens
    for backend in ("--enable-nvenc", "--enable-alsa", "--enable-libxcb"):
        assert backend in manifest["platform_backends"]["desktop_linux"]["configure_tokens"]
        assert backend not in manifest["media_policy"]["configure_tokens"]
    android_tokens = manifest["platform_backends"]["android"]["configure_tokens"]
    assert any("alsa" in tok for tok in android_tokens)


def test_manifest_validator_rejects_broken_manifest():
    manifest = copy.deepcopy(_manifest())
    manifest["engine"]["ffmpeg_sha256"] = "nope"
    manifest["media_policy"]["configure_tokens"].append("not-a-token")
    manifest["packages"].append(copy.deepcopy(manifest["packages"][0]))
    errors = engine_manifest.validate_manifest(manifest)
    assert any("ffmpeg_sha256" in e for e in errors)
    assert any("invalid configure token" in e for e in errors)
    assert any("duplicate package" in e for e in errors)


def test_manifest_matches_installed_desktop_wheel_configure():
    inventory_mod = _load_script("engine_inventory")
    manifest = _manifest()

    tokens = inventory_mod.configure_tokens(inventory_mod.find_configure_string())
    assert tokens, "could not read embedded FFmpeg configure from installed wheel"
    media = set(engine_manifest.media_configure_tokens(manifest))
    backend = set(
        engine_manifest.normalize_configure_tokens(
            manifest["platform_backends"]["desktop_linux"]["configure_tokens"]
        )
    )
    observed_shared = {
        t
        for t in tokens
        if (t.startswith("--enable-") or t.startswith("--disable-")) and t not in backend
    }
    assert observed_shared == media


def test_inventory_script_reports_live_av_surface():
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / "engine_inventory.py"), "--json", "--no-options"],
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    inventory = json.loads(proc.stdout)
    import av
    import av.filter

    assert inventory["av_version"] == av.__version__
    assert inventory["ffmpeg_version_info"] == str(av.ffmpeg_version_info)
    assert set(inventory["filters"]) == set(av.filter.filters_available)
    assert set(inventory["formats"]) == set(av.formats_available)
    assert set(inventory["bitstream_filters"]) == set(av.bitstream_filters_available)
    assert "mpeg4" in inventory["codecs"]["encoders"]
    assert "h264" in inventory["codecs"]["decoders"]
    assert inventory["configure_tokens"]


def test_parity_passes_for_identical_inventories():
    manifest = _manifest()
    base = _base_inventory(manifest)
    report = check_engine_parity.compare_inventories(
        manifest, {"desktop": base, "android": copy.deepcopy(base)}
    )
    assert report["ok"] is True, report["errors"]


def test_parity_fails_on_unallowlisted_codec_delta():
    manifest = _manifest()
    desktop = _base_inventory(manifest)
    android = copy.deepcopy(desktop)
    android["codecs"]["encoders"].remove("libx264")
    report = check_engine_parity.compare_inventories(
        manifest, {"desktop": desktop, "android": android}
    )
    assert report["ok"] is False
    assert any("libx264" in err for err in report["errors"])


def test_parity_allows_platform_hardware_backends_only():
    manifest = _manifest()
    desktop = _base_inventory(manifest)
    android = copy.deepcopy(desktop)
    desktop["codecs"]["encoders"].append("h264_nvenc")
    desktop["formats"].append("fbdev")
    report = check_engine_parity.compare_inventories(
        manifest, {"desktop": desktop, "android": android}
    )
    assert report["ok"] is True, report["errors"]
    assert any("h264_nvenc" in item for item in report["allowed_deltas"])


def test_parity_fails_on_media_configure_delta():
    manifest = _manifest()
    desktop = _base_inventory(manifest)
    android = copy.deepcopy(desktop)
    android["configure_tokens"].remove("--enable-libsvtav1")
    report = check_engine_parity.compare_inventories(
        manifest, {"desktop": desktop, "android": android}
    )
    assert report["ok"] is False
    assert any("libsvtav1" in err for err in report["errors"])


def test_parity_fails_on_library_version_or_option_delta():
    manifest = _manifest()
    desktop = _base_inventory(manifest)
    android = copy.deepcopy(desktop)
    android["library_versions"]["libavcodec"] = [63, 2, 0]
    android["options"]["encoders"]["libx264"] = ["b"]
    report = check_engine_parity.compare_inventories(
        manifest, {"desktop": desktop, "android": android}
    )
    assert report["ok"] is False
    assert any("library_versions" in err for err in report["errors"])
    assert any("option names differ for encoders codec libx264" in err for err in report["errors"])
