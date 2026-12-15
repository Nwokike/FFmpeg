#!/usr/bin/env python3
"""Validate/load/hash the single engine build contract.

The manifest in ``packaging/engine_manifest.json`` is derived from upstream
PyAV's own FFmpeg build definition (PyAV-Org/pyav-ffmpeg tag 9.0.2-1). Both the
desktop reference wheels and the Android FFmpeg/av wheels are checked against
it; no build step may keep a second hand-curated component list.

Stdlib only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = ROOT / "packaging" / "engine_manifest.json"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def load_manifest(path: str | Path | None = None) -> dict:
    p = Path(path) if path else DEFAULT_MANIFEST
    with p.open(encoding="utf-8") as fh:
        return json.load(fh)


def normalize_configure_token(token: str) -> str:
    """Remove shell quoting and canonicalize comma-separated option lists."""
    token = token.strip()
    if "'" in token or '"' in token:
        try:
            parts = shlex.split(token, posix=True)
            if parts:
                token = parts[0]
        except ValueError:
            token = token.strip("'\"")
    if "=" in token:
        key, value = token.split("=", 1)
        value = value.strip().strip("'\"")
        if "," in value:
            value = ",".join(sorted(part for part in value.split(",") if part))
        token = f"{key}={value}"
    return token


def normalize_configure_tokens(tokens) -> list[str]:
    return sorted({normalize_configure_token(str(t)) for t in tokens})


def media_configure_tokens(manifest: dict) -> list[str]:
    return normalize_configure_tokens(manifest["media_policy"]["configure_tokens"])


def manifest_hash(manifest: dict | None = None) -> str:
    data = manifest if manifest is not None else load_manifest()
    blob = json.dumps(data, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def validate_manifest(manifest: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(manifest, dict):
        return ["manifest must be a JSON object"]
    if manifest.get("schema") != 1:
        errors.append("schema must be 1")

    engine = manifest.get("engine") or {}
    for key in ("av_version", "ffmpeg_version", "ffmpeg_source_url", "ffmpeg_sha256"):
        if not engine.get(key):
            errors.append(f"engine.{key} is required")  # noqa: PERF401
    if engine.get("ffmpeg_sha256") and not _SHA256_RE.match(str(engine["ffmpeg_sha256"])):
        errors.append("engine.ffmpeg_sha256 must be a lowercase sha256")

    source = manifest.get("source_of_truth") or {}
    for key in ("builder", "tag", "commit"):
        if not source.get(key):
            errors.append(f"source_of_truth.{key} is required")  # noqa: PERF401

    media = manifest.get("media_policy") or {}
    tokens = media.get("configure_tokens")
    if not isinstance(tokens, list) or not tokens:
        errors.append("media_policy.configure_tokens must be a non-empty list")
    else:
        for token in tokens:
            if not isinstance(token, str) or not token.startswith("--"):
                errors.append(f"invalid configure token: {token!r}")  # noqa: PERF401
        norm = normalize_configure_tokens(tokens)
        if len(norm) != len(set(norm)):
            errors.append("duplicate configure tokens")
    libs = media.get("external_libraries")
    if not isinstance(libs, list) or not libs:
        errors.append("media_policy.external_libraries must be a non-empty list")

    backends = manifest.get("platform_backends")
    if not isinstance(backends, dict) or not backends:
        errors.append("platform_backends is required")
        backends = {}
    media_set = set(normalize_configure_tokens(tokens or []))
    for name, backend in backends.items():
        if name == "description":
            continue
        if not isinstance(backend, dict):
            errors.append(f"platform_backends.{name} must be an object")
            continue
        btok = backend.get("configure_tokens")
        if not isinstance(btok, list):
            errors.append(f"platform_backends.{name}.configure_tokens must be a list")
            continue
        overlap = media_set & set(normalize_configure_tokens(btok))
        if overlap:
            errors.append(f"platform_backends.{name} repeats media tokens: {sorted(overlap)}")
    if "android" not in backends:
        errors.append("platform_backends.android is required")

    packages = manifest.get("packages")
    if not isinstance(packages, list) or not packages:
        errors.append("packages must be a non-empty list")
        packages = []
    names: set[str] = set()
    for pkg in packages:
        if not isinstance(pkg, dict):
            errors.append("package entry must be an object")
            continue
        name = pkg.get("name")
        if not name:
            errors.append("package missing name")
            continue
        if name in names:
            errors.append(f"duplicate package: {name}")
        names.add(name)
        if not pkg.get("source_url"):
            errors.append(f"package {name} missing source_url")
        if not pkg.get("sha256") or not _SHA256_RE.match(str(pkg["sha256"])):
            errors.append(f"package {name} has invalid sha256")
    if "ffmpeg" not in names:
        errors.append("packages must include ffmpeg")
    else:
        ff = next(pkg for pkg in packages if pkg.get("name") == "ffmpeg")
        if ff.get("sha256") != engine.get("ffmpeg_sha256"):
            errors.append("packages[ffmpeg].sha256 != engine.ffmpeg_sha256")

    parity = manifest.get("parity") or {}
    for key in ("must_match", "platform_exempt_configure_tokens"):
        if not isinstance(parity.get(key), list):
            errors.append(f"parity.{key} must be a list")  # noqa: PERF401
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--hash", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        manifest = load_manifest(args.manifest)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"cannot read manifest: {exc}", file=sys.stderr)
        return 2
    errors = validate_manifest(manifest)
    if args.json:
        print(
            json.dumps(
                {
                    "ok": not errors,
                    "errors": errors,
                    "hash": manifest_hash(manifest),
                    "manifest": args.manifest,
                },
                indent=2,
            )
        )
    else:
        if errors:
            for err in errors:
                print(f"error: {err}", file=sys.stderr)
        else:
            print(f"manifest valid: {args.manifest}")
        if args.hash:
            print(manifest_hash(manifest))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
