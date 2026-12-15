#!/usr/bin/env python3
"""Compare engine inventories across platforms against the manifest contract.

Usage::

    python scripts/check_engine_parity.py desktop.json android-arm64-v8a.json
    python scripts/check_engine_parity.py --json desktop.json android-arm64-v8a.json

Exit 0 when all non-platform-backend capabilities match; 1 on any delta.
Only OS/hardware backend tokens/codecs/formats listed in the manifest's
``parity`` allowlists may differ; media capabilities must be identical.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from engine_manifest import (
    DEFAULT_MANIFEST,
    load_manifest,
    media_configure_tokens,
    normalize_configure_token,
    normalize_configure_tokens,
    validate_manifest,
)


def _read_inventory(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_exempt_codec(name: str, prefixes: list[str]) -> bool:
    low = name.lower()
    return any(low.startswith(p.lower()) for p in prefixes)


def _is_exempt_filter(name: str, prefixes: list[str]) -> bool:
    low = name.lower()
    return any(low.startswith(p.lower()) for p in prefixes)


def compare_inventories(manifest: dict, inventories: dict[str, dict]) -> dict:
    """Return a structured report: errors list + allowed_deltas list."""
    errors: list[str] = []
    allowed: list[str] = []
    names = list(inventories)
    if len(names) < 2:
        errors.append("at least two inventories are required")
        return {"ok": False, "errors": errors, "allowed_deltas": allowed}

    parity = manifest.get("parity") or {}
    exempt_tokens = {
        normalize_configure_token(t) for t in parity.get("platform_exempt_configure_tokens", [])
    }
    exempt_codec_prefixes = list(parity.get("platform_exempt_codec_prefixes", []))
    exempt_filter_prefixes = list(parity.get("platform_exempt_filter_prefixes", []))
    exempt_formats = set(parity.get("platform_exempt_formats", []))
    expected_media_tokens = set(media_configure_tokens(manifest))

    for key in ("av_version", "ffmpeg_version_info", "library_versions"):
        values = {n: inventories[n].get(key) for n in names}
        ref_name, ref_value = names[0], values[names[0]]
        for n in names[1:]:
            if values[n] != ref_value:
                errors.append(f"{key} differs: {ref_name}={ref_value!r} vs {n}={values[n]!r}")  # noqa: PERF401

    def _compare_set(label: str, getter, exempt_pred=None) -> None:
        sets = {n: set(getter(inventories[n])) for n in names}
        for n in names:
            filtered = {x for x in sets[n] if not (exempt_pred and exempt_pred(x))}
            excluded = sorted(sets[n] - filtered)
            if excluded:
                allowed.append(f"{n}: {label} platform-exempt: {', '.join(excluded)}")
            if label == "configure tokens":
                filtered &= expected_media_tokens
            sets[n] = filtered
        ref_name = names[0]
        ref = sets[ref_name]
        for n in names[1:]:
            missing = sorted(ref - sets[n])
            extra = sorted(sets[n] - ref)
            if missing:
                errors.append(f"{label}: {n} missing vs {ref_name}: {missing}")
            if extra:
                errors.append(f"{label}: {n} extra vs {ref_name}: {extra}")

    _compare_set(
        "codecs.encoders",
        lambda inv: (inv.get("codecs") or {}).get("encoders", []),
        lambda x: _is_exempt_codec(x, exempt_codec_prefixes),
    )
    _compare_set(
        "codecs.decoders",
        lambda inv: (inv.get("codecs") or {}).get("decoders", []),
        lambda x: _is_exempt_codec(x, exempt_codec_prefixes),
    )
    _compare_set(
        "filters",
        lambda inv: inv.get("filters", []),
        lambda x: _is_exempt_filter(x, exempt_filter_prefixes),
    )
    _compare_set(
        "formats",
        lambda inv: inv.get("formats", []),
        lambda x: x in exempt_formats,
    )
    _compare_set("bitstream_filters", lambda inv: inv.get("bitstream_filters", []))

    # Configure tokens: compare shared media policy only; platform backends
    # (and non-enable/disable build args) are out of scope.
    media_sets = {}
    for n in names:
        raw = inventories[n].get("configure_tokens") or []
        normalized = normalize_configure_tokens(raw)
        shared = {
            t
            for t in normalized
            if (t.startswith("--enable-") or t.startswith("--disable-")) and t not in exempt_tokens
        }
        if shared != expected_media_tokens:
            missing = sorted(expected_media_tokens - shared)
            extra = sorted(shared - expected_media_tokens)
            if missing:
                errors.append(f"{n}: configure missing manifest media tokens: {missing}")
            if extra:
                errors.append(f"{n}: configure has non-manifest media tokens: {extra}")
        media_sets[n] = shared
    ref = media_sets[names[0]]
    for n in names[1:]:
        if media_sets[n] != ref:
            errors.append(f"shared media configure differs between {names[0]} and {n}")  # noqa: PERF401

    # Option schemas: compare only when both sides provide them.
    for group in ("encoders", "decoders"):
        for n in names:
            options = (inventories[n].get("options") or {}).get(group)
            if options is None:
                continue
            ref_opts = (inventories[names[0]].get("options") or {}).get(group)
            if ref_opts is None:
                continue
            ref_keys = set(ref_opts)
            keys = set(options)
            missing = sorted(ref_keys - keys)
            extra = sorted(keys - ref_keys)
            if missing:
                errors.append(f"{n}: option schemas missing codecs: {missing}")
            if extra:
                errors.append(f"{n}: option schemas extra codecs: {extra}")
            for codec in sorted(ref_keys & keys):
                if sorted(options[codec]) != sorted(ref_opts[codec]):
                    errors.append(f"{n}: option names differ for {group} codec {codec}")  # noqa: PERF401

    return {"ok": not errors, "errors": errors, "allowed_deltas": allowed}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventories", nargs="+", help="inventory JSON files")
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    manifest = load_manifest(args.manifest)
    manifest_errors = validate_manifest(manifest)
    if manifest_errors:
        for err in manifest_errors:
            print(f"manifest error: {err}", file=sys.stderr)
        return 1
    try:
        inventories = {Path(p).name: _read_inventory(p) for p in args.inventories}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read inventory: {exc}", file=sys.stderr)
        return 1
    report = compare_inventories(manifest, inventories)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for item in report["allowed_deltas"]:
            print(f"allowed: {item}")
        for err in report["errors"]:
            print(f"parity failure: {err}", file=sys.stderr)
        if report["ok"]:
            print(
                f"parity OK: {', '.join(inventories)} match "
                f"FFmpeg {manifest['engine']['ffmpeg_version']} / av {manifest['engine']['av_version']}"
            )
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
