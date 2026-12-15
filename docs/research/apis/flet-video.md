# flet-video 1.1.2 — API mapping (installed source of truth)

## 1. Header / source-of-truth

- **Package:** `flet-video` `1.1.2` (PyPI dist metadata: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video-1.1.2.dist-info/METADATA`).
- **Summary:** "Cross-platform video playback for Flet apps." (`METADATA`).
- **License:** Apache-2.0 (`METADATA` `License-Expression: Apache-2.0`; license text at `.../flet_video-1.1.2.dist-info/licenses/LICENSE`, Apache License 2.0).
- **Requires:** `flet==1.1.2`, Python `>=3.10` (`METADATA`).
- **Upstream repo/home/docs (from metadata):**
  - Homepage: https://flet.dev
  - Docs: https://flet.dev/docs/controls/video/
  - Repository: https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-video
  - Issues: https://github.com/flet-dev/flet/issues
- **Installed Python package path:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video/`
- **Installed bundled Flutter extension path:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/`
- **Dist-info:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video-1.1.2.dist-info/` (`INSTALLER`, `METADATA`, `RECORD`, `REQUESTED`, `WHEEL`, `licenses/LICENSE`, `top_level.txt`).

### Files read (every source file)

Python (`flet_video`):
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video/__init__.py` (47 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video/video.py` (345 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video/types.py` (1034 lines)

Flutter (`flutter/flet_video`):
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/pubspec.yaml` (29 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/flet_video.dart` (3 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/src/extension.dart` (23 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/src/video.dart` (474 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/src/utils/video.dart` (556 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/src/utils/file_utils_io.dart` (9 lines)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_video/lib/src/utils/file_utils_web.dart` (5 lines)

Metadata:
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video-1.1.2.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video-1.1.2.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_video-1.1.2.dist-info/licenses/LICENSE` (header inspected)

### Platform support / backend

- **Declared platform support (METADATA):** Windows ✅, macOS ✅, Linux ✅, iOS ✅, Android ✅, Web ✅.
- **Flutter/media_kit backing (METADATA + pubspec):** based on `media_kit` Flutter package. `pubspec.yaml` pins `media_kit: 1.2.6`, `media_kit_video: 2.0.1`, `media_kit_libs_video: 1.0.7`, `material_ui: ^1.6.0`, Flutter `>=3.47.0`, Dart `>=3.2.3 <4.0.0`.
- **Flutter extension entry:** `Extension.ensureInitialized()` calls `MediaKit.ensureInitialized()`; `createWidget` maps control type `"Video"` to `VideoControl` (`flutter/.../src/extension.dart:8-20`).
- **Linux runtime note (METADATA):** `Video` is only available in the **full** Flet desktop client (`FLET_DESKTOP_FLAVOR=full` / `desktop_flavor = "full"`). Default light client shows `Unknown control: Video`. Full client needs `libmpv` and GStreamer runtime libs (Debian 12+/Ubuntu 24.04+: `libmpv2 libgstreamer-plugins-base1.0-0`; Debian 11/Ubuntu 20.04/22.04: `libmpv1`).
- **Online cross-check note:** `https://flet.dev/docs/controls/video/` fetch timed out in this environment (WebFetch 60s timeout); DDGS search confirmed the page exists and describes "playlist support, hardware acceleration controls, and subtitle configuration". Installed 1.1.2 source + metadata are treated as authoritative.

## 2. Exhaustive API inventory

### 2.1 Python public exports

`flet_video.__init__` exports (`__all__`): `AdaptiveVideoControls`, `MaterialDesktopVideoControls`, `MaterialVideoControls`, `PlaylistMode`, `Video`, `VideoBarItem`, `VideoConfiguration`, `VideoControls`, `VideoControlsMode`, `VideoFullscreenButton`, `VideoMedia`, `VideoPlayOrPauseButton`, `VideoPositionIndicator`, `VideoSkipNextButton`, `VideoSkipPreviousButton`, `VideoSpacer`, `VideoSubtitleConfiguration`, `VideoSubtitleTrack`, `VideoVolumeButton` (`__init__.py:27-47`).

No `__version__` attribute is exposed by the module (runtime inspection).

### 2.2 `Video` control (`flet_video.video.Video`)

- **Decorator/base:** `@ft.control("Video") class Video(ft.LayoutControl)` (`video.py:23-24`).
- **Doc:** "A control that displays a video from a playlist." (`video.py:25-27`).
- **Validation:** `before_update()` raises `ValueError` if `volume` not in `0..100` inclusive (`video.py:222-227`).

#### Constructor parameters / properties (defaults/types)

| Name | Type | Default | Notes (from source) |
|---|---|---|---|
| `playlist` | `list[VideoMedia]` | `[]` (factory) | Video files to play (`video.py:29-32`). |
| `title` | `str` | `"flet-video"` | Native backend window/process name; visible in Windows volume mixer (`video.py:34-38`). |
| `fit` | `ft.BoxFit` | `ft.BoxFit.CONTAIN` | Video box fit (`video.py:40-43`). |
| `fill_color` | `ft.ColorValue` | `ft.Colors.BLACK` | Background fill color (`video.py:45-48`). |
| `wakelock` | `bool` | `True` | Acquire wake lock while playing (`video.py:50-55`). |
| `autoplay` | `bool` | `False` | Start playing automatically (`video.py:57-60`). |
| `controls` | `VideoControls \| ft.Control \| dict[VideoControlsMode, VideoControls \| ft.Control \| None] \| None` | `AdaptiveVideoControls()` (factory) | Built-in controls, custom Flet control, or per-mode dict; `None` hides. Mode fallback: `DEFAULT` used when `NORMAL` missing; `FULLSCREEN` falls back to `NORMAL` then `DEFAULT`; mode value `None` hides only that mode (`video.py:62-84`, Dart resolver `utils/video.dart:423-439,456-482`). |
| `fullscreen` | `bool` | `False` | Programmatic enter/exit fullscreen (`video.py:86-91`). |
| `muted` | `bool` | `False` | Start muted (`video.py:93-96`). |
| `playlist_mode` | `PlaylistMode \| None` | `None` | Playlist playback mode (`video.py:98-101`). |
| `shuffle_playlist` | `bool` | `False` | Shuffle playlist (`video.py:103-106`). |
| `volume` | `ft.Number` (`int|float`) | `100.0` | Range `0.0..100.0` inclusive (`0.0` muted, `100.0` max); `ValueError` outside range (`video.py:108-119,222-227`). |
| `playback_rate` | `ft.Number` | `1.0` | Playback rate (`video.py:121-124`). |
| `alignment` | `ft.Alignment` | `Alignment.CENTER` (factory) | Viewport alignment (`video.py:126-129`). |
| `filter_quality` | `ft.FilterQuality` | `ft.FilterQuality.LOW` | Texture filter quality; doc notes Android blur reported with `HIGH`, prefer `MEDIUM` on Android (`video.py:131-140`). |
| `pause_upon_entering_background_mode` | `bool` | `True` | Pause on background (`video.py:142-145`). |
| `resume_upon_entering_foreground_mode` | `bool` | `False` | Resume on foreground; only effective if pause-on-background is `True` (`video.py:147-152`). |
| `pitch` | `ft.Number` | `1.0` | Relative pitch (`video.py:154-157`). |
| `configuration` | `VideoConfiguration` | `VideoConfiguration()` (factory) | Additional player config (`video.py:159-164`). |
| `subtitle_configuration` | `VideoSubtitleConfiguration` | `VideoSubtitleConfiguration()` (factory) | Subtitle styling/config (`video.py:166-171`). |
| `subtitle_track` | `VideoSubtitleTrack \| None` | `None` | Selected subtitle track (`video.py:173-176`). |
| `on_load` | `ControlEventHandler[Video] \| None` | `None` | Fires when player initialized/ready for playback (`video.py:178-179`). |
| `on_enter_fullscreen` | `ControlEventHandler[Video] \| None` | `None` | Fires on fullscreen enter (`video.py:181-182`). |
| `on_exit_fullscreen` | `ControlEventHandler[Video] \| None` | `None` | Fires on fullscreen exit (`video.py:184-185`). |
| `on_error` | `ControlEventHandler[Video] \| None` | `None` | Fires on error; event `data` contains error info (`video.py:187-193`). |
| `on_complete` | `ControlEventHandler[Video] \| None` | `None` | Fires when video completes (`video.py:195-196`). |
| `on_track_change` | `ControlEventHandler[Video] \| None` | `None` | Fires on track change; event `data` is new track index (`video.py:198-204`). |
| `on_position_change` | `ControlEventHandler[Video] \| None` | `None` | Fires on position change; event `data` is current position as `flet.Duration` (`video.py:206-212`). |
| `on_duration_change` | `ControlEventHandler[Video] \| None` | `None` | Fires on duration change; event `data` is current duration as `flet.Duration` (`video.py:214-220`). |

Inherited `LayoutControl`/control kwargs also present in signature (standard Flet): `data`, `key`, `ref`, `expand`, `expand_loose`, `col`, `opacity`, `tooltip`, `badge`, `visible`, `disabled`, `rtl`, sizing/positioning (`width/height/min/max/left/top/right/bottom/align/margin`), transforms (`rotate/scale/offset/flip/transform`), `aspect_ratio`, animation props, `size_change_interval`, `on_size_change`, `on_animation_end`.

#### Methods (async API)

| Method | Signature | Behavior |
|---|---|---|
| `play` | `async play()` | Invokes `"play"` (`video.py:229-231`). |
| `pause` | `async pause()` | Invokes `"pause"` (`video.py:233-235`). |
| `play_or_pause` | `async play_or_pause()` | Toggles play/pause (`video.py:237-242`). |
| `stop` | `async stop()` | Invokes `"stop"` (`video.py:244-246`). Dart also stops and reopens current playlist with `play: false` (`flutter/.../video.dart:308-314`). |
| `next` | `async next()` | Jumps to next playlist media (`video.py:248-250`). |
| `previous` | `async previous()` | Jumps to previous playlist media (`video.py:252-254`). |
| `seek` | `async seek(position: ft.DurationValue)` | Seeks to position (`video.py:256-264`). Dart ignores null parsed duration (`video.dart:315-318`). |
| `jump_to` | `async jump_to(media_index: int)` | Jumps to playlist index; Python validates range `-len..len-1`, normalizes negative index for Dart (`video.py:266-279`). Dart calls `_player.jump(mediaIndex)` when parsed (`video.dart:325-328`). |
| `is_playing` | `async is_playing() -> bool` | Returns current playing state (`video.py:281-286`, Dart returns `_player.state.playing`). |
| `is_completed` | `async is_completed() -> bool` | Returns completion state (`video.py:288-294`, Dart returns `_player.state.completed`). |
| `get_duration` | `async get_duration() -> ft.Duration` | Returns current media duration (`video.py:296-301`, Dart returns `_player.state.duration`). |
| `get_current_position` | `async get_current_position() -> ft.Duration` | Returns current position (`video.py:303-308`, Dart returns `_player.state.position`). |
| `take_screenshot` | `async take_screenshot(format: Optional[str] = "image/png", include_libass_subtitles: bool = False) -> Optional[bytes]` | Captures screenshot. Supported formats: `"image/png"`, `"image/jpeg"`, `None` (raw BGRA pixel buffer on native backends). `include_libass_subtitles` applies on native backends requiring libass support, ignored on web backend. Returns bytes or `None` if backend cannot capture. Raises `ValueError` for unsupported format (`video.py:310-344`). Dart waits for `_openFuture`, returns `null` if not initialized, then calls `_player.screenshot(format:..., includeLibassSubtitles:...)` (`video.dart:337-345`). |

### 2.3 Types / enums / dataclasses (`flet_video.types`)

All config/value classes are `@ft.value` dataclasses except enums.

#### `PlaylistMode` (Enum)
- `NONE = "none"` — end playback once playlist end reached.
- `SINGLE = "single"` — indefinitely loop current file.
- `LOOP = "loop"` — loop playlist from beginning (`types.py:33-44`).

#### `VideoControlsMode` (Enum)
- `NORMAL = "normal"` — controls when not fullscreen.
- `FULLSCREEN = "fullscreen"` — controls when fullscreen.
- `DEFAULT = "default"` — fallback when no applicable mode-specific value (`types.py:47-56`).

#### `VideoMedia`
Represents a media resource (`types.py:59-71`).
- `resource: str` (required) — URI of media resource.
- `http_headers: Optional[dict[str, str]] = None` — HTTP headers for resource.
- `extras: Optional[dict[str, str]] = None` — additional metadata.

Dart parsing (`utils/video.dart:27-46`): returns default/null when value missing or `resource` missing; maps `extras`/`http_headers` to string maps; resolves resource via `backend.getAssetSource(resource).path` (so relative paths resolve against assets/page URI; same path works for URL/absolute filesystem/native/web semantics as per comment); constructs `media_kit.Media(resource, extras:, httpHeaders:)`.

#### `VideoConfiguration`
Additional playback configuration (`types.py:74-141`).
- `output_driver: Optional[str] = None` — sets mpv `--vo` on native backend. Default platform dependent: Windows/GNU Linux/macOS/iOS `"libmpv"`, Android `"gpu"`.
- `hardware_decoding_api: Optional[str] = None` — sets mpv `--hwdec`. Default platform dependent: Windows/GNU Linux/macOS/iOS `"auto"`, Android `"auto-safe"`.
- `enable_hardware_acceleration: bool = True` — enable HW acceleration; disabling may cause battery drain/heating/high CPU.
- `width: Optional[ft.Number] = None` — fixed output width.
- `height: Optional[ft.Number] = None` — fixed output height.
- `scale: ft.Number = 1.0` — output scale; specifying scale causes `width` & `height` to be ignored.
- `mpv_properties: Optional[dict[str, Union[str, int, float, bool]]] = None` — extra mpv/libmpv properties for native backends (Windows/macOS/Linux/iOS/Android). Keys are option/property names without leading `--`. Values converted to strings; bool becomes `"yes"/"no"`. Example given in docstring.

Dart parsing/use (`utils/video.dart:142-154`, `video.dart:141-159,226-229`): maps to `VideoControllerConfiguration(vo, hwdec, enableHardwareAcceleration default true, width, height, scale default 1.0)`. `mpv_properties` are applied after player creation by calling native player `setProperty` per entry (skips null values; bool -> yes/no; requires `NativePlayer` platform). Applied before `player.open(...)` in setup.

#### Video controls base/items

`VideoBarItem` base (`types.py:144-153`): `_type: str = ""` (internal discriminator).

Concrete bar items (all `@ft.value`, inherit `VideoBarItem`):
- `VideoPlayOrPauseButton` (`_type="playOrPauseButton"`): `icon_size: ft.Number|None=None`, `icon_color: ColorValue|None=None` (`types.py:156-174`).
- `VideoSkipNextButton` (`_type="skipNextButton"`): `icon: ft.Control|None=None`, `icon_size`, `icon_color` (`types.py:177-200`).
- `VideoSkipPreviousButton` (`_type="skipPreviousButton"`): `icon`, `icon_size`, `icon_color` (`types.py:203-227`).
- `VideoFullscreenButton` (`_type="fullscreenButton"`): `icon`, `icon_size`, `icon_color` (`types.py:230-253`).
- `VideoPositionIndicator` (`_type="positionIndicator"`): `text_style: ft.TextStyle|None=None` (`types.py:256-268`).
- `VideoSpacer` (`_type="spacer"`): `flex: int = 1` (`types.py:271-283`).
- `VideoVolumeButton` (`_type="volumeButton"`): `icon_size`, `icon_color`, `volume_mute_icon`, `volume_low_icon`, `volume_high_icon`, `slider_width`. Doc note: currently rendered only by `MaterialDesktopVideoControls` (`types.py:286-335`; Dart returns null for non-desktop material context `utils/video.dart:229-239`).

`VideoControls` base (`types.py:338-347`): `_type: str = ""`.

#### `MaterialVideoControls` (touch-oriented)
`_type="material"` (`types.py:350-632`). Fields/defaults:

- Behavior: `display_seek_bar=True`, `automatically_imply_skip_next_button=True`, `automatically_imply_skip_previous_button=True`, `volume_gesture=False`, `brightness_gesture=False`, `seek_gesture=False`, `gestures_enabled_while_controls_visible=True`, `seek_on_double_tap=False`, `seek_on_double_tap_enabled_while_controls_visible=True`, `seek_on_double_tap_layout_taps_ratios=[1,1,1]`, `seek_on_double_tap_layout_widget_ratios=[1,1,1]`, `seek_on_double_tap_backward_duration=10000` (DurationValue ms), `seek_on_double_tap_forward_duration=10000`, `visible_on_mount=False`, `speed_up_on_long_press=False`, `speed_up_factor=2.0`, `vertical_gesture_sensitivity=100`, `horizontal_gesture_sensitivity=1000`, `backdrop_color="#66000000"`.
- Generic: `padding=None`, `controls_hover_duration=3000` ms, `controls_transition_duration=300` ms, `initial_volume=0.5` (0.0-1.0), `initial_brightness=0.5` (0.0-1.0).
- Button bars: `primary_button_bar=None` (default shown in doc when `None`: `[VideoSpacer(flex=2), VideoSkipPreviousButton(), VideoSpacer(), VideoPlayOrPauseButton(icon_size=48.0), VideoSpacer(), VideoSkipNextButton(), VideoSpacer(flex=2)]`), `top_button_bar=None` (default empty), `top_button_bar_margin=Padding.symmetric(horizontal=16.0)`, `bottom_button_bar=None` (default `[VideoPositionIndicator(), VideoSpacer(), VideoFullscreenButton()]`), `bottom_button_bar_margin=Padding.only(left=16.0, right=8.0)`, `button_bar_height=56.0`, `button_bar_button_size=24.0`, `button_bar_button_color="#FFFFFFFF"`.
- Seek bar: `seek_bar_margin=0`, `seek_bar_height=2.4`, `seek_bar_container_height=36.0`, `seek_bar_color="#3DFFFFFF"`, `seek_bar_position_color="#FFFF0000"`, `seek_bar_buffer_color="#3DFFFFFF"`, `seek_bar_thumb_size=12.8`, `seek_bar_thumb_color="#FFFF0000"`, `seek_bar_alignment=Alignment.BOTTOM_CENTER`.
- Subtitle: `shift_subtitles_on_controls_visibility_change=False`.

#### `MaterialDesktopVideoControls` (desktop-oriented)
`_type="materialDesktop"` (`types.py:635-871`). Fields/defaults:

- Behavior: `display_seek_bar=True`, `automatically_imply_skip_next_button=True`, `automatically_imply_skip_previous_button=True`, `modify_volume_on_scroll=True`, `toggle_fullscreen_on_double_press=True`, `hide_mouse_on_controls_removal=False` (note: mouse must move on most platforms; macOS works without moving), `play_and_pause_on_tap=False`, `visible_on_mount=False`.
- Generic: `padding=None`, `controls_hover_duration=3000` ms, `controls_transition_duration=150` ms.
- Button bars: `primary_button_bar=None` (default empty), `top_button_bar=None` (default empty), `top_button_bar_margin=Padding.symmetric(horizontal=16.0)`, `bottom_button_bar=None` (default `[VideoSkipPreviousButton(), VideoPlayOrPauseButton(), VideoSkipNextButton(), VideoSpacer(), VideoPositionIndicator(), VideoFullscreenButton(), VideoVolumeButton()]`), `bottom_button_bar_margin=Padding.symmetric(horizontal=16.0)`, `button_bar_height=56.0`, `button_bar_button_size=28.0`, `button_bar_button_color="#FFFFFFFF"`.
- Seek bar: `seek_bar_transition_duration=300` ms, `seek_bar_thumb_transition_duration=150` ms, `seek_bar_margin=Padding.symmetric(horizontal=16.0)`, `seek_bar_height=3.2`, `seek_bar_hover_height=5.6`, `seek_bar_container_height=36.0`, `seek_bar_color="#3DFFFFFF"`, `seek_bar_hover_color="#3DFFFFFF"`, `seek_bar_position_color="#FFFF0000"`, `seek_bar_buffer_color="#3DFFFFFF"`, `seek_bar_thumb_size=12.0`, `seek_bar_thumb_color="#FFFF0000"`.
- Volume bar: `volume_bar_color="#3DFFFFFF"`, `volume_bar_active_color="#FFFFFFFF"`, `volume_bar_thumb_size=12.0`, `volume_bar_thumb_color="#FFFFFFFF"`, `volume_bar_transition_duration=150` ms.
- Subtitle: `shift_subtitles_on_controls_visibility_change=True`.

#### `AdaptiveVideoControls`
`_type="adaptive"` (`types.py:874-908`).
- `material: Optional[MaterialVideoControls] = None` — used when adaptive selects Material controls (Android/iOS).
- `material_desktop: Optional[MaterialDesktopVideoControls] = None` — used when adaptive selects Material desktop controls (macOS/Windows/Linux).
- Platform selection at runtime by `flet.Page.platform`; other platforms show no built-in controls (`types.py` doc; Dart `_adaptiveVideoControls` `utils/video.dart:13-25`).

#### `VideoSubtitleTrack`
Represents a subtitle track (`types.py:911-994`).
- `src: str` (required) — source. Supported: URL (`https://...`, `http://...`, `www...` by Dart URL regex), absolute local file path (not supported on web platform), or raw subtitle text string (full SRT/VTT contents).
- `title: Optional[str] = None`
- `language: Optional[str] = None`
- `channels_count: Optional[int] = None` (doc: number of audio channels detected in media)
- `channels: Optional[str] = None` (channel layout string)
- `sample_rate: Optional[int] = None` (Hz)
- `fps: Optional[ft.Number] = None`
- `bitrate: Optional[int] = None` (bits/sec)
- `rotate: Optional[int] = None` (degrees)
- `par: Optional[ft.Number] = None` (pixel aspect ratio)
- `audio_channels: Optional[int] = None` (explicit override)
- `album_art: Optional[bool] = None`
- `codec: Optional[str] = None`
- `decoder: Optional[str] = None`
- Class methods: `VideoSubtitleTrack.none()` returns `VideoSubtitleTrack(src="none")` (disables subtitle output); `VideoSubtitleTrack.auto()` returns `VideoSubtitleTrack(src="auto")` (select first subtitle track).

Dart parsing (`utils/video.dart:90-140`): `src=="none"` -> `SubtitleTrack.no()`; `src=="auto"` -> `SubtitleTrack.auto()`. URL detected by regex `^(http:\/\/|https:\/\/|www\.)`; URL path sets `uri=true,data=!uri`. Non-URL on non-web tries reading local file as string (`file_utils_io.dart` uses `File(path).existsSync()/readAsStringSync()`; web returns null via `file_utils_web.dart`); if file read succeeds uses file contents, else treats `src` as raw subtitle text; sets `data=!uri`. Passes metadata fields (`channelscount`, `samplerate`, `fps`, `bitrate`, `rotate`, `par`, `audiochannels`, `albumart`, `codec`, `decoder`).

#### `VideoSubtitleConfiguration`
Subtitle config (`types.py:997-1034`).
- `text_style: ft.TextStyle` default factory: `TextStyle(height=1.4, size=32.0, letter_spacing=0.0, word_spacing=0.0, color=ft.Colors.WHITE, weight=ft.FontWeight.NORMAL, bgcolor=ft.Colors.BLACK_54)`.
- `text_scale_factor: ft.Number = 1.0`.
- `text_align: ft.TextAlign = ft.TextAlign.CENTER`.
- `padding: ft.PaddingValue` default `Padding(left=16.0, top=0.0, right=16.0, bottom=24.0)`.
- `visible: bool = True`.

Dart parsing (`utils/video.dart:60-83`): maps to `SubtitleViewConfiguration` with equivalent defaults (text style default includes same visual values; `textScaler` linear from `text_scale_factor`; `textAlign` default center; `padding` default L16/T0/R16/B24; `visible` default true).

## 3. Dart runtime behavior / actual backend semantics (important for usage)

Source: `flutter/flet_video/lib/src/video.dart`, `flutter/flet_video/lib/src/utils/video.dart`.

- **Player creation (`_setup`)**: creates `Player(PlayerConfiguration(title, muted, pitch: pitch!=null, ready: on_load?))`; creates `VideoController(_player, configuration: parseControllerConfiguration(configuration))`; registers invoke-method listener. Registers stream listeners only when corresponding Python event handler exists: `error -> on_error(data=message)`, `completed -> on_complete(data=completed bool)`, `playlist -> on_track_change(data=playlist.index)`, `position -> on_position_change(data=position)`, `duration -> on_duration_change(data=duration)`. Applies mpv properties then opens playlist (`_player.open(Playlist(medias), play: autoplay)`) (`video.dart:161-230`).
- **Playlist updates**: on property change, diffs playlist deeply. If single appended media, calls `_player.add(media)`; if single removed index, calls `_player.remove(index)`; otherwise reopens full playlist preserving play state (`autoplay || _player.state.playing`) (`video.dart:109-139,427-430`).
- **Property re-application**: volume/pitch/playbackRate/shuffle/playlistMode/subtitleTrack are diffed against last-applied values; on new player setup they are reset to null so all are re-applied. Fullscreen is handled as control UI state (`_fullscreen` internal property) and synced via `VideoState.enterFullscreen/exitFullscreen` in post-frame callback (`video.dart:32-49,172-180,361-468`).
- **Methods dispatched from Python:** `play`, `pause`, `play_or_pause`, `stop` (stops then reopens playlist with play false), `seek` (Duration parsed), `next`, `previous`, `jump_to` (`media_index`), `is_playing`, `is_completed`, `get_duration`, `get_current_position`, `take_screenshot(format default "image/png" in Dart side when arg missing; passes `include_libass_subtitles==true`)`. Unknown method throws (`video.dart:296-349`).
- **Fullscreen events:** entering fullscreen updates control `_fullscreen/fullscreen` and triggers `enter_fullscreen`; exiting triggers `exit_fullscreen`; both call `defaultEnterNativeFullscreen/defaultExitNativeFullscreen` (`video.dart:256-272,398-399`).
- **Controls handling:** `controls` can be a control instance (custom), a dict by mode (`normal/fullscreen/default`) resolved by fullscreen state, or a typed built-in config (`adaptive/material/materialDesktop`); `null` means no controls. Custom Flet controls are wrapped in transparent Material for fullscreen route compatibility (`utils/video.dart:8-11,423-537`).
- **Theme wrapping:** `MaterialVideoControlsTheme`/`MaterialDesktopVideoControlsTheme` are applied for adaptive/material/materialDesktop values (including mode maps for normal/fullscreen) (`utils/video.dart:486-551`).
- **Subtitle track application:** waits for `_openFuture` before `setSubtitleTrack` (`video.dart:444-450`).
- **Screenshot caveat:** may return `null` if backend cannot capture; Dart also returns `null` if not initialized (`video.dart:337-345`, Python doc).
- **Resource resolution:** media `resource` is resolved via Flet backend asset source (`backend.getAssetSource(...).path`), not passed raw except through resolver (`utils/video.dart:41-45`).
- **Local subtitle path reading:** non-web may read local file path contents for subtitle `src`; web cannot read local paths and returns null from file helper (`utils/video.dart:104-120`, `file_utils_io.dart`, `file_utils_web.dart`).

## 4. Current app usage (FFmpeg repo)

Search scope: `/home/Nwokike/.zcode/workspace/default/FFmpeg/src`, `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests` (grep for `flet_video|VideoMedia|VideoControls|PlaylistMode|VideoConfiguration|VideoSubtitle`).

### 4.1 Runtime usage

| File:line | Usage |
|---|---|
| `src/screens/streams_screen.py:31-35` | Optional import `import flet_video as ftv`; `_HAS_VIDEO` flag. |
| `src/screens/streams_screen.py:65-68` | Commented domain note about live HLS seek-noise errors from media_kit/flet_video. |
| `src/screens/streams_screen.py:296` | `await player.stop()` on teardown. |
| `src/screens/streams_screen.py:324-337` | Constructs `ftv.Video(playlist=[ftv.VideoMedia(stage_url)], autoplay=True, wakelock=True, expand=True, fit=ft.BoxFit.CONTAIN, fill_color=ft.Colors.BLACK, filter_quality=ft.FilterQuality.MEDIUM, playlist_mode=ftv.PlaylistMode.NONE, on_load=..., on_error=..., on_enter_fullscreen=..., on_exit_fullscreen=...)`. |
| `src/screens/result_screen.py:44-48` | Optional import + `_HAS_VIDEO`. |
| `src/screens/result_screen.py:180-187` | A/B compare: `pause()`, `jump_to(idx)`, `seek(ft.Duration(seconds=0))`, `play()` (notes `PlaylistMode.NONE` no resync). |
| `src/screens/result_screen.py:205` | `await v.stop()` on cleanup. |
| `src/screens/result_screen.py:266-293` | Builds playlist `[ftv.VideoMedia(str(out_p))]` (+ optional original input as second item), optional `ftv.VideoSubtitleTrack(src=str(sidecar), title=..., language="en")` for extract_subtitles SRT/VTT sidecar; constructs `ftv.Video(...)` with `autoplay=False`, `title`, `filter_quality=ft.FilterQuality.MEDIUM`, `playlist_mode=ftv.PlaylistMode.NONE`, `subtitle_track`, `on_load`, `on_enter_fullscreen`, `on_exit_fullscreen`, `on_error`. |
| `src/screens/cut_screen.py:44-48` | Optional import + `_HAS_VIDEO`. |
| `src/screens/cut_screen.py:153` | `await v.seek(ft.Duration(milliseconds=...))` for scrub. |
| `src/screens/cut_screen.py:172` | `await v.stop()` cleanup. |
| `src/screens/cut_screen.py:185` | `await v.pause()` on drag/pause action. |
| `src/screens/cut_screen.py:198` | `await v.take_screenshot("image/jpeg")` frame verification. |
| `src/screens/cut_screen.py:225-235` | Constructs scrub preview `ftv.Video(playlist=[ftv.VideoMedia(media_path)], autoplay=False, title=..., controls=None, filter_quality=ft.FilterQuality.MEDIUM, playlist_mode=ftv.PlaylistMode.NONE, on_load=..., on_error=...)`. |

### 4.2 Test usage

| File:line | Usage |
|---|---|
| `tests/test_flet_type_contract.py:297` | Contract map includes `"ftv": "flet_video"`. |
| `tests/test_m8_phone_truth.py:163-179` | Asserts `flet_audio.Audio` has no `on_error` (and notes `ftv.Video` *does* have `on_error`). |
| `tests/test_m8_phone_truth.py:183-190` | Verifies `VideoMedia` dataclass field is `resource` (not `src`). |
| `tests/test_previews.py:119-130` | Builds `ftv.Video(playlist=[ftv.VideoMedia(src)], autoplay=False, title=..., playlist_mode=ftv.PlaylistMode.NONE)`; asserts playlist length/resource/mode. |
| `tests/test_previews.py:135-143` | Builds `ftv.Video` with subtitle track `ftv.VideoSubtitleTrack(src="C:/x/out.srt", title="out.srt", language="en")` and asserts track fields. |

### 4.3 Actually used API surface (current)

- Classes/types: `Video`, `VideoMedia`, `VideoSubtitleTrack`, `PlaylistMode`.
- `Video` constructor args used: `playlist`, `autoplay`, `title`, `filter_quality`, `playlist_mode`, `subtitle_track`, `on_load`, `on_error`, `on_enter_fullscreen`, `on_exit_fullscreen`, `controls` (`None`), `wakelock`, `expand`, `fit`, `fill_color`.
- `Video` methods used: `play`, `pause`, `stop`, `seek`, `jump_to`, `take_screenshot`.
- Enum values used: `PlaylistMode.NONE`.
- `VideoMedia` fields used: `resource` (positional).
- `VideoSubtitleTrack` fields used: `src`, `title`, `language`.

## 5. Gaps / opportunities (full utilization)

Compared against full 1.1.2 API above, the app uses a small but solid subset. Main gaps/opportunities:

### Playback / source model
- **No `VideoMedia.http_headers` / `extras`:** Streams screen passes only URL (`streams_screen.py:325`) and result/cut pass only local paths. For authenticated/remote streams, custom headers/cookies/user-agent metadata could be exposed; `extras` could carry per-media metadata.
- **No multi-source playlist UX beyond output/original A/B:** Result screen uses two-item playlist for compare (`result_screen.py:266-268`), but no next/previous controls/UI, no `on_track_change` handling, no `jump_to` UI except internal compare. Could expose playlist navigation (`next/previous/jump_to`) and show current track.
- **`playlist_mode` only `NONE`:** no `SINGLE`/`LOOP` option for preview/cut workflows. (Result screen has audio loop for audio-only path but video uses `PlaylistMode.NONE`.)
- **No `shuffle_playlist` usage** (likely low value, but available).

### Player controls / UX
- **No built-in/custom controls configuration:** only default adaptive controls (streams/result) or `controls=None` (cut scrubber). Unused: `MaterialVideoControls`, `MaterialDesktopVideoControls`, `AdaptiveVideoControls`, mode map (`VideoControlsMode.NORMAL/FULLSCREEN/DEFAULT`), all bar item classes (`VideoPlayOrPauseButton`, skip buttons, fullscreen button, position indicator, spacer, volume button), and rich theming knobs (seek/volume colors, gestures, double-tap seek, hover durations etc.).
- **No custom Flet overlay controls:** `controls` can accept a `ft.Control` for fully custom UI.
- **No fullscreen programmatic control:** `fullscreen` property not set by app (only reacts to enter/exit events in streams/result). Could add explicit fullscreen toggles/state sync.
- **No `alignment` tuning** (defaults center; may be useful in constrained layouts).

### State/events/telemetry
- **Unused events:** `on_complete`, `on_track_change`, `on_position_change`, `on_duration_change` (video). App tracks audio position via `flet_audio` but not video position/duration.
- **No state polling methods used:** `is_playing()`, `is_completed()`, `get_duration()`, `get_current_position()` unused. Could improve A/B/scrub state, progress UI, or recovery logic.
- **No `play_or_pause()` method use** (app calls play/pause separately).
- **Error handling is log-only:** `on_error` logs warning (`streams_screen.py:319-321`, `result_screen.py:292`, `cut_screen.py:234`); no user-facing recovery action/state except streams watchdog/fatal message path.

### Media configuration / robustness
- **No `VideoConfiguration` use:** defaults only. Unused knobs: `output_driver` (`--vo`), `hardware_decoding_api` (`--hwdec`), `enable_hardware_acceleration`, `width/height/scale`, `mpv_properties`. These are relevant for Android/Linux/desktop hardware decode issues, battery/thermal tradeoffs, low-latency/network tuning (`profile`, `untimed`, cache/demuxer options), and render scaling.
- **No `subtitle_configuration` use:** default subtitle styling only. Could expose visibility/scale/style/align/padding for accessibility.
- **Subtitle track support is narrow:** only local sidecar `.srt/.vtt` for extract_subtitles result (`result_screen.py:271-281`); no auto/none selection, no URL/raw-text subtitle sources, no language/title selection UI, no use of metadata fields.
- **No `volume`/`muted`/`playback_rate`/`pitch` controls** exposed (except streams hardcodes autoplay+wakelock; others rely on defaults/muted default false).
- **No `resume_upon_entering_foreground_mode` / `pause_upon_entering_background_mode` customization** (defaults used).

### Quality/fit/sizing
- **`filter_quality` hardcoded to `MEDIUM`:** matches Android blur caution in source docs; but no user/device-adaptive choice (`LOW/HIGH` etc.).
- **`fit` only set in streams (`CONTAIN`)**; others default. Could expose cover/fill/fitWidth/fitHeight choices where appropriate.
- **No explicit `width/height/aspect_ratio`/layout tuning beyond `expand` in streams.**

### Platform caveats to honor (from source/metadata)

- **Linux:** needs full desktop flavor + libmpv/GStreamer runtime libs (`METADATA`).
- **Android:** filter quality `HIGH` can blur (source doc); `VideoConfiguration` defaults differ (`output_driver="gpu"`, `hwdec="auto-safe"`). HW accel can be disabled but costs CPU/battery.
- **Web:** local subtitle file path not supported; screenshot/raw BGRA/libass subtitle inclusion behavior is backend-dependent (screenshot returns `None` when unsupported).
- **Subtitles:** `VideoSubtitleTrack` source may be URL/local path/raw text; local path reading is non-web only.
- **`take_screenshot` requires initialized/open player** (Dart waits for open future and returns null if not initialized); app already uses it after mount but should handle null/error (it does).
- **Volume invariant:** Python validates `0 <= volume <= 100` before update.
- **`stop()` reopens playlist paused** (Dart implementation detail) — useful for reset semantics.
- **Negative `jump_to` indices are supported in Python API** (normalized before Dart call).

### Test/contract drift notes

- Tests and code comments mention "verified flet_video 1.0.3" in a couple places (`tests/test_m8_phone_truth.py:183` comment context, `src/screens/result_screen.py:180`, `tests/test_previews.py` assumptions are simple), but installed/authoritative package is **1.1.2**. The API surface used still matches 1.1.2, but versioned comments should be refreshed when touching these areas.
- `tests/test_m8_phone_truth.py` only guards `VideoMedia.resource` field name and audio `on_error` absence; there is no contract test covering `Video` methods/events/config/controls types. Adding focused contract tests would reduce regression risk when expanding usage. 

## 6. Evidence summary (key source lines)

- Public exports: `flet_video/__init__.py:27-47`.
- Video class/props/events/methods/validation: `flet_video/video.py:23-345`.
- Types/enums/config/controls/subtitles: `flet_video/types.py:33-1034`.
- Flutter extension registration + MediaKit init: `flutter/flet_video/lib/src/extension.dart:8-20`.
- Dart runtime behavior (player setup, method dispatch, playlist diff, fullscreen, event wiring, subtitle apply, screenshot): `flutter/flet_video/lib/src/video.dart:21-473`.
- Dart parsing/mapping (media resolution, controls mode/theme, subtitle parsing, config parsing): `flutter/flet_video/lib/src/utils/video.dart:13-556`.
- Local subtitle file helpers: `flutter/flet_video/lib/src/utils/file_utils_io.dart:1-9`, `flutter/flet_video/lib/src/utils/file_utils_web.dart:1-5`.
- Package metadata/platform/backend/pubspec deps: `flet_video-1.1.2.dist-info/METADATA`, `flutter/flet_video/pubspec.yaml`.
- App usages: `src/screens/streams_screen.py:31-35,65-68,296,324-337`; `src/screens/result_screen.py:44-48,180-187,205,266-293`; `src/screens/cut_screen.py:44-48,153,172,185,198,225-235`; tests listed in section 4.2.
