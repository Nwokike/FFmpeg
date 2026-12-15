"""Bundled built-in studio contributions (explicit, no dynamic discovery)."""

from __future__ import annotations

from plugins.manifest import (
    ActionContribution,
    CommandContribution,
    PanelContribution,
    PluginManifest,
    ScreenContribution,
    ToolContribution,
)

# Every route the single-view shell can render; kept in sync with app_shell.
_SCREENS = (
    ("dashboard", "Home", "Studio", "Import media and open studio tools"),
    ("convert", "Convert", "Deliver", "Change container, codec and quality"),
    ("compress", "Compress", "Deliver", "Hit a target file size"),
    ("cut", "Trim", "Edit", "Cut and trim with stream copy or re-encode"),
    ("join", "Join", "Edit", "Merge clips with cut or crossfade"),
    ("extract", "Extract", "Deliver", "Extract audio, frames, GIFs or subtitles"),
    ("filters", "Filters", "Enhance", "Apply measured video and audio filters"),
    ("audio", "Audio Studio", "Enhance", "Master audio and loudness"),
    ("probe", "Media Dossier", "Inspect", "Full stream, metadata and chapter report"),
    ("engine_info", "Engine Info", "Inspect", "Measured wheel capabilities"),
    ("result", "Result", "Studio", "Preview, compare, save and share output"),
    ("capture", "Capture", "Create", "Camera, photo, video and microphone capture"),
    ("streams", "Streams", "Create", "Open, record and monitor network streams"),
    ("terminal", "Terminal", "Pro", "Expert ffmpeg-syntax plan and run"),
    ("history", "Jobs & History", "Studio", "Active queue and past jobs"),
    ("settings", "Settings", "System", "Appearance, storage, ads and diagnostics"),
    ("onboarding", "Onboarding", "System", "First-run terms and overview"),
    ("license_view", "Licenses", "System", "Open-source licenses and sources"),
)

_TOOLS = (
    (
        "convert",
        "Convert",
        "Container, codec and quality",
        "transform",
        "Deliver",
        "convert",
        ("convert", "transcode"),
    ),
    (
        "compress",
        "Compress",
        "Fit a target size",
        "compress",
        "Deliver",
        "compress",
        ("compress",),
    ),
    (
        "cut",
        "Trim",
        "Cut start and end",
        "content_cut",
        "Edit",
        "cut",
        ("cut", "trim"),
    ),
    (
        "join",
        "Join",
        "Merge clips",
        "merge",
        "Edit",
        "join",
        ("concat", "join", "merge"),
    ),
    (
        "extract",
        "Extract",
        "Audio, frames, GIFs, subtitles",
        "download",
        "Deliver",
        "extract",
        ("extract", "extract_audio", "extract_frames", "extract_subtitles", "create_gif"),
    ),
    (
        "filters",
        "Filters",
        "Enhance video and audio",
        "tune",
        "Enhance",
        "filters",
        ("filters",),
    ),
    (
        "audio",
        "Audio Studio",
        "Master and convert audio",
        "graphic_eq",
        "Enhance",
        "audio",
        ("audio", "audio_studio"),
    ),
    (
        "probe",
        "Media Dossier",
        "Streams, metadata and chapters",
        "analytics",
        "Inspect",
        "probe",
        ("probe", "inspect", "dossier"),
    ),
    (
        "capture",
        "Capture",
        "Camera and microphone",
        "camera_alt",
        "Create",
        "capture",
        ("capture",),
    ),
    (
        "streams",
        "Streams",
        "Live network streams",
        "podcasts",
        "Create",
        "streams",
        ("record", "stream", "streams"),
    ),
    (
        "engine_info",
        "Engine Info",
        "Live schema of this build",
        "info",
        "Analyze",
        "engine_info",
        ("engine_info", "capabilities", "schema"),
    ),
    (
        "terminal",
        "Terminal",
        "Expert command line",
        "terminal",
        "Pro",
        "terminal",
        ("terminal", "console", "command"),
    ),
)


def _commands() -> tuple[CommandContribution, ...]:
    # The 14 executable dispatch ops (one source of truth in job_dispatch).
    ops = (
        ("convert", "Convert", "transcode", "convert media with codecs/options"),
        ("compress", "Compress", "shrink", "compress to a target size"),
        ("cut", "Trim", "trim", "cut or trim a media window"),
        ("extract_audio", "Extract Audio", "audio", "extract an audio track"),
        ("extract_frames", "Extract Frames", "frames", "extract still frames"),
        ("extract_subtitles", "Extract Subtitles", "subtitles", "extract subtitle track"),
        ("create_gif", "Create GIF", "gif", "create an animated GIF"),
        ("record", "Record", "stream", "record a network stream"),
        ("concat", "Join", "join", "concatenate clips"),
        ("remux", "Remux", "container", "change container losslessly"),
        ("mux_subs", "Mux Subtitles", "mux_subs", "mux a sidecar subtitle"),
        ("burn_subs", "Burn Subtitles", "burn_subs", "burn subtitles into video"),
        ("attachments", "Extract Attachments", "attachments", "extract attachments"),
        ("thumbnail_sheet", "Thumbnail Sheet", "sheet", "build a contact sheet"),
    )
    return (
        *tuple(
            CommandContribution(
                name=name,
                title=title,
                description=desc,
                aliases=(alias,) if alias != name else (),
                op=name,
            )
            for name, title, alias, desc in ops
        ),
        CommandContribution(
            name="probe",
            title="Probe",
            description="probe a media file's streams and metadata",
            aliases=("inspect",),
            usage="ffmpeg-av probe <file>",
            op=None,
        ),
        CommandContribution(
            name="plan",
            title="Plan",
            description="parse and validate an ffmpeg-style command",
            usage='ffmpeg-av plan "ffmpeg -i in.mp4 out.mp4"',
            op=None,
        ),
        CommandContribution(
            name="capabilities",
            title="Capabilities",
            description="list installed wheel capabilities and option schemas",
            usage="ffmpeg-av capabilities encoders --json",
            op=None,
        ),
    )


def builtin_manifests() -> tuple[PluginManifest, ...]:
    """Return the bundled manifests (explicit contribution registry)."""
    try:
        from core.constants import TOOL_MEDIA_KINDS

        kinds = {k: tuple(sorted(v)) for k, v in TOOL_MEDIA_KINDS.items() if v}
    except Exception:  # keep importable in minimal environments
        kinds = {}

    screens = tuple(
        ScreenContribution(id=sid, title=title, group=group, description=desc)
        for sid, title, group, desc in _SCREENS
    )
    tools = tuple(
        ToolContribution(
            id=tid,
            title=title,
            description=desc,
            icon=icon,
            group=group,
            input_kinds=kinds.get(tid, ()),
            view=view,
            commands=commands,
            keywords=(tid, title.lower()),
        )
        for tid, title, desc, icon, group, view, commands in _TOOLS
    )
    panels = (
        PanelContribution(
            id="inspector",
            title="Inspector",
            slot="inspector",
            description="Selected stream, codec and option details",
        ),
        PanelContribution(
            id="jobs", title="Jobs", slot="jobs", description="Active queue and history"
        ),
        PanelContribution(
            id="console",
            title="Console",
            slot="console",
            description="Professional ffmpeg-style command console",
        ),
        PanelContribution(
            id="logs",
            title="Diagnostics",
            slot="logs",
            description="Engine build, capability schema and log capture",
        ),
        PanelContribution(
            id="status",
            title="Status",
            slot="status",
            description="Engine identity, job count and progress",
        ),
    )
    actions = (
        ActionContribution(id="open_jobs", title="Open Jobs", icon="work_history"),
        ActionContribution(id="cancel_active_job", title="Cancel Active Job", icon="cancel"),
        ActionContribution(id="open_probe", title="Inspect Media", icon="analytics"),
        ActionContribution(id="open_terminal", title="Open Terminal", icon="terminal"),
        ActionContribution(id="toggle_theme", title="Toggle Theme", icon="contrast"),
    )
    return (
        PluginManifest(
            id="builtin.studio",
            name="Studio Core",
            description="Bundled tools, screens, panels, commands and actions",
            tools=tools,
            screens=screens,
            panels=panels,
            commands=_commands(),
            actions=actions,
            builtin=True,
        ),
    )
