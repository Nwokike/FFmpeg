"""Command-line interface for FFmpeg AV.

Uses the same validated ffmpeg-syntax parser, PyAV capability probe, and
in-process job dispatch as the Flet app. Nothing is shelled out and no
capability list is written here: codecs, filters, formats and option schemas
come from the installed ``av`` wheel at runtime.

Usage examples::

    ffmpeg-av plan "ffmpeg -i in.mp4 -c:v libx264 -crf 23 out.mp4"
    ffmpeg-av run  "ffmpeg -i in.mp4 -c:v libx264 -crf 23 out.mp4"
    ffmpeg-av probe clip.mkv --json
    ffmpeg-av capabilities encoders --json
    ffmpeg-av capabilities options --codec libx264 --json

Run from a source checkout with ``PYTHONPATH=src python -m cli ...``.
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import logging
import sys
import threading
from pathlib import Path
from typing import Any

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_CAPABILITY = 3
EXIT_INPUT = 4
EXIT_EXECUTION = 5
EXIT_CANCELLED = 130

logger = logging.getLogger("cli")


class CliError(Exception):
    """User-facing CLI failure with a stable exit code."""

    def __init__(self, message: str, code: int = EXIT_USAGE) -> None:
        super().__init__(message)
        self.code = code


def _json_default(value: Any) -> Any:
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        return dataclasses.asdict(value)
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (set, frozenset, tuple)):
        return sorted(value, key=str)
    if hasattr(value, "to_dict"):
        return value.to_dict()
    return str(value)


def _dump_json(payload: Any) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default)


def _normalize_command(parts: list[str]) -> str:
    if not parts:
        raise CliError("empty command — pass an ffmpeg-style command line")
    if len(parts) == 1:
        return parts[0]
    # argparse leaves tokens after the positional; join back with quoting where
    # needed so tokenize() sees the same text a user typed.
    text = " ".join(parts)
    return text


def _probe_duration_for_plan(command: str) -> float | None:
    """Resolve an open-ended -ss once, matching the in-app terminal."""
    from services.command_parser import CommandError, tokenize
    from services.engine_service import EngineService

    try:
        tokens = tokenize(command)
    except CommandError:
        return None
    inputs = [tokens[i + 1] for i in range(len(tokens) - 1) if tokens[i].lower() == "-i"]
    has_ss = any(t.lower() == "-ss" for t in tokens)
    has_end = any(t.lower() in ("-t", "-to") for t in tokens)
    if not inputs or not has_ss or has_end:
        return None
    try:
        return float(EngineService.probe(inputs[0]).duration_s)
    except Exception:
        return None


def _parse_plan(command: str, *, check_exist: bool = True):
    from services.command_parser import CommandError, parse_command

    duration = _probe_duration_for_plan(command) if check_exist else None
    try:
        return parse_command(command, duration_s=duration, check_exist=check_exist)
    except CommandError as exc:
        raise CliError(str(exc), EXIT_USAGE) from exc


def _plan_payload(plan) -> dict[str, Any]:
    return {
        "ok": True,
        "op": plan.op,
        "input_path": plan.input_path,
        "output_path": plan.output_path,
        "params": plan.params,
        "notes": list(plan.notes),
        "summary": plan.summary(),
    }


def cmd_plan(args: argparse.Namespace) -> int:
    command = _normalize_command(args.command)
    plan = _parse_plan(command)
    if args.json:
        print(_dump_json(_plan_payload(plan)))
    else:
        print(plan.summary())
        for note in plan.notes:
            print(f"note: {note}")
        print(f"input:  {plan.input_path}")
        print(f"output: {plan.output_path}")
        print("params:")
        for key in sorted(plan.params):
            print(f"  {key}: {plan.params[key]!r}")
    return EXIT_OK


def _apply_run_fields(job, exc: BaseException | None = None) -> None:
    import time

    if exc is None:
        job.status = "completed"
        job.progress = 1.0
        job.status_message = "Completed"
        job.finished_at = time.time()
        output = Path(job.output_path)
        if output.exists() and output.is_file():
            job.output_size_bytes = output.stat().st_size
    elif isinstance(exc, InterruptedError):
        job.status = "cancelled"
        job.status_message = "Cancelled"
        job.finished_at = time.time()
    else:
        job.status = "failed"
        job.error_message = str(exc)
        job.status_message = f"Failed: {exc}"
        job.finished_at = time.time()


def _classify_error(exc: BaseException) -> int:
    from services.command_parser import CommandError
    from services.engine_service import EngineCapabilityError

    if isinstance(exc, InterruptedError):
        return EXIT_CANCELLED
    if isinstance(exc, EngineCapabilityError):
        return EXIT_CAPABILITY
    if isinstance(exc, CommandError):
        return EXIT_USAGE
    if isinstance(exc, (FileNotFoundError, IsADirectoryError, PermissionError, ValueError)):
        return EXIT_INPUT
    return EXIT_EXECUTION


def cmd_run(args: argparse.Namespace) -> int:
    from core.state import Job, state
    from services.command_parser import CommandError
    from services.engine_service import EngineCapabilityError, EngineService
    from services.job_dispatch import _build_job_dispatch, _dispatch_job_op

    command = _normalize_command(args.command)
    try:
        plan = _parse_plan(command)
    except CliError as exc:
        if args.json:
            print(_dump_json({"ok": False, "code": exc.code, "error": str(exc)}))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return exc.code

    if args.dry_run:
        payload = _plan_payload(plan)
        payload["dry_run"] = True
        if args.json:
            print(_dump_json(payload))
        else:
            print(f"dry-run OK: {plan.summary()}")
        return EXIT_OK

    job = Job(
        op=plan.op,
        input_path=plan.input_path,
        output_path=plan.output_path,
        params=dict(plan.params),
    )

    cancel_evt = threading.Event()
    last_message = ""

    def _on_progress(pct: float, message: str) -> None:
        nonlocal last_message
        last_message = message
        if args.progress == "jsonl":
            print(
                json.dumps({"type": "progress", "pct": round(pct, 4), "message": message}),
                file=sys.stderr,
                flush=True,
            )
        elif args.progress == "text":
            print(f"\r{int(pct * 100):3d}% {message}", end="", file=sys.stderr, flush=True)

    exc_seen: BaseException | None = None
    try:
        dispatch = _build_job_dispatch(EngineService(), state, job, _on_progress, cancel_evt)
        _dispatch_job_op(dispatch, job)
    except KeyboardInterrupt:
        cancel_evt.set()
        exc_seen = InterruptedError("cancelled")
    except (CommandError, EngineCapabilityError, Exception) as exc:
        exc_seen = exc

    _apply_run_fields(job, exc_seen)

    if args.progress == "text":
        print(file=sys.stderr)
    if exc_seen is not None:
        code = _classify_error(exc_seen)
        if args.json:
            print(
                _dump_json(
                    {
                        "ok": False,
                        "code": code,
                        "error": str(exc_seen),
                        "op": job.op,
                        "output_path": job.output_path,
                    }
                )
            )
        else:
            print(f"error: {exc_seen}", file=sys.stderr)
        return code

    payload = {
        "ok": True,
        "op": job.op,
        "input_path": job.input_path,
        "output_path": job.output_path,
        "output_size_bytes": job.output_size_bytes,
        "status": job.status,
        "message": last_message,
    }
    if args.json:
        print(_dump_json(payload))
    else:
        size = job.output_size_bytes
        suffix = f" ({size} bytes)" if size else ""
        print(f"done: {job.output_path}{suffix}")
    return EXIT_OK


def cmd_probe(args: argparse.Namespace) -> int:
    from services.engine_service import EngineService

    path = Path(args.path)
    if not path.exists():
        raise CliError(f"file not found: {path}", EXIT_INPUT)
    try:
        info = EngineService.probe(str(path))
    except Exception as exc:
        raise CliError(f"probe failed: {exc}", EXIT_INPUT) from exc
    if args.json:
        payload = dataclasses.asdict(info)
        payload["kind"] = info.kind
        payload["video_stream"] = (
            dataclasses.asdict(info.video_stream) if info.video_stream is not None else None
        )
        payload["audio_stream"] = (
            dataclasses.asdict(info.audio_stream) if info.audio_stream is not None else None
        )
        print(_dump_json(payload))
    else:
        print(f"file: {info.file_path}")
        print(f"format: {info.format_name or '?'} ({info.format_long_name or '?'})")
        print(f"duration: {info.duration_s:.3f}s  bitrate: {info.bitrate or 0}")
        print(f"streams: {len(info.streams)}")
        for stream in info.streams:
            bits = [f"#{stream.index}", stream.stream_type or "?", stream.codec_name or "?"]
            if stream.width and stream.height:
                bits.append(f"{stream.width}x{stream.height}")
            if stream.fps:
                bits.append(f"{stream.fps:.2f}fps")
            if stream.sample_rate:
                bits.append(f"{stream.sample_rate}Hz")
            if stream.channels:
                bits.append(f"{stream.channels}ch")
            if stream.language:
                bits.append(f"lang={stream.language}")
            print("  " + " ".join(bits))
        if info.chapters:
            print(f"chapters: {len(info.chapters)}")
    return EXIT_OK


def cmd_capabilities(args: argparse.Namespace) -> int:
    from core.engine_probe import probe

    info = probe()
    area = args.area
    error: CliError | None = None

    if area == "encoders":
        payload: Any = sorted(info.encoders)
    elif area == "decoders":
        payload = sorted(info.decoders)
    elif area == "filters":
        payload = sorted(info.filters)
    elif area == "formats":
        payload = sorted(info.formats)
    elif area == "bitstream-filters":
        payload = sorted(info.bitstream_filters)
    elif area == "options":
        if not args.codec:
            raise CliError("capabilities options requires --codec NAME")
        schema = (getattr(info, "encoder_option_schema", None) or {}).get(args.codec)
        if schema is None:
            dec_schema = (getattr(info, "decoder_option_schema", None) or {}).get(args.codec)
            if dec_schema is not None:
                schema = dec_schema
        if schema is None:
            raise CliError(
                f"no option schema for codec {args.codec!r} on this build", EXIT_CAPABILITY
            )
        payload = schema
    elif area == "summary":
        payload = {
            "av_version": info.av_version,
            "ffmpeg_version": getattr(info, "ffmpeg_version", ""),
            "encoder_count": info.encoder_count,
            "decoder_count": info.decoder_count,
            "filter_count": info.filter_count,
            "format_count": info.format_count,
            "bitstream_filter_count": len(info.bitstream_filters),
        }
    else:
        raise CliError(f"unknown capabilities area: {area}")

    if args.json:
        print(_dump_json({"ok": True, "area": area, "data": payload}))
    else:
        if isinstance(payload, list):
            if payload and isinstance(payload[0], dict):
                for item in payload:
                    print(json.dumps(item, ensure_ascii=False, sort_keys=True))
            else:
                print("\n".join(str(item) for item in payload))
        else:
            print(json.dumps(payload, ensure_ascii=False, indent=2, default=_json_default))
    if error is not None:
        raise error
    return EXIT_OK


def cmd_presets(args: argparse.Namespace) -> int:
    from plugins.runtime import get_harness

    presets = get_harness().registry.presets()
    if args.json:
        print(
            _dump_json(
                {
                    "ok": True,
                    "presets": [preset.to_dict() for preset in presets],
                }
            )
        )
    elif not presets:
        print("no presets loaded (add JSON files under app-data/presets/)")
    else:
        for preset in presets:
            kind = "user" if preset.user else "built-in"
            print(f"{preset.id}\t{preset.tool}\t{preset.title} ({kind})")
    return EXIT_OK


def build_parser() -> argparse.ArgumentParser:
    from core.constants import APP_VERSION

    parser = argparse.ArgumentParser(
        prog="ffmpeg-av",
        description=(
            "FFmpeg AV CLI — real ffmpeg-syntax plans and in-process PyAV execution. "
            "Capabilities and option schemas come from the installed av wheel."
        ),
    )
    parser.add_argument("--version", action="version", version=f"FFmpeg AV {APP_VERSION}")
    parser.add_argument(
        "-q", "--quiet", action="store_true", help="suppress informational logging on stderr"
    )
    sub = parser.add_subparsers(dest="command_name", required=True)

    p_plan = sub.add_parser("plan", help="parse and validate an ffmpeg-style command")
    p_plan.add_argument("--json", action="store_true", help="emit JSON")
    p_plan.add_argument("command", nargs=argparse.REMAINDER, help="ffmpeg-style command line")
    p_plan.set_defaults(handler=cmd_plan)

    p_run = sub.add_parser("run", help="parse, validate and execute a job in-process")
    p_run.add_argument("--dry-run", action="store_true", help="validate only; no output written")
    p_run.add_argument("--json", action="store_true", help="emit a JSON result")
    p_run.add_argument(
        "--progress",
        choices=("text", "jsonl", "none"),
        default="text",
        help="progress stream on stderr (default: text)",
    )
    p_run.add_argument("command", nargs=argparse.REMAINDER, help="ffmpeg-style command line")
    p_run.set_defaults(handler=cmd_run, progress_default="text")

    p_probe = sub.add_parser("probe", help="probe a media file")
    p_probe.add_argument("path", help="media file path")
    p_probe.add_argument("--json", action="store_true", help="emit JSON")
    p_probe.set_defaults(handler=cmd_probe)

    p_cap = sub.add_parser("capabilities", help="query the installed av wheel's capabilities")
    p_cap.add_argument(
        "area",
        choices=(
            "encoders",
            "decoders",
            "filters",
            "formats",
            "bitstream-filters",
            "options",
            "summary",
        ),
    )
    p_cap.add_argument("--codec", help="codec name (for options)")
    p_cap.add_argument("--json", action="store_true", help="emit JSON")
    p_cap.set_defaults(handler=cmd_capabilities)

    p_presets = sub.add_parser("presets", help="list plugin-harness presets (built-in + user JSON)")
    p_presets.add_argument("--json", action="store_true", help="emit JSON")
    p_presets.set_defaults(handler=cmd_presets)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv if argv is not None else sys.argv[1:])
    except SystemExit as exc:
        return int(exc.code) if isinstance(exc.code, int) else EXIT_USAGE

    if getattr(args, "progress", None) == "none":
        args.progress = "none"
    if not getattr(args, "quiet", False):
        logging.basicConfig(level=logging.WARNING, stream=sys.stderr, format="%(message)s")

    # argparse.REMAINDER can include a leading "--" separator; drop it.
    if hasattr(args, "command") and args.command and args.command[0] == "--":
        args.command = args.command[1:]
    if hasattr(args, "progress") and args.progress == "none":
        # keep handler branches simple: no progress output
        pass

    try:
        return int(args.handler(args))
    except CliError as exc:
        if getattr(args, "json", False):
            print(_dump_json({"ok": False, "code": exc.code, "error": str(exc)}))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return exc.code
    except KeyboardInterrupt:
        return EXIT_CANCELLED
    except Exception as exc:  # last-resort honest failure
        from services.engine_service import EngineCapabilityError

        code = EXIT_CAPABILITY if isinstance(exc, EngineCapabilityError) else EXIT_EXECUTION
        if getattr(args, "json", False):
            print(_dump_json({"ok": False, "code": code, "error": str(exc)}))
        else:
            print(f"error: {exc}", file=sys.stderr)
        return code


if __name__ == "__main__":
    sys.exit(main())
