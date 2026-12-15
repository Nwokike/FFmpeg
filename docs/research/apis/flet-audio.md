# flet-audio 1.1.2 — API mapping (installed source of truth)

## Header

| Field | Value |
|---|---|
| Package | `flet-audio` 1.1.2 (`flet_audio` module) |
| PyPI summary | "Provides audio integration and playback in Flet apps." |
| Install path (source read) | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_audio/` |
| Dist-info | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_audio-1.1.2.dist-info/` (`METADATA`, `RECORD`, `WHEEL`, `top_level.txt`, `licenses/LICENSE`, `REQUESTED`) |
| Upstream repo (METADATA Project-URL) | `https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-audio` |
| Documentation (METADATA / README) | `https://flet.dev/docs/services/audio/` |
| Issues | `https://github.com/flet-dev/flet/issues` |
| License | Apache-2.0 (`License-Expression: Apache-2.0`; `flet_audio-1.1.2.dist-info/licenses/LICENSE`, Apache License 2.0 text) |
| Requires | Python `>=3.10`, `flet==1.1.2` (METADATA `Requires-Dist: flet==1.1.2`) |
| Wheel | `py3-none-any` (`flet_audio-1.1.2.dist-info/WHEEL`) |

### Files read (exhaustive)

Python package (`site-packages/flet_audio/`):
- `__init__.py` (exports)
- `audio.py` (`Audio` service/control)
- `types.py` (`ReleaseMode`, `AudioState`, `AudioFocus`, `AudioContext`, event dataclasses)

Dist-info (`site-packages/flet_audio-1.1.2.dist-info/`):
- `METADATA`
- `RECORD`
- `WHEEL`
- `top_level.txt`
- `licenses/LICENSE`

Bundled Flutter extension (present in venv; RECORD lists them under `flutter/flet_audio/...`, actual files read from `site-packages/flutter/flet_audio/`):
- `flutter/flet_audio/pubspec.yaml`
- `flutter/flet_audio/lib/src/extension.dart`
- `flutter/flet_audio/lib/src/audio.dart`
- `flutter/flet_audio/lib/src/utils/audio.dart`
- (RECORD also lists `flutter/flet_audio/lib/flet_audio.dart`, not separately needed for API mapping)

Runtime introspection (venv Python): `inspect.signature`/annotations/dataclass fields for `Audio`, `AudioContext`, events, enums; `ft.Duration` fields; `ft.DurationValue`.

### Platform support / backing

- Declared platform support (README/METADATA + Flet docs): Windows ✅, macOS ✅, Linux ✅, iOS ✅, Android ✅, Web ✅.
- Flutter plugin backing: `audioplayers: ^6.6.0` (`flutter/flet_audio/pubspec.yaml`). Dart extension registers service type `"Audio"` (`extension.dart:createService`).
- Linux caveat (README/docs): only available in the **full** desktop client (`FLET_DESKTOP_FLAVOR=full` / `desktop_flavor = "full"`). Default light client fails calls like `play()` with `Timeout waiting for invoke method listener`. Full client needs GStreamer and (because it also contains Video) `libmpv`; README lists Debian/Ubuntu package guidance and GStreamer troubleshooting.
- Web caveat (docs example note): autoplay does not work in Chrome/Edge (works in desktop/mobile/Safari). Historical web issue exists in search results (issue #6184) — not re-verified here beyond source/docs.
- Mobile audio-context scope (docs/source): `AudioContext` applies on Android/iOS; other platforms ignore it. On iOS context applies to the whole app (last-applied wins across `Audio` instances). On Android focus belongs to each player.

## 2. Exhaustive API inventory

### Module exports (`flet_audio/__init__.py`)

Exports: `Audio`, `AudioContext`, `AudioDurationChangeEvent`, `AudioFocus`, `AudioPositionChangeEvent`, `AudioState`, `AudioStateChangeEvent`, `ReleaseMode`.

### `Audio` (`flet_audio/audio.py`, `@ft.control("Audio")`, extends `ft.Service`)

`Audio` is a Flet `Service` (MRO: `Audio -> Service -> BaseControl -> object`). Control name is declared by decorator `@ft.control("Audio")`; Flutter side matches `case "Audio"`.

Constructor (dataclass/inspect signature; all audio-specific args are positional-or-keyword in field order, followed by kw-only `data/key/ref` from base):

| Param | Type | Default | Notes |
|---|---:|---:|---|
| `src` | `str \| bytes \| None` | `None` | URL/local asset-file path, base64 string, or raw bytes. Can be unset and assigned later; while unset `play()`, `resume()`, `seek()` raise (`_requireSource`). Supported formats: see audioplayers troubleshooting link in docstring. |
| `autoplay` | `bool` | `False` | Starts playing as soon as control added to page. Doc note: works desktop/mobile/Safari; does not work in Chrome/Edge. |
| `volume` | `int \| float` (`ft.Number`) | `1.0` | Amplitude 0.0 (mute) .. 1.0 (max), linear interpolation. Dart applies only when value changed and in [0,1]. |
| `balance` | `int \| float` (`ft.Number`) | `0.0` | Stereo balance: `-1` left full/right silent, `1` right full/left silent, `0` equal. Dart applies only when changed and in [-1,1] and `!kIsWeb` (balance not applied on web). |
| `playback_rate` | `int \| float` (`ft.Number`) | `1.0` | Playback rate. Ideally set at construction. Docs: iOS/macOS limits 0.5x..2x; Android SDK >= 23. |
| `release_mode` | `ReleaseMode` | `ReleaseMode.RELEASE` | Resource behavior on completion/stop (see enum). |
| `context` | `AudioContext \| None` | `None` | Mobile (Android/iOS) audio focus/silent-mode config; ignored on other platforms. Default when `None`: `respect_silence=False`; focus default depends on platform (Android `DUCK_OTHERS`, iOS `GAIN`). On iOS context is app-wide (last applied wins; another Audio's applied context can override). Changing context after source set on Android re-prepares source (restarts playing from beginning); changing to `GAIN` stops that audio until `resume()`. Setting back to `None` after being set applies defaults. Permission caveat: `android.permission.MODIFY_AUDIO_SETTINGS` causes device audio mode reset to normal / speakerphone off (also happens once at app start whether or not set). |
| `on_loaded` | `ControlEventHandler[Audio] \| None` | `None` | Fires when audio loaded/buffered. (Dart triggers `"loaded"` after source preparation/settings; also after reload path.) |
| `on_duration_change` | `EventHandler[AudioDurationChangeEvent] \| None` | `None` | Fires as soon as duration available (may take time for remote/buffered). |
| `on_state_change` | `EventHandler[AudioStateChangeEvent] \| None` | `None` | Fires on player state changes. Caveats: on Android/iOS does not fire when another app pauses this audio, nor on Android when phone call rings (last reported remains `PLAYING`; `get_current_position` stops advancing; `resume()` plays again). On iOS, LOOP reports `COMPLETED` each restart while still playing. |
| `on_position_change` | `EventHandler[AudioPositionChangeEvent] \| None` | `None` | Fires on position changes; continuously updates ~every 1s while playing. Caveats: Android stops firing while something else pauses audio (e.g. phone call / focus loss); iOS stops firing once LOOP restarts for first time. |
| `on_seek_complete` | `ControlEventHandler[Audio] \| None` | `None` | Fires when seek completes. |
| `data` (kw-only, base) | `Any` | `None` | BaseControl data payload. |
| `key` (kw-only, base) | `KeyValue \| None` | `None` | Base control key. |
| `ref` (kw-only, base InitVar) | `Ref[BaseControl] \| None` | `None` | Base control ref. |

No `on_error` property/event exists (verified by inspect and by tests in this repo: `tests/test_m8_phone_truth.py::test_audio_kwargs_match_installed_flet_audio`).

#### Public methods (async; invoke Flutter service methods)

| Method | Signature | Behavior (source) |
|---|---|---|
| `play` | `async def play(self, position: ft.DurationValue = 0)` | Starts playback from `position` (default beginning). `DurationValue = Duration | int` (ms int accepted per Flet typing). Raises if no `src` set. |
| `pause` | `async def pause(self)` | Pauses current playback; `resume()` continues from paused point. Cancels a `play`/`resume`/`autoplay` still waiting for audio to load. |
| `resume` | `async def resume(self)` | Resumes paused/stopped audio. Raises if no `src` set. |
| `release` | `async def release(self)` | Releases media-player resources; fetched/buffered again on source change or `play`/`resume`/`seek`. Audio still loading is released once loaded. Cancels pending `play`/`resume`/`autoplay` waiting for load. |
| `seek` | `async def seek(self, position: ft.DurationValue)` | Moves cursor to desired position. Raises if no `src` set; also throws if source cleared during wait (Dart). |
| `get_duration` | `async def get_duration(self) -> Optional[ft.Duration]` | Returns playback duration; available once duration known (may take time for remote/non-local). |
| `get_current_position` | `async def get_current_position(self) -> Optional[ft.Duration]` | Returns current playback position. |

Inherited/base methods present (not audio-specific): `before_event`, `before_update`, `build`, `did_mount`, `get_data_channel`, `init`, `is_isolated`, `update`, `will_unmount`, plus internal `_invoke_method`.

#### Flutter-side behavior details worth knowing (source: `flutter/flet_audio/lib/src/audio.dart`, `utils/audio.dart`)

- Service init registers invoke method listener and subscribes to audioplayers streams: `onDurationChanged` -> triggers `"duration_change"` `{duration}` and caches duration; `onPlayerStateChanged` -> triggers `"state_change"` `{state: state.name}` and tracks iOS ducking; `onPositionChanged` -> triggers `"position_change"` `{position}` rounded to whole seconds (`/1000 round *1000`) unless it is the final duration millisecond; `onSeekComplete` -> triggers `"seek_complete"`.
- `update()` resolves `src` via `control.getSrc("src")`; empty/missing src pauses existing playback (does not release, so web can replay same src). Supports URL/file/bytes sources; bytes compared by content (`listEquals`) to detect change. Source changes increment `_sourceVersion` and cancel stale preparations/autoplay. Applies audio context before source; re-applies volume/balance/playback_rate after source load (web media element can reset rate). Triggers `loaded` after successful source apply and autoplays if current control `autoplay` is true and request not superseded.
- `play/resume/seek` wait for source preparation; if source load failed or was released, reloads source/settings then proceeds. `pause`/`release` invalidate pending playback requests (`_playbackVersion++`).
- Completed-state handling: on `play`, if completed and release mode is RELEASE (default) it re-prepares source; seeks only for non-zero requested position. On `seek` while completed+RELEASE, re-prepares source to avoid hanging on seek completion.
- `release()` is deferred until current source preparation completes (avoids broken load state on iOS/Android timeout behavior).
- `get_duration` / `get_current_position` return values from underlying audioplayers `AudioPlayer` (Dart `Duration?`), bridged through Flet invoke result.
- Audio context parsing (`utils/audio.dart:parseAudioContext`): default focus is `duckOthers` on Android mobile, `gain` on other platforms when not specified; `respect_silence` default false. Extension sets Android global default context at startup (`ensureInitialized`) so an Audio with no context never has to apply one later (avoids resetting device audio mode/speakerphone on Android when applying context).
- iOS ducking workaround (`IosDucking`): when using `duckOthers` on iOS, session can remain lowered after playback; implementation swaps to `mixWithOthers` when idle to end lowering without interrupting other apps, and restores before next play.
- Dispose cancels subscriptions, disposes player, removes iOS ducking tracking.

### `AudioContext` (`flet_audio/types.py`, `@ft.value(kw_only=True)`, dataclass)

How an `Audio` interacts with device/other audio. Applies Android/iOS only; ignored elsewhere. On iOS applies to whole app (last-applied wins).

| Field | Type | Default | Notes |
|---|---:|---:|---|
| `focus` | `AudioFocus \| None` | `None` | Sharing mode. `None` => Android `DUCK_OTHERS` (app audios play together), iOS `GAIN`. |
| `respect_silence` | `bool` | `False` | Whether audio follows device silent mode. On Android plays as ringtone and follows ringer volume instead of media volume. iOS cannot combine `respect_silence=True` with `focus=DUCK_OTHERS` or `MIX_WITH_OTHERS` (per docs/source warnings). |

### `AudioFocus` (`enum.Enum`)

| Member | Value | Meaning / platform notes |
|---|---|---|
| `GAIN` | `"gain"` | Plays as only audio. Android: other playing audio including another same-app `Audio` paused and does not auto-resume; on iOS interrupts other apps and does not auto-resume. If app already played audio, takes effect as soon as context applied (even before play). Best for music players. |
| `DUCK_OTHERS` | `"duckOthers"` | Lowers other apps' audio while playing. Android: another same-app `Audio` keeps its own volume; some apps may pause instead of duck for speech; other apps stay lowered while this audio paused until released or finishes after resuming. iOS: other apps return to volume once no app `Audio` is playing; an Audio paused by something else still counts as playing until paused/released/finished-after-resume. iOS warning: cannot combine with `respect_silence`. |
| `MIX_WITH_OTHERS` | `"mixWithOthers"` | Plays over other audio, unaffected. Android: nothing else pauses this audio, but Android still mutes during phone ringing while position keeps advancing. Best for short sound effects. iOS warning: cannot combine with `respect_silence`. |

### `ReleaseMode` (`enum.Enum`)

| Member | Value | Meaning |
|---|---|---|
| `RELEASE` | `"release"` | Default. Frees all resources on completion (as if `release()` auto-called). Buffered audio/native player released; replay works but reloads from scratch (remote re-downloaded) with delay. Best for rare replay / low memory. Android: lets resource-intensive media player go. iOS/macOS: behaves like `release()`. |
| `LOOP` | `"loop"` | Restarts from beginning on completion continuously; keeps resources buffered. Best for background music. Never auto-releases; free via source change or `release()`. |
| `STOP` | `"stop"` | Stops on completion but keeps resources buffered/intact; replay is immediate (no reload/redownload) at cost of memory while idle. Best for frequent replay / short effects. |

### `AudioState` (`enum.Enum`)

| Member | Value |
|---|---|
| `STOPPED` | `"stopped"` |
| `PLAYING` | `"playing"` |
| `PAUSED` | `"paused"` |
| `COMPLETED` | `"completed"` |
| `DISPOSED` | `"disposed"` |

Notes: `DISPOSED` exists in source enum and is used defensively by this app's fallback type (`src/screens/result_screen.py`), but docs page text primarily describes state-change behavior around PLAYING/COMPLETED. Dart forwards `state.name` from audioplayers.

### Event classes (`flet_audio/types.py`, dataclasses extending `ft.Event["Audio"]`)

Common inherited `Event` fields (inspect): `name: str`, `data: Any | None`, `control: EventControlType` (the `Audio` control).

| Class | Fields | Notes |
|---|---|---|
| `AudioDurationChangeEvent` | `duration: ft.Duration` | Duration becomes available; may be delayed for remote/buffered source. Dart sends `{"duration": duration}`. |
| `AudioPositionChangeEvent` | `position: int` | Current playback position in milliseconds. Dart rounds to 1000ms steps while playing; emits final duration ms at end. |
| `AudioStateChangeEvent` | `state: AudioState` | Current player state. |

`ft.Duration` (Flet type, inspected): fields `microseconds/milliseconds/seconds/minutes/hours/days: int = 0` (dataclass). `DurationValue` alias is `Duration | int`.

## 3. Current app usage (FFmpeg repo)

### Actual `flet_audio` usage

| File:line | API used | Purpose |
|---|---|---|
| `src/screens/audio_screen.py:30` | `from flet_audio import Audio` | Optional import; sets `_HAS_AUDIO_PLAYER`. |
| `src/screens/audio_screen.py:203-217` | `Audio(src=..., on_state_change=..., on_loaded=...)`, `page.services.append(player)`, `player.balance = float(value)` (property set) | Audition player for source file: hear pan/tempo without re-encoding. Tracks playing/ready state. Balance used for left/center/right audition pan. |
| `src/screens/audio_screen.py:224-244` | `await player.release()`, service removal from `page.services` | Cleanup audition player on unmount/switch. |
| `src/screens/audio_screen.py:205-206` (comment) | (non-use note) | Explicitly avoids nonexistent `on_error` kwarg. |
| `src/screens/result_screen.py:51-55` | `from flet_audio import Audio, AudioState, ReleaseMode` (+ fallback stubs when import fails) | Result preview player imports. Fallback defines minimal `AudioState`/`ReleaseMode` values used by UI refs. |
| `src/screens/result_screen.py:304-327` | `Audio(src=..., release_mode=ReleaseMode.STOP, on_state_change=..., on_loaded=..., on_position_change=..., on_duration_change=...)` | Audio output preview: play/seek UI, position/duration tracking, completed-state tracking. |
| `src/screens/result_screen.py:330-339` | `page.services.append(player)` / construction error handling | Mounts audio preview service; fallback when construction fails. |
| `src/screens/result_screen.py:301-303` (comment) | (non-use note) | Explicitly avoids nonexistent `on_error` kwarg. |
| `tests/test_previews.py:149-159` | `Audio`, `ReleaseMode` construction; sets `release_mode`, `balance`, `playback_rate` | Contract test for fields/properties existing. |
| `tests/test_m8_phone_truth.py:162-180` | `inspect.signature(flet_audio.Audio.__init__)`; asserts no `on_error`, requires `src/on_state_change/on_loaded/release_mode`; scans source for `Audio(...on_error...)` | Regression guard for installed flet-audio API shape. |

### flet-audio-adjacent but not `flet_audio` API usage

- `src/screens/capture_screen.py:69` imports `Audio as AudioPlayer` from `flet_audio_recorder` (different package) for recording playback meter — not `flet_audio`.
- `src/screens/capture_screen.py:63,945-957` and `tests/test_capture_helpers.py:73` use `flet_audio_recorder` config types.

### Observed usage patterns

- Service lifecycle is manual: create `Audio(...)`, `page.services.append(player)`, later `await player.release()` and remove from `page.services` (both screens). This matches package note to keep a live reference.
- State is read defensively (`getattr(e, "state", None)`, string/value normalization in audition screen; enum comparison in result screen).
- Result screen uses `ReleaseMode.STOP` for preview (keeps buffer for immediate replay/seek behavior after completion) and handles completed-state replay logic.
- Position UI uses `AudioPositionChangeEvent.position` (ms int) and `AudioDurationChangeEvent.duration.in_milliseconds`.

## 4. Gaps / opportunities (relative to current app usage)

### Used today

- `Audio` construction with `src`, `release_mode`, `on_loaded`, `on_state_change`, `on_position_change`, `on_duration_change`.
- Property assignment: `balance` (audio studio audition), `release_mode`/`playback_rate` only in tests (not product flow).
- Service mount/release lifecycle.

### Not used / underused (real API surface)

| API | Current status | Realistic FFmpeg-app opportunity / note |
|---|---|---|
| `play(position=...)` | Not used | Start preview/audition from a chosen timestamp (e.g. "preview from current waveform/trim cursor", "play from detection point"). Position accepts `Duration` or ms int. |
| `pause()` / `resume()` | Not used by inspected flet_audio screens (result screen uses video player controls / custom flow; audition sets state but no explicit transport shown in inspected excerpt) | Explicit transport controls for audio preview/audition; pause on screen hide/background. |
| `seek(position)` | Not used | Scrubber/seek bar for result audio and audition; jump to markers (silence/loudness/chapters) after analysis. Must handle "no src" / loading state. |
| `get_duration()` / `get_current_position()` | Not used | On-demand duration/position sync (e.g. after seek complete, or when position events are sparse). Useful fallback because position events are throttled/rounded to 1s by Dart implementation and have platform caveats. |
| `on_seek_complete` | Not used | Re-enable scrubber / finalize pending seek UI state; trigger post-seek position refresh. |
| `autoplay` | Not used | Optional "auto-preview output" after job completion / auto-audition on file load (but web Chrome/Edge limitation). |
| `volume` | Not used | Preview/audition volume slider independent of system volume; mute toggle. |
| `playback_rate` | Only test-covered | Audition tempo/speed preview (0.5x-2x useful; iOS/macOS limited to 0.5-2.0, Android SDK>=23). Good for speech/transcription review; do not present as export-time effect. |
| `balance` | Used in audio studio audition | Also useful in result audio preview for channel check; expose as accessible L/R/C control with reset. Note balance is not applied on web by Dart implementation. |
| `release_mode=LOOP` | Only test-covered | Loop preview for short SFX/ringtones/trimmed segments. LOOP has platform caveats: iOS reports COMPLETED on each restart and position-change stops firing after first restart; resources never auto-release. |
| `release_mode=RELEASE` / `STOP` semantics | `STOP` used in result | Keep `STOP` where instant replay/scrub matters; use `RELEASE` for one-shot previews to reduce memory. Be aware RELEASE reloads/re-downloads source for replay. |
| `AudioContext` / `AudioFocus` / `respect_silence` | Not used | Mobile media-studio UX: set `AudioContext(focus=AudioFocus.GAIN)` for foreground "music/player" preview that should pause other audio; keep default/`DUCK_OTHERS` for mix-friendly audition; `MIX_WITH_OTHERS` for short UI/effect previews. `respect_silence=True` can honor silent/ringer mode (Android uses ringer volume) but cannot combine with DUCK_OTHERS/MIX_WITH_OTHERS on iOS. Also note Android `MODIFY_AUDIO_SETTINGS` caveat and app-wide iOS context behavior. |
| `src` as bytes/base64/late assignment | Not used (file/URL paths used) | Could preview in-memory generated audio (e.g. tiny probe tone) without temp file; can assign `src` after user pick. Must keep reference and handle load errors/state. |
| `on_loaded` for readiness gating | Used partially | Disable transport/seek until loaded; show buffering state; read `get_duration()` after load. |
| `AudioState` values (`STOPPED/PAUSED/COMPLETED/DISPOSED`) | Partial (playing/completed checks) | Drive richer UI: show replay when COMPLETED+STOP/RELEASE, show disabled/error when DISPOSED, handle STOPPED after release. |
| Error-path behavior | No `on_error` API | Current code correctly avoids `on_error`. For robustness, surface failures via state changes/timeouts around async calls (`play/seek` can throw when src missing or load fails), and log `release()`/service detach failures (already mostly done). |

### Platform/behavior constraints to design around

- No waveform/PCM stream/level-meter API is exposed by flet-audio 1.1.2; waveform/true peak visualization would need FFmpeg-generated data or a different component.
- Position updates are coarsened to 1-second ticks in Dart and can pause under platform focus/loop conditions; don't rely on them for frame-accurate editing.
- `balance` is ignored on web; playback-rate limits differ on Apple platforms.
- `context` is mobile-focused (Android/iOS); on iOS it is app-global and has incompatible combinations (`respect_silence` with DUCK_OTHERS/MIX_WITH_OTHERS).
- Linux needs full desktop flavor + GStreamer/libmpv runtime deps.
- Service reference must remain alive; app already follows this pattern.

## Evidence sources

- Installed source: `flet_audio/__init__.py`, `flet_audio/audio.py`, `flet_audio/types.py`.
- Installed metadata: `flet_audio-1.1.2.dist-info/METADATA`, `RECORD`, `WHEEL`, `top_level.txt`, `licenses/LICENSE`.
- Bundled Flutter extension: `flutter/flet_audio/pubspec.yaml`, `flutter/flet_audio/lib/src/extension.dart`, `flutter/flet_audio/lib/src/audio.dart`, `flutter/flet_audio/lib/src/utils/audio.dart` (site-packages/flutter path).
- Flet docs (web, cross-check): `https://flet.dev/docs/services/audio`, `https://flet.dev/docs/services/audio/types/audiocontext`, `https://flet.dev/docs/services/audio/types/audiofocus`, `https://flet.dev/docs/services/audio/types/releasemode`.
- App usage: `src/screens/audio_screen.py`, `src/screens/result_screen.py`, `tests/test_previews.py`, `tests/test_m8_phone_truth.py` (and recorder-only refs in `src/screens/capture_screen.py`, `tests/test_capture_helpers.py`).
