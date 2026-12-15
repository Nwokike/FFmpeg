"""Media conversion screen for container, codec, and quality transcoding."""

from __future__ import annotations

from pathlib import Path

import flet as ft

from components.encoder_options import ContainerOptionRows, EncoderOptionPanel, OptionValues
from components.studio import chip_group, media_summary_card, screen_header
from components.tool_job_status import tool_job_row
from core.engine_probe import (
    codec_family,
    codec_label,
    container_label,
    containers_for_kind,
    muxers_for_container,
)
from core.notify import ERROR, show_snack
from core.state import Job, use_app_state
from core.storage_paths import get_temp_dir, unique_temp_name
from core.styles import card_container, section_header
from core.theme import ACCENT_RED, TEXT_MUTED_DARK, TEXT_MUTED_LIGHT, is_dark_mode
from core.tokens import (
    FONT_SM,
    RADIUS_LG,
    SPACE_MD,
    SPACE_SM,
)
from services.engine_service import check_pair
from state.controller_ctx import use_controller

# Still-image containers are the one list the wheel cannot classify (see
# engine_probe.containers_for_kind: av does not tag still-image muxers, and
# intra-only video codecs like dnxhd are not still images). Presentation only —
# the encoder itself is still measured per build.
_IMAGE_CONTAINERS = ("png", "jpg", "webp")


@ft.component
def ConvertScreen() -> ft.Control:
    """Format and codec conversion view with interactive presets and settings."""
    page = ft.context.page
    ctrl = use_controller()
    app_state = use_app_state()
    is_dark = is_dark_mode(page, app_state)
    muted = TEXT_MUTED_DARK if is_dark else TEXT_MUTED_LIGHT

    media_path = app_state.current_media_path
    info = app_state.current_media_info
    file_name = Path(media_path).name if media_path else "No file selected"

    # Codec choices are shown only when the INSTALLED wheel verified them as a
    # mode='w' encoder. Hardcoding libx264/libx265/vp9 is what let a tap reach
    # add_stream() and crash on Android's LGPL build with UnknownCodecError.
    # Alias-aware: an h264-only wheel (no libx264 entry) still offers H.264 —
    # the engine resolves libx264↔h264 itself.
    probe_info = app_state.probe_info
    available_video = list(probe_info.video_encoder_picks or []) if probe_info else []
    # Wheel-measured audio encoders (the video list above is curated∩verified;
    # audio comes straight from the probe — the old static tuple never met the
    # wheel and let AAC-in-.mp3-class mismatches through to mux time).
    available_audio = list(probe_info.audio_encoder_picks or []) if probe_info else []

    available_set = set(available_video)

    def _video_visible(key: str) -> bool:
        if key in available_set:
            return True
        return any(alias in available_set for alias in codec_family(key))

    # Every verified video encoder the wheel ships, in the probe's display
    # order, labeled from the wheel's own long names.
    visible_video = [(name, codec_label(name)) for name in available_video]

    # What kind of file the user picked. Selecting a still image and seeing
    # "playback speed / H.264 / 4K resolution" was the reported bug — the
    # controls are now per media kind, not hardwired to video.
    media_kind = info.kind if info is not None else "video"
    needs_video = media_kind != "audio"
    needs_audio = media_kind == "audio"

    # State variables
    container_fmt, set_container_fmt = ft.use_state("mp4")
    v_codec, set_v_codec = ft.use_state("")
    a_codec, set_a_codec = ft.use_state("aac")
    crf_val, set_crf_val = ft.use_state(23)
    res_choice, set_res_choice = ft.use_state("original")
    muxer_rows, set_muxer_rows = ft.use_state([])
    # Touched encoder settings per codec (video and audio are separate
    # encoders with separate option sets). A ref: the panel mutates the value
    # object in place, and only Start reads it — no re-render per keystroke.
    option_values = ft.use_ref({})

    # Output containers come from the wheel's own muxer matrix (name,
    # extensions, default codecs): the app offers what this build can write,
    # in a presentation order that puts the familiar targets first.
    containers = containers_for_kind(media_kind) if media_kind != "image" else []
    allowed_containers = [entry["container"] for entry in containers] or list(_IMAGE_CONTAINERS)
    default_container = allowed_containers[0] if allowed_containers else "mp4"
    chosen_container = container_fmt if container_fmt in allowed_containers else default_container
    # The clamp is DERIVED (not written back): the UI always shows the effective
    # value, so stale state can never silently resurrect.
    # Wheel-measured audio encoders, shared by every kind branch below.
    visible_audio = list(available_audio)

    def _pick_audio() -> str | None:
        # Wheel default for the container wins (aac-for-m4a, mp3-for-mp3...),
        # then the user's pick if the wheel encodes it, else first verified.
        wheel_default = ""
        if probe_info:
            for match in muxers_for_container(chosen_container):
                if match.get("default_audio"):
                    wheel_default = str(match["default_audio"])
                    break
        default_choice = next(
            (name for name in available_audio if name in codec_family(wheel_default)),
            None,
        )
        if a_codec in visible_audio:
            return a_codec
        if default_choice in visible_audio:
            return default_choice
        return visible_audio[0] if visible_audio else a_codec

    if media_kind == "image":
        still_choices = [
            c for c in available_video if c in (probe_info.encoder_intra_only if probe_info else [])
        ]
        chosen_video = (
            v_codec
            if v_codec in still_choices
            else (still_choices[0] if still_choices else v_codec)
        )
        chosen_audio = None
    elif media_kind == "audio":
        chosen_video = None
        chosen_audio = _pick_audio()
    else:
        chosen_video = (
            v_codec
            if _video_visible(v_codec)
            else (visible_video[0][0] if visible_video else v_codec)
        )
        chosen_audio = _pick_audio()

    # Probe state: None until the boot capability probe lands.  Starting a
    # job before that means guessing the encoder — the phone log showed
    # H.264-encode jobs failing on the LGPL wheel for exactly this reason.
    probing = app_state.probe_info is None

    # Generic option panel data: the schema measured for THIS build (never a
    # written table) plus the generic-option set the panel hides by default.
    encoder_schemas = (probe_info.encoder_option_schema if probe_info else {}) or {}
    common_options = list(probe_info.common_encoder_options if probe_info else [])

    def _values_for(codec: str | None) -> OptionValues:
        """The touched-settings store for one encoder, created on first use."""
        store = option_values.current
        if not codec:
            return OptionValues("")
        values = store.get(codec)
        if values is None:
            values = OptionValues(codec)
            store[codec] = values
        return values

    def _panel(codec: str | None, label: str) -> list:
        """The advanced-settings panel for one encoder (empty when unknown)."""
        if not codec:
            return []
        return [
            EncoderOptionPanel(
                codec,
                encoder_schemas.get(codec) or [],
                _values_for(codec),
                common_options=common_options,
                is_dark=is_dark,
                title=label,
            )
        ]

    # Container↔codec matrix: pairs the wheel's muxers reject (vp9+mp4,
    # aac-in-.mp3…) refuse BEFORE Start, not after a full encode.
    # check_params validates pix_fmt/fps against declared encoder facts —
    # with the ENCODER-FITTED pix_fmt (mjpeg-family rejects yuv420p, and the
    # engine fits per encoder since the still-image fix).
    from services.engine_service import _encoder_pix_fmt as _fit_pix_fmt
    from services.engine_service import check_params as _check_params

    pair_reason = (
        check_pair(chosen_container, chosen_video, chosen_audio)
        if not probing and media_path
        else None
    )
    params_reason = (
        _check_params(video_codec=chosen_video, pix_fmt=_fit_pix_fmt(chosen_video))
        if not probing and media_path and media_kind == "video" and chosen_video
        else None
    )
    start_blocked_reason = pair_reason or params_reason

    # Live pipeline: derived from the queue, never a stuck local flag.
    running_job = (
        app_state.active_job if (app_state.active_job and app_state.active_job.is_running) else None
    )
    busy = running_job is not None

    def show_snack_needs_probe() -> None:
        show_snack(
            page,
            "Still probing engine capabilities — try again in a moment.",
            bgcolor=ERROR,
        )

    def _start_conversion(_):
        if not media_path:
            return
        if busy:
            return
        if (
            probing
            or (needs_video and not available_video)
            or (needs_audio and not available_audio)
        ):
            show_snack_needs_probe()
            return
        if start_blocked_reason is not None:
            show_snack(page, start_blocked_reason, bgcolor=ERROR)
            return

        # Aspect-correct scale: width-only scaling squished 3840x2160 into
        # 1920x2160. Both dims derive from the source aspect (portrait-safe).
        scale_w = None
        scale_h = None
        src_w = info.video_stream.width if info and info.video_stream else None
        src_h = info.video_stream.height if info and info.video_stream else None
        if res_choice != "original" and src_w and src_h:
            target_w = {"1080p": 1920, "720p": 1280, "480p": 854}[res_choice]
            if src_w > target_w:
                scale_w = target_w
                scale_h = max(2, (round(target_w * src_h / src_w) // 2) * 2)

        out_name = unique_temp_name(f"{Path(media_path).stem}_converted", chosen_container)
        out_path = str(get_temp_dir() / out_name)

        params: dict = {"container": chosen_container}
        if media_kind == "video":
            params.update(
                {
                    "video_codec": chosen_video,
                    "audio_codec": chosen_audio,
                    "crf": int(crf_val),
                    "scale_width": scale_w,
                    "scale_height": scale_h,
                }
            )
        elif media_kind == "audio":
            params.update({"audio_codec": chosen_audio})
        else:
            # Still image: the still encoder carries the transcode; no
            # video bitrate/scale params apply.
            params.update({"video_codec": chosen_video})

        # Generic option panels: only what the user actually touched.
        if chosen_video:
            video_opts = _values_for(chosen_video).as_dict()
            if video_opts:
                params["encoder_options"] = video_opts
        if chosen_audio:
            audio_opts = _values_for(chosen_audio).as_dict()
            if audio_opts:
                params["audio_encoder_options"] = audio_opts
        muxer_opts = {str(row[0]): str(row[1]) for row in (muxer_rows or []) if str(row[0]).strip()}
        if muxer_opts:
            params["container_options"] = muxer_opts

        job = Job(
            op="convert",
            input_path=media_path,
            output_path=out_path,
            params=params,
            original_size_bytes=Path(media_path).stat().st_size if Path(media_path).exists() else 0,
        )
        ctrl.start_job(job)

    # Resolution mapping
    res_options = [
        ft.DropdownOption(key="original", text="Original Resolution"),
        ft.DropdownOption(key="1080p", text="1080p Full HD (1920x1080)"),
        ft.DropdownOption(key="720p", text="720p HD (1280x720)"),
        ft.DropdownOption(key="480p", text="480p SD (854x480)"),
    ]

    container_options = [
        ft.DropdownOption(key=key, text=container_label(key)) for key in allowed_containers
    ]

    audio_options = [ft.DropdownOption(key=key, text=codec_label(key)) for key in visible_audio]

    def _apply_preset(preset: str) -> None:
        """One-tap starting points: container + quality + resolution only.

        Codecs deliberately stay on the probe's measured defaults — a screen
        must never name an encoder (test_capability_schema enforces it).
        """
        if preset == "web":
            if "mp4" in allowed_containers:
                set_container_fmt("mp4")
            set_crf_val(23)
            set_res_choice("1080p")
        elif preset == "chat":
            if "mp4" in allowed_containers:
                set_container_fmt("mp4")
            set_crf_val(28)
            set_res_choice("720p")
        elif preset == "archive":
            if "mkv" in allowed_containers:
                set_container_fmt("mkv")
            set_crf_val(20)
            set_res_choice("original")

    return ft.ListView(
        controls=[
            screen_header(
                "Convert",
                subtitle=file_name,
                on_back=lambda: ctrl.navigate("dashboard"),
                is_dark=is_dark,
            ),
            media_summary_card(
                media_path,
                info,
                is_dark=is_dark,
                on_change=lambda: ctrl.pick_media_for("convert"),
            ),
            # Live pipeline status (derived, never stuck)
            *([tool_job_row(running_job, ctrl, is_dark=is_dark)] if running_job else []),
            # One-tap presets: the common outcomes, before any detail controls.
            *(
                [
                    section_header(
                        "Quick Presets", "Starting points — adjust anything below", is_dark=is_dark
                    ),
                    chip_group(
                        [
                            ("Web 1080p", "web"),
                            ("Chat friendly", "chat"),
                            ("Archive MKV", "archive"),
                        ],
                        value="",
                        on_change=_apply_preset,
                        is_dark=is_dark,
                    ),
                ]
                if media_kind == "video"
                else []
            ),
            # Target Format Section
            section_header("Output Format", "Select destination container", is_dark=is_dark),
            ft.Dropdown(
                value=chosen_container,
                options=container_options,
                disabled=not container_options,
                on_select=lambda e: set_container_fmt(e.control.value),
            ),
            # Muxer settings (free-form: av does not enumerate muxer options).
            ContainerOptionRows(muxer_rows, set_muxer_rows, is_dark=is_dark),
            # Audio codec picker (was hardcoded aac — AAC-in-.mp3 mismatched).
            *(
                [
                    section_header("Audio Codec", "Encoding algorithm", is_dark=is_dark),
                    ft.Dropdown(
                        value=chosen_audio,
                        options=audio_options,
                        on_select=lambda e: set_a_codec(e.control.value),
                    ),
                    *_panel(chosen_audio, "Advanced audio settings"),
                ]
                if media_kind in ("video", "audio")
                else []
            ),
            # Video-only sections — never shown for a still image or a pure
            # audio file (reported bug: an image showed H.264/4K controls).
            *(
                [
                    # Video Codec Chips — populated from the measured encoder set.
                    section_header("Video Codec", "Encoding algorithm", is_dark=is_dark),
                    *(
                        [
                            chip_group(
                                [
                                    (label, key)
                                    for key, label in (
                                        visible_video
                                        if media_kind == "video"
                                        else [(key, codec_label(key)) for key in still_choices]
                                    )
                                ],
                                value=chosen_video,
                                on_change=set_v_codec,
                            )
                        ]
                        if (visible_video if media_kind == "video" else True)
                        else [
                            card_container(
                                content=ft.Text(
                                    "This device's FFmpeg build has no still-image encoders.",
                                    size=FONT_SM,
                                    color=muted,
                                ),
                                padding=SPACE_MD,
                                border_radius=RADIUS_LG,
                                is_dark=is_dark,
                            )
                        ]
                    ),
                    # Every encoder setting this build exposes for the chosen
                    # video codec — measured from the wheel, nothing written.
                    *_panel(chosen_video, "Advanced video settings"),
                    # Quality & CRF (lossy codecs only — vacuous for
                    # lossless prores/ffv1/mjpeg, so hidden there).
                    *(
                        [
                            section_header(
                                "Compression Quality",
                                f"Constant Rate Factor: {crf_val} (Lower is higher quality)",
                                is_dark=is_dark,
                            ),
                            ft.Slider(
                                value=float(crf_val),
                                min=15,
                                max=35,
                                divisions=20,
                                on_change=lambda e: set_crf_val(int(e.control.value)),
                            ),
                        ]
                        if media_kind == "video"
                        and chosen_video not in (probe_info.encoder_lossless if probe_info else [])
                        and chosen_video
                        not in (probe_info.encoder_intra_only if probe_info else [])
                        else []
                    ),
                    # Resolution
                    *(
                        [
                            section_header(
                                "Output Resolution", "Optionally downscale video", is_dark=is_dark
                            ),
                            ft.Dropdown(
                                value=res_choice,
                                options=res_options,
                                on_select=lambda e: set_res_choice(e.control.value),
                            ),
                        ]
                        if media_kind == "video"
                        else []
                    ),
                ]
                if media_kind in ("video", "image")
                else []
            ),
            # Pair-matrix / param refusal (before Start, not after an encode).
            *(
                [
                    ft.Text(
                        start_blocked_reason,
                        size=FONT_SM,
                        color=ACCENT_RED,
                    )
                ]
                if start_blocked_reason is not None
                else []
            ),
            # Action Button — gated on the probe so Start can never fire with
            # a guessed (possibly unencodable) default codec.
            *(
                [
                    ft.Row(
                        controls=[
                            ft.ProgressRing(width=22, height=22),
                            ft.Text(
                                "Probing engine capabilities…",
                                size=FONT_SM,
                                color=muted,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.CENTER,
                        spacing=SPACE_SM,
                    )
                ]
                if probing
                else []
            ),
            ft.FilledButton(
                "Start Conversion",
                icon=ft.Icons.PLAY_ARROW_ROUNDED,
                height=48,
                disabled=not media_path
                or busy
                or probing
                or (needs_video and not available_video)
                or (needs_audio and not available_audio)
                or start_blocked_reason is not None,
                on_click=_start_conversion,
            ),
        ],
        spacing=SPACE_MD,
        expand=True,
    )
