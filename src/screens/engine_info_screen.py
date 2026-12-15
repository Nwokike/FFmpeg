"""Engine Info / schema browser — live searchable catalog of the installed av wheel.

Every list (encoders, decoders, option schemas, filters, formats, bitstream
filters, dispositions, side-data types, errors, log levels, hardware devices)
is measured from the installed PyAV wheel at runtime; no capability table is
written here.
"""

from __future__ import annotations

import asyncio
import logging

import flet as ft

from components.studio import chip_group
from core.engine_probe import probe
from core.state import use_app_state
from core.styles import card_container, section_header
from core.theme import TEXT_MUTED_DARK, TEXT_MUTED_LIGHT, is_dark_mode
from core.tokens import FONT_LG, FONT_SM, FONT_XS, RADIUS_LG, SPACE_MD, SPACE_SM
from core.versions import ffmpeg_version
from state.controller_ctx import use_controller

logger = logging.getLogger(__name__)

_CATEGORIES = (
    ("overview", "Overview"),
    ("encoders", "Encoders"),
    ("decoders", "Decoders"),
    ("filters", "Filters"),
    ("formats", "Formats"),
    ("bitstream", "BSFs"),
    ("streams", "Streams/Side-data"),
    ("runtime", "Errors/Logs"),
)
_MAX_ROWS = 150


def catalog_entries(info, category: str, query: str = "") -> list[tuple[str, str]]:
    """Pure catalog lookup: [(title, detail)] for one category, filtered."""
    q = (query or "").strip().lower()
    rows: list[tuple[str, str]] = []
    if category in ("encoders", "decoders"):
        names = sorted(info.encoders if category == "encoders" else info.decoders)
        rows = [(name, info.codec_types.get(name, "")) for name in names]
    elif category == "filters":
        for name in sorted(info.filters):
            meta = info.filter_meta.get(name, {})
            rows.append((name, str(meta.get("description", ""))))
    elif category == "formats":
        for name in sorted(info.formats):
            meta = info.format_meta.get(name, {})
            flags = []
            if meta.get("is_input"):
                flags.append("in")
            if meta.get("is_output"):
                flags.append("out")
            exts = ", ".join(str(e) for e in meta.get("extensions", [])[:6])
            detail = " ".join(
                part for part in ("/".join(flags), exts, str(meta.get("long_name", ""))) if part
            )
            rows.append((name, detail))
    elif category == "bitstream":
        rows = [(name, "bitstream filter") for name in sorted(info.bitstream_filters)]
    elif category == "streams":
        rows = [
            (f"disposition.{name}", str(value)) for name, value in info.disposition_values.items()
        ]
        rows.extend(
            (f"side_data.{name}", str(value)) for name, value in info.side_data_values.items()
        )
        rows.extend((f"packet_side_data.{name}", "") for name in info.packet_side_data_types)
        rows.extend((f"pix_fmt.{name}", "") for name in info.pixel_formats)
        rows.extend((f"sample_fmt.{name}", "") for name in info.sample_formats)
        rows.extend((f"hw_device.{name}", "") for name in sorted(info.hw_devices))
    elif category == "runtime":
        rows = [(f"error_type.{name}", "") for name in info.error_types]
        rows.extend((f"error.{name}", "") for name in info.error_classes)
        rows.extend(
            (f"loglevel.{name}", str(level)) for name, level in sorted(info.log_levels.items())
        )
        rows.extend(
            (f"protocol.{proto}", status) for proto, status in sorted(info.protocol_probe.items())
        )
    if q:
        rows = [
            (title, detail) for title, detail in rows if q in title.lower() or q in detail.lower()
        ]
    return rows


def option_rows(info, codec: str, mode: str) -> list[tuple[str, str]]:
    """Renderable rows for one codec's measured option schema."""
    rows: list[tuple[str, str]] = []
    for option in info.options_for(codec, mode):
        name = str(option.get("name", ""))
        bits = [str(option.get("type", ""))]
        if option.get("default") not in (None, ""):
            bits.append(f"default={option['default']}")
        choices = option.get("choices") or []
        if choices:
            shown = ", ".join(str(c) for c in choices[:8]) + (" …" if len(choices) > 8 else "")
            bits.append(f"choices=[{shown}]")
        if option.get("min") is not None or option.get("max") is not None:
            bits.append(f"range={option.get('min')}..{option.get('max')}")
        help_text = str(option.get("help", "") or "")
        if help_text:
            bits.append(help_text)
        rows.append((name, " · ".join(bit for bit in bits if bit)))
    return rows


def _headers(ctrl, is_dark, query, on_query, on_refresh) -> list[ft.Control]:
    return [
        ft.Row(
            controls=[
                ft.IconButton(
                    icon=ft.Icons.ARROW_BACK_ROUNDED,
                    on_click=lambda _: ctrl.navigate("dashboard"),
                    tooltip="Back to Dashboard",
                ),
                ft.Text("Engine Info", size=FONT_LG, weight=ft.FontWeight.BOLD),
                ft.Container(expand=True),
                ft.IconButton(
                    icon=ft.Icons.REFRESH_ROUNDED,
                    tooltip="Refresh probe",
                    on_click=lambda _: on_refresh(),
                ),
            ],
            spacing=SPACE_SM,
        ),
    ]


@ft.component
def EngineInfoScreen() -> ft.Control:
    """Live capability schema browser."""
    page = ft.context.page
    ctrl = use_controller()
    app_state = use_app_state()
    is_dark = is_dark_mode(page, app_state)
    muted = TEXT_MUTED_DARK if is_dark else TEXT_MUTED_LIGHT

    info, set_info = ft.use_state(None)
    loading, set_loading = ft.use_state(True)
    error_text, set_error_text = ft.use_state("")
    category, set_category = ft.use_state("overview")
    query, set_query = ft.use_state("")
    selected_codec, set_selected_codec = ft.use_state("")

    async def _load() -> None:
        set_loading(True)
        set_error_text("")
        page.update()
        try:
            loaded = await asyncio.to_thread(probe)
        except Exception as exc:
            logger.exception("Engine probe failed")
            set_error_text(f"Engine probe failed: {exc}")
            set_loading(False)
            page.update()
            return
        set_info(loaded)
        set_loading(False)
        page.update()

    ft.use_effect(lambda: page.run_task(_load), [])

    if loading or info is None:
        return ft.ListView(
            controls=[
                *_headers(ctrl, is_dark, "", None, lambda: page.run_task(_load)),
                section_header(
                    f"FFmpeg {ffmpeg_version()} Capability Schema",
                    "Probed live on this device",
                    is_dark=is_dark,
                ),
                card_container(
                    content=ft.Row(
                        controls=[
                            ft.ProgressRing(width=20, height=20),
                            ft.Text(
                                error_text or "Probing device capabilities…",
                                size=FONT_SM,
                                color=muted,
                            ),
                        ],
                        spacing=SPACE_SM,
                    ),
                    padding=SPACE_MD,
                    border_radius=RADIUS_LG,
                    is_dark=is_dark,
                ),
            ],
            spacing=SPACE_MD,
            expand=True,
        )

    counts = {
        "overview": 0,
        "encoders": len(info.encoders),
        "decoders": len(info.decoders),
        "filters": len(info.filters),
        "formats": len(info.formats),
        "bitstream": len(info.bitstream_filters),
        "streams": len(info.disposition_names)
        + len(info.side_data_types)
        + len(info.pixel_formats)
        + len(info.sample_formats),
        "runtime": len(info.error_classes) + len(info.log_levels),
    }
    options = [(f"{label} ({counts[key]})", key) for key, label in _CATEGORIES]
    rows = catalog_entries(info, category, query)

    controls: list[ft.Control] = [
        *_headers(ctrl, is_dark, query, set_query, lambda: page.run_task(_load)),
        section_header(
            f"FFmpeg {ffmpeg_version()} · av {info.av_version} schema",
            f"{info.codec_count} codecs · {info.filter_count} filters · "
            f"{info.format_count} formats · {len(info.bitstream_filters)} BSFs",
            is_dark=is_dark,
        ),
        chip_group(options, value=category, on_change=set_category, is_dark=is_dark),
    ]

    if category in ("encoders", "decoders"):
        mode = "w" if category == "encoders" else "r"
        controls.append(
            ft.TextField(
                value=query,
                hint_text="Filter codecs by name or type…",
                prefix_icon=ft.Icons.SEARCH_ROUNDED,
                dense=True,
                on_change=lambda e: set_query(e.control.value or ""),
            )
        )
        names = [title for title, _detail in rows]
        if names:
            chosen = selected_codec if selected_codec in names else names[0]
            controls.append(
                chip_group(
                    [(name, name) for name in names[:40]],
                    value=chosen,
                    on_change=set_selected_codec,
                    is_dark=is_dark,
                )
            )
            if len(names) > 40:
                controls.append(
                    ft.Text(
                        f"Showing 40 of {len(names)} — search to narrow the catalog.",
                        size=FONT_XS,
                        color=muted,
                    )
                )
            schema_rows = option_rows(info, chosen, mode)
            controls.append(
                section_header(
                    f"{'Encoder' if mode == 'w' else 'Decoder'} options: {chosen}",
                    f"{len(schema_rows)} measured option(s)",
                    is_dark=is_dark,
                )
            )
            if schema_rows:
                controls.append(
                    card_container(
                        content=ft.Column(
                            controls=[
                                ft.Row(
                                    controls=[
                                        ft.Text(
                                            name,
                                            size=FONT_XS,
                                            font_family="monospace",
                                            weight=ft.FontWeight.W_600,
                                            width=170,
                                        ),
                                        ft.Text(
                                            detail,
                                            size=FONT_XS,
                                            color=muted,
                                            selectable=True,
                                            expand=True,
                                        ),
                                    ],
                                    spacing=SPACE_SM,
                                    vertical_alignment=ft.CrossAxisAlignment.START,
                                )
                                for name, detail in schema_rows
                            ],
                            spacing=SPACE_SM,
                        ),
                        padding=SPACE_MD,
                        border_radius=RADIUS_LG,
                        is_dark=is_dark,
                    )
                )
            else:
                controls.append(
                    ft.Text("No option schema exposed by this codec.", size=FONT_SM, color=muted)
                )
        else:
            controls.append(ft.Text("No matching codecs.", size=FONT_SM, color=muted))
    elif category == "overview":
        controls.append(
            card_container(
                content=ft.Text(
                    info.to_text(),
                    size=12,
                    font_family="monospace",
                    selectable=True,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_LG,
                is_dark=is_dark,
            )
        )
    else:
        controls.append(
            ft.TextField(
                value=query,
                hint_text=f"Filter {category}…",
                prefix_icon=ft.Icons.SEARCH_ROUNDED,
                dense=True,
                on_change=lambda e: set_query(e.control.value or ""),
            )
        )
        if len(rows) > _MAX_ROWS:
            controls.append(
                ft.Text(
                    f"Showing {_MAX_ROWS} of {len(rows)} entries — search to narrow.",
                    size=FONT_XS,
                    color=muted,
                )
            )
        visible_rows = rows[:_MAX_ROWS]
        if visible_rows:
            controls.append(
                card_container(
                    content=ft.Column(
                        controls=[
                            ft.Row(
                                controls=[
                                    ft.Text(
                                        name,
                                        size=FONT_XS,
                                        font_family="monospace",
                                        weight=ft.FontWeight.W_600,
                                        width=180,
                                    ),
                                    ft.Text(
                                        detail,
                                        size=FONT_XS,
                                        color=muted,
                                        selectable=True,
                                        expand=True,
                                    ),
                                ],
                                spacing=SPACE_SM,
                                vertical_alignment=ft.CrossAxisAlignment.START,
                            )
                            for name, detail in visible_rows
                        ],
                        spacing=SPACE_SM,
                    ),
                    padding=SPACE_MD,
                    border_radius=RADIUS_LG,
                    is_dark=is_dark,
                )
            )
        else:
            controls.append(ft.Text("No matching entries.", size=FONT_SM, color=muted))

    return ft.ListView(controls=controls, spacing=SPACE_MD, expand=True)
