"""Settings screen for theme, storage cache management, diagnostics, and engine status."""

from __future__ import annotations

import asyncio
import logging
import math

import flet as ft

from components.banner_ad import BannerAdView
from core.assets import app_icon_svg
from core.constants import APP_NAME, APP_VERSION, BUILD_NUMBER, GITHUB_RELEASE_URL
from core.engine_probe import probe
from core.logger_handler import MemoryLogHandler
from core.notify import ERROR, SUCCESS, show_snack
from core.state import use_app_state
from core.storage_paths import clear_cache, format_bytes, get_cache_size_bytes
from core.styles import card_container, section_header
from core.theme import (
    ACCENT_AMBER,
    ACCENT_BLUE,
    PRIMARY,
    TEXT_MUTED_DARK,
    TEXT_MUTED_LIGHT,
    is_dark_mode,
)
from core.tokens import (
    FONT_MD,
    FONT_SM,
    FONT_XS,
    RADIUS_MD,
    SPACE_LG,
    SPACE_MD,
    SPACE_SM,
)
from core.versions import ffmpeg_version, pyav_major
from plugins.runtime import get_harness
from screens.license_view import licenses_view
from state.controller_ctx import use_controller
from state.service_ctx import use_services

logger = logging.getLogger(__name__)


@ft.component
def SettingsScreen() -> ft.Control:
    """Preferences, diagnostics terminal, cache cleaner, and engine inspector."""
    page = ft.context.page
    ctrl = use_controller()
    services = use_services()
    app_state = use_app_state()
    is_dark = is_dark_mode(page, app_state)
    muted = TEXT_MUTED_DARK if is_dark else TEXT_MUTED_LIGHT

    harness = get_harness()
    registry = harness.registry
    plugin_summary = " · ".join(f"{m.name} {m.version}" for m in registry.manifests()) or "none"
    user_preset_count = len(registry.presets(user_only=True))
    tool_count = len(registry.tools())
    command_count = len(registry.commands())

    cache_size, set_cache_size = ft.use_state(get_cache_size_bytes())
    hls_cap_text, set_hls_cap_text = ft.use_state(
        str(app_state.settings.get("max_hls_download_mb", 2048))
    )
    # Derive this from the subscribed app state instead of caching a second
    # local copy; the header toggle must update this picker immediately.
    active_theme = app_state.settings.get("theme_mode", "system")
    engine_counts, set_engine_counts = ft.use_state("")
    self_test, set_self_test = ft.use_state("")
    self_testing, set_self_testing = ft.use_state(False)

    async def _load_engine_counts() -> None:
        # Capability probe off the UI loop; counts fill the subtitle live
        # instead of hardcoded numerals that would rot as the wheel changes.
        # The PyAV numeral is derived from the installed wheel, same reason.
        try:
            p = await asyncio.to_thread(probe)
            set_engine_counts(
                f"Inspect {p.codec_count} codecs, {p.filter_count} filters, "
                f"and formats in PyAV {pyav_major()}"
            )
            page.update()
        except Exception as exc:
            logger.warning("Engine counts probe failed: %s", exc)

    ft.use_effect(lambda: page.run_task(_load_engine_counts), [])

    def _run_self_test() -> None:
        """The on-device gate: a real encode→mux→decode→extract round trip.

        Runs ``engine_probe.run`` off the UI loop and renders the capability
        report plus the round-trip result, so a phone pass can prove the wheel
        works without a computer nearby.
        """
        set_self_testing(True)
        set_self_test("Running…")

        async def _job() -> None:
            from core.engine_probe import run as _engine_run

            try:
                probe_result, result = await asyncio.to_thread(_engine_run)
                outcome = (
                    "PASS"
                    if result.get("ok")
                    else f"FAIL ({result.get('error', 'round trip incomplete')})"
                )
                set_self_test(
                    f"{outcome} — {result.get('frames', 0)} frames, "
                    f"{result.get('mp4_bytes', 0)} B mp4, {result.get('jpg_bytes', 0)} B jpg, "
                    f"{result.get('encode_s', 0):.2f}s encode\n\n{probe_result.to_text()}"
                )
            except Exception as exc:
                set_self_test(f"FAIL — {type(exc).__name__}: {exc}")
            finally:
                set_self_testing(False)
                page.update()

        page.run_task(_job)

    def _update_theme(mode_str: str):
        # Whole-value assignment — a dict-item write would never publish and
        # the header would only re-tint after an unrelated re-render.
        app_state.set_setting("theme_mode", mode_str)
        if mode_str == "dark":
            page.theme_mode = ft.ThemeMode.DARK
        elif mode_str == "light":
            page.theme_mode = ft.ThemeMode.LIGHT
        else:
            page.theme_mode = ft.ThemeMode.SYSTEM
        # Mirror main.toggle_theme exactly: publish the observable AND bump the
        # revision, otherwise is_dark_mode's subscription never fires and the
        # whole app keeps the old palette until an unrelated interaction.
        app_state.theme_mode = page.theme_mode
        app_state.theme_revision += 1
        page.update()
        if services.storage:
            services.storage.set("theme_mode", mode_str)

    def _set_hardware_accel(e) -> None:
        enabled = bool(e.control.value)
        app_state.set_setting("hardware_accel", enabled)
        if services.storage:
            services.storage.set("hardware_accel", enabled)
        page.update()

    def _set_hls_cap(value: str) -> None:
        # Validated finite/positive MB; garbage keeps the old value with a
        # snack instead of persisting nonsense the engine would choke on.
        try:
            cap = float(value)
        except (TypeError, ValueError):
            show_snack(page, "Download cap must be a number in MB", bgcolor=ERROR)
            return
        if not math.isfinite(cap) or cap <= 0:
            show_snack(page, "Download cap must be a positive number in MB", bgcolor=ERROR)
            return
        cap = min(cap, 65536.0)
        app_state.set_setting("max_hls_download_mb", cap)
        set_hls_cap_text(str(cap))
        if services.storage:
            services.storage.set("max_hls_download_mb", cap)
        page.update()

    def _do_clear_cache(_):
        freed = clear_cache()
        set_cache_size(get_cache_size_bytes())
        page.update()
        show_snack(
            page,
            f"Removed {format_bytes(freed)} of regenerable cache (in-progress work untouched)",
            bgcolor=SUCCESS,
        )

    def _copy_logs(text: str) -> None:
        # services.clipboard defaults to None — tapping Copy without the
        # service raised AttributeError on the None.
        if services.clipboard is None:
            show_snack(page, "Clipboard is unavailable on this platform", bgcolor=ERROR)
            return
        page.run_task(services.clipboard.set, text)

    def _open_link(url: str) -> None:
        # services.url_launcher also defaults to None.
        if services.url_launcher is None:
            show_snack(page, "No browser available to open links", bgcolor=ERROR)
            return
        page.run_task(services.url_launcher.launch_url, url)

    async def _open_privacy_options() -> None:
        # EEA/UK re-consent without reinstalling. No-ops off-mobile or when
        # the region doesn't require it (service guards internally).
        if services.ads is None:
            show_snack(page, "Ads service unavailable on this platform", bgcolor=ERROR)
            return
        try:
            await services.ads.show_privacy_options()
        except Exception as exc:
            logger.warning("Privacy options failed: %s", exc)
            show_snack(page, "Privacy choices unavailable right now", bgcolor=ERROR)

    async def _open_notification_settings() -> None:
        """Open the OS notification settings when the user needs to re-allow."""
        notify = getattr(services, "notify", None)
        if notify is None:
            show_snack(page, "Notifications are unavailable on this platform", bgcolor=ERROR)
            return
        enabled = await notify.are_enabled()
        if enabled:
            show_snack(page, "Job notifications are enabled", bgcolor=SUCCESS)
            return
        await notify.open_settings()

    def _open_activity_terminal(_):
        logs = MemoryLogHandler.get_logs(limit=100)
        log_text = "\n".join(logs) if logs != ["No logs recorded yet."] else "No logs yet."
        page.show_dialog(
            ft.AlertDialog(
                title=ft.Text("Activity Terminal"),
                content=ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                log_text, size=FONT_XS, font_family="monospace", selectable=True
                            ),
                        ],
                        scroll=ft.ScrollMode.AUTO,
                    ),
                    width=500,
                    height=350,
                ),
                actions=[
                    ft.TextButton(
                        "Copy",
                        on_click=lambda _: _copy_logs(log_text),
                    ),
                    ft.TextButton("Close", on_click=lambda _: page.pop_dialog()),
                ],
            )
        )

    def _open_engine_inspector(_):
        # Probe off the UI thread (it enumerates every codec/filter on device)
        async def _load():
            try:
                p = await asyncio.to_thread(probe)
            except Exception as exc:
                logger.exception("Engine probe failed")
                show_snack(page, f"Engine probe failed: {exc}")
                return
            page.show_dialog(
                ft.AlertDialog(
                    title=ft.Text("FFmpeg Engine Capabilities"),
                    content=ft.Container(
                        content=ft.Column(
                            controls=[
                                ft.Text(
                                    p.to_text(),
                                    size=FONT_XS,
                                    font_family="monospace",
                                    selectable=True,
                                ),
                            ],
                            scroll=ft.ScrollMode.AUTO,
                        ),
                        width=500,
                        height=350,
                    ),
                    actions=[
                        ft.TextButton("Close", on_click=lambda _: page.pop_dialog()),
                    ],
                )
            )

        page.run_task(_load)

    def _open_about_update(_):
        ctrl.show_update_dialog()

    about_card = card_container(
        content=ft.Column(
            controls=[
                ft.Image(
                    src=app_icon_svg(),
                    width=64,
                    height=64,
                    fit=ft.BoxFit.CONTAIN,
                    color=ft.Colors.WHITE if is_dark else PRIMARY,
                    color_blend_mode=ft.BlendMode.SRC_IN,
                    semantics_label=f"{APP_NAME} icon",
                ),
                ft.Text(
                    APP_NAME,
                    size=FONT_MD,
                    weight=ft.FontWeight.W_700,
                ),
                ft.Container(
                    content=ft.Text(
                        f"Version {APP_VERSION} (Build {BUILD_NUMBER})",
                        size=FONT_SM,
                        color=muted,
                    ),
                    ink=True,
                    tooltip="Tap to view release notes",
                    on_click=_open_about_update,
                ),
                ft.Text(
                    f"On-device media studio powered by FFmpeg {ffmpeg_version()} via PyAV.",
                    size=FONT_SM,
                    color=muted,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=SPACE_SM,
        ),
        padding=SPACE_LG,
        border_radius=RADIUS_MD,
        is_dark=is_dark,
    )

    return ft.ListView(
        controls=[
            # Header
            section_header("Settings & Diagnostics", "Application preferences", is_dark=is_dark),
            # Appearance Section
            section_header("Appearance", "Theme preference", is_dark=is_dark),
            card_container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(
                                    ft.Icons.DARK_MODE_ROUNDED
                                    if is_dark
                                    else ft.Icons.LIGHT_MODE_ROUNDED,
                                    size=24,
                                    color=PRIMARY,
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            "Interface Theme",
                                            size=FONT_MD,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                        ft.Text(
                                            f"Current: {active_theme.title()}",
                                            size=FONT_SM,
                                            color=muted,
                                        ),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=SPACE_MD,
                        ),
                        ft.SegmentedButton(
                            # Keep the selector on its own row so it remains
                            # comfortable on narrow phones instead of squeezing
                            # the label and control into an overflowing row.
                            selected=[active_theme],
                            segments=[
                                ft.Segment(value="system", label=ft.Text("Auto")),
                                ft.Segment(value="dark", label=ft.Text("Dark")),
                                ft.Segment(value="light", label=ft.Text("Light")),
                            ],
                            show_selected_icon=False,
                            expand=True,
                            on_change=lambda e: _update_theme(
                                next(iter(e.control.selected), active_theme)
                            ),
                        ),
                    ],
                    spacing=SPACE_MD,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            # Performance
            section_header(
                "Performance", "Use the fastest decoder exposed by this device", is_dark=is_dark
            ),
            card_container(
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.SPEED_ROUNDED, size=24, color=PRIMARY),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            "Hardware Decode",
                                            size=FONT_MD,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                        ft.Text(
                                            "Hardware acceleration with software fallback",
                                            size=FONT_SM,
                                            color=muted,
                                        ),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=SPACE_MD,
                        ),
                        ft.Switch(
                            value=bool(app_state.settings.get("hardware_accel", True)),
                            on_change=_set_hardware_accel,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            # Storage & Cache Section
            section_header(
                "Storage & Cache", "Cache & temporary files (regenerable)", is_dark=is_dark
            ),
            card_container(
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(
                                    ft.Icons.CLEANING_SERVICES_ROUNDED, size=24, color=ACCENT_AMBER
                                ),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            "Regenerable Cache",
                                            size=FONT_MD,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                        ft.Text(
                                            f"{format_bytes(cache_size)} cached (thumbnails, previews)",
                                            size=FONT_SM,
                                            color=muted,
                                        ),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=SPACE_MD,
                        ),
                        ft.OutlinedButton(
                            "Clear", icon=ft.Icons.DELETE_SWEEP_ROUNDED, on_click=_do_clear_cache
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            card_container(
                content=ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.CLOUD_DOWNLOAD_OUTLINED, size=24, color=PRIMARY),
                                ft.Column(
                                    controls=[
                                        ft.Text(
                                            "Max Stream Download",
                                            size=FONT_MD,
                                            weight=ft.FontWeight.W_600,
                                        ),
                                        ft.Text(
                                            "HLS/HTTPS past this needs Download anyway",
                                            size=FONT_SM,
                                            color=muted,
                                        ),
                                    ],
                                    spacing=2,
                                ),
                            ],
                            spacing=SPACE_MD,
                        ),
                        ft.Row(
                            controls=[
                                ft.TextField(
                                    value=hls_cap_text,
                                    label="MB",
                                    dense=True,
                                    width=110,
                                    keyboard_type=ft.KeyboardType.NUMBER,
                                    on_change=lambda e: set_hls_cap_text(e.control.value or ""),
                                    on_submit=lambda e: _set_hls_cap(e.control.value or ""),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.CHECK_ROUNDED,
                                    tooltip="Save download cap",
                                    on_click=lambda _: _set_hls_cap(hls_cap_text),
                                ),
                            ],
                            spacing=SPACE_SM,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            # Background-job notifications: what they do and how to fix a
            # denied permission (Android 13+ blocks them until allowed).
            section_header("Notifications", "Background job progress", is_dark=is_dark),
            card_container(
                content=ft.ListTile(
                    leading=ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE_ROUNDED, color=PRIMARY),
                    title=ft.Text("Job notifications", weight=ft.FontWeight.W_600),
                    subtitle=ft.Text(
                        "A persistent notification shows progress and Cancel while a job "
                        "runs, and keeps it alive when the app is minimized.",
                        color=muted,
                    ),
                    trailing=ft.OutlinedButton(
                        "System settings",
                        on_click=lambda _: page.run_task(_open_notification_settings),
                    ),
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            # Plugin harness: bundled contributions + data-only user presets.
            section_header(
                "Extensions & Presets", "Plugin harness (data-only user presets)", is_dark=is_dark
            ),
            card_container(
                content=ft.Column(
                    controls=[
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.EXTENSION_ROUNDED, color=PRIMARY),
                            title=ft.Text("Loaded plugins", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(plugin_summary, color=muted),
                        ),
                        ft.Divider(height=1),
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.BOOKMARKS_OUTLINED, color=ACCENT_BLUE),
                            title=ft.Text("Catalog & presets", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(
                                f"{tool_count} tools · {command_count} commands · "
                                f"{user_preset_count} user preset(s) · "
                                "presets live in app-data/presets/*.json",
                                color=muted,
                            ),
                        ),
                    ],
                    spacing=0,
                ),
                padding=SPACE_MD,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            # UMP consent appears at startup when the regulated region requires
            # it — AND here, so EEA users can re-consent without reinstalling.
            # Diagnostics & Engine
            section_header("Diagnostics", "Engine and runtime logs", is_dark=is_dark),
            card_container(
                content=ft.Column(
                    controls=[
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.TERMINAL_ROUNDED, color=PRIMARY),
                            title=ft.Text("Activity Terminal", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(
                                "View live in-memory execution logs and errors", color=muted
                            ),
                            on_click=_open_activity_terminal,
                        ),
                        ft.Divider(height=1),
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.PRIVACY_TIP_OUTLINED, color=ACCENT_BLUE),
                            title=ft.Text("Ad Privacy Choices", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(
                                "Review or withdraw ad consent (EEA/UK)",
                                color=muted,
                            ),
                            on_click=lambda _: page.run_task(_open_privacy_options),
                        ),
                        ft.Divider(height=1),
                        ft.ListTile(
                            leading=ft.Icon(ft.Icons.INFO_OUTLINE_ROUNDED, color=ACCENT_BLUE),
                            title=ft.Text("Engine Capabilities", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(
                                engine_counts
                                or f"Inspect codecs, filters, and formats in PyAV {pyav_major()}",
                                color=muted,
                            ),
                            on_click=_open_engine_inspector,
                        ),
                        ft.Divider(height=1),
                        ft.ListTile(
                            leading=ft.Icon(
                                ft.Icons.FACT_CHECK_ROUNDED,
                                color=PRIMARY if not self_testing else ACCENT_AMBER,
                            ),
                            title=ft.Text("Engine Self-Test", weight=ft.FontWeight.W_600),
                            subtitle=ft.Text(
                                "Encode → mux → decode → extract one synthetic clip,"
                                " then report what this wheel can actually do",
                                color=muted,
                            ),
                            trailing=(
                                ft.ProgressRing(width=18, height=18, stroke_width=2)
                                if self_testing
                                else None
                            ),
                            on_click=None
                            if self_testing
                            else lambda _: page.run_task(_run_self_test),
                        ),
                        *(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        self_test,
                                        size=FONT_SM,
                                        font_family="monospace",
                                        selectable=True,
                                        color=muted,
                                    ),
                                    padding=ft.Padding(SPACE_MD, 0, SPACE_MD, SPACE_SM),
                                )
                            ]
                            if self_test
                            else []
                        ),
                    ],
                    spacing=0,
                ),
                padding=0,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            BannerAdView(slot="settings-storage"),
            # About & Updates
            section_header("About", "Application release details", is_dark=is_dark),
            about_card,
            card_container(
                content=ft.ListTile(
                    leading=ft.Icon(ft.Icons.OPEN_IN_BROWSER_ROUNDED, color=PRIMARY),
                    title=ft.Text("GitHub Repository", weight=ft.FontWeight.W_600),
                    subtitle=ft.Text("Source code, releases, and discussions", color=muted),
                    on_click=lambda _: _open_link(GITHUB_RELEASE_URL),
                ),
                padding=0,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
            card_container(
                content=ft.ListTile(
                    leading=ft.Icon(ft.Icons.GAVEL_ROUNDED, color=PRIMARY),
                    title=ft.Text("Open-Source Licenses", weight=ft.FontWeight.W_600),
                    subtitle=ft.Text(
                        "GPL source offer and license texts for FFmpeg and every "
                        "bundled codec library",
                        color=muted,
                    ),
                    on_click=lambda _: page.show_dialog(
                        ft.AlertDialog(
                            title=ft.Text("Open-Source Licenses"),
                            content=ft.Container(
                                content=licenses_view(is_dark),
                                width=520,
                                height=420,
                            ),
                            actions=[ft.TextButton("Close", on_click=lambda _: page.pop_dialog())],
                        )
                    ),
                ),
                padding=0,
                border_radius=RADIUS_MD,
                is_dark=is_dark,
            ),
        ],
        spacing=SPACE_MD,
        expand=True,
    )
