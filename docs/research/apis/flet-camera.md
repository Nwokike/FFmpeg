# flet-camera (installed) — API map

## 1. Header

- **Package**: `flet-camera`
- **Installed version**: `1.1.2` (source: `.venv/lib/python3.14/site-packages/flet_camera-1.1.2.dist-info/METADATA` `Version: 1.1.2`)
- **Install path (site-packages)**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_camera/`
- **Dist-info**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_camera-1.1.2.dist-info/` (`METADATA`, `RECORD`, `WHEEL`, `top_level.txt`, `licenses/LICENSE`, `INSTALLER`, `REQUESTED`)
- **Upstream repo (per metadata)**: `https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-camera`
- **Upstream tag**: not embedded in dist-info; package version is `1.1.2` and repo path above is authoritative for source location (METADATA). Flet monorepo conventionally tags releases as `v<version>` (inferred, not present locally).
- **Docs URL (per metadata)**: `https://flet.dev/docs/controls/camera`
- **License**: Apache-2.0 (`METADATA` `License-Expression: Apache-2.0`; license text at `.../flet_camera-1.1.2.dist-info/licenses/LICENSE`)
- **Python requirement**: `>=3.10` (METADATA)
- **Runtime dependency**: `flet==1.1.2` (METADATA `Requires-Dist`)
- **Wheel/build**: pure Python wheel `py3-none-any` (`WHEEL`: `Root-Is-Purelib: true`, `Tag: py3-none-any`, generator `setuptools 84.2.1`).
- **Platform support (declared)**:
  - README/METADATA table: iOS ✅, Android ✅, Web ✅, Windows ❌, macOS ❌, Linux ❌.
  - Python runtime gate (`Camera.before_update`) raises `FletUnsupportedPlatformException("Camera is currently only supported on Android, iOS and Web platforms.")` unless `page.web` or platform is Android/iOS (`camera.py` lines 263-277).
- **Flutter plugin backing (bundled extension)**: Flutter package `flet_camera` (`flutter/flet_camera/pubspec.yaml`): depends on `camera: ^0.12.0`, `image: ^4.5.4`, and `flet` (local path in package source). Dart sources: `flutter/flet_camera/lib/flet_camera.dart`, `src/extension.dart`, `src/camera.dart`, `src/utils/camera.dart` (all present in `RECORD`).

### Files read (source of truth)
- Python: `flet_camera/__init__.py`, `flet_camera/camera.py`, `flet_camera/types.py`, `flet_camera/utils.py`
- Flutter/Dart: `flutter/flet_camera/lib/flet_camera.dart`, `flutter/flet_camera/lib/src/extension.dart`, `flutter/flet_camera/lib/src/camera.dart`, `flutter/flet_camera/lib/src/utils/camera.dart`, `flutter/flet_camera/pubspec.yaml`
- Dist metadata: `flet_camera-1.1.2.dist-info/METADATA`, `RECORD`, `WHEEL`, `top_level.txt`, `licenses/LICENSE`
- Runtime introspection: `inspect.signature` / annotations / dataclass fields / enum members via `.venv/bin/python` for installed package.

### Cross-check notes (online)
- Flet docs page `https://flet.dev/docs/controls/camera` confirms same API surface (properties/events/methods/params), platform support (Android/iOS/Web), permission requirements, and example usage patterns (initialize/get_available_cameras/start/stop recording/stream/take_picture/pause/resume/lock orientation). (Fetched 2026-12-15.)
- Flutter `camera` package 0.12.0 changelog confirms underlying plugin version lineage used by bundled Flutter package (`pubspec.yaml` uses `camera: ^0.12.0`; changelog shows 0.12.0 adds video stabilization). (Fetched 2026-12-15.)

## 2. Exhaustive API inventory (installed `flet_camera` 1.1.2)

### 2.1 Public exports (`flet_camera/__init__.py`)

`__all__` exports: `Camera`, `CameraDescription`, `CameraImageEvent`, `CameraLensDirection`, `CameraLensType`, `CameraPreviewSize`, `CameraStateEvent`, `ExposureMode`, `FlashMode`, `FocusMode`, `ImageFormatGroup`, `ResolutionPreset`, `detect_video_extension` (`__init__.py`).

No `__version__` attribute in package (runtime introspection).

### 2.2 `Camera` control (`flet_camera/camera.py`)

- **Class**: `@ft.control("Camera") class Camera(ft.LayoutControl)` (line 25-28).
- **Doc**: "A control that provides camera preview and capture capabilities."
- **Inherits**: `flet.LayoutControl` (thus inherits all LayoutControl/BaseControl fields/behavior: `expand`, `visible`, `width/height`, `opacity`, alignment/margins/transforms/animation hooks, `update()`, etc.; introspected constructor includes these inherited fields).

#### Constructor / dataclass fields (Python-visible)
Own fields (camera.py lines 31-44; introspected annotations/defaults):
- `preview_enabled: bool = True` — whether preview surface is shown.
- `content: Optional[ft.Control] = None` — optional child overlay on top of camera preview.
- `on_state_change: Optional[ft.EventHandler[CameraStateEvent]] = None` — fires when camera controller state changes.
- `on_stream_image: Optional[ft.EventHandler[CameraImageEvent]] = None` — fires when an image frame is available while streaming.

Inherited LayoutControl/BaseControl constructor args are present (introspection): `data`, `key`, `ref`, `expand`, `expand_loose`, `col`, `opacity`, `tooltip`, `badge`, `visible`, `disabled`, `rtl`, sizing/position (`width/height/min_*/max_*/left/top/right/bottom`), `align`, `margin`, `rotate`, `scale`, `offset`, `flip`, `transform`, `aspect_ratio`, animation props, `size_change_interval`, `on_size_change`, `on_animation_end`.

#### Methods (all async except `before_update`)
All method signatures below are from source + runtime introspection.

- `async get_available_cameras(self) -> list[CameraDescription]`
  - Invokes backend method `get_available_cameras` with no args.
  - Maps each result dict to `CameraDescription` via `from_dict(CameraDescription, c)`.
  - Returns `[]` if backend returns falsy (`cameras or []`).
  - Source: camera.py 46-55.

- `async initialize(self, description: CameraDescription, resolution_preset: ResolutionPreset, enable_audio: bool = True, fps: Optional[int] = None, video_bitrate: Optional[int] = None, audio_bitrate: Optional[int] = None, image_format_group: Optional[ImageFormatGroup] = None)`
  - Initializes camera controller for given description.
  - Sends payload keys: `description`, `resolution_preset`, `enable_audio`, `fps`, `video_bitrate`, `audio_bitrate`, `image_format_group`.
  - No return value.
  - Source: camera.py 57-91.

- `async get_exposure_offset_step_size(self) -> float` — smallest exposure-offset increment. (93-95)
- `async get_max_exposure_offset(self) -> float` — max exposure offset. (97-99)
- `async get_max_zoom_level(self) -> float` — max zoom level. (101-103)
- `async get_min_exposure_offset(self) -> float` — min exposure offset. (105-107)
- `async get_min_zoom_level(self) -> float` — min zoom level. (109-111)

- `async lock_capture_orientation(self, orientation: Optional[ft.DeviceOrientation] = None)`
  - Locks capture orientation to specific orientation, or current device orientation when `None`.
  - Payload: `{"orientation": orientation}`.
  - Source: 113-127.

- `async unlock_capture_orientation(self)` — unlocks capture orientation. (129-131)
- `async pause_preview(self)` — pauses preview. (133-135)
- `async resume_preview(self)` — resumes preview. (137-139)

- `async take_picture(self) -> bytes`
  - Captures still image and returns encoded bytes.
  - Source: 141-149.

- `async prepare_for_video_recording(self)` — prepares capture session for video recording. (151-153)
- `async start_video_recording(self)` — starts video capture. (155-157)
- `async pause_video_recording(self)` — pauses active video recording. (159-161)
- `async resume_video_recording(self)` — resumes paused video recording. (163-165)

- `async stop_video_recording(self) -> bytes`
  - Stops recording and returns encoded video file bytes.
  - Source: 167-175.

- `async supports_image_streaming(self) -> bool` — whether image streaming is supported on current platform. (177-179)
- `async start_image_stream(self)` — begins streaming camera image frames. (181-183)
- `async stop_image_stream(self)` — stops streaming camera image frames. (185-187)

- `async set_description(self, description: CameraDescription)`
  - Switches to another camera description.
  - Payload: `{"description": description}`.
  - Source: 189-197.

- `async set_exposure_mode(self, mode: ExposureMode)` — payload `{"mode": mode}`. (199-206)
- `async set_exposure_offset(self, offset: float) -> float` — sets EV offset, returns offset value that was set. Payload `{"offset": offset}`. (208-218)
- `async set_exposure_point(self, point: Optional[ft.OffsetValue])` — normalized offset (0..1) or `None` to reset. Payload `{"point": point}`. (220-228)
- `async set_flash_mode(self, mode: FlashMode)` — payload `{"mode": mode}`. (230-237)
- `async set_focus_mode(self, mode: FocusMode)` — payload `{"mode": mode}`. (239-246)
- `async set_focus_point(self, point: Optional[ft.OffsetValue])` — normalized offset (0..1) or `None` to reset. Payload `{"point": point}`. (248-256)
- `async set_zoom_level(self, zoom: float)` — payload `{"zoom": zoom}`. (258-265 in source text actually 258 onward; method named `set_zoom_level`).

- `before_update(self)` (sync)
  - Calls `super().before_update()`.
  - Enforces platform support: allowed only when `self.page.web` is truthy OR `self.page.platform` is `ft.PagePlatform.ANDROID` or `ft.PagePlatform.IOS`; otherwise raises `ft.FletUnsupportedPlatformException("Camera is currently only supported on Android, iOS and Web platforms.")`.
  - Source: 267-281.

#### Behavioral/contract notes from Python side
- This is a Flet control wrapper: behavior is implemented by Flutter extension via `_invoke_method(...)` / control event wiring; Python class defines schema and invocation contract.
- `initialize` requires a `CameraDescription` and `ResolutionPreset`; optional recording/format tuning params map directly to Flutter `CameraController` constructor args (see Dart).
- `take_picture` / `stop_video_recording` return raw bytes (Python type `bytes`).
- `set_exposure_point` / `set_focus_point` accept `ft.OffsetValue | None` (normalized coordinates on Flutter side).
- `lock_capture_orientation` accepts optional `ft.DeviceOrientation`.

### 2.3 Types (`flet_camera/types.py`)

#### Enums

- `ResolutionPreset(Enum)` — capture resolution preset.
  - `LOW = "low"`
  - `MEDIUM = "medium"`
  - `HIGH = "high"`
  - `VERY_HIGH = "veryHigh"` (note camelCase value)
  - `ULTRA_HIGH = "ultraHigh"`
  - `MAX = "max"`

- `ImageFormatGroup(Enum)` — image output format.
  - `BGRA8888 = "bgra8888"`
  - `JPEG = "jpeg"`
  - `NV21 = "nv21"` (YUV format, Android)
  - `YUV420 = "yuv420"`
  - `UNKNOWN = "unknown"`

- `FlashMode(Enum)` — flash modes.
  - `OFF = "off"`
  - `AUTO = "auto"`
  - `ALWAYS = "always"`
  - `TORCH = "torch"` (continuous flashlight)

- `ExposureMode(Enum)`
  - `AUTO = "auto"`
  - `LOCKED = "locked"`

- `FocusMode(Enum)`
  - `AUTO = "auto"`
  - `LOCKED = "locked"`

- `CameraLensDirection(Enum)`
  - `FRONT = "front"`
  - `BACK = "back"`
  - `EXTERNAL = "external"`

- `CameraLensType(Enum)`
  - `WIDE = "wide"`
  - `TELEPHOTO = "telephoto"`
  - `ULTRA_WIDE = "ultraWide"`
  - `UNKNOWN = "unknown"`

#### Value objects (`@ft.value` dataclasses)

- `CameraPreviewSize`
  - `width: ft.Number` — preview width in logical pixels.
  - `height: ft.Number` — preview height in logical pixels.

- `CameraDescription`
  - `name: str` — human-readable camera device identifier.
  - `lens_direction: CameraLensDirection` — physical lens direction.
  - `sensor_orientation: int` — clockwise angle (0,90,180,270) needed to display upright output.
  - `lens_type: CameraLensType = CameraLensType.UNKNOWN` — lens hardware type.

#### Event dataclasses

- `CameraStateEvent(ft.Event["Camera"])` — snapshot of camera controller state.
  - Required fields: `is_initialized: bool`, `is_recording_video: bool`, `is_recording_paused: bool`, `is_taking_picture: bool`, `is_streaming_images: bool`, `is_preview_paused: bool`, `is_capture_orientation_locked: bool`.
  - Optional fields/default `None`: `device_orientation: Optional[ft.DeviceOrientation]`, `locked_capture_orientation`, `recording_orientation`, `preview_pause_orientation`, `flash_mode: Optional[FlashMode]`, `exposure_mode: Optional[ExposureMode]`, `focus_mode: Optional[FocusMode]`, `exposure_point_supported: Optional[bool]`, `focus_point_supported: Optional[bool]`, `preview_size: Optional[CameraPreviewSize]`, `aspect_ratio: Optional[ft.Number]`, `error_description: Optional[str]`, `has_error: Optional[bool]`, `description: Optional[CameraDescription]`.
  - Inherits event base fields (`name`, `control`, `data` per runtime dataclass fields).

- `CameraImageEvent(ft.Event["Camera"])` — image data produced by camera stream.
  - Required: `width: int`, `height: int`, `format: Optional[ImageFormatGroup]`, `encoded_format: str`, `bytes: bytes`.
  - Optional/default `None`: `lens_aperture: Optional[ft.Number]`, `sensor_exposure_time: Optional[int]` (nanoseconds), `sensor_sensitivity: Optional[ft.Number]` (ISO).
  - Inherits event base fields (`name`, `control`, `data`).

### 2.4 Utility (`flet_camera/utils.py`)

- `detect_video_extension(data: bytes) -> str`
  - Returns likely video file extension from encoded bytes.
  - Logic:
    - Matroska/WebM EBML header `\x1a\x45\xdf\xa3` => `"webm"`.
    - ISO BMFF box where bytes[4:8] == `ftyp`: brand `qt  ` => `"mov"`, else => `"mp4"`.
    - Fallback => `"bin"`.
  - Source: utils.py 10-28.

## 3. Flutter-side backing behavior (important implementation details)

Source: `flutter/flet_camera/lib/src/camera.dart`, `src/utils/camera.dart`, `src/extension.dart`.

### 3.1 Extension registration
- `Extension.createWidget` returns `CameraControl` for control type `"Camera"`, else `null` (`extension.dart`).

### 3.2 CameraControl lifecycle / event wiring (`camera.dart`)
- State holds `_controller: CameraController?`, `_previewEnabled`, `_processingImage`.
- `initState`: reads `preview_enabled` (default true), registers invoke method listener `_invokeMethod`.
- `didUpdateWidget`: updates `_previewEnabled` when prop changes.
- `dispose`: removes invoke listener, clears processing flag, detaches/disposes controller.
- `_attachController`: detaches previous, stores controller, adds listener `_onControllerValueChanged`.
- `_detachController`: removes listener and disposes controller; nulls ref.
- `_onControllerValueChanged`: if control has `on_state_change` event handler, triggers `state_change` with `cameraValueToMap(controller.value)`; then `setState()`.
- `_requireController()`: throws `Exception("Camera is not initialized. Call initialize() first.")` if no controller.

### 3.3 Initialization and argument parsing
- `initialize` args parsed from dynamic map:
  - `description` via `parseCameraDescription` (required; throws if missing).
  - `resolution_preset` parsed with default `ResolutionPreset.max`.
  - `enable_audio` default `true`.
  - `fps`, `video_bitrate`, `audio_bitrate` parsed as ints (nullable).
  - `image_format_group` parsed with default `ImageFormatGroup.unknown`.
- Creates `CameraController(description, resolutionPreset, enableAudio, fps, videoBitrate, audioBitrate, imageFormatGroup)`, attaches it, awaits `controller.initialize()`, returns `cameraValueToMap(controller.value)`.
- Note: Python API does not return init state; Dart handler returns it (internal bridge detail).

### 3.4 Method dispatch mapping (Dart `_invokeMethod`)
- `get_available_cameras` -> `availableCameras()` mapped by `cameraDescriptionToMap`.
- `initialize` -> `_initializeController`.
- Exposure/zoom getters -> `getExposureOffsetStepSize/Max/Min`, `getMaxZoomLevel/getMinZoomLevel`.
- `lock_capture_orientation` -> `lockCaptureOrientation(parseDeviceOrientation(args["orientation"]))` (None allowed).
- `unlock_capture_orientation` -> `unlockCaptureOrientation()`.
- `pause_preview` / `resume_preview` -> controller pause/resumePreview.
- `take_picture` -> `takePicture().readAsBytes()` returns bytes.
- `prepare_for_video_recording` -> `prepareForVideoRecording()`.
- `start_video_recording`/`pause_video_recording`/`resume_video_recording` -> corresponding controller calls.
- `stop_video_recording` -> `stopVideoRecording().readAsBytes()` returns bytes.
- `supports_image_streaming` -> `controller.supportsImageStreaming()`.
- `start_image_stream` -> registers stream callback that drops frames while previous frame is processing (`_processingImage` guard) and only emits when `stream_image` event handler exists.
- `stop_image_stream` -> `stopImageStream()` and clears processing flag.
- `set_description` -> `setDescription(parsed description)` only if parsed non-null.
- `set_exposure_mode` / `set_flash_mode` / `set_focus_mode` -> parse enum and apply if non-null.
- `set_exposure_offset` -> parse double; returns controller result.
- `set_exposure_point` / `set_focus_point` -> parse offset (nullable allowed) and pass through.
- `set_zoom_level` -> parse double and apply.
- Unknown method throws `Exception("Unknown Camera method: $name")`.

### 3.5 Image streaming behavior
- Stream callback ignores frame if no `stream_image` handler or if already processing (`_processingImage` backpressure).
- For JPEG source frames (`image.format.group == ImageFormatGroup.jpeg`): encodes on current path via `encodeCameraImage` (returns plane bytes directly for JPEG case).
- For non-JPEG formats (`bgra8888`, `nv21`, `yuv420`): builds payload with raw plane bytes and encodes in background isolate (`Isolate.run(...)`) to JPEG via `image` package (`encodeJpg`).
- Emits event `stream_image` with map: `width`, `height`, `format` (source group name), `encoded_format: "jpeg"`, lens/sensor metadata, and encoded `bytes`.
- If encoded bytes empty, no event is triggered.
- `supports_image_streaming()` delegates to Flutter camera controller capability.

### 3.6 State map (`cameraValueToMap`)
Exposed keys (nulls removed): `is_initialized`, `is_recording_video`, `is_recording_paused`, `is_taking_picture`, `is_streaming_images`, `is_preview_paused`, `is_capture_orientation_locked`, `locked_capture_orientation`, `recording_orientation`, `device_orientation`, `flash_mode`, `exposure_mode`, `focus_mode`, `exposure_point_supported`, `focus_point_supported`, `preview_pause_orientation`, `preview_size` (`{width,height}`), `aspect_ratio` (only when `previewSize != null`), `error_description`, `has_error`, `description` (mapped camera description).

### 3.7 Format/encoding helpers (`utils/camera.dart`)
- `parseCameraDescription` accepts `CameraDescription` or map with `name`, `lens_direction`, `sensor_orientation`, `lens_type`; defaults lens direction to back and lens type unknown when parsing.
- `parseResolutionPreset` defaults to provided default and force-unwraps enum parse result (`!`) — caller passes default.
- Enum parsing uses Flet `parseEnum` for all enum types.
- `cameraDescriptionToMap` serializes `name`, `lens_direction.name`, `sensor_orientation`, `lens_type.name`.
- Image encoding supports BGRA8888, NV21, YUV420 -> JPEG; JPEG passthrough; unknown/empty -> empty bytes.
- YUV/NV21 conversion uses manual YUV-to-RGB conversion and `img.encodeJpg`.

### 3.8 Preview rendering
- Build returns `LayoutControl(control: widget.control, child: preview)`.
- Preview is `SizedBox.shrink()` unless `_previewEnabled` is true AND controller exists AND `controller.value.isInitialized`; then uses `CameraPreview(controller, child: contentWidget)`.
- `content` is built via `widget.control.buildWidget("content")` and passed as overlay child to `CameraPreview`.

### 3.9 Platform/permission behavior (cross-source)
- Python gate allows only Android/iOS/Web (or `page.web`).
- Flet docs state: camera/microphone runtime permissions required on mobile; use `flet-permission-handler` / permission bundles; iOS needs `NSCameraUsageDescription` and `NSMicrophoneUsageDescription` (when audio recording enabled); Android needs `CAMERA` and optionally `RECORD_AUDIO`.
- Flutter `camera` plugin 0.12.x underlies behavior; actual hardware/OS support, codec/container details, and feature support (zoom/focus/exposure points/streaming) are device/platform dependent. `supports_image_streaming()` exposes runtime capability.

## 4. Current app usage (FFmpeg codebase)

Search scope: `src/`, `tests/` for `flet_camera|Camera(|get_available_cameras|take_picture|start_video_recording|CameraDescription|ResolutionPreset|FlashMode|...`.

### 4.1 Direct runtime usage

- `src/screens/capture_screen.py`
  - Line 50: optional import `import flet_camera as ftc` behind try/except (`_HAS_CAMERA` flag).
  - Line 406: creates control `camera_ref.current = ftc.Camera(on_state_change=_on_camera_state)`.
  - Line 441: enumerates devices `cameras = await cam.get_available_cameras()`.
  - Lines 454-476: selects camera by `lens_direction` comparing to `ftc.CameraLensDirection.FRONT/BACK`.
  - Lines 475-479: chooses resolution preset by app quality (`HIGH/MEDIUM/LOW`) mapping to `ftc.ResolutionPreset.HIGH/MEDIUM/LOW`.
  - Line 486: initializes camera `await cam.initialize(target, preset, enable_audio=enable_audio, **init_kwargs)` where video mode adds `fps`, `video_bitrate`, `audio_bitrate`.
  - Lines 490-495: probes zoom range via `get_min_zoom_level()` / `get_max_zoom_level()`.
  - Line 498: locks capture orientation for video when configured `await cam.lock_capture_orientation()`.
  - Lines 528, 700, 826, 1088: pauses/resumes preview (`pause_preview`, `resume_preview` helper).
  - Line 652: toggles torch via `set_flash_mode(ftc.FlashMode.TORCH/OFF)`.
  - Line 662-679: lens flip uses `get_available_cameras()` + `set_description(target)` hot-switch, with fallback to full reconfigure.
  - Line 691: applies zoom with `set_zoom_level(clamped)`.
  - Line 720: captures photo `await cam.take_picture()` and writes bytes.
  - Line 747: detects video extension via `ftc.detect_video_extension(data)` (fallback to mp4).
  - Lines 762-763: unlocks capture orientation after video finalize.
  - Lines 784-786: video start path uses `prepare_for_video_recording()` + `start_video_recording()`.
  - Lines 801-814: pause/resume video uses `resume_video_recording()` / `pause_video_recording()` and manages app timer state.
  - Line 745-752: stops video with `stop_video_recording()` returning bytes.

### 4.2 Tests referencing flet_camera

- `tests/test_capture_helpers.py`
  - Lines 91-105: asserts presence of Camera methods (`set_flash_mode`, `set_description`, `set_zoom_level`, `get_min_zoom_level`, `get_max_zoom_level`, `lock_capture_orientation`, `unlock_capture_orientation`, `resume_preview`) and enum values `FlashMode.TORCH/OFF`.
- `tests/test_m8_phone_truth.py`
  - Lines 195-199: asserts `flet_camera.Camera` subclasses `flet.LayoutControl` and `Camera.initialize` signature includes `description` and `resolution_preset`.
- `tests/test_flet_type_contract.py`
  - Line 295: type-contract mapping includes `"ftc": "flet_camera"`.

### 4.3 API usage map (used vs unused)

**Used in app/runtime code (`src/`)**
- Control/event: `Camera(...)`, `on_state_change` callback (state inspected for `is_initialized`; handler passed).
- Methods: `get_available_cameras()`, `initialize(...)` (with `enable_audio`, `fps`, `video_bitrate`, `audio_bitrate`), `get_min_zoom_level()`, `get_max_zoom_level()`, `set_zoom_level()`, `set_flash_mode()`, `set_description()`, `pause_preview()`, `resume_preview()`, `take_picture()`, `prepare_for_video_recording()`, `start_video_recording()`, `pause_video_recording()`, `resume_video_recording()`, `stop_video_recording()`, `lock_capture_orientation()`, `unlock_capture_orientation()`.
- Types/enums: `CameraLensDirection.FRONT/BACK`, `ResolutionPreset.HIGH/MEDIUM/LOW`, `FlashMode.TORCH/OFF`.
- Utility: `detect_video_extension()`.

**Not used in app/runtime code (available in 1.1.2 API)**
- Control props/events: `preview_enabled` (left default), `content` overlay, `on_stream_image`.
- Methods: `get_exposure_offset_step_size()`, `get_max_exposure_offset()`, `get_min_exposure_offset()`, `set_exposure_mode()`, `set_exposure_offset()`, `set_exposure_point()`, `set_focus_mode()`, `set_focus_point()`, `supports_image_streaming()`, `start_image_stream()`, `stop_image_stream()`.
- Types/enums not referenced by app code: `CameraDescription` type annotation/constructor usage (only returned objects consumed), `CameraPreviewSize`, `CameraStateEvent` type, `CameraImageEvent`, `CameraLensType` (and `EXTERNAL/TELEPHOTO/ULTRA_WIDE/UNKNOWN` distinctions), `ExposureMode`, `FocusMode`, `ImageFormatGroup` (no explicit selection), `ResolutionPreset.VERY_HIGH/ULTRA_HIGH/MAX/LOW` only partially used (LOW used indirectly in map), `CameraLensDirection.EXTERNAL`.
- State event fields not consumed (app only reads `is_initialized`): recording/preview/stream flags, orientation fields, flash/exposure/focus mode, point support flags, preview_size/aspect_ratio, error fields, description.

## 5. Gaps / opportunities (for full utilization in capture flow)

Evidence base: unused APIs above + app capture implementation in `src/screens/capture_screen.py`.

1. **Camera selection richness (partially used)**
   - Used: front/back selection by `lens_direction`, hot-switch via `set_description()`.
   - Gaps: no UI/logic for `CameraLensDirection.EXTERNAL`; no use of `CameraDescription.lens_type` (wide/telephoto/ultra-wide/unknown) or `name`/`sensor_orientation` for labeling/selection; no explicit camera list surfaced to user.
   - Opportunity: expose camera picker (all `get_available_cameras()` results) with labels including lens type/direction; prefer specific lens types when available.

2. **Resolution preset / image format control (partial)**
   - Used: quality maps to HIGH/MEDIUM/LOW only.
   - Gaps: no `VERY_HIGH/ULTRA_HIGH/MAX` option; no `image_format_group` passed to `initialize()` (Dart defaults to unknown when omitted in app call path / plugin defaulting applies).
   - Opportunity: add user-selectable preset including MAX/ULTRA_HIGH/VERY_HIGH with fallback probing; select `ImageFormatGroup.JPEG`/platform-appropriate format when needed (docs example uses JPEG for streaming).

3. **Flash/focus/exposure controls (minimal)**
   - Used: torch toggle only (`FlashMode.TORCH/OFF`).
   - Gaps: no `AUTO/ALWAYS` flash modes; no focus mode/point (`set_focus_mode`, `set_focus_point`), no exposure mode/offset/point (`set_exposure_mode`, `set_exposure_offset`, min/max/step queries), no exposure/focus support checks from state.
   - Opportunity: add tap-to-focus/metering using `set_focus_point`/`set_exposure_point` (normalized 0..1 offset) with reset (`None`); expose AE/AF lock (`ExposureMode.LOCKED`, `FocusMode.LOCKED`); add EV compensation slider bounded by `get_min_exposure_offset`/`get_max_exposure_offset` and step size.

4. **Zoom UX (basic)**
   - Used: min/max queried and `set_zoom_level` applied.
   - Gaps: no continuous gesture UX surfaced by this module beyond value setter; no display of current zoom limits/capability in UI metadata.
   - Opportunity: clamp always to probed range (already done) and expose preset zoom buttons per lens/camera.

5. **Preview/overlay/aspect handling (partial)**
   - Used: listens to `on_state_change` and reads `preview_size` for aspect ratio.
   - Gaps: `preview_enabled` never toggled; `content` overlay unused; no use of `aspect_ratio`, orientation fields, `is_preview_paused` state.
   - Opportunity: use `content` for grid/focus ring/recording indicator overlay; use state-driven preview/orientation indicators; pause/resume preview based on lifecycle with state confirmation.

6. **Video recording robustness/features (partial)**
   - Used: prepare/start/pause/resume/stop, orientation lock/unlock, extension detection.
   - Gaps: no handling/inspection of `is_recording_video`, `is_recording_paused`, `recording_orientation`, `has_error/error_description` from state events; no pre-checks around stream/support capabilities; no post-stop metadata beyond bytes.
   - Opportunity: drive UI from `CameraStateEvent` flags; surface controller errors (`has_error`, `error_description`); gate actions by state flags (`is_taking_picture`, `is_recording_video`).

7. **Image streaming / frame analysis (unused)**
   - Gaps: no `supports_image_streaming()` check, no `start_image_stream()`/`stop_image_stream()`, no `on_stream_image` handler.
   - Opportunity: optional live analysis (histogram/QR/barcode/leveling) using streamed JPEG bytes + frame metadata (`width/height/lens_aperture/sensor_exposure_time/sensor_sensitivity`); keep backpressure in mind (Flutter side drops frames while processing).

8. **Photo metadata/orientation/error handling (partial)**
   - Used: takes photo bytes and saves.
   - Gaps: no use of state error fields; no orientation metadata usage (`device_orientation`, `locked_capture_orientation`); no capture-state guarding from `is_taking_picture`.
   - Opportunity: guard shutter via state (`is_taking_picture`), handle `has_error` events, persist orientation metadata alongside capture when relevant.

9. **Platform-specific constraints to respect**
   - Python wrapper hard-blocks non-Android/iOS/Web platforms before update (`camera.py` before_update).
   - Feature availability varies by platform/device (focus/exposure points, image streaming, lens types, max zoom). Runtime probing methods/state (`supports_image_streaming`, exposure/focus point supported, min/max zoom/exposure) should gate UI.
   - iOS audio recording requires microphone permission/usage string when `enable_audio=True` (docs/metadata); Android requires CAMERA and RECORD_AUDIO as needed.

## 6. Notable observed mismatches / risks

- **Docs/platform messaging nuance**: README/METADATA and Flet docs list Android/iOS/Web supported; runtime code enforces same set but via exception in `before_update`. Desktop platforms are explicitly unsupported by this wrapper.
- **`initialize` return value**: Python signature returns `None` but Dart invoke handler returns `cameraValueToMap(controller.value)`; Python caller currently ignores return (and cannot access it). Not a bug, but a contract asymmetry.
- **Video bytes/extension**: `stop_video_recording()` returns bytes; app uses `detect_video_extension()` (webm/mov/mp4/bin fallback) then persists. Container varies by platform/backend (`bin` fallback possible).
- **Image stream encoding cost**: Dart converts non-JPEG frames to JPEG (including per-frame isolate path for non-JPEG) before emitting bytes; high-frequency handlers should be careful.
- **Error visibility**: `CameraStateEvent` carries `has_error/error_description`, but app only checks `is_initialized`; errors may be missed unless surfaced.

## 7. Evidence commands used

- `inspect.signature`/member introspection via `.venv/bin/python` for `flet_camera` classes/functions.
- Source reads: all `.py` files in package + all bundled `flutter/flet_camera` Dart sources + `pubspec.yaml` + dist-info metadata/record/wheel/top_level/license.
- App usage scan: `rg -n "flet_camera|Camera(|get_available_cameras|take_picture|start_video_recording|CameraDescription|ResolutionPreset|FlashMode" src tests` and targeted line reads in `src/screens/capture_screen.py` and tests.
- Online cross-check: Flet camera docs page and Flutter camera 0.12.0 changelog (DDGS search + extract).