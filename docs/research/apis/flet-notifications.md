# `flet-notifications` 1.1.2 — exhaustive API map (installed source of truth)

## Header

- **Package**: `flet-notifications` `1.1.2` (`flet_notifications-1.1.2.dist-info/METADATA`).
- **Summary**: Local notifications service for Flet.
- **License**: Apache-2.0 (`.dist-info/licenses/LICENSE`; Apache License 2.0 text present).
- **Requires**: Python `>=3.10`; runtime deps `flet==1.1.2`, `tzdata` (METADATA `Requires-Dist`).
- **Upstream repo/tag (per metadata)**: `https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-notifications` (Project-URL Repository); issues `https://github.com/flet-dev/flet/issues`; docs `https://flet.dev/docs/services/notifications`; homepage `https://flet.dev`.
- **Install path (source read)**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_notifications/` (Python) and `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_notifications/` (bundled Flutter extension).
- **Flutter plugin backing** (`flutter/flet_notifications/pubspec.yaml`): wraps `flutter_local_notifications: ^22.3.1` plus `flutter_timezone: ^5.1.1`, `timezone: ^0.11.0`, `shared_preferences: ^2.5.6`, `crypto: ^3.0.6`, `ffi: ^2.1.0`, `package_info_plus: ^10.2.2`; depends on Flet Flutter SDK path `../../../../../../../packages/flet`. Flutter env `sdk >=3.3.0 <4.0.0`, `flutter >=3.38.1`. Declares Android plugin class `dev.flet.flet_notifications.FletNotificationsPlugin`.
- **Platform support (declared/implemented)**:
  - Python docstring (`notifications.py`): “Provides native local notifications for Android, iOS, macOS, Windows, Linux, and Web.”
  - Feature matrix from source/docstrings: `show`/tap/actions/permissions/status/settings/active query are broadly cross-platform with per-platform caveats; scheduling (`schedule`) supported Android/iOS/macOS/Windows (Windows one-shot only, ignores `match_components`); periodic (`periodically_show`) supported Android/iOS/macOS; pending-query supported Android/iOS/macOS/Windows (web returns empty list for pending); Linux/Web do not support scheduling through this extension. Foreground service / channels / full-screen intent / notification policy / exact alarms are Android-only. `update_windows_progress` Windows-only. `open_settings` Android/iOS/macOS only. `get_active` Android 6.0+/iOS 10+/macOS 10.14+/web/Windows (with MSIX identity caveat), not Linux.
  - Android build/manifest (`flutter/.../android/build.gradle`, `AndroidManifest.xml`, `flet-extension.toml`): minSdk 24, compileSdk 36, Java 17; core library desugaring enabled (`desugar_jdk_libs:2.1.4`) via extension toml. Manifest merges `RECEIVE_BOOT_COMPLETED` permission and receivers `ActionBroadcastReceiver`, `ScheduledNotificationReceiver`, `ScheduledNotificationBootReceiver` (handles `BOOT_COMPLETED`, `MY_PACKAGE_REPLACED`, `QUICKBOOT_POWERON`, `com.htc.intent.action.QUICKBOOT_POWERON`) for actions/scheduled delivery/reboot-reschedule.
  - Web: handled by `flutter_local_notifications` web plugin (`WebFlutterLocalNotificationsPlugin`); permission probe returns false when unsupported.
  - Windows: uses `WindowsInitializationSettings` (app name/AUMID/GUID/icon); launcher registration for packaged (`flet build`) activation flow; MSIX identity affects some queries/removal.
  - Linux: uses `LinuxInitializationSettings(defaultActionName="Open")`; no launch-details replay on Linux (`UnimplementedError` swallowed); action/tap after app closed not delivered.

### Every file read (source of truth)

Python package (`.venv/.../flet_notifications/`): `__init__.py`, `notifications.py`, `types.py`, `android.py`, `android_styles.py`, `darwin.py`, `linux.py`, `web.py`, `windows.py`, `events.py`, `exceptions.py`, `scheduling.py`, `validation.py`.

Flutter extension (`.venv/.../flutter/flet_notifications/`): `flet-extension.toml`, `pubspec.yaml`, `lib/flet_notifications.dart`, `lib/src/extension.dart`, `lib/src/notifications.dart`, `lib/src/platforms/android.dart`, `lib/src/platforms/android_styles.dart`, `lib/src/platforms/darwin.dart`, `lib/src/platforms/linux.dart`, `lib/src/platforms/web.dart`, `lib/src/platforms/windows.dart`, `lib/src/platforms/windows_identity.dart`, `lib/src/platforms/windows_identity_io.dart`, `lib/src/platforms/windows_identity_stub.dart`, `lib/src/responses/response_queue_signal.dart`, `lib/src/responses/response_queue_signal_io.dart`, `lib/src/responses/response_queue_signal_stub.dart`, `lib/src/responses/responses.dart`, `lib/src/utils/actions.dart`, `lib/src/utils/details.dart`, `lib/src/utils/errors.dart`, `lib/src/utils/scheduling.dart`, `android/build.gradle`, `android/src/main/AndroidManifest.xml`, `android/src/main/java/dev/flet/flet_notifications/FletNotificationsPlugin.java`, `android/src/main/res/raw/flet_notifications_keep.xml` (and noted `android/src/main/res/drawable/flet_notifications_icon.xml` from RECORD).

Metadata: `flet_notifications-1.1.2.dist-info/METADATA`, `RECORD`, `licenses/LICENSE`, plus `INSTALLER`/`WHEEL`/`top_level.txt` presence observed.

App usage read: `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/services/notification_service.py`, `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests/test_notifications.py`, `/home/Nwokike/.zcode/workspace/default/FFmpeg/pyproject.toml` (notification-relevant sections), `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/main.py` (usage context grep).

## 2. Exhaustive API inventory

### 2.1 Top-level exports (`flet_notifications/__init__.py`)

`__all__` exports: `ActiveNotification`, `AndroidAudioAttributesUsage`, `AndroidBigPictureStyle`, `AndroidBigTextStyle`, `AndroidBitmap`, `AndroidBytesBitmap`, `AndroidCategory`, `AndroidContentUriIcon`, `AndroidDrawableBitmap`, `AndroidFileBitmap`, `AndroidFlag`, `AndroidForegroundServiceType`, `AndroidGroup`, `AndroidGroupAlertBehavior`, `AndroidIcon`, `AndroidImportance`, `AndroidInboxStyle`, `AndroidMessage`, `AndroidMessagingStyle`, `AndroidOptions`, `AndroidPerson`, `AndroidPriority`, `AndroidProgress`, `AndroidScheduleMode`, `AndroidServiceStartType`, `AndroidStyle`, `AndroidVisibility`, `DarwinInterruptionLevel`, `DarwinOptions`, `DateTimeComponents`, `LinuxCategory`, `LinuxOptions`, `LinuxUrgency`, `NotificationAction`, `NotificationActionEvent`, `NotificationActionInput`, `NotificationChannel`, `NotificationEvent`, `NotificationException`, `NotificationInitializationException`, `NotificationInvalidArgumentException`, `NotificationOptions`, `NotificationPermissionException`, `NotificationUnsupportedPlatformException`, `Notifications`, `PendingNotification`, `RepeatInterval`, `WebDirection`, `WebOptions`, `WindowsDuration`, `WindowsOptions`, `WindowsProgress`, `WindowsScenario`, `WindowsSound`.

### 2.2 Main service: `Notifications` (`notifications.py`, `@ft.control("Notifications")`, extends `ft.Service`)

Constructor / control properties (defaults): `android_default_icon: str = "flet_notifications_icon"`, `windows_app_name: str | None = None`, `windows_app_user_model_id: str | None = None`, `windows_guid: str | None = None`, `on_tap: EventHandler[NotificationEvent["Notifications"]] | None = None`, `on_action: EventHandler[NotificationActionEvent["Notifications"]] | None = None`. Also inherits `ft.Service`/control args (`data`, `key`, `ref` seen in runtime signature).

Behavior (from docstring/implementation):
- One service per page; registers automatically (no need to add to visual controls). Backend initializes when service reaches client; method calls wait for initialization (`_ensureInitialized`/`_initFuture`).
- Changing `android_default_icon`/Windows identity properties triggers re-init with new values (`update()` compares `_initializationProperties`; Windows identity changes apply from next launch as documented).
- Failed initialization is retried on next method call (`_doInitialize` stores `_initializationError`, clears initialized; `invokeMethod` retries). 
- Windows keeps identity the app's notifications first registered with until app exits.
- `show()` posts immediately from running app code (desktop/web while window/tab open; Android process may stop after leaving screen unless foreground service used; iOS suspends soon after leaving screen so schedule instead).
- Tap/launch response delivered once service initializes; background action responses persisted by native Dart handler and replayed on next init (no Python in background isolate). Windows/Linux action/tap after app closed limited (see method/property notes).
- Internal helpers: `_require_platform(method, platforms, web=False)` raises `NotificationUnsupportedPlatformException` with platform listing; `_call()` wraps bridge RuntimeError into `error_from_bridge`; `parse_query_list(result, item_type)` validates list/mappings and reconstructs typed dataclasses via `from_dict`, raising `NotificationException` on malformed data.

#### Methods (signatures/defaults/behavior)

- `show(self, id: int, *, title: str | None = None, body: str | None = None, payload: str | None = None, actions: list[NotificationAction] | None = None, options: NotificationOptions | None = None) -> None`
  - Displays local notification immediately. Reusing `id` updates existing notification (useful for Android progress). Android tag also participates in immediately displayed notification identity. Web requires permission before showing.
  - Validates `id` (32-bit signed) and validates `actions`/`options` recursively. Calls bridge `show`.
  - Raises: `NotificationInvalidArgumentException` for bad id/actions/options; `NotificationException` on bridge/init/operation failure.

- `cancel(self, id: int, *, tag: str | None = None) -> None`
  - Removes displayed notification and cancels scheduled request. Android tag applies only to notifications posted immediately; scheduled alarms identified by ID. On Windows removal requires MSIX package identity. Validates id.

- `cancel_all(self) -> None`
  - Removes all displayed and scheduled notifications. To remove only pending undelivered requests use `cancel_all_pending`. Windows removal requires MSIX identity. Does not remove Android channels/channel groups.

- `request_permissions(self, *, alert: bool = True, sound: bool = True, badge: bool = True, critical: bool = False, provisional: bool = False) -> bool`
  - Requests authorization where platform supports prompt. Never prompts on its own.
  - Android 13+ requests `POST_NOTIFICATIONS`; older Android no runtime prompt. iOS/macOS requests selected kinds; previous denial may require system settings. Web requests browser permission (should be from user interaction, HTTPS/trusted localhost); dismissal/denial/unsupported returns `False`. Windows/Linux return `True` without requesting/checking.
  - `critical` requires Apple critical-alert entitlement/authorization (see `DarwinInterruptionLevel.CRITICAL`). `provisional` delivers quietly on iOS/macOS.
  - Returns bool success/`True` on no-prompt platforms; not a delivery guarantee.

- `schedule(self, id: int, *, when: datetime | timedelta, title: str | None = None, body: str | None = None, payload: str | None = None, actions: list[NotificationAction] | None = None, match_components: DateTimeComponents | None = None, options: NotificationOptions | None = None, schedule_mode: AndroidScheduleMode = AndroidScheduleMode.INEXACT_ALLOW_WHILE_IDLE) -> None`
  - Schedules for date/delay/recurring calendar match. Use `periodically_show` for fixed elapsed interval.
  - Platform: Android/iOS/macOS/Windows. Windows delivers once and ignores `match_components`. Linux/web unsupported (`_require_platform`).
  - Android schedules restored after reboot/app update via `RECEIVE_BOOT_COMPLETED` (manifest merges it). iOS keeps at most 64 pending notifications per app.
  - `when`: `datetime` or `timedelta` (must be future). Naive datetime = wall-clock device timezone; aware preserves exact instant. `ZoneInfo` tz name used for calendar recurrence; other tz recurs in device tz (fallback UTC if lookup fails). Native scheduling at best second precision; delay fractions truncated to whole seconds.
  - `match_components`: recurrence on Android/iOS/macOS; `None` schedules once; first delivery is next matching occurrence (may precede full date in `when`). Windows ignores.
  - `schedule_mode`: Android alarm precision/idle behavior (default inexactAllowWhileIdle, no special access but may be minutes late). Exact modes need exact-alarm access; missing access raises `NotificationPermissionException`. Ignored on other platforms.
  - Validates id/actions/options; builds args via `build_schedule_args`.

- `periodically_show(self, id: int, *, repeat_interval: RepeatInterval | ft.DurationValue, title: str | None = None, body: str | None = None, payload: str | None = None, actions: list[NotificationAction] | None = None, schedule_mode: AndroidScheduleMode = AndroidScheduleMode.INEXACT_ALLOW_WHILE_IDLE, options: NotificationOptions | None = None) -> None`
  - Repeats after fixed elapsed interval; first delivery is one interval after call. For specific local time use `schedule` + `DateTimeComponents`.
  - Platform: Android/iOS/macOS only. Android restored after reboot/app update.
  - `repeat_interval`: `RepeatInterval` enum or custom duration >= 1 minute (`ft.Duration` or int milliseconds). Integer values interpreted as milliseconds. `< 60000ms` invalid.
  - Default schedule mode inexactAllowWhileIdle.

- `cancel_all_pending(self) -> None`
  - Cancels scheduled notifications without removing displayed ones. Supported Android/iOS/macOS; does nothing on web (which has no scheduled notifications). Unsupported on Windows ("can't cancel pending notifications all at once") and Linux (no scheduled notifications).

- `get_pending(self) -> list[PendingNotification]`
  - Queries scheduled future notifications. Supported Android/iOS/macOS/Windows (Windows query depends on package identity). Returns empty list on web. Unsupported on Linux.
  - Returns snapshots (not every platform detail; not editable). Malformed bridge data raises `NotificationException`.

- `can_schedule_exact_alarms(self) -> bool`
  - Android authorization to schedule exact alarms (Android 12+ restricted). Separate from notification-display permission/channel settings. Returns `True` on non-Android platforms.

- `request_exact_alarm_permission(self) -> bool`
  - Opens Android system settings screen for exact-alarm access when needed (not a dialog); returns once user leaves screen. Requires `SCHEDULE_EXACT_ALARM` in manifest permissions; without it cannot grant and returns `False`. On Android 14+ access off until user turns on. Separate from `request_permissions()`. Returns `True` on non-Android.

- `create_channel(self, channel: NotificationChannel) -> None`
  - Creates Android notification channel or updates mutable details. Android 8.0+. Existing channel sound/vibration/lights/importance cannot be reset through this call. Create group first when `group_id` supplied. Does nothing on other platforms.
  - Validates channel (non-empty id/name via dataclass validation). Posts to channel by passing its ID as `AndroidOptions.channel`.

- `delete_channel(self, channel_id: str) -> None`
  - Deletes Android channel (Android 8.0+). Does not cancel pending schedules still referring to channel. No-op on non-Android. Validates non-empty `channel_id`.

- `get_channels(self) -> list[NotificationChannel]`
  - Queries app's Android notification channels. Returns snapshots on supported Android versions; empty list on non-Android. Reflects native settings including user changes. Malformed data raises `NotificationException`.

- `start_foreground_service(self, id: int, title: str | None = None, body: str | None = None, payload: str | None = None, actions: list[NotificationAction] | None = None, options: NotificationOptions | None = None, start_type: AndroidServiceStartType | None = None, service_types: list[AndroidForegroundServiceType] | None = None) -> None`
  - Starts Android foreground service with visible notification. Android-only.
  - Requires service declaration, appropriate permissions, and types matching actual work (see `AndroidForegroundServiceType` docs). Starts plugin's native foreground service (not a Python worker); Android start restrictions/service time limits still apply. Use `stop_foreground_service` when done.
  - `id` must be nonzero and valid 32-bit signed. `start_type` default `None` -> Dart passes STICKY default (`parseServiceStartType(..., startSticky)`); Python docs say native restart policy. `service_types=None` or empty uses manifest's service types. Reuses same id for subsequent updates (per module doc / plugin behavior).

- `stop_foreground_service(self) -> None`
  - Stops Android foreground service started by this extension; removes service foreground notification. Does not terminate Python tasks. No-op on other platforms.

- `update_windows_progress(self, id: int, progress: WindowsProgress) -> bool`
  - Updates progress bar of shown Windows notification in place (no toast pop-up). Notification must already have been shown with `WindowsOptions.progress`; change same progress object values and pass it.
  - Windows applies only bar value/max/indeterminate and label behavior as documented: status/title keep original shown values; label can be updated only if shown with one and `None` keeps last label.
  - Windows-only (including not web-on-Windows). Validates id/progress. Returns bool (`True` updated, `False` not found/no longer shown); bridge error becomes `NotificationException`.

- `are_notifications_enabled(self) -> bool`
  - Checks app-level notification authorization where supported. Android queries app notifications enabled; iOS/macOS includes provisional authorization; Web checks current browser permission without prompt (denied/undecided/unsupported => False). Windows/Linux return `True` unconditionally (no system-settings check). Not a guarantee for channel/sound/alert interruption.

- `open_settings(self) -> None`
  - Opens OS notification settings for this app. Android/iOS/macOS only. iOS tries app notification settings then falls back to general settings; bridge discards native success flag so successful return doesn't confirm screen opened.

- `get_active(self) -> list[ActiveNotification]`
  - Queries delivered notifications not dismissed/removed. Supported Android 6.0+, iOS 10+, macOS 10.14+, web, and Windows with MSIX package identity (without identity Windows returns empty list). Unsupported on Linux.
  - Returns snapshots with platform-dependent fields; unavailable `None`.

- `request_full_screen_intent_permission(self) -> bool`
  - Requests access to Android full-screen notification intents. Android 14+ access can depend on permitted use/user settings. Requires `USE_FULL_SCREEN_INTENT` manifest permission. After access, enable `AndroidOptions.full_screen_intent`. Grant not guarantee full-screen presentation. Returns `False` on non-Android.

- `has_notification_policy_access(self) -> bool`
  - Checks Android notification-policy access (needed before creating channel that requests DND bypass). Distinct from notification-display permission. `False` on other platforms.

- `request_notification_policy_access(self) -> bool`
  - Opens Android notification-policy access settings when required. Requires `ACCESS_NOTIFICATION_POLICY` manifest permission. Obtain before creating channels with `NotificationChannel.bypass_dnd=True`. Returns whether access granted after request; `False` on other platforms; user can decline.

- `create_channel_group(self, group_id: str, *, name: str, description: str | None = None) -> None`
  - Creates Android channel group organizing channels in system notification settings (Android 8.0+). Distinct from displayed-notification grouping (`AndroidOptions.group`). Create group before channels that refer to its ID. No-op on other platforms. Validates non-empty `group_id`, `name`.

- `delete_channel_group(self, group_id: str) -> None` (present in code; also in runtime inspection)
  - Deletes Android notification-channel group and all its channels (Android 8.0+). Also removes channel configuration for group's channels; cancel unwanted pending notifications separately. No-op on other platforms. Validates non-empty `group_id`.

### 2.3 Types / dataclasses (`types.py`)

#### `RepeatInterval(Enum)` (for `periodically_show`; Android/iOS/macOS only)
- `EVERY_MINUTE = "everyMinute"` — repeats every minute, starting one minute after scheduling.
- `HOURLY = "hourly"` — every hour.
- `DAILY = "daily"` — every day.
- `WEEKLY = "weekly"` — every week.

#### `DateTimeComponents(Enum)` (calendar match for `schedule`; Android/iOS/macOS; Windows ignores)
- `TIME = "time"` — daily at hour/minute/second of scheduled time.
- `DAY_OF_WEEK_AND_TIME = "dayOfWeekAndTime"` — weekly on weekday and time.
- `DAY_OF_MONTH_AND_TIME = "dayOfMonthAndTime"` — monthly on day-of-month and time.
- `DATE_AND_TIME = "dateAndTime"` — yearly on month/day and time.

#### `NotificationActionInput` (`@ft.value(kw_only=True)`)
- `label: str | None = None` — visible label. Android labels reply input; iOS/macOS supplies text-input button title+placeholder (`None` uses action title); Windows supplies text box title+placeholder.
- `choices: list[str] = field(default_factory=list)` — suggested replies (Android only).
- `allow_free_form: bool = True` — allow arbitrary reply (Android only). Set `False` with `choices` to restrict to suggestions. iOS/macOS/Windows reply inputs allow free-form.
- `allowed_mime_types: list[str] = field(default_factory=list)` — accepted reply MIME types (Android only). Event model exposes text responses, not dedicated attachment-result field.

#### `NotificationAction` (`@ft.value(kw_only=True)`)
- `id: Annotated[str, V.non_empty()]` — nonempty identifier returned on selection; distinct IDs within notification. Windows also uses to identify associated input.
- `title: Annotated[str, V.non_empty()]` — nonempty button label. Linux server decides if buttons appear; Web browser/OS support determines appearance/count.
- `destructive: bool = False` — style as destructive (iOS/macOS only); presentation only.
- `foreground: bool = True` — bring app to foreground on action. Android/iOS/macOS supported; `False` may queue event for replay on next service init (no Python in background isolate). Windows uses dismiss activation regardless. Linux ignores and reports only while running. Web ignores; upstream service worker delivers click to open app window or opens app.
- `require_authentication: bool = False` — require device unlock before action runs (iOS/macOS only).
- `cancel_notification: bool = True` — dismiss notification when action selected (Android only).
- `input: NotificationActionInput | None = None` — reply input (Android/iOS/macOS/Windows). Linux/Web remain regular button.

#### `PendingNotification` (`@dataclass`)
- `id: int`
- `title: str | None = None`
- `body: str | None = None`
- `payload: str | None = None`
Query snapshot; mutating does not update/cancel native request.

#### `ActiveNotification` (`@dataclass`)
- `id: int | None = None` — native notification identifier.
- `channel_id: str | None = None` — Android channel ID.
- `group_key: str | None = None` — Android group key.
- `tag: str | None = None` — Android tag.
- `title: str | None = None`
- `body: str | None = None`
- `payload: str | None = None`
- `big_text: str | None = None` — expanded Android big-text content.
Snapshot; availability platform-dependent.

#### `NotificationOptions` (`@ft.value(kw_only=True)`)
- `android: AndroidOptions | None = None`
- `ios: DarwinOptions | None = None`
- `macos: DarwinOptions | None = None`
- `linux: LinuxOptions | None = None`
Only current platform entry used; unset entries use bridge defaults. No explicit `windows`/`web` field in Python type (Windows/Web options are represented by platform-specific classes but `NotificationOptions` only exposes android/ios/macos/linux; however Flutter parser reads `windows` and `web` keys from `options` map — see gap note).

### 2.4 Android options/channels (`android.py`)

#### `AndroidAudioAttributesUsage(Enum)` (channel sound usage)
Values: `ALARM="alarm"`, `ASSISTANCE_ACCESSIBILITY="assistanceAccessibility"`, `ASSISTANCE_NAVIGATION_GUIDANCE="assistanceNavigationGuidance"`, `ASSISTANCE_SONIFICATION="assistanceSonification"`, `ASSISTANT="assistant"`, `GAME="game"`, `MEDIA="media"`, `NOTIFICATION="notification"`, `NOTIFICATION_EVENT="notificationEvent"`, `NOTIFICATION_RINGTONE="notificationRingtone"`, `UNKNOWN="unknown"`, `VOICE_COMMUNICATION="voiceCommunication"`, `VOICE_COMMUNICATION_SIGNALLING="voiceCommunicationSignalling"`.

#### `AndroidFlag(IntFlag)` (additional behavior bits for `AndroidOptions.additional_flags`)
Values: `NONE=0`, `ONGOING_EVENT=2`, `INSISTENT=4`, `ONLY_ALERT_ONCE=8`, `AUTO_CANCEL=16`, `NO_CLEAR=32`, `LOCAL_ONLY=256`, `GROUP_SUMMARY=512`. Combine with `|`; bits added after build (cannot clear flags set by other options). Deprecated/system-managed flags omitted.

#### `AndroidScheduleMode(Enum)` (Android alarm delivery)
Values: `ALARM_CLOCK="alarmClock"` (exact alarm-clock; can run during idle; appears in next-alarm UI; requires exact-alarm access), `EXACT="exact"` (requested time, deferral possible during idle; requires exact-alarm access), `EXACT_ALLOW_WHILE_IDLE="exactAllowWhileIdle"` (exact, can execute during low-power idle; requires exact-alarm access), `INEXACT="inexact"` (approximate; may defer during idle; no exact-alarm access), `INEXACT_ALLOW_WHILE_IDLE="inexactAllowWhileIdle"` (approximate including idle; no exact-alarm access; may batch/delay; default for schedule/periodically_show).
Exact-alarm notes: inexact no special access but may be late. Exact modes need `SCHEDULE_EXACT_ALARM` manifest permission; Android 14+ off until user enables in settings; missing access raises `NotificationPermissionException`; revoke cancels future exact alarms. `USE_EXACT_ALARM` alternative for alarm-clock/calendar apps (Play-restricted). Delivery subject to quotas/background restrictions/OEM kills (max 500 scheduled alarms reported on Samsung).

#### `AndroidImportance(Enum)` (channel importance, Android 8.0+)
Values: `UNSPECIFIED="unspecified"` (sentinel, not for new channel), `MIN="min"`, `NONE="none"`, `LOW="low"`, `DEFAULT="default"`, `HIGH="high"`, `MAX="max"` (Android max constant, documented unused; prefer HIGH).

#### `AndroidGroupAlertBehavior(Enum)`
Values: `ALL="all"`, `SUMMARY="summary"`, `CHILDREN="children"`.

#### `AndroidCategory(Enum)` (semantic category)
Values: `ALARM="alarm"`, `CALL="call"`, `EMAIL="email"`, `ERROR="error"`, `EVENT="event"`, `LOCATION_SHARING="locationSharing"`, `MESSAGE="message"`, `MISSED_CALL="missedCall"`, `NAVIGATION="navigation"`, `PROGRESS="progress"`, `PROMO="promo"`, `RECOMMENDATION="recommendation"`, `REMINDER="reminder"`, `SERVICE="service"`, `SOCIAL="social"`, `STATUS="status"`, `STOPWATCH="stopwatch"`, `SYSTEM="system"` (reserved for system use), `TRANSPORT="transport"`, `WORKOUT="workout"`.

#### `AndroidServiceStartType(Enum)`
Values: `STICKY_COMPATIBILITY="startStickyCompatibility"`, `STICKY="startSticky"` (default used by Dart when None), `NOT_STICKY="startNotSticky"`, `REDELIVER_INTENT="startRedeliverIntent"`. Controls native service recreation, not Python task restart.

#### `AndroidForegroundServiceType(Enum)`
Values/members (each includes manifest/permission/runtime prerequisites in docstring): `CAMERA="camera"`, `CONNECTED_DEVICE="connectedDevice"`, `DATA_SYNC="dataSync"`, `HEALTH="health"`, `LOCATION="location"`, `MEDIA_PLAYBACK="mediaPlayback"`, `MEDIA_PROJECTION="mediaProjection"`, `MICROPHONE="microphone"`, `PHONE_CALL="phoneCall"`, `REMOTE_MESSAGING="remoteMessaging"`, `SHORT_SERVICE="shortService"`, `SPECIAL_USE="specialUse"`, `SYSTEM_EXEMPTED="systemExempted"`.
Common setup: declare service `com.dexterous.flutterlocalnotifications.ForegroundService` exported false and `FOREGROUND_SERVICE` permission; add type-specific permission/service type/property as documented. Multiple types can be combined (`|` in manifest, include all permissions/prereqs). Selecting type does not start actual work and does not bypass Android restrictions.

#### `AndroidPriority(Enum)` (Android <=7.1)
Values: `MIN="min"`, `LOW="low"`, `DEFAULT="default"`, `HIGH="high"`, `MAX="max"`.

#### `AndroidVisibility(Enum)`
Values: `PUBLIC="public"`, `PRIVATE="private"`, `SECRET="secret"`.

#### `NotificationChannel` (`@ft.value(kw_only=True)`)
Fields/defaults:
- `id: Annotated[str, V.non_empty()]` — stable channel identifier.
- `name: Annotated[str, V.non_empty()]` — user-visible name.
- `description: str | None = None`
- `group_id: str | None = None` — group must be created first (`create_channel_group`).
- `importance: AndroidImportance = AndroidImportance.DEFAULT` (initial; user-controlled after creation).
- `bypass_dnd: bool = False` — attempt DND bypass; needs notification-policy access before channel creation; cannot override silent/vibrate mode.
- `play_sound: bool = True` (fixed at creation).
- `sound: str | None = None` — raw resource name or `content://`/`file://` URI on Android device; raw name refers to `res/raw` (no extension); requires `play_sound`; `None` default sound; fixed at creation; `file://` in private storage stored but not playable.
- `enable_vibration: bool = True` (requires `VIBRATE`; fixed at creation).
- `vibration_pattern: list[int] | None = None` — alternating delay/vibration ms; requires `enable_vibration`; fixed at creation.
- `show_badge: bool = True`.
- `enable_lights: bool = False` (fixed at creation).
- `led_color: ft.ColorValue | None = None` — concrete Flet color names/hex; theme-dependent colors cannot be resolved by headless service; fixed at creation.
- `audio_attributes_usage: AndroidAudioAttributesUsage = AndroidAudioAttributesUsage.NOTIFICATION` (fixed at creation).

#### `AndroidProgress` (`@ft.value(kw_only=True)`)
- `value: Annotated[int, V.ge(0), V.le_field("max")] = 0`
- `max: Annotated[int, V.gt(0)] = 100`
- `indeterminate: bool = False` (when True, value/max ignored)

#### `AndroidGroup` (`@ft.value(kw_only=True)`)
- `key: Annotated[str, V.non_empty()]`
- `summary: bool = False`
- `alert_behavior: AndroidGroupAlertBehavior = AndroidGroupAlertBehavior.ALL`

#### `AndroidOptions` (`@ft.value(kw_only=True)`)
- `channel: NotificationChannel | str | None = None` — channel object (created on first use) or existing channel ID; missing ID-only channel created with name `"Notifications"` and default settings; `None` uses extension default channel. Before Android 8.0 channel sound/vibration/lights/importance apply per notification.
- `style: AndroidStyle | None = None`
- `progress: AndroidProgress | None = None`
- `group: AndroidGroup | None = None`
- `icon: str | None = None` — drawable resource name without extension; `None` uses `Notifications.android_default_icon` (`flet_notifications_icon`). Must be white silhouette on transparent background; add via `res_dir`; bundled resources exist only in `flet build`/`flet debug` (missing under `flet run` can raise).
- `priority: AndroidPriority | None = None` — Android <=7.1; channel importance applies on 8.0+.
- `auto_cancel: bool | None = None`
- `ongoing: bool | None = None` — marks ongoing activity; does not start foreground service.
- `silent: bool | None = None` — suppress sound/vibration per notification.
- `color: ft.ColorValue | None = None` — accent color (concrete names/hex; no theme resolution).
- `colorized: bool | None = None` — use color for background (Android usually restricts to foreground-service notifications).
- `large_icon: AndroidBitmap | None = None` (inferred from style docs / bridge parsing support; field present in source section around AndroidOptions — see source `android.py` for full field set; parser supports `large_icon`). 
- `only_alert_once: bool | None = None` (parser supports; important for progress updates).
- `show_timestamp: bool | None = None` (parser).
- `timestamp: datetime | None = None` / `when` display timestamp (parser reads `timestamp`).
- `uses_chronometer: bool | None = None`, `chronometer_count_down: bool | None = None` (parser).
- `led_on_duration` / `led_off_duration` (`DurationValue`) (parser; used for pre-8.0 LED).
- `ticker: str | None = None`.
- `visibility: AndroidVisibility | None = None`.
- `timeout_after: DurationValue | None = None`.
- `category: AndroidCategory | None = None`.
- `full_screen_intent: bool | None = None` (default false in parser) — requires permission/access flow.
- `shortcut_id: str | None = None`.
- `sub_text: str | None = None`.
- `tag: str | None = None` — participates in immediate notification identity/cancel.
- `badge_number: int | None = None`.
- `additional_flags: AndroidFlag | int | None = None` (parser accepts int; Python exposes `AndroidFlag`).

*Note:* The AndroidOptions Python source (tail beyond line shown) contains the remaining fields listed above as used by `parseAndroidDetails` in `flutter/.../platforms/android.dart` (icon/priority/auto_cancel/ongoing/silent/color/colorized/large_icon/only_alert_once/show_timestamp/timestamp/uses_chronometer/chronometer_count_down/led_on_duration/led_off_duration/ticker/visibility/timeout_after/category/full_screen_intent/shortcut_id/sub_text/tag/badge_number/additional_flags). The bridge parser is authoritative for wire names.

### 2.5 Android styles / icons (`android_styles.py`)

#### Abstract bases
- `AndroidStyle(ABC, @ft.value kw_only)` — base for rich Android layouts; set as `AndroidOptions.style`. Concrete: `AndroidBigTextStyle`, `AndroidBigPictureStyle`, `AndroidInboxStyle`, `AndroidMessagingStyle`. Discriminator `_type` set in `__post_init__`.
- `AndroidIcon(ABC, @ft.value kw_only)` — base for Android image sources. Person icon accepts any concrete source; notification images accept only `AndroidBitmap` sources.
- `AndroidBitmap(AndroidIcon, ABC)` — bitmap-decodable image sources accepted by `AndroidOptions.large_icon` and `AndroidBigPictureStyle`.

#### Bitmap/icon concrete classes
- `AndroidDrawableBitmap(AndroidBitmap)`: `name: str` (resource name without extension, e.g. `contact_avatar` for `res/drawable/contact_avatar.png`); `_type="drawable"`.
- `AndroidFileBitmap(AndroidBitmap)`: `path: str` absolute device file path readable by app. (`flet run` against phone: Python path not on device; use bytes instead.)
- `AndroidBytesBitmap(AndroidBitmap)`: `data: bytes` encoded image bytes; works wherever Python runs.
- `AndroidContentUriIcon(AndroidIcon)`: `uri: str` (`content://...`); supported only by `AndroidPerson.icon`; app must have read permission.

#### Style classes
- `AndroidBigTextStyle(AndroidStyle)`: `text: str` (nonempty expanded text), `content_title: str | None = None`, `summary_text: str | None = None`; `_type="big_text"`. Collapsed body remains normal notification body.
- `AndroidBigPictureStyle(AndroidStyle)`: `image: AndroidBitmap` (required), `large_icon: AndroidBitmap | None = None`, `content_title: str | None = None`, `summary_text: str | None = None`; `_type="big_picture"`.
- `AndroidInboxStyle(AndroidStyle)`: `lines: Annotated[list[str], V.non_empty()] = field(default_factory=list)` (max 7 displayed by Android; empty raises `ValueError` per doc), `content_title: str | None = None`, `summary_text: str | None = None`; `_type="inbox"`.
- `AndroidPerson(@ft.value kw_only)`: `name: str` nonempty, `key: str | None = None`, `bot: bool = False`, `important: bool = False`, `uri: str | None = None`, `icon: AndroidIcon | None = None`.
- `AndroidMessage(@ft.value kw_only)`: `text: str`, `timestamp: datetime` (aware preserves instant; naive interpreted in Python host local timezone), `person: AndroidPerson`.
- `AndroidMessagingStyle(AndroidStyle)`: `person: AndroidPerson` (local user), `messages: list[AndroidMessage] = field(default_factory=list)` chronological, `conversation_title: str | None = None`, `group_conversation: bool = False`; `_type="messaging"`. Bridge does not apply on iOS/macOS (use thread_identifier).

### 2.6 Darwin options (`darwin.py`)

#### `DarwinInterruptionLevel(Enum)`
`PASSIVE="passive"`, `ACTIVE="active"`, `TIME_SENSITIVE="timeSensitive"` (requires Time Sensitive Notifications capability on iOS), `CRITICAL="critical"` (requires Apple entitlement/approval, app entitlement `com.apple.developer.usernotifications.critical-alerts` in pyproject `[tool.flet.ios.entitlement]`/macOS, and user critical-alert authorization via `request_permissions(critical=True)`).

#### `DarwinOptions(@ft.value kw_only)`
- `sound: str | None = None` (bundle sound file name; requires `present_sound`; `None` with sound enabled uses default; Apple format/duration limits).
- `badge_number: Annotated[int | None, V.ge(0)] = None` (0 clears; requires badge auth).
- `subtitle: str | None = None`.
- `thread_identifier: str | None = None` (groups in Notification Center).
- `interruption_level: DarwinInterruptionLevel | None = None` (iOS 15+/macOS 12+).
- `critical_sound_volume: Annotated[float | None, V.between(0.0, 1.0)] = None` (critical alerts only; iOS 12+/macOS 10.14+; needs critical entitlement/auth).
- `attachments: list[str] | None = None` (local device file paths; iOS 10+/macOS 10.14+; must be accessible and accepted media formats).
- `present_alert: bool | None = None` (older presentation option; newer use banner/list).
- `present_badge: bool | None = None`.
- `present_sound: bool | None = None` (foreground sound; `None` inherits enabled default; `False` and no custom sound suppresses background notification sound per upstream note; explicit unrecognized sound falls back to system sound).
- `present_banner: bool | None = None` (iOS 14+/macOS 11+).
- `present_list: bool | None = None` (iOS 14+/macOS 11+).

### 2.7 Linux options (`linux.py`)

#### `LinuxUrgency(Enum)`: `LOW="low"`, `NORMAL="normal"`, `CRITICAL="critical"`.
#### `LinuxCategory(Enum)`: `DEVICE="device"`, `DEVICE_ADDED="device.added"`, `DEVICE_ERROR="device.error"`, `DEVICE_REMOVED="device.removed"`, `EMAIL="email"`, `EMAIL_ARRIVED="email.arrived"`, `EMAIL_BOUNCED="email.bounced"`, `IM="im"`, `IM_ERROR="im.error"`, `IM_RECEIVED="im.received"`, `NETWORK="network"`, `NETWORK_CONNECTED="network.connected"`, `NETWORK_DISCONNECTED="network.disconnected"`, `NETWORK_ERROR="network.error"`, `PRESENCE="presence"`, `PRESENCE_OFFLINE="presence.offline"`, `PRESENCE_ONLINE="presence.online"`, `TRANSFER="transfer"`, `TRANSFER_COMPLETE="transfer.complete"`, `TRANSFER_ERROR="transfer.error"`.
#### `LinuxOptions(@ft.value kw_only)`
- `icon: str | None = None` (theme icon name or absolute device file path; `file://` recognized as file-icon source).
- `sound: str | None = None` (desktop sound theme name).
- `category: LinuxCategory | None = None`.
- `urgency: LinuxUrgency | None = None`.
- `timeout: Annotated[ft.DurationValue | None, non_negative_duration(-1)] = None` (ms ints; `None` or `-1` uses server timeout; `0` requests no expiry; server may ignore).
- `resident: bool | None = None` (retain after action invoked; requires persistence support).
- `transient: bool | None = None` (bypass history/persistence).
- `silent: bool | None = None` (suppress sounds).
- `action_key_as_icon_name: bool | None = None` (show action buttons as icons; action id read as theme icon name; title becomes accessible label).

### 2.8 Web options (`web.py`)

#### `WebDirection(Enum)`: `AUTO="auto"`, `LEFT_TO_RIGHT="leftToRight"`, `RIGHT_TO_LEFT="rightToLeft"`.
#### `WebOptions(@ft.value kw_only)`
- `direction: WebDirection | None = None`
- `badge_url: str | None = None`
- `icon_url: str | None = None`
- `image_url: str | None = None`
- `lang: str | None = None` (BCP 47 tag)
- `require_interaction: bool | None = None`
- `silent: bool | None = None`
- `renotify: bool | None = None` (replacement with same id/tag may alert again)
- `timestamp: datetime | None = None` (display metadata only; aware preserves instant; naive interpreted in Python host local timezone)

### 2.9 Windows options (`windows.py`)

#### `WindowsScenario(Enum)`: `REMINDER="reminder"`, `ALARM="alarm"`, `INCOMING_CALL="incomingCall"`, `URGENT="urgent"`.
#### `WindowsDuration(Enum)`: `SHORT="short"`, `LONG="long"`.
#### `WindowsSound(Enum)`: `DEFAULT="default"`, `SILENT="silent"`, `IM="im"`, `MAIL="mail"`, `REMINDER="reminder"`, `SMS="sms"`, `ALARM_1`..`ALARM_10`, `CALL_1`..`CALL_10` (alarm/call sounds loop with `loop_sound`).
#### `WindowsProgress(@ft.value kw_only)`
- `status: Annotated[str, V.non_empty()]`
- `value: Annotated[int, V.ge(0), V.le_field("max")] = 0`
- `max: Annotated[int, V.gt(0)] = 100`
- `indeterminate: bool = False`
- `title: str | None = None`
- `label: str | None = None`
#### `WindowsOptions(@ft.value kw_only)`
- `header: str | None = None` (groups notifications; fixed header id `"header"`, no activation args)
- `sound: WindowsSound | None = None`
- `loop_sound: bool | None = None` (loops only for alarm/reminder/incoming_call scenarios or long duration; use with alarm/call sounds)
- `duration: WindowsDuration | None = None`
- `scenario: WindowsScenario | None = None`
- `timestamp: datetime | None = None` (display override; naive interpreted as Python host local timezone)
- `subtitle: str | None = None`
- `progress: WindowsProgress | None = None`
- `images: list[str] | None = None` (URI strings accessible to Windows, e.g. `file:///...`; default placement/empty alt)
- `bindings: dict[str, str] | None = None` (substitution values for named bindings)

### 2.10 Events (`events.py`)

- `NotificationEvent(ft.Event[ft.EventControlType], dataclass kw_only)`: `id: int | None = None`, `payload: str | None = None`. Delivered to `Notifications.on_tap`; action buttons deliver `NotificationActionEvent`. `control` is emitting service.
- `NotificationActionEvent(NotificationEvent[ft.EventControlType])`: adds `action_id: str`, `input: str | None = None`. Delivered to `on_action`. Windows also returns input values in inherited `data` mapping keyed by action id.

### 2.11 Exceptions (`exceptions.py`)

- `NotificationException(ft.FletException)` — base for notification failures; also raised as-is for unmapped platform codes (`"<code>: <message>"`).
- `NotificationUnsupportedPlatformException(NotificationException, ft.FletUnsupportedPlatformException)` — operation not available on current platform.
- `NotificationInitializationException(NotificationException)` — backend could not initialize; message describes cause; service retries on next method call.
- `NotificationInvalidArgumentException(NotificationException, ValueError)` — invalid argument value.
- `NotificationPermissionException(NotificationException)` — platform refused for lack of permission (e.g. exact alarm without access).
- Bridge mapping (`_BRIDGE_ERRORS`): `unsupported_platform`, `initialization_failed`, `invalid_argument`, `permission_denied`, `operation_failed` -> corresponding classes; unknown/missing code becomes plain `NotificationException(text)`.

### 2.12 Validation/scheduling helpers (behavioral API constraints)

- `validation.validate_notification_id`: 32-bit signed integer range `[-2**31, 2**31-1]`.
- `validation.validate_non_empty`: rejects empty strings by arg name.
- `validation.validate_arguments`: recursively validates dataclasses against `V` field rules and nested list/tuple/dict values; wraps `ValueError` as `NotificationInvalidArgumentException("<Class>: ...")`.
- `validation.non_negative_duration(*special)`: `DurationValue` must not be negative except special millisecond values (used for Linux timeout allowing `-1`).
- `scheduling.build_schedule_args`: accepts `datetime|timedelta`; timedelta must be > 0 future delay; delay encoded as microsecond duration; datetime encoded as ISO + `utc_offset_seconds` + `timezone` (ZoneInfo key only); passes `match_components`, `schedule_mode`.
- `scheduling.build_periodic_args`: accepts `RepeatInterval | ft.DurationValue | int ms`; rejects other types; custom duration/ints must be >= 60000 ms.

### 2.13 Flutter bridge behavior (important semantics/edge cases)

`extension.dart`: registers `NotificationsService` for control type `"Notifications"`.

`notifications.dart` key behaviors:
- Idempotent initialization (`_ensureInitialized` / `_initFuture`); retries after failure. Web unavailable backend: `request_permissions`/`are_notifications_enabled` return `False`, other calls throw unsupported platform `"this browser can't show notifications"`.
- Reinitializes when initialization properties change (`android_default_icon`, `windows_app_name`, `windows_app_user_model_id`, `windows_guid`).
- Initializes timezone database (`flutter_timezone` + `timezone`) for scheduling; on failure falls back silently (scheduled times fallback to UTC/local handling caveats). Windows identity resolved/launcher registered (packaged app launch activation) unless custom `windows_guid` set.
- Apple action categories persisted in `SharedPreferencesAsync` under key `flet_notifications_darwin_categories`; loaded/restored and re-registered as needed; category id is stable hash of action specs.
- Response handling: live service receives responses; if no live service response is queued. Background isolate entry `notificationResponseBackground` is `@pragma('vm:entry-point')`, registers Dart plugins, queues response. Queue stored in SharedPreferencesAsync keys prefixed `flet_notifications_queue_` (out of `ft.SharedPreferences` namespace), replayed oldest-first; unreadable entries removed; delivery stops/retains remaining if service disposed.
- Launch details replayed once per process (`_launchReplayComplete`), with duplicate suppression for Android launch-response delivered both live and via launch details.
- Windows launch payload encodes notification id/payload/action id as JSON launch arguments; decode distinguishes body click vs action and restores ids/payload/input.
- Dispatch methods bridge to plugin: `show/cancel/cancel_all/schedule/periodically_show/cancel_all_pending/get_pending/create_channel/delete_channel/get_channels/start_foreground_service/update_windows_progress/stop_foreground_service/request_permissions/can_schedule_exact_alarms/request_exact_alarm_permission/are_notifications_enabled/open_settings/get_active/request_full_screen_intent/has_notification_policy_access/request_notification_policy_access/create_channel_group/delete_channel_group`.
- `delete_channel_group` exists in Dart bridge but there is no Python wrapper method named `delete_channel_group` in `notifications.py` (Python has `create_channel_group` only) — see gaps.
- Permission behavior: web uses `WebFlutterLocalNotificationsPlugin` support/permissionStatus/request; Android requests notification permission; iOS/macOS request alert/sound/badge/critical/provisional; Windows/Linux return true.
- `are_notifications_enabled`: web checks granted; Android `areNotificationsEnabled`; iOS/macOS enabled or provisional; Windows/Linux true.
- Foreground service: Android only; rejects id 0; parses start type (default sticky) and foreground service types.
- Channel creation: inline channel in notification details is created/updated before show/schedule/periodic/foreground start (`_ensureAndroidChannel`).
- Windows progress update returns `false` when not found.

`utils/details.dart`: maps `options.android/ios/macos/linux/windows/web` keys. **This confirms Flutter supports `windows` and `web` option keys even though Python `NotificationOptions` dataclass only declares `android/ios/macos/linux`.**

`platforms/android.dart`: default channel id `flet_notifications`, default name `Notifications`; parses channel/sound/importance/priority/visibility/group/category/schedule/service types; builds AndroidNotificationDetails including actions/inputs/style/progress/group/timestamps/chronometer/LED/color/timeout/full-screen/tag/badge/shortcut/subText/additionalFlags.
`platforms/android_styles.dart`: parses big_text/big_picture/inbox/messaging styles and bitmap/icon sources (drawable/file/bytes/content URI; notification bitmaps reject content URI).
`platforms/windows.dart`: action launch arguments JSON encoding; header fixed id `header`; audio/duration/scenario/progress/images/bindings; inputs separate elements for Windows; action activation behavior dismiss.
`platforms/darwin.dart`: category identifier stable FNV-1a hash of action specs; background action prefix; persists/round-trips category specs; maps interruption/presentation/attachments/thread/category/input/auth/destructive/foreground.
`platforms/linux.dart`: default action name "Open"; icon/sound/category/urgency/timeout/resident/transient/silent/actions/actionKeyAsIconName.
`platforms/web.dart`: direction/badge/icon/image/lang/requireInteraction/silent/renotify/timestamp and action list.
`responses/responses.dart`: queues responses in SharedPreferencesAsync (`flet_notifications_queue_*`), background isolate entrypoint; Windows launch argument decoding restores action/payload/id; Darwin background action id prefix stripped; event routing (`tap`/`action`), includes `data` map for Windows input values.
`utils/errors.dart`: exception codes `unsupported_platform|initialization_failed|invalid_argument|permission_denied|operation_failed` serialized as `"<code>: <message>"`.

## 3. Current app usage (FFmpeg codebase)

Search scope: `src/` and `tests/` for `flet_notifications` / `Notifications(`.

### Production usage
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/services/notification_service.py`
  - `:10-28` module docstring: states facts used (service registers on construction; re-posting `show(id=...)` updates in place; `only_alert_once` advances progress without re-alerting; `start_foreground_service` reuses same id and is Android-only; `stop_foreground_service` removes notification; action taps on `on_action(action_id)`; Python not run in background isolate so actions must use `foreground=True`; worker threads never touch bridge; every call degrades to log line).
  - `:30-66` imports/constants/helpers: uses `OP_LABELS`; constants `FGS_ID=1`, `DONE_ID=2`, `CHANNEL="jobs"`, `CHANNEL_NAME="Jobs"`, `ICON="ic_stat_ffmpegav"`, `_MIN_INTERVAL=0.5`; `_is_android(page)` gates to Android/Android TV and non-web.
  - `:69-87` `mount()`: lazy imports `flet_notifications as ftn`; constructs `ftn.Notifications(android_default_icon=ICON)`; wires `on_action`/`on_tap`; appends to `page.services` if missing. Missing package/logging fallback.
  - `:89-95` `request_permission()`: calls `request_permissions()`.
  - `:97-118` `_options(progress)`: builds `AndroidOptions` with inline `NotificationChannel(id=CHANNEL,name=CHANNEL_NAME,importance=LOW)`, `silent=True`, `only_alert_once=True`, `ongoing=True`, `progress=progress`. `_actions()`: creates `Cancel` and `Exit` `NotificationAction`s with `cancel_notification=True, foreground=True`.
  - `:121-162` `update(body, percent, force=False)`: Android-only gated; throttled by `_MIN_INTERVAL`; builds `AndroidProgress(value=clamped int percent,max=100)` or None; first time calls `start_foreground_service(...)` with `STICKY` start type and `SPECIAL_USE` foreground service type; subsequent calls `show(...)` to same `FGS_ID` to update in place.
  - `:164-172` `update_job(job, queued=0)`: formats `"{OpLabel}: {name} — {pct:.0f}%"` (+ queued suffix) and delegates to `update`.
  - `:174-197` `finished(job, queued=0)`: Android-only; if queued jobs remain, returns (hands service to next job). Stops foreground service when active, then posts completion `show` on `DONE_ID` with payload `job:{id}`, body done/failed, `AndroidOptions(channel=CHANNEL, auto_cancel=True)`.
  - `:199-209` `stop()`: stops foreground service if active and cancels `DONE_ID`.
  - `:211-226` `are_enabled()` / `open_settings()`: wrappers around `Notifications.are_notifications_enabled()` and `open_settings()` (used for settings UI affordance per tests/contract naming).
  - `:229-276` action/tap handling: `_on_action` dispatches `cancel` -> `_cancel_and_report()` (runs cancel callback then updates "Cancelling…"), `exit` -> `_exit_app()` (cancel, stop service, Android process kill via pyjnius fallback to `os._exit(0)`). Tap opens jobs via callback.

### Test usage
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests/test_notifications.py`
  - `:35-89` fake `flet_notifications` module with `Notifications` fake and minimal AndroidOptions/NotificationChannel/AndroidProgress/NotificationAction/Importance/Service enums.
  - `:92-134` contract tests: missing package is no-op; progress posts cancel+exit actions and SPECIAL_USE sticky foreground service; second update uses `show` in place; off-Android no-op.
  - `:136-167` cancel action invokes callback; finished stops service and posts completion result with payload/body.
  - `:169-177` queued-next-job handoff does not stop/post done.
  - `:189-215` asserts pyproject Android declarations/res dir/icon files/dependency present.
  - `:217-223` regression guard for `queue.active_jobs()` call style in `main.py`.

### Android packaging/config usage (related to notifications)
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/pyproject.toml`: dependency `flet-notifications==1.1.2` (`[project.dependencies]`); `[tool.flet.android] res_dir="android_res"`; permissions include `WAKE_LOCK`, `POST_NOTIFICATIONS`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_SPECIAL_USE`; foreground service declaration for `com.dexterous.flutterlocalnotifications.ForegroundService` with `foregroundServiceType="specialUse"` and property `android.app.PROPERTY_SPECIAL_USE_FGS_SUBTYPE`.
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/android_res/drawable-*/ic_stat_ffmpegav.png` exists for all densities (asserted by test).

## 4. Gaps / opportunities (relative to installed 1.1.2 capabilities)

### Currently used (narrow but correct core)
Used: service construction (`android_default_icon`), `mount` into `page.services`, `on_action`/`on_tap`, `request_permissions()`, `start_foreground_service(...)`, in-place `show(...)` updates, `stop_foreground_service()`, `cancel()`, `are_notifications_enabled()`, `open_settings()`, Android-only gating, `AndroidOptions` (`channel`, `silent`, `only_alert_once`, `ongoing`, `progress`, `auto_cancel` on completion), inline `NotificationChannel` (id/name/importance LOW), `AndroidProgress`, `NotificationAction` (cancel/exit, foreground, cancel_notification), `AndroidServiceStartType.STICKY`, `AndroidForegroundServiceType.SPECIAL_USE`, payload for completion tap routing.

### Not used / available for fuller media-studio UX
- **Permission/state UX**: no use of `request_permissions` result/args beyond default call; no iOS/macOS-specific permission kinds exposure (`critical/provisional/alert/sound/badge`) if ever cross-platform; no `open_settings()` surfaced in UI from notification-specific flow (wrapper exists but only as helper; confirm UI wiring separately); no handling of denied-permission path except logs.
- **Action-rich completion**: completion notification only has payload/tap; no actions like Open/Share/Retry/Show in folder/Delete temp. `NotificationAction` supports platform-specific behaviors (`destructive`, `require_authentication`, `input` for reply, `icon` not in API but text actions supported; foreground/background semantics).
- **Tap/action routing**: tap handler opens jobs generically; payload carries `job:{id}` but not parsed for deep-link to specific job/result. No `on_action` data/input handling.
- **Progress semantics**: uses determinate progress only; no indeterminate state for unknown-duration phases; no title/body updates for queued count beyond text; no `sub_text`, `ticker`, `category=PROGRESS/TRANSPORT/SERVICE`, `color/colorized`, `large_icon`, `badge_number`, `timeout_after`, `visibility`, `chronometer` (`uses_chronometer`/`chronometer_count_down`/`show_timestamp`/`timestamp`) which could show elapsed/remaining for long transcodes.
- **Channel strategy**: single inline channel `jobs` LOW created implicitly; no explicit `create_channel()` lifecycle, no channel migration/versioning strategy, no separate channels for active progress vs completion vs errors/reminders (different importance/sound/badge), no `delete_channel()` cleanup, no `get_channels()` inspection. No channel groups (`create_channel_group`; no `delete_channel_group` Python wrapper exposed, but Dart supports it).
- **Foreground service controls**: always `STICKY` + `SPECIAL_USE`; no `AndroidServiceStartType` choice (e.g. not-sticky/redeliver) or matching policy to actual work lifecycle; no `service_types` adaptation/documentation-driven checks. No explicit handling for `start_foreground_service` failure/permission issues beyond log.
- **Android advanced notification features**: no `AndroidStyle` (BigText for ffmpeg error/log excerpt, BigPicture for thumbnail, Inbox for batch queue summary, Messaging not relevant), no `group`/summary for multiple concurrent jobs, no `tag` namespacing, no `shortcut_id`, no `full_screen_intent` (probably not appropriate), no `delete_intent` equivalent (not exposed), no custom `sound`/vibration/LED (channel-level constraints noted), no `AndroidAudioAttributesUsage` tuning, no visibility/category beyond default.
- **Scheduling/reminders**: no `schedule()`/`periodically_show()` for delayed reminders (e.g. "resume queued jobs", maintenance) where appropriate; no `cancel_all_pending()`/`get_pending()` management. Would need platform/capability gating and exact-alarm UX (`can_schedule_exact_alarms`/`request_exact_alarm_permission`) if exact modes used.
- **Query/observability**: no `get_active()` or `get_pending()` diagnostics; no `get_channels()` settings/debug view.
- **Windows support**: no Windows-specific options/progress updates (`WindowsOptions`, `update_windows_progress`) even though wrapper/service is Android-gated by design. `NotificationOptions` Python type lacks `windows`/`web` fields (Dart accepts them) — cross-platform extension would require raw dict wiring or API awareness.
- **Web support**: no `WebOptions` (icons/badge/image/lang/require_interaction/renotify/timestamp/silent) and no web permission UX; `NotificationOptions` lacks `web` field.
- **Linux/Darwin options**: no `LinuxOptions`/`DarwinOptions` exposure in app use; no Darwin interruption/thread/badge/sound/attachment controls.
- **Dismiss/cancel semantics**: no explicit `cancel_all()` on app shutdown policy; completion uses fixed IDs (`FGS_ID`/`DONE_ID`) which is simple but limits multiple concurrent result notifications/history.
- **Error/action payload structure**: payload is plain string; no structured schema/versioning for future actions.
- **Exact alarm / DND / full-screen/policy APIs**: unused (`can_schedule_exact_alarms`, `request_exact_alarm_permission`, `has_notification_policy_access`, `request_notification_policy_access`, `request_full_screen_intent_permission`) — only relevant for scheduled alarm/reminder or DND-bypass channel scenarios.
- **Background-response model**: app assumes foreground action (`foreground=True`) which matches docs; no explicit handling for replayed background action on next init beyond normal `on_action` callback (should be safe but worth deliberate UX).
- **API surface mismatch**: Dart bridge implements `delete_channel_group`; Python API does not expose it (possible upstream omission / version-specific gap).

### Risks / caveats evidenced by source
- Android exact alarms require manifest permission + user settings; revoked access cancels future exact alarms.
- Android 8+ channel sound/vibration/importance immutable after creation; need new channel id for changed behavior.
- Reposted immediate notification identity on Android can involve tag; app does not use tags.
- `start_foreground_service` requires manifest service+permissions+FGS type matching actual work; SPECIAL_USE requires subtype property and Play review considerations (already configured in pyproject).
- Windows identity/AUMID/GUID behavior sticky until app exit; some Windows removal/query behaviors depend on MSIX identity.
- Linux/Web cannot open settings via this API; Linux action/tap after close not delivered; web permission requires user gesture/secure context.
- `NotificationOptions` Python dataclass omits `windows` and `web` fields while Dart parser supports those keys (cross-platform options would be awkward through typed API).

## 5. Sources consulted

- Installed source (authoritative): all files listed above under `.venv/lib/python3.14/site-packages/flet_notifications/` and `.venv/lib/python3.14/site-packages/flutter/flet_notifications/`, plus dist metadata/RECORD/license.
- Flet docs page (reference): https://flet.dev/docs/services/notifications/ (not fetched in depth here; installed 1.1.2 source + metadata used as authoritative behavior).
- Upstream repo path (from metadata): https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-notifications
- Flutter plugin backing: https://pub.dev/packages/flutter_local_notifications (version from pubspec: ^22.3.1).