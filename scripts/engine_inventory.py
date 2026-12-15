#!/usr/bin/env python3
"""Emit a deterministic JSON inventory of the installed PyAV/FFmpeg wheel.

Run with the venv Python that has ``av`` installed::

    .venv/bin/python scripts/engine_inventory.py --json > inventory.json

Used by CI parity: the desktop wheel and every Android wheel/ABI emit the same
inventory shape, and ``scripts/check_engine_parity.py`` fails on any
non-platform delta. Only ``av``/stdlib are required (no Flet imports).
"""

from __future__ import annotations

import argparse
import glob
import json
import re
import shlex
from pathlib import Path

_QUOTE_RE = re.compile(r"['\"]")


def _normalize_token(token: str) -> str:
    token = token.strip()
    if "'" in token or '"' in token:
        try:
            parts = shlex.split(token, posix=True)
            if parts:
                token = parts[0]
        except ValueError:
            token = _QUOTE_RE.sub("", token)
    if "=" in token:
        key, value = token.split("=", 1)
        value = value.strip().strip("'\"")
        if "," in value:
            value = ",".join(sorted(x for x in value.split(",") if x))
        token = f"{key}={value}"
    return token


def find_configure_string() -> str:
    """Locate FFmpeg's embedded configure line in the bundled libavutil."""
    import av

    here = Path(av.__file__).resolve().parent
    candidates: list[str] = []
    for pattern in (
        "av.libs/libavutil*",
        "**/libavutil*.so*",
        "**/avutil*.dll",
        "**/libavutil*.dylib",
    ):
        candidates.extend(glob.glob(str(here.parent / pattern), recursive=True))  # noqa: PTH207
        candidates.extend(glob.glob(str(here / pattern), recursive=True))  # noqa: PTH207
    seen: set[str] = set()
    for path in candidates:
        if path in seen or not Path(path).is_file():
            continue
        seen.add(path)
        try:
            blob = Path(path).read_bytes()
        except OSError:
            continue
        idx = blob.find(b"--prefix=")
        if idx == -1:
            idx = blob.find(b"--disable-programs")
        if idx == -1:
            continue
        end = blob.find(b"\x00", idx)
        if end == -1:
            continue
        text = blob[idx:end].decode("utf-8", "replace")
        if "--" in text:
            return text
    return ""


def configure_tokens(configure_string: str) -> list[str]:
    if not configure_string:
        return []
    try:
        raw = shlex.split(configure_string, posix=True)
    except ValueError:
        raw = configure_string.split()
    tokens = [t for t in raw if t.startswith("--")]
    return sorted({_normalize_token(t) for t in tokens})


def collect_codecs(av) -> dict:
    all_names = sorted({str(name) for name in av.codecs_available})
    encoders: list[str] = []
    decoders: list[str] = []
    enc_by_type: dict[str, list[str]] = {}
    dec_by_type: dict[str, list[str]] = {}
    for name in all_names:
        for mode, bucket, by_type in (
            ("r", decoders, dec_by_type),
            ("w", encoders, enc_by_type),
        ):
            try:
                codec = av.codec.Codec(name, mode)
            except Exception:
                continue
            bucket.append(name)
            kind = str(getattr(codec, "type", "") or "other")
            by_type.setdefault(kind, []).append(name)
    for by_type in (enc_by_type, dec_by_type):
        for kind in by_type:
            by_type[kind] = sorted(by_type[kind])
    return {
        "all": all_names,
        "encoders": sorted(encoders),
        "decoders": sorted(decoders),
        "encoders_by_type": enc_by_type,
        "decoders_by_type": dec_by_type,
    }


def collect_encoder_options(av, codecs: dict, *, include_decoders: bool = False) -> dict:
    def _schema(name: str, mode: str) -> list[str] | None:
        try:
            ctx = av.CodecContext.create(name, mode)
            options = list(ctx.supported_options.generic) + list(ctx.supported_options.private)
            return sorted({str(getattr(o, "name", o)) for o in options})
        except Exception:
            return None

    encoders = {}
    for name in codecs["encoders"]:
        names = _schema(name, "w")
        if names is not None:
            encoders[name] = names
    result: dict = {"encoders": encoders}
    if include_decoders:
        decoders = {}
        for name in codecs["decoders"]:
            names = _schema(name, "r")
            if names is not None:
                decoders[name] = names
        result["decoders"] = decoders
    return result


def collect_inventory(*, options: bool = True, decoder_options: bool = False) -> dict:
    import av

    try:
        import av.config as av_config
    except Exception:
        av_config = None

    codecs = collect_codecs(av)
    try:
        filters = sorted(str(x) for x in av.filter.filters_available)
    except Exception:
        try:
            import av.filter

            filters = sorted(str(x) for x in av.filter.filters_available)
        except Exception:
            filters = []
    try:
        hwdevices_mod = __import__("av.codec.hwaccel", fromlist=["hwdevices_available"])
        hwdevices = sorted(str(x) for x in hwdevices_mod.hwdevices_available())
    except Exception:
        hwdevices = []

    library_versions = {
        str(name): list(version) for name, version in dict(av.library_versions).items()
    }
    configure = find_configure_string()
    inventory = {
        "schema": 1,
        "av_version": str(av.__version__),
        "ffmpeg_version_info": str(av.ffmpeg_version_info),
        "library_versions": library_versions,
        "configure": configure,
        "configure_tokens": configure_tokens(configure),
        "codecs": codecs,
        "formats": sorted(str(x) for x in av.formats_available),
        "filters": filters,
        "bitstream_filters": sorted(str(x) for x in av.bitstream_filters_available),
        "hwdevices": hwdevices,
    }
    if options:
        inventory["options"] = collect_encoder_options(av, codecs, include_decoders=decoder_options)
    # av.config might expose a build hash in some wheels; keep it optional.
    if av_config is not None:
        for attr in ("FFMPEG_LICENSE", "FFMPEG_CONFIGURATION"):
            if hasattr(av_config, attr):
                inventory.setdefault("av_config", {})[attr] = str(getattr(av_config, attr))
    return inventory


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="emit JSON to stdout")
    parser.add_argument("--out", help="write JSON to this path")
    parser.add_argument("--no-options", action="store_true", help="skip option schemas")
    parser.add_argument(
        "--decoder-options",
        action="store_true",
        help="also include decoder option schemas (slower)",
    )
    args = parser.parse_args(argv)
    inventory = collect_inventory(options=not args.no_options, decoder_options=args.decoder_options)
    text = json.dumps(inventory, ensure_ascii=False, indent=2, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    if args.json or not args.out:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
