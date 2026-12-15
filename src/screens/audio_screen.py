"""Audio Studio screen for loudness normalization, resampling, and channel mixing."""

from __future__ import annotations

import logging
from pathlib import Path

import flet as ft

from components.encoder_options import ContainerOptionRows, EncoderOptionPanel, OptionValues
from components.studio import chip_group, media_summary_card, screen_header
from components.tool_job_status import tool_job_row
from core.constants import (
    BITRATE_PRESETS,
    DEFAULT_STUDIO_BITRATE_KEY,
    DEFAULT_STUDIO_FORMAT,
    LOSSLESS_FORMATS,
    LOUDNESS_PRESETS,
    STUDIO_RATES,
)
from core.engine_probe import can_encode_format
from core.notify import ERROR, show_snack
from core.state import Job, use_app_state
from core.storage_paths import get_temp_dir, unique_temp_name
from core.styles import card_container, section_header
from core.theme import TEXT_MUTED_DARK, TEXT_MUTED_LIGHT, is_dark_mode
from core.tokens import FONT_SM, FONT_XS, RADIUS_LG, SPACE_MD, SPACE_SM
from services.command_parser.primitives import _split_chain
from state.controller_ctx import use_controller

try:
    from flet_audio import Audio

    _HAS_AUDIO_PLAYER = True
except ImportError:  # pragma: no cover — package is in the dev tree
    _HAS_AUDIO_PLAYER = False

logger = logging.getLogger(__name__)

_LOUDNESS_CHOICES = LOUDNESS_PRESETS
_BITRATE_CHOICES = BITRATE_PRESETS


@ft.component
def AudioScreen() -> ft.Control:
    """Audio post-production studio: loudness targets, bitrates, and acoustic routing."""
    page = ft.context.page
    ctrl = use_controller()
    app_state = use_app_state()
    is_dark = is_dark_mode(page, app_state)
    muted = TEXT_MUTED_DARK if is_dark else TEXT_MUTED_LIGHT

    media_path = app_state.current_media_path
    info = app_state.current_media_info
    file_name = Path(media_path).name if media_path else "No file selected"
    # Audio Studio needs an audio timeline: images, muted video, and
    # streamless files are refused with an explanation (the engine raises
    # ValueError in a background job otherwise). info-None stays permissive —
    # Start is disabled without a picked file anyway.
    has_audio = info.audio_stream is not None if info is not None else True
    audio_ok = has_audio

    loudness_key, set_loudness_key = ft.use_state("podcast")
    channel_layout, set_channel_layout = ft.use_state("stereo")
    sample_rate, set_sample_rate = ft.use_state(48000)
    audio_format, set_audio_format = ft.use_state(DEFAULT_STUDIO_FORMAT)
    bitrate_key, set_bitrate_key = ft.use_state(DEFAULT_STUDIO_BITRATE_KEY)
    gain_db, set_gain_db = ft.use_state(0.0)
    fade_in_s, set_fade_in_s = ft.use_state(0.0)
    fade_out_s, set_fade_out_s = ft.use_state(0.0)
    custom_chain, set_custom_chain = ft.use_state("")
    muxer_rows, set_muxer_rows = ft.use_state([])
    # Touched encoder settings for the derived encoder (ref: mutated in place
    # by the panel, read once at Start — no re-render per keystroke).
    option_values = ft.use_ref({})

    # Live pipeline: derived from the queue, never a stuck local flag.
    running_job = (
        app_state.active_job if (app_state.active_job and app_state.active_job.is_running) else None
    )
    busy = running_job is not None

    # Output formats are measured against the installed wheel. The Android
    # LGPL build has no MP3 encoder, so "mp3" used to fail only after the user
    # pressed Process & Master.
    audio_formats = [
        f for f in ("m4a", "mp3", "aac", "flac", "opus", "ogg", "wav") if can_encode_format(f)
    ]
    # DERIVED (not written back): the UI always shows the effective value.
    chosen_audio_format = (
        audio_format
        if audio_format in audio_formats
        else (audio_formats[0] if audio_formats else audio_format)
    )
    lossless_audio = chosen_audio_format in LOSSLESS_FORMATS
    lufs_target = next((v for k, _, v in _LOUDNESS_CHOICES if k == loudness_key), -16.0)
    bitrate_kbps = next((v for k, v in _BITRATE_CHOICES if k == bitrate_key), 192)

    rates = list(STUDIO_RATES)

    # The encoder the engine derives for the chosen format, so the option panel
    # configures the codec that will actually run (aac for m4a, libmp3lame for
    # mp3, pcm for wav…). Measured, never assumed.
    from services.engine_service import audio_codec_for_format

    derived_codec = audio_codec_for_format(chosen_audio_format)
    encoder_schemas = (
        app_state.probe_info.encoder_option_schema if app_state.probe_info else {}
    ) or {}
    common_options = list(
        app_state.probe_info.common_encoder_options if app_state.probe_info else []
    )

    def _values_for(codec: str | None) -> OptionValues:
        store = option_values.current
        if not codec:
            return OptionValues("")
        values = store.get(codec)
        if values is None:
            values = OptionValues(codec)
            store[codec] = values
        return values

    def _codec_panel() -> list:
        if not derived_codec:
            return []
        return [
            EncoderOptionPanel(
                derived_codec,
                encoder_schemas.get(derived_codec) or [],
                _values_for(derived_codec),
                common_options=common_options,
                is_dark=is_dark,
                title="Advanced encoder settings",
            )
        ]

    def _toggle_audition(_=None) -> None:
        player = audition_ref.current
        if player is None:
            return

        async def _t():
            try:
                if audition_playing:
                    await player.pause()
                else:
                    await player.play()
            except Exception as exc:
                logger.warning("Audition toggle failed: %s", exc)

        try:
            page.run_task(_t)
        except Exception as exc:
            logger.debug("Audition skipped (page gone): %s", exc)

    def _set_audition_rate(value: float) -> None:
        set_audition_rate(value)
        player = audition_ref.current
        if player is None:
            return

        async def _r():
            try:
                player.playback_rate = float(value)
            except Exception as exc:
                logger.warning("Audition rate failed: %s", exc)

        try:
            page.run_task(_r)
        except Exception as exc:
            logger.debug("Audition rate skipped: %s", exc)

    def _set_audition_pan(value: float) -> None:
        # -1 left-only … 0 center … 1 right-only. Auditioning one side tells
        # you whether the mono downmix will lose anything important.
        set_audition_pan_state(value)
        player = audition_ref.current
        if player is None:
            return

        async def _p():
            try:
                player.balance = float(value)
            except Exception as exc:
                logger.warning("Audition pan failed: %s", exc)

        try:
            page.run_task(_p)
        except Exception as exc:
            logger.debug("Audition pan skipped: %s", exc)

    # Audition player: hear pan/tempo WITHOUT re-encoding. Mounted on the
    # source file (service lifecycle like result: append on mount effect,
    # release on cleanup). Player-side only — zero wheel risk.
    audition_ref = ft.use_ref(None)
    audition_ready, set_audition_ready = ft.use_state(False)
    audition_playing, set_audition_playing = ft.use_state(False)
    audition_rate, set_audition_rate = ft.use_state(1.0)
    audition_pan, set_audition_pan_state = ft.use_state(0.0)

    def _mount_audition():
        if not _HAS_AUDIO_PLAYER or not media_path or audition_ref.current is not None:
            return None
        try:
            # No on_error: the installed flet_audio Audio has no such kwarg
            # (verified against .venv: on_loaded/on_state_change only here).
            # Errors surface via on_state_change → DISPOSED, never a crash.
            player = Audio(
                src=media_path,
                on_state_change=lambda e: set_audition_playing(
                    getattr(e, "state", None) is not None
                    and str(getattr(e.state, "value", e.state)) == "playing"
                ),
                on_loaded=lambda _: set_audition_ready(True),
            )
            page.services.append(player)
            audition_ref.current = player
        except Exception as exc:
            logger.warning("Audition player unavailable: %s", exc)
        return None

    def _release_audition() -> None:
        player, audition_ref.current = audition_ref.current, None
        set_audition_playing(False)
        set_audition_ready(False)
        if player is None:
            return

        async def _release():
            try:
                await player.release()
            except Exception as exc:
                logger.debug("Audition release failed: %s", exc)
            finally:
                try:
                    if any(s is player for s in page.services):
                        page.services.remove(player)
                        page.update()
                except Exception as exc:
                    logger.debug("Audition removal skipped: %s", exc)

        try:
            page.run_task(_release)
        except Exception as exc:
            logger.debug("Audition teardown skipped: %s", exc)

    ft.use_effect(
        _mount_audition,
        [media_path or ""],
        cleanup=lambda: (_release_audition(),),
    )

    def _start_audio_studio(_):
        if not media_path or busy or not audio_ok:
            return

        audio_nodes = None
        if custom_chain.strip():
            from services.command_parser import CommandError

            try:
                audio_nodes = _split_chain(custom_chain.strip(), "-af")
            except CommandError as exc:
                show_snack(page, str(exc), bgcolor=ERROR)
                return

        stem = Path(media_path).stem
        out_name = unique_temp_name(f"{stem}_mastered", chosen_audio_format)
        out_path = str(get_temp_dir() / out_name)

        # Generic option panels: only what the user actually touched.
        encoder_opts = _values_for(derived_codec).as_dict()
        muxer_opts = {str(row[0]): str(row[1]) for row in muxer_rows if str(row[0]).strip()}

        job = Job(
            op="extract_audio",
            input_path=media_path,
            output_path=out_path,
            params={
                "format_name": chosen_audio_format,
                "bitrate_kbps": int(bitrate_kbps),
                **({"target_lufs": float(lufs_target)} if lufs_target is not None else {}),
                "channels": 2 if channel_layout == "stereo" else 1,
                "sample_rate": int(sample_rate),
                "gain_db": float(gain_db or 0.0),
                "fade_in_s": float(fade_in_s or 0.0),
                "fade_out_s": float(fade_out_s or 0.0),
                **({"audio_filter": audio_nodes} if audio_nodes else {}),
                **({"encoder_options": encoder_opts} if encoder_opts else {}),
                **({"container_options": muxer_opts} if muxer_opts else {}),
            },
            original_size_bytes=Path(media_path).stat().st_size if Path(media_path).exists() else 0,
        )
        ctrl.start_job(job)

    return ft.ListView(
        controls=[
            screen_header(
                "Audio Studio",
                subtitle=file_name,
                on_back=lambda _: ctrl.navigate("dashboard"),
                is_dark=is_dark,
            ),
            media_summary_card(
                media_path,
                info,
                is_dark=is_dark,
                on_change=lambda: ctrl.pick_media_for("audio"),
            ),
            # Live pipeline status (derived, never stuck)
            *([tool_job_row(running_job, ctrl, is_dark=is_dark)] if running_job else []),
            # Kind gate: no audio timeline, no mastering.
            *(
                [
                    card_container(
                        content=ft.Text(
                            "This file has no audio track — mastering needs sound. "
                            "Pick a video or audio file to continue.",
                            size=FONT_SM,
                            color=muted,
                        ),
                        padding=SPACE_MD,
                        border_radius=RADIUS_LG,
                        is_dark=is_dark,
                    )
                ]
                if media_path and not audio_ok
                else []
            ),
            # Audition (preview pan/tempo without encoding).
            section_header(
                "Audition",
                "Hear the source before you encode (no re-encode)",
                is_dark=is_dark,
            ),
            *(
                [
                    card_container(
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.IconButton(
                                            icon=ft.Icons.PLAY_ARROW_ROUNDED
                                            if not audition_playing
                                            else ft.Icons.PAUSE_ROUNDED,
                                            icon_size=32,
                                            tooltip="Preview source audio",
                                            on_click=lambda _: _toggle_audition(),
                                        ),
                                        ft.Column(
                                            controls=[
                                                ft.Text(
                                                    "Preview tempo",
                                                    size=FONT_SM,
                                                    color=muted,
                                                ),
                                                ft.Slider(
                                                    value=float(audition_rate),
                                                    min=0.5,
                                                    max=2.0,
                                                    divisions=15,
                                                    on_change=lambda e: _set_audition_rate(
                                                        round(float(e.control.value), 2)
                                                    ),
                                                ),
                                            ],
                                            expand=True,
                                            spacing=2,
                                        ),
                                        ft.Text(
                                            f"{audition_rate:.2f}x",
                                            size=FONT_SM,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                    ],
                                    spacing=SPACE_SM,
                                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                ),
                                ft.Text(
                                    (
                                        "Pan one side to check what the mono downmix "
                                        "keeps; tempo previews without touching "
                                        "the encode below."
                                        if audition_ready
                                        else "Loading preview…"
                                    ),
                                    size=FONT_XS,
                                    color=muted,
                                ),
                                ft.Row(
                                    controls=[
                                        ft.Text("Pan", size=FONT_SM, color=muted),
                                        *[
                                            ft.Chip(
                                                label=ft.Text(label),
                                                selected=audition_pan == value,
                                                on_click=lambda _, v=value: _set_audition_pan(v),
                                            )
                                            for label, value in (
                                                ("L", -1.0),
                                                ("C", 0.0),
                                                ("R", 1.0),
                                            )
                                        ],
                                    ],
                                    spacing=SPACE_SM,
                                ),
                            ],
                            spacing=SPACE_SM,
                        ),
                        padding=SPACE_MD,
                        border_radius=RADIUS_LG,
                        is_dark=is_dark,
                    )
                ]
                if media_path and audio_ok and _HAS_AUDIO_PLAYER
                else []
            ),
            # Loudness Normalization Presets (Off = single-pass, no loudnorm
            # filter needed — every job used to pay the two-pass cost).
            section_header(
                "Loudness Normalization",
                "Target integrated loudness (Off skips the measure pass)",
                is_dark=is_dark,
            ),
            chip_group(
                [(label, key) for key, label, _ in _LOUDNESS_CHOICES],
                value=loudness_key,
                on_change=set_loudness_key,
                is_dark=is_dark,
            ),
            # Gain and Fades (engine: volume + afade on the source timeline)
            section_header("Gain & Fades", "Trim levels and shape the ends", is_dark=is_dark),
            ft.Row(
                controls=[
                    ft.Container(
                        width=90,
                        content=ft.Text(f"Gain {gain_db:+.0f} dB", size=FONT_SM),
                    ),
                    ft.Slider(
                        value=float(gain_db),
                        min=-12.0,
                        max=12.0,
                        divisions=24,
                        on_change=lambda e: set_gain_db(round(float(e.control.value), 1)),
                    ),
                ],
                spacing=SPACE_SM,
            ),
            ft.Row(
                controls=[
                    ft.Container(width=90, content=ft.Text("Fade In", size=FONT_SM)),
                    ft.Slider(
                        value=float(fade_in_s),
                        min=0,
                        max=5,
                        divisions=10,
                        on_change=lambda e: set_fade_in_s(round(float(e.control.value), 1)),
                    ),
                    ft.Text(f"{fade_in_s:.1f}s", size=FONT_SM),
                ],
                spacing=SPACE_SM,
            ),
            ft.Row(
                controls=[
                    ft.Container(width=90, content=ft.Text("Fade Out", size=FONT_SM)),
                    ft.Slider(
                        value=float(fade_out_s),
                        min=0,
                        max=5,
                        divisions=10,
                        on_change=lambda e: set_fade_out_s(round(float(e.control.value), 1)),
                    ),
                    ft.Text(f"{fade_out_s:.1f}s", size=FONT_SM),
                ],
                spacing=SPACE_SM,
            ),
            # Channel Routing
            section_header("Channel Layout", "Acoustic layout", is_dark=is_dark),
            chip_group(
                [("Stereo (2 Channels)", "stereo"), ("Mono (1 Channel)", "mono")],
                value=channel_layout,
                on_change=set_channel_layout,
                is_dark=is_dark,
            ),
            section_header("Sample Rate", "Digital frequency", is_dark=is_dark),
            chip_group(
                [(f"{r // 1000} kHz", r) for r in rates],
                value=sample_rate,
                on_change=set_sample_rate,
                is_dark=is_dark,
            ),
            # Output Format
            section_header("Output Format", "Container / codec target", is_dark=is_dark),
            chip_group(
                [(fmt.upper() if fmt != "m4a" else "M4A (AAC)", fmt) for fmt in audio_formats],
                value=chosen_audio_format,
                on_change=set_audio_format,
                is_dark=is_dark,
            ),
            # Every encoder setting this build exposes for the derived codec.
            *_codec_panel(),
            ContainerOptionRows(muxer_rows, set_muxer_rows, is_dark=is_dark),
            # Bitrate (lossy only — WAV ignores it, FLAC treats it as a hint).
            *(
                [
                    section_header("Bitrate", "Target for lossy codecs", is_dark=is_dark),
                    chip_group(
                        [(label, label) for label, _ in _BITRATE_CHOICES],
                        value=bitrate_key,
                        on_change=set_bitrate_key,
                        is_dark=is_dark,
                    ),
                ]
                if not lossless_audio
                else []
            ),
            # Full surface: custom audio filter chain (any filter in this build).
            section_header(
                "Custom audio filter chain (all filters)",
                "Comma-separated ffmpeg syntax, appended after loudness/gain/fades",
                is_dark=is_dark,
            ),
            ft.TextField(
                value=custom_chain,
                hint_text="loudnorm=I=-16,aresample=48000",
                dense=True,
                text_size=FONT_SM,
                text_style=ft.TextStyle(font_family="monospace"),
                on_change=lambda e: set_custom_chain(e.control.value or ""),
            ),
            # Action button
            ft.FilledButton(
                "Process & Master Audio",
                icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                height=48,
                disabled=not media_path or busy or not audio_ok or not audio_formats,
                on_click=_start_audio_studio,
            ),
        ],
        spacing=SPACE_MD,
        expand=True,
    )
