# `flet-permission-handler` 1.1.2 — API mapping (installed source of truth)

## Header

- **Package**: `flet-permission-handler` `1.1.2` (`flet_permission_handler-1.1.2.dist-info/METADATA`).
- **Summary**: "Manage runtime permissions in Flet apps." (METADATA).
- **License**: Apache-2.0 (`METADATA` `License-Expression: Apache-2.0`; bundled license text at `.venv/lib/python3.14/site-packages/flet_permission_handler-1.1.2.dist-info/licenses/LICENSE`, Apache License 2.0).
- **Requires**: `flet==1.1.2` (METADATA `Requires-Dist`); Python `>=3.10`.
- **Upstream project URLs** (METADATA):
  - Homepage: https://flet.dev
  - Docs: https://flet.dev/docs/services/permissionhandler
  - Repo: https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-permission-handler
  - Issues: https://github.com/flet-dev/flet/issues
- **Install path (source read)**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_permission_handler/`
- **Dist-info read**: `.../flet_permission_handler-1.1.2.dist-info/{METADATA,RECORD,WHEEL,top_level.txt,licenses/LICENSE}`
- **Bundled Flutter extension read**: `.../.venv/lib/python3.14/site-packages/flutter/flet_permission_handler/{pubspec.yaml,lib/flet_permission_handler.dart,lib/src/extension.dart,lib/src/permission_handler.dart,lib/src/utils/permission_handler.dart}`
- **Flutter plugin backing**: `permission_handler: 12.0.1` (`flutter/flet_permission_handler/pubspec.yaml`). Dart imports `package:permission_handler/permission_handler.dart` and uses `openAppSettings()` top-level function (`lib/src/permission_handler.dart`).

### Files read (every package source file)

| Path | Notes |
|---|---|
| `flet_permission_handler/__init__.py` | Re-exports `PermissionHandler`, `Permission`, `PermissionStatus`. |
| `flet_permission_handler/permission_handler.py` | `PermissionHandler(ft.Service)` control/service API. |
| `flet_permission_handler/types.py` | `PermissionStatus` and `Permission` enums (39 permissions). |
| `flet_permission_handler-1.1.2.dist-info/METADATA` | version/deps/URLs/license. |
| `flet_permission_handler-1.1.2.dist-info/RECORD` | confirms shipped files (no more Python sources than the 3 above; Flutter extension included). |
| `flet_permission_handler-1.1.2.dist-info/WHEEL` | `py3-none-any`. |
| `flet_permission_handler-1.1.2.dist-info/top_level.txt` | (present). |
| `flet_permission_handler-1.1.2.dist-info/licenses/LICENSE` | Apache-2.0 text. |
| `flutter/flet_permission_handler/pubspec.yaml` | Flutter extension metadata; depends on `permission_handler 12.0.1`, `flet` path dep. |
| `flutter/flet_permission_handler/lib/flet_permission_handler.dart` | exports `Extension`. |
| `flutter/flet_permission_handler/lib/src/extension.dart` | registers `PermissionHandler` service factory. |
| `flutter/flet_permission_handler/lib/src/permission_handler.dart` | method dispatch (`get_status`, `request`, `open_app_settings`). |
| `flutter/flet_permission_handler/lib/src/utils/permission_handler.dart` | `parsePermission` string->`Permission` mapping. |

### Platform support (cross-checked)

- **Flet wrapper metadata/docs**: supported on Windows, iOS, Android, Web; not supported on macOS/Linux (METADATA table; https://flet.dev/docs/services/permissionhandler/ "Platform Support" + "Currently only supported on Android, iOS, Windows, and Web platforms").
- **Runtime guard (authoritative behavior)**: `PermissionHandler.before_update()` raises `ft.FletUnsupportedPlatformException("PermissionHandler is currently only supported on Android, iOS, Windows, and Web platforms.")` unless `self.page.web` is true OR `self.page.platform` is one of `ANDROID`, `ANDROID_TV`, `IOS`, `WINDOWS` (`permission_handler.py:21-38`). Therefore **macOS and Linux desktop are rejected by the wrapper** (and Android TV is accepted by code even though not listed in README table).
- **Underlying Flutter plugin (`permission_handler` 12.0.1)** is cross-platform, but the Flet wrapper's explicit guard is the effective constraint in this app.

## 2. Exhaustive API inventory

### 2.1 `PermissionHandler` (service/control)

- **Python class**: `@ft.control("PermissionHandler") class PermissionHandler(ft.Service)` (`permission_handler.py:9-10`).
- **Export**: `flet_permission_handler.__init__` exports `PermissionHandler` (`__init__.py:1-8`).
- **Constructor**: inherits `ft.Service`/control dataclass constructor. Runtime-inspected signature: `(self, *, data=None, key: KeyValue|None=None, ref: dataclasses.InitVar[Ref[BaseControl]|None]=None) -> None`. No package-specific constructor args; permission operations are method calls.
- **Docstring / platform note**: "Manages permissions for the application. ... Currently only supported on Android, iOS, Windows, and Web platforms." Raises `FletUnsupportedPlatformException` if unsupported (`permission_handler.py:11-19`).

#### `before_update(self)`

- Calls `super().before_update()` then enforces platform guard (`permission_handler.py:21-38`).
- No args/return beyond normal control lifecycle. This means the control must be usable only on supported page platforms; constructing/registering on unsupported desktop can fail at update time.

#### `async get_status(self, permission: Permission) -> Optional[PermissionStatus]`

- Source: `permission_handler.py:40-54`.
- Invokes Flutter method `"get_status"` with `{"permission": permission}` (`_invoke_method`), then converts non-`None` result via `PermissionStatus(status)`; returns `None` if result is `None`.
- **Args**: `permission` (`Permission`) — required, single permission only.
- **Return**: `PermissionStatus | None` (`Optional[PermissionStatus]`). `None` when status unknown/unmapped on the Dart side (Dart returns `null` when permission parse fails).
- **No default**.

#### `async request(self, permission: Permission) -> Optional[PermissionStatus]`

- Source: `permission_handler.py:56-72`.
- Invokes `"request"` with `{"permission": permission}`, converts to `PermissionStatus` or `None`.
- **Args**: `permission` (`Permission`) — required, single permission only.
- **Return**: `PermissionStatus | None` — "The new `PermissionStatus` after the request, or `None` if the request was not successful." (docstring). Also `None` if Dart side cannot parse permission.
- **Semantics from docstring**: "Request the user for access to the `permission` if access hasn't already been granted access before."

#### `async open_app_settings(self) -> bool`

- Source: `permission_handler.py:74-84`.
- Invokes `"open_app_settings"` with no arguments; returns bool result.
- **Return**: `True` if app settings page could be opened, otherwise `False`.
- **No args**.

#### Not present (important gap surface)

- No `request_multiple` / `requestPermissions` / list-accepting API in Python wrapper. Each call handles exactly one `Permission`.
- No `shouldShowRequestRationale` / `should_show_request_rationale` wrapper.
- No `isGranted/isDenied` convenience methods (status enum is returned instead).
- No callback/event API; this is a request/response service.

### 2.2 Flutter/Dart extension behavior (authoritative wire behavior)

- **Extension registration**: `Extension.createService` returns `PermissionHandlerService(control: control)` only for control type `"PermissionHandler"` (`lib/src/extension.dart:5-15`).
- **Service lifecycle**: on `init()` logs and registers `_invokeMethod` as invoke listener; on `dispose()` removes listener (`lib/src/permission_handler.dart:11-45`).
- **Method dispatch** (`_invokeMethod`, `permission_handler.dart:18-38`):
  - `"get_status"`: `parsePermission(args['permission'])?.status.then((value) => value.name)`. Returns Dart enum `name` string (e.g. `granted`, `denied`, `permanentlyDenied`, `limited`, `provisional`, `restricted`) or `null` if permission unparsable.
  - `"request"`: parses permission; if non-null calls `permission.request()` and returns `status.name`; if permission is null, breaks and returns `null` (implicit).
  - `"open_app_settings"`: returns `await openAppSettings()` (from `permission_handler` plugin).
  - Unknown method: throws `Exception("Unknown PermissionHandler method: $name")`.
- **Permission parsing** (`lib/src/utils/permission_handler.dart:4-11`): `parsePermission(String? value, [Permission? defaultValue])` returns `defaultValue` for `null`; otherwise finds `Permission.values` where `p.toString().split('.').last.toLowerCase() == value.toLowerCase()`; falls back to `defaultValue` (default `null`). This means Python enum `.value` strings (e.g. `"camera"`, `"accessMediaLocation"`) are matched case-insensitively against Dart permission enum names.
- **No batching**: Dart side accepts one `permission` arg; no list handling.

### 2.3 `PermissionStatus` enum

Source: `types.py:9-64`. Values are wire strings used by Dart/JS side and reconstructed by Python with `PermissionStatus(status)`.

| Member | Value | Meaning (from source/docs) | Platform notes (source/docs) |
|---|---|---|---|
| `GRANTED` | `"granted"` | User granted access to requested feature. | General. |
| `DENIED` | `"denied"` | User denied access; permission needs to be asked first. | General; on iOS this can be the pre-prompt/not-determined mapping depending on plugin behavior, but wrapper docs say "denied access... needs to be asked first". |
| `PERMANENTLY_DENIED` | `"permanentlyDenied"` | Permanently denied; dialog will not be shown when requesting; user may still change in settings. | Android: Android 11+ (API 30+) denied a second time; below Android 11 denied and selected "never ask again". iOS: user denied access to requested feature. |
| `LIMITED` | `"limited"` | User authorized limited access (so far only relevant for Photo Library picker). | iOS 14+ and Android 14+ only (doc). |
| `PROVISIONAL` | `"provisional"` | Application provisionally authorized to post non-interruptive user notifications. | iOS 12+ only. |
| `RESTRICTED` | `"restricted"` | OS denied access; user cannot change app status (e.g. parental controls/device policy). | iOS only (doc). |

Notes:
- Python reconstructs with `PermissionStatus(status)` (`permission_handler.py:54,72`); unknown string would raise `ValueError` (not specially handled).
- The app's capture flow normalizes status by raw string value (`capture_screen.py:_status_value`) and maps with `core.permissions.next_permission_action` / local logic; it treats `granted|limited|provisional` as usable (`ok`).

### 2.4 `Permission` enum (all members, values, platform meaning/groups)

Source: `types.py:70-426` (39 members). "Defines the permissions which can be checked and requested." (`types.py:71`).

| Member | Value | Group / meaning | Platform notes (source) |
|---|---|---|---|
| `ACCESS_MEDIA_LOCATION` | `accessMediaLocation` | Media/location metadata in user's shared collection. | Android 10+ (API 29+) only. |
| `ACCESS_NOTIFICATION_POLICY` | `accessNotificationPolicy` | Notification policy / DND access. | Android Marshmallow+ (API 23+) only. |
| `ACTIVITY_RECOGNITION` | `activityRecognition` | Activity recognition. | Android 10+ (API 29+) only. |
| `APP_TRACKING_TRANSPARENCY` | `appTrackingTransparency` | Tracking authorization (ATT). | iOS only. |
| `ASSISTANT` | `assistant` | Assistant/SiriKit. | Android: nothing; iOS: SiriKit. |
| `AUDIO` | `audio` | Audio files from external storage. | Android 13+ (API 33+) only. |
| `BACKGROUND_REFRESH` | `backgroundRefresh` | Read background refresh status. | iOS only. |
| `BLUETOOTH` | `bluetooth` | Bluetooth adapter state. | Android: always allowed. iOS: 13+ CoreBluetooth auth state; below 13 always allowed. |
| `BLUETOOTH_ADVERTISE` | `bluetoothAdvertise` | Advertise Bluetooth devices / make discoverable. | Android 12+ (API 31+) only. |
| `BLUETOOTH_CONNECT` | `bluetoothConnect` | Connect to already paired Bluetooth devices. | Android 12+ (API 31+) only. |
| `BLUETOOTH_SCAN` | `bluetoothScan` | Scan for Bluetooth devices. | Android 12+ (API 31+) only. |
| `CALENDAR_FULL_ACCESS` | `calendarFullAccess` | Read/write device calendar. | Cross-platform per permission_handler mapping (not otherwise restricted in source). |
| `CALENDAR_WRITE_ONLY` | `calendarWriteOnly` | Write-only calendar access. | iOS 16 and lower identical to `CALENDAR_FULL_ACCESS` (source note). |
| `CAMERA` | `camera` | Camera access. | Android: Camera; iOS: Photos (Camera Roll and Camera) note in source. |
| `CONTACTS` | `contacts` | Contacts/address book. | Android: Contacts; iOS: AddressBook. |
| `CRITICAL_ALERTS` | `criticalAlerts` | Critical alerts / override ringer. | iOS only. |
| `IGNORE_BATTERY_OPTIMIZATIONS` | `ignoreBatteryOptimizations` | Ignore battery optimizations. | Android only. |
| `LOCATION` | `location` | Device location. | Android: Fine and Coarse Location; iOS: CoreLocation (Always and WhenInUse). |
| `LOCATION_ALWAYS` | `locationAlways` | Always location. | iOS: CoreLocation (Always). |
| `LOCATION_WHEN_IN_USE` | `locationWhenInUse` | Foreground location. | Android: Fine and Coarse Location; iOS: CoreLocation WhenInUse. |
| `MANAGE_EXTERNAL_STORAGE` | `manageExternalStorage` | Broad external storage access (scoped storage escape hatch). | Android 11+ (API 30+) only; use only when privacy-friendly APIs insufficient; Play declaration may be required (source notes). |
| `MEDIA_LIBRARY` | `mediaLibrary` | Media library access. | iOS 9.3+ only. |
| `MICROPHONE` | `microphone` | Microphone access. | Cross-platform. |
| `NEARBY_WIFI_DEVICES` | `nearbyWifiDevices` | Connect to nearby devices via Wi-Fi. | Android 13+ (API 33+) only. |
| `NOTIFICATION` | `notification` | Push notifications. | Cross-platform. |
| `PHONE` | `phone` | Phone state. | Android only. |
| `PHOTOS` | `photos` | Read & write device photos. | iOS: add-only alternative exists; Android: on API 33+ storage model maps via plugin/media permissions (see STORAGE note). |
| `PHOTOS_ADD_ONLY` | `photosAddOnly` | Add photos only. | iOS only (source states "iOS only" / Photos 14+ read & write access level note). |
| `REMINDERS` | `reminders` | Reminders access. | iOS only. |
| `REQUEST_INSTALL_PACKAGES` | `requestInstallPackages` | Request package installs. | Android Marshmallow+ (API 23+) only. |
| `SCHEDULE_EXACT_ALARM` | `scheduleExactAlarm` | Schedule exact alarms. | Android 12+ (API 31+) only. |
| `SENSORS` | `sensors` | Sensors. | Android: Body Sensors; iOS: CoreMotion. |
| `SENSORS_ALWAYS` | `sensorsAlways` | Sensors in background. | Android 13+ (API 33+) only. |
| `SMS` | `sms` | Send/read SMS. | Android only. |
| `SPEECH` | `speech` | Speech recognition. | Android: requests microphone access (identical to `MICROPHONE`); iOS: speech access (different from microphone). |
| `STORAGE` | `storage` | External storage. | Android: deprecated on Android 13+ (API 33+) and always returns `PermissionStatus.denied`; use `PHOTOS`/`VIDEOS`/`AUDIO`/`MANAGE_EXTERNAL_STORAGE` as appropriate. Below Android 13 requests `READ_EXTERNAL_STORAGE`/`WRITE_EXTERNAL_STORAGE` per manifest. iOS: access to folders like Documents/Downloads, implicitly granted. |
| `SYSTEM_ALERT_WINDOW` | `systemAlertWindow` | Create system alert / overlay window. | Android only. |
| `UNKNOWN` | `unknown` | Return-type only, never requested. | N/A. |
| `VIDEOS` | `videos` | Video files from external storage. | Android 13+ (API 33+) only. |

Source note: `types.py` includes a TODO "show how pyproject config for each could look like..." (line 66-68) — the package itself does not ship manifest/Info.plist snippets; Flet docs point to publish docs for Android/iOS permission declarations.

## 3. Current app usage (FFmpeg codebase)

### Direct package usage

- `src/main.py:51` imports `PermissionHandler` (guarded `try/except ImportError`, sets `_HAS_PERM_HANDLER`).
- `src/main.py:378-396` registers service only on web or Android/Android TV/iOS/Windows; creates `PermissionHandler()`, appends to `page.services`, stores as `permission_handler`; on exception logs and disables. (Matches wrapper guard; avoids macOS/Linux crash.)
- `src/main.py:404-413` passes `permission_handler=permission_handler` into `Services(...)`.
- `src/state/service_ctx.py:31,39` exposes `Services.permission_handler: Any = None` and documents service locator is root-mounted once.
- `src/screens/capture_screen.py:56-61` imports `Permission, PermissionStatus` (guarded); `PermissionStatus` symbol is imported but not referenced by name after import.
- `src/screens/capture_screen.py:85-89` `_status_value()` normalizes enum/str status to lowercase raw value.
- `src/screens/capture_screen.py:276-318` camera/mic rationale dialog; on "Open Settings" calls `await services.permission_handler.open_app_settings()` (`:285`) and handles `False`/exception with user feedback.
- `src/screens/capture_screen.py:322-351` `_permission_ok()`:
  - no handler + `mic_fallback`: falls back to `services.audio_recorder.has_permission()`; else shows "Permissions are unavailable on this platform".
  - with handler: `get_status(perm)` -> `next_permission_action(...)`; if action is `ask` then `request(perm)` and recompute; if `ok` returns `True`; otherwise shows rationale (`_perm_rationale`) and returns `False`.
- `src/screens/capture_screen.py:401-405` requests `CAMERA` (and `MICROPHONE` when video mode) before camera creation.
- `src/screens/capture_screen.py:779-782` requests microphone before video recording start.
- `src/screens/capture_screen.py:886-900` mic recording path: uses `_permission_ok(Permission.MICROPHONE, mic_fallback=True)` then additionally checks `rec.has_permission()` just-in-time.

### Related local abstractions (not calling flet-permission-handler directly)

- `src/core/permissions.py:16-64` defines `next_permission_action(status, just_requested=False)` and `async check_permission(handler, permission, on_rationale=None)` implementing get->ask/request->rationale; returns `True` only on grant-like `ok`. This helper is currently **not used by capture_screen** (capture_screen has its own `_permission_ok` with mic fallback and UI messaging). Exported as `__all__ = ["check_permission", "next_permission_action"]`.
- `src/screens/capture_screen.py:23` imports `next_permission_action` from `core.permissions` (and re-exports it in `__all__` at `:1570`).
- `tests/test_capture_helpers.py` pins `next_permission_action` mapping and parity between `core.permissions` and `screens.capture_screen` re-export; also covers `_can_capture` gate. No tests call real `PermissionHandler` methods.

### Used vs unused

**Used by app code paths:**
- `PermissionHandler` class construction/registration.
- `PermissionHandler.get_status(permission)`.
- `PermissionHandler.request(permission)`.
- `PermissionHandler.open_app_settings()`.
- `Permission.CAMERA`, `Permission.MICROPHONE`.
- Status semantics indirectly via raw string values: `granted`, `limited`, `provisional`, `denied`, `permanentlyDenied`, `restricted`.

**Not used by app:**
- All other 37 `Permission` enum members (everything except CAMERA/MICROPHONE).
- `PermissionStatus` enum members by name in runtime logic (only imported in capture_screen; core logic is string-based).
- `Permission.UNKNOWN`.
- No list/multi-request API (none exists in wrapper).
- No rationale-introspection API (none exists in wrapper).
- `core.permissions.check_permission()` helper exists but is unused.

## 4. Gaps / opportunities for this media studio (full utilization)

### 4.1 Direct permission gaps for current/expected media features

- **Camera capture**: uses `CAMERA` only. On platforms/plugins where microphone is separate, video path already requests `MICROPHONE` (good). Consider also surfacing rationale text specific to video-audio capture before first video record.
- **Microphone capture**: uses `MICROPHONE`; fallback to recorder `has_permission()` when handler absent (good desktop/no-handler behavior). But there is no `open_app_settings` path from mic fallback denial because handler is absent.
- **Notifications (post-job / foreground service)**: app has `JobNotificationService.request_permission()` via `flet_notifications` (`src/main.py:363`, `src/services/notification_service.py:87-93`) but does **not** use `PermissionHandler`'s `Permission.NOTIFICATION`. On Android 13+/iOS this is a separate permission surface; using `PermissionHandler.get_status/request(Permission.NOTIFICATION)` could provide a unified pre-check/rationale/settings path consistent with capture.
- **Photos/media library access**: no use of `PHOTOS`, `PHOTOS_ADD_ONLY`, `VIDEOS`, `AUDIO`, `MEDIA_LIBRARY`, `ACCESS_MEDIA_LOCATION`, `STORAGE`, `MANAGE_EXTERNAL_STORAGE`. Relevant if the app adds "save to gallery/photos", import from media library metadata/location, or scoped-storage workflows beyond the current file picker/save paths.
- **File/save/share**: current save/share uses `MediaIO`/file picker/share services, not permission_handler. `STORAGE` is deprecated on Android 13+ and would return denied by design (`types.py:391-403`); Android 13+ should prefer `PHOTOS`/`VIDEOS`/`AUDIO` or no permission where SAF/MediaStore/picker is used. `MANAGE_EXTERNAL_STORAGE` is high-risk/Play-restricted and should only be considered for true all-files-manager use cases.
- **Location for media metadata**: if capture/save preserves GPS metadata, `ACCESS_MEDIA_LOCATION` (Android 10+) / location permissions may become relevant; currently no evidence of use.
- **Bluetooth/wifi/contacts/calendar/etc.**: present in enum but not relevant to FFmpeg media studio core; avoid requesting.

### 4.2 Status-handling gaps

- **Limited/provisional treated as granted** (`core/permissions.py:24-25`): reasonable default. But UI does not explain limited photo access or provisional notifications; for photo-library features this matters (user may need "Select more photos"/settings).
- **Permanently denied** maps to settings action (good) and capture screen offers "Open Settings" (`capture_screen.py:276-317`). This matches the enum contract.
- **Restricted** is correctly distinguished from permanently denied (`next_permission_action` returns `unavailable`; tests pin this) — good OS-policy handling.
- **Denied after request** becomes `explain` + "Try Again" (good). First denial becomes `ask` (request).
- **`None`/unknown status** becomes `ask` then `explain` (`core/permissions.py:30-32`) — defensive but may hide real plugin/platform errors.
- **No `shouldShowRequestRationale` equivalent**: wrapper cannot distinguish "not yet asked" vs "denied once" beyond status transitions; current heuristic (`just_requested`) is acceptable but coarse.

### 4.3 Desktop/web/no-op behavior

- Desktop Linux/macOS: app intentionally does not register handler (`main.py` platform gate), so capture permission checks fall back to recorder capability or show unavailable. This avoids wrapper `FletUnsupportedPlatformException` (`permission_handler.py:35-38`).
- Web: wrapper guard allows `self.page.web` (`permission_handler.py:26`), and main registers handler on web (`main.py:388-389`). Browser permission UX is still browser/plugin mediated; statuses may differ.
- Windows: allowed by wrapper and registered by app, but actual camera/mic permission semantics depend on Windows support in permission_handler 12.0.1 / Flet runtime.

### 4.4 Concrete opportunities (low-risk to consider)

1. **Unify permission UX through one helper**: `core.permissions.check_permission()` exists but is unused; capture screen duplicates flow. Consolidate to one path that also supports mic fallback and structured status result (`ok/ask/explain/settings/unavailable/error`).
2. **Preflight status display/onboarding**: before opening Capture, show current CAMERA/MICROPHONE status (and NOTIFICATION if used) with clear CTA; handle `denied` -> request, `permanentlyDenied` -> settings, `restricted` -> unavailable explanation.
3. **Notification permission parity**: add optional `Permission.NOTIFICATION` check/request via `PermissionHandler` where available, especially for Android 13+ post-notifications; keep `flet_notifications.request_permissions()` as actual service call/fallback.
4. **Media-library/save permissions only when needed**: if adding gallery export/import features, map carefully:
   - Android <=12: `STORAGE` (legacy) may be relevant.
   - Android 13+: `PHOTOS`/`VIDEOS`/`AUDIO` (granular), not `STORAGE`.
   - Android 14+ limited photo access: handle `LIMITED`.
   - iOS photo add-only: `PHOTOS_ADD_ONLY`; read/write: `PHOTOS` / `MEDIA_LIBRARY` as needed.
5. **`open_app_settings()` result handling is already good** in capture screen (handles `False` and exception). Reuse same pattern everywhere.
6. **Expose permission status in settings/debug UI** for supportability (camera/mic/notification/storage-related), but avoid requesting on startup except where justified (app currently requests notification permission at startup via notification service, not permission_handler).
7. **Do not over-request**: this app is a local media studio; avoid unrelated permissions present in enum (contacts, SMS, calendar, sensors, Bluetooth, phone, etc.).

## 5. Evidence / commands used

- Read installed sources and dist metadata listed above.
- Inspected runtime signatures/docstrings with:
  - `.venv/bin/python` importing `PermissionHandler`, `Permission`, `PermissionStatus`; `inspect.signature`/`inspect.getdoc`; enumerated all enum members.
- Searched app usage:
  - `grep -RIn "flet_permission_handler\|PermissionHandler\|PermissionStatus\|open_app_settings" src tests`
  - `grep -RIn "check_permission" src tests`
- Cross-checked docs via MCP DDGS + page extraction:
  - https://flet.dev/docs/services/permissionhandler/
  - https://flet.dev/docs/services/permissionhandler/types/permission/
  - https://flet.dev/docs/services/permissionhandler/types/permissionstatus/
  - https://flet-dev.github.io/flet-permission-handler/types/permission_status/ (older mirror; consistent)

## 6. Confidence / caveats

- **High confidence** for wrapper API surface and enum members/values: directly from installed 1.1.2 source.
- **High confidence** for Flutter dispatch contract: directly from bundled extension source.
- **Medium confidence** for OS-version-specific runtime semantics beyond wrapper docs (actual behavior ultimately depends on `permission_handler` 12.0.1 and OS). The report treats installed wrapper source/docs as authoritative for exposed API and carries forward the platform notes stated by the package/docs.
- **Notable implementation detail**: Python `request/get_status` accept only one `Permission` and return `PermissionStatus|None`; there is no batch request in this wrapper. Dart returns `status.name` strings; Python maps by `PermissionStatus(value)`.
