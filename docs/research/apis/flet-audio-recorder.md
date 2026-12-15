# flet-audio-recorder 1.1.2 — API mapping

## 1. Header

- **Package**: `flet-audio-recorder` 1.1.2 (`flet-audio-recorder-1.1.2.dist-info/METADATA`).
- **Summary**: "Adds audio recording support to Flet apps."
- **License**: Apache-2.0 (`METADATA` `License-Expression: Apache-2.0`; `dist-info/licenses/LICENSE`, Apache License 2.0 full text).
- **Requires**: Python `>=3.10`, runtime dep `flet==1.1.2` (`METADATA`).
- **Install path (this workspace venv)**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_audio_recorder/`
- **Dist-info**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_audio_recorder-1.1.2.dist-info/` (`METADATA`, `RECORD`, `WHEEL`, `licenses/LICENSE`, `top_level.txt`, `INSTALLER`, `REQUESTED`).
- **Bundled Flutter extension**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_audio_recorder/` (`pubspec.yaml`, `lib/flet_audio_recorder.dart`, `lib/src/extension.dart`, `lib/src/audio_recorder.dart`, `lib/src/utils/audio_recorder.dart`).
- **Upstream repo/tag (from METADATA / README)**: `https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-audio-recorder` (monorepo path); issues `https://github.com/flet-dev/flet/issues`; docs `https://flet.dev/docs/services/audiorecorder/`.
- **Flutter plugin backing**: `record` (Dart package) — `pubspec.yaml` declares `record: ^7.1.0`; README says "It is based on the [record](https://pub.dev/packages/record) Flutter package." The Dart implementation imports `package:record/record.dart` and uses `AudioRecorder`, `RecordConfig`, `RecordState`, `AudioEncoder`, `InputDevice`, `AndroidRecordConfig`/`AndroidAudioSource`, `IosRecordConfig`/`IosAudioCategoryOption`.
- **Files read (all source files)**:
  - `flet_audio_recorder/__init__.py` (28 lines) — exports.
  - `flet_audio_recorder/audio_recorder.py` (194 lines) — `AudioRecorder` service control.
  - `flet_audio_recorder/types.py` (435 lines) — enums/dataclasses/events/configs.
  - `flet_audio_recorder-1.1.2.dist-info/METADATA` (62 lines incl. README).
  - `flet_audio_recorder-1.1.2.dist-info/RECORD` (12 entries).
  - `flet_audio_recorder-1.1.2.dist-info/licenses/LICENSE` (Apache-2.0).
  - `flutter/flet_audio_recorder/pubspec.yaml` (24 lines).
  - `flutter/flet_audio_recorder/lib/flet_audio_recorder.dart` (3 lines, export).
  - `flutter/flet_audio_recorder/lib/src/extension.dart` (15 lines).
  - `flutter/flet_audio_recorder/lib/src/audio_recorder.dart` (492 lines) — Dart service implementation.
  - `flutter/flet_audio_recorder/lib/src/utils/audio_recorder.dart` (72 lines) — config/enum parsing.
- **Platform support (README/METADATA/docs)**: Windows ✅, macOS ✅, Linux ✅, iOS ✅, Android ✅, Web ✅. Linux note: encoding depends on `fmedia` per package README; Flet docs / record package note Linux uses `parecord`, `pactl`, and `ffmpeg` (record 7.x platform details). The package README's Linux note is terse ("encoding is provided by fmedia which must be installed separately") while upstream `record` 7.2.0 docs list `parecord/pactl/ffmpeg` — treat as platform/runtime dependency nuance; installed package README is authoritative for this package's stated requirement.

## 2. Exhaustive API inventory (installed 1.1.2, source of truth)

### 2.1 Module export surface (`__init__.py`)

`__init__.py` re-exports and declares `__all__` for: `AndroidAudioSource`, `AndroidRecorderConfiguration`, `AudioEncoder`, `AudioRecorder`, `AudioRecorderConfiguration`, `AudioRecorderState`, `AudioRecorderStateChangeEvent`, `AudioRecorderStreamEvent`, `AudioRecorderUploadEvent`, `AudioRecorderUploadSettings`, `InputDevice`, `IosAudioCategoryOption`, `IosRecorderConfiguration` (lines 1-28).

### 2.2 `AudioRecorder` (`audio_recorder.py`)

- **Declaration**: `@ft.control("AudioRecorder") class AudioRecorder(ft.Service)` (line 21-22). Inherits Flet `Service` (control/service, not a visual control).
- **Docstring**: records audio from device; supports different encoders and config such as noise suppression, echo cancellation, and more (lines 23-29).

#### Constructor / dataclass-style fields (control properties)

Signature (runtime introspected): `(self, configuration: AudioRecorderConfiguration = <factory>, on_state_change: EventHandler[AudioRecorderStateChangeEvent] | None = None, on_upload: EventHandler[AudioRecorderUploadEvent] | None = None, on_stream: EventHandler[AudioRecorderStreamEvent] | None = None, *, data: Any = None, key: KeyValue | None = None, ref: Ref | None = None) -> None`.

- `configuration: AudioRecorderConfiguration = field(default_factory=lambda: AudioRecorderConfiguration())` (lines 31-36). "The default configuration of the audio recorder."
- `on_state_change: Optional[ft.EventHandler[AudioRecorderStateChangeEvent]] = None` (lines 38-41). "Called when recording state changes."
- `on_upload: Optional[ft.EventHandler[AudioRecorderUploadEvent]] = None` (lines 43-46). "Called when streaming upload progress or errors are available."
- `on_stream: Optional[ft.EventHandler[AudioRecorderStreamEvent]] = None` (lines 48-53). "Called when a raw `AudioEncoder.PCM16BITS` recording chunk is available."

Inherited `Service`/control args observed by introspection: `data`, `key`, `ref`.

#### Methods

All methods are `async` and delegate to `self._invoke_method(...)` (Flet control bridge). No `dispose()` override in Python; lifecycle handled by Flet service/control framework and Dart side.

1. `start_recording(self, output_path: Optional[str] = None, configuration: Optional[AudioRecorderConfiguration] = None, upload: Optional[AudioRecorderUploadSettings] = None) -> bool` (lines 55-122).
   - Behavior:
     - Computes `is_streaming = upload is not None or self.on_stream is not None` (line 96).
     - Validates: if not streaming and not web and no `output_path`, raises `ValueError("output_path must be provided on platforms other than web")` (lines 97-98).
     - On desktop non-web (`self.page.platform.is_desktop() and not self.page.web`) resolves `output_path = os.path.abspath(output_path)` (lines 100-101).
     - Chooses `effective_configuration = configuration if configuration is not None else self.configuration` (lines 103-105).
     - Validates streaming encoder: if streaming and `effective_configuration.encoder != AudioEncoder.PCM16BITS`, raises `ValueError("Streaming recordings require AudioEncoder.PCM16BITS as encoder.")` (lines 106-109).
     - Invokes Dart method `start_recording` with args `{output_path, configuration, upload}` and returns bool result (lines 111-118).
   - Doc notes: if neither `upload` nor `on_stream` is used, `output_path` required on non-web. When streaming use `PCM16BITS`; emitted/uploaded chunks contain raw PCM16 data and may need wrapping (e.g. WAV) to be directly playable. `upload` can be URL from `Page.get_upload_url`.
   - Returns: `True` if started, `False` otherwise.
   - Raises: `ValueError` for missing non-web output path in non-streaming mode; `ValueError` for non-PCM16BITS streaming.

2. `is_recording(self) -> bool` (lines 120-127). Invokes `is_recording`.

3. `stop_recording(self) -> Optional[str]` (lines 129-138). Invokes `stop_recording`. Returns local file path where audio saved, a Blob URL on web, or `None` when streaming (`upload` or `on_stream` set).

4. `cancel_recording(self)` (lines 140-145). Invokes `cancel_recording`. Cancels current recording.

5. `resume_recording(self)` (lines 147-152). Invokes `resume_recording`. Resumes paused recording.

6. `pause_recording(self)` (lines 154-159). Invokes `pause_recording`. Pauses ongoing recording.

7. `is_paused(self) -> bool` (lines 161-168). Invokes `is_paused`.

8. `is_supported_encoder(self, encoder: AudioEncoder) -> bool` (lines 170-180). Invokes `is_supported_encoder` with `{"encoder": encoder}`.

9. `get_input_devices(self) -> list[InputDevice]` (lines 182-191). Invokes `get_input_devices`; converts returned map (`{id: label, ...}`) into `[InputDevice(id=device_id, label=label) ...]`.

10. `has_permission(self) -> bool` (lines 193-194+). Invokes `has_permission`. Doc: checks if app has permission to record audio, requesting it if needed; returns `True` if already granted or granted after request, `False` otherwise.

### 2.3 Types / enums / events (`types.py`)

#### `AudioRecorderState` (Enum, str values)
- `STOPPED = "stopped"` — stopped/not recording.
- `RECORDING = "recording"` — currently recording.
- `PAUSED = "paused"` — paused, can be resumed.

#### `AudioRecorderStateChangeEvent` (`@dataclass`, extends `ft.Event["AudioRecorder"]`)
- Payload for `AudioRecorder.on_state_change`.
- Fields: inherited Event fields (`name: str`, `data: Any | None = None`, `control`) plus `state: AudioRecorderState` (required).

#### `AudioRecorderUploadEvent` (`@dataclass`, extends `ft.Event["AudioRecorder"]`)
- Payload for `AudioRecorder.on_upload` for uploads started with `start_recording()`.
- Fields: `file_name: Optional[str] = None` (from `AudioRecorderUploadSettings.file_name`), `progress: Optional[float] = None` (0.0-1.0; docs note total size unknown until recording stops, so `bytes_uploaded` is usually best progress indicator while active), `bytes_uploaded: Optional[int] = None`, `error: Optional[str] = None`.

#### `AudioRecorderStreamEvent` (`@dataclass`, extends `ft.Event["AudioRecorder"]`)
- Payload for raw recording stream chunks delivered by `AudioRecorder.on_stream`.
- Fields: `chunk: bytes` (raw `PCM16BITS` audio bytes), `sequence: int` (incremental chunk number), `bytes_streamed: int` (total bytes delivered through `chunk` so far).

#### `AudioEncoder` (Enum)
- `AACLC = "aacLc"` — AAC Low Complexity.
- `AACELD = "aacEld"` — AAC Enhanced Low Delay.
- `AACHE = "aacHe"` — AAC High Efficiency.
- `AMRNB = "amrNb"` — AMR Narrow Band.
- `AMRWB = "amrWb"` — AMR Wide Band.
- `OPUS = "opus"`.
- `FLAC = "flac"`.
- `WAV = "wav"`.
- `PCM16BITS = "pcm16bits"` — PCM 16-bit depth.

#### `AndroidAudioSource` (Enum)
- `DEFAULT_SOURCE = "defaultSource"`
- `MIC = "mic"`
- `VOICE_UPLINK = "voiceUplink"`
- `VOICE_DOWNLINK = "voiceDownlink"`
- `VOICE_CALL = "voiceCall"`
- `CAMCORDER = "camcorder"` (tuned for video recording, orientation matches camera if available)
- `VOICE_RECOGNITION = "voiceRecognition"`
- `VOICE_COMMUNICATION = "voiceCommunication"` (VoIP-tuned)
- `REMOTE_SUBMIX = "remoteSubMix"`
- `UNPROCESSED = "unprocessed"` (raw/unprocessed if available else behaves like default)
- `VOICE_PERFORMANCE = "voicePerformance"` (live performance/karaoke real-time)

#### `AndroidRecorderConfiguration` (`@ft.value` dataclass)
- `use_legacy: bool = False` — use Android `MediaRecorder`; legacy is stability-oriented while advanced recorder (default) unlocks additional features.
- `mute_audio: bool = False` — mute all audio streams (alarms/music/ring etc.) during recording; restored after stop and stays current state on pause/resume.
- `manage_bluetooth: bool = True` — try to start Bluetooth SCO headset connection.
- `audio_source: AndroidAudioSource = AndroidAudioSource.DEFAULT_SOURCE` — defines physical source and recording configuration; most of the time use `DEFAULT_SOURCE` or `MIC`.

#### `IosAudioCategoryOption` (Enum)
- `MIX_WITH_OTHERS = "mixWithOthers"`
- `DUCK_OTHERS = "duckOthers"`
- `ALLOW_BLUETOOTH = "allowBluetooth"`
- `DEFAULT_TO_SPEAKER = "defaultToSpeaker"`
- `INTERRUPT_SPOKEN_AUDIO_AND_MIX_WITH_OTHERS = "interruptSpokenAudioAndMixWithOthers"` (iOS 9.0+)
- `ALLOW_BLUETOOTH_A2DP = "allowBluetoothA2DP"` (iOS 10.0+)
- `ALLOW_AIRPLAY = "allowAirPlay"` (iOS 10.0+)
- `OVERRIDE_MUTED_MICROPHONE_INTERRUPTION = "overrideMutedMicrophoneInterruption"` (iOS 14.5+)

#### `IosRecorderConfiguration` (`@ft.value` dataclass)
- `options: list[IosAudioCategoryOption] = default_factory(lambda: [IosAudioCategoryOption.DEFAULT_TO_SPEAKER, IosAudioCategoryOption.ALLOW_BLUETOOTH, IosAudioCategoryOption.ALLOW_BLUETOOTH_A2DP])` — optional audio behaviors.

#### `InputDevice` (`@ft.value` dataclass)
- `id: str` — ID used to select device on platform.
- `label: str` — label text representation.

#### `AudioRecorderConfiguration` (`@ft.value` dataclass)
- `encoder: AudioEncoder = AudioEncoder.WAV` — requested output format/encoder.
- `suppress_noise: bool = False` — try to negate input noise if available; may lower recording volume.
- `cancel_echo: bool = False` — try to reduce echo if available; may lower recording volume.
- `auto_gain: bool = False` — try to auto-adjust recording volume in limited range if available; may lower recording volume.
- `channels: int = 2` — number of channels (`1` mono, `2` stereo); most platforms accept at most 2.
- `sample_rate: int = 44100` — samples per second if applicable.
- `bit_rate: ft.Number = 128000` — bits per second if applicable.
- `device: Optional[InputDevice] = None` — device to be used for recording; `None` selects default device.
- `android_configuration: AndroidRecorderConfiguration = field(default_factory=AndroidRecorderConfiguration)` — Android-specific config.
- `ios_configuration: IosRecorderConfiguration = field(default_factory=IosRecorderConfiguration)` — iOS-specific config.

#### `AudioRecorderUploadSettings` (`@ft.value` dataclass)
- Python source (lines 401-435) defines:
  - `upload_url: str` — destination URL, e.g. from `Page.get_upload_url`.
  - `method: str = "PUT"` — HTTP method for uploading streamed bytes.
  - `headers: Optional[dict[str, str]] = None` — HTTP headers sent with upload request.
  - `file_name: Optional[str] = None` — friendly name reported in upload events.
- Doc: upload settings for streaming recordings; uploads started by `start_recording` send raw `PCM16BITS` bytes and do not add a playable container such as WAV.

### 2.4 Dart/Flutter implementation details (behavioral source of truth for runtime)

`extension.dart` (`Extension.createService`): creates `AudioRecorderService` when `control.type == "AudioRecorder"` (lines 6-14).

`utils/audio_recorder.dart`:
- `parseAudioEncoder` maps string case-insensitively to `record` `AudioEncoder` (default fallback supported).
- `parseAndroidAudioSource` case-insensitive.
- `parseAndroidRecordConfig` defaults: `audioSource=defaultSource`, `manageBluetooth=true`, `muteAudio=false`, `useLegacy=false`.
- `parseIosRecordConfig` maps `options` list through `parseIosAudioCategoryOption`, drops nulls.
- `parseRecordConfig` defaults: `autoGain=false`, `bitRate=128000`, `encoder=wav`, `echoCancel=false`, `noiseSuppress=false`, `numChannels=2`, `device=null`, `sampleRate=44100`, `androidConfig=AndroidRecordConfig()`, `iosConfig=IosRecordConfig()`.

`audio_recorder.dart` (`AudioRecorderService`):
- `init()`: creates `record.AudioRecorder()`, subscribes to `recorder.onStateChanged()` and forwards as control event `state_change` with mapped values `RecordState.record -> "recording"`, `pause -> "paused"`, `stop -> "stopped"` (lines 31-57).
- `start_recording`:
  - Parses config/upload/stream flag (`control.hasEventHandler("stream")`).
  - Only proceeds if config parsed and `recorder.hasPermission()` is true (line 67-68).
  - If `upload != null || stream`, uses `_startStreamingRecording(config, upload, stream)`.
  - Otherwise prepares output path and calls `recorder.start(config, path: path)`.
  - Returns `false` when config missing or no permission (line 82).
- Output path preparation (`_prepareOutputPath`): on web returns `outputPath ?? ""`; on non-web returns `null` for missing/empty path; otherwise resolves absolute file and creates parent dirs recursively (`file.parent.create(recursive: true)`) then returns absolute path. This confirms Python doc about desktop relative paths and missing parent dir creation (actual creation happens in Dart for file mode; Python also absolutizes desktop path before invoke).
- `stop_recording`: if streaming session active, calls `recorder.stop()` then awaits `_streamSession.completed.future` and returns `null`; else returns `await recorder.stop()` (path/blob URL) (lines 84-95).
- `cancel_recording`: cancels active streaming session first (`_cancelStreamingRecording("Recording cancelled")`) then `await recorder.cancel()` (lines 96-102).
- `resume_recording` / `pause_recording` delegate to recorder.
- `is_supported_encoder` parses encoder and returns `recorder.isEncoderSupported(encoder)`.
- `is_paused`, `is_recording`, `has_permission` delegate.
- `get_input_devices` returns `Map<id, label>` from `recorder.listInputDevices()`.
- Unknown method throws.
- `dispose()`: cancels state subscription, cancels record stream subscription, disposes streaming session, disposes recorder, removes invoke listener.

Streaming implementation:
- `_startStreamingRecording` cancels previous lingering session, builds upload config, builds chunked `http.StreamedRequest` (method default PUT uppercased, headers applied), creates `_StreamingSession`.
- Calls `recorder.startStream(config)`; emits initial upload event (`progress=0.0, bytesUploaded=0`) when uploading.
- On each audio chunk: increments `bytesSent`, adds chunk to upload sink, emits upload event (`bytesUploaded` only) and/or stream event (`chunk`, `sequence` starting at 1, `bytes_streamed`).
- On stream error: emits upload error event (if uploading) and cancels streaming recording.
- On done: finalizes streaming recording.
- Starts upload request after subscription wiring (`session.startUpload()` uses `request.send()`).
- On start exception: emits upload error (if uploading), completes/discards session, returns `false`.
- `_finishStreamingRecording`: closes upload sink, awaits response; for 2xx..204 emits final upload event (`progress=1.0`, bytesUploaded); otherwise reads response body and emits error with status/body; on exception emits error; always completes/cancels subscription/resets state.
- `_cancelStreamingRecording`: cancels stream subscription, closes sink, emits upload error (`Recording cancelled` default), completes and clears session.
- Upload URL resolution: relative URL is resolved against current Flet page URI scheme/host/port/path/query; absolute URL used verbatim.
- `_UploadConfig.fromMap` reads `upload_url`, `method` (default `PUT`, uppercased), `headers` (map string->string), `file_name`.
- `_StreamingSession` tracks `stream`, `uploadConfig`, `request`, `completed` completer, `responseFuture`, `bytesSent`, sequence counter.

Notable runtime/contract details from Dart/Python combined:
- Permission gate is enforced in Dart before start/stream (`hasPermission()`); Python has no pre-check.
- Streaming can be triggered by `upload` arg OR by presence of `on_stream` handler.
- For streaming sessions, `stop_recording()` returns `None` (Python doc matches).
- Stream chunks are `Uint8List` raw PCM bytes (Dart) surfaced as `bytes` in Python event.
- Upload progress events during recording include `bytes_uploaded` but no `progress`; final success emits `progress: 1.0`.
- Python-side `start_recording` validates streaming encoder == PCM16BITS before invoking Dart; Dart itself does not re-check this.
- `AudioRecorderUploadSettings` in Python includes `method/headers/file_name` (confirmed by runtime introspection/source) and Dart parses them; this is richer than the short web doc snippet but consistent with actual package code.
- No `on_state_change` event is emitted manually for start/pause/resume/stop calls except through underlying `record` package state stream.

## 3. Current app usage (FFmpeg repo)

### 3.1 Where used

- `src/main.py:44-51` — optional import: `from flet_audio_recorder import AudioRecorder`; sets `_HAS_RECORDER`.
- `src/main.py:400-407` — constructs `AudioRecorder()` and registers as page service (`page.services.append(audio_recorder)`) when available; logs warning on failure; passes as `services.audio_recorder`.
- `src/screens/capture_screen.py:63-67` — optional import of `AudioEncoder`, `AudioRecorderConfiguration` (module-level aliases to `None` on ImportError).
- `src/screens/capture_screen.py:78-87` — design note/constants: direct file mode, no PCM streaming wired (`on_stream` stays `None`, no live level meter); `_PCM_RATE_CHANNELS = {"studio": (44100, 2), "voice": (16000, 1)}`; `_MAX_RECORD_SEC = 1200`.
- `src/screens/capture_screen.py:173-188` — unmount cleanup: if recording, `await rec.is_recording()` then `await rec.cancel_recording()`; clears `rec.on_stream = None`; resets paused flag.
- `src/screens/capture_screen.py:332` — mic fallback permission check uses `rec.has_permission()` when permission handler lacks microphone request support.
- `src/screens/capture_screen.py:829-853` — `_codec_for()` maps app codec names to `AudioEncoder.WAV/OPUS/AACLC/FLAC`; `_load_mic_devices()` calls `rec.get_input_devices()` and stores `(id, label)`.
- `src/screens/capture_screen.py:855-878` — `_finish_mic()` stops ticker, calls `rec.stop_recording()`, prefers returned path else saved output path, validates file exists/size > 100 bytes before finalizing capture; on finally clears `on_stream`, resets recording/paused/busy.
- `src/screens/capture_screen.py:880-1018` — `_toggle_mic()` main recording flow:
  - guards availability/config class; toggles stop when already recording.
  - checks microphone permission (permission handler path or recorder fallback).
  - just-in-time `await rec.has_permission()` check.
  - chooses encoder from UI (`pcm16/opus/aac/flac`) via `_codec_for`; probes `rec.is_supported_encoder(enc)` and falls back to WAV on unsupported/failure.
  - computes format params: WAV uses preset rate/channels (`studio` 44100/2, `voice` 16000/1) ext wav bit_rate 128000; opus 48000/2/opus/96000; flac 44100/2/flac/0; else (aac) 44100/2/m4a/128000.
  - forces direct-file mode (`rec.on_stream = None`).
  - builds `AudioRecorderConfiguration` with encoder/channels/sample_rate/bit_rate and DSP flags `suppress_noise/cancel_echo/auto_gain`; optionally sets `device`.
  - conditionally configures Android: if voice preset, imports `AndroidRecorderConfiguration` and `AndroidAudioSource` and sets `audio_source=VOICE_RECOGNITION`.
  - conditionally configures iOS: sets `IosRecorderConfiguration(options=[ALLOW_BLUETOOTH, DEFAULT_TO_SPEAKER])`.
  - retries with bare config (`encoder/channels/sample_rate/bit_rate` only) on `TypeError` for older plugin builds.
  - uses bare filename via `unique_temp_name(...)` (workaround for Dart path-resolution behavior) and stores expected cache path.
  - calls `rec.start_recording(output_path=recording_name, configuration=cfg)`.
  - handles start exception/false result; post-start checks `rec.is_recording()` and reports "mic may be in use" if false.
  - sets recording state and starts ticker.
- `src/screens/capture_screen.py:1019-1043` — `_pause_mic()` toggles `resume_recording()`/`pause_recording()`, reads `is_paused()`, updates UI and ticker.
- `src/core/permissions.py:33-48` — comment mentions mic fallback uses `AudioRecorder.has_permission()`; no direct import/use.
- `tests/test_capture_helpers.py:72-96` — validates config surface (`AudioRecorderConfiguration` accepts encoder/channels/sample_rate/bit_rate/DSP booleans; checks `AudioEncoder.FLAC` exists).

### 3.2 APIs currently used

Used directly by app code:
- `AudioRecorder` class (construct/register service).
- `AudioRecorder.start_recording(output_path=..., configuration=...)` (file mode only).
- `AudioRecorder.stop_recording()`.
- `AudioRecorder.cancel_recording()`.
- `AudioRecorder.has_permission()`.
- `AudioRecorder.is_recording()`.
- `AudioRecorder.is_supported_encoder()`.
- `AudioRecorder.get_input_devices()`.
- `AudioRecorder.pause_recording()`.
- `AudioRecorder.resume_recording()`.
- `AudioRecorder.is_paused()`.
- `AudioRecorder.on_stream` (set to `None` only; no handler attached).
- `AudioRecorderConfiguration` (encoder/channels/sample_rate/bit_rate/suppress_noise/cancel_echo/auto_gain/device; fallback bare config).
- `AudioEncoder` values used: `WAV`, `OPUS`, `AACLC`, `FLAC` (PCM16BITS not used).
- `AndroidRecorderConfiguration`, `AndroidAudioSource.VOICE_RECOGNITION` (conditional import/use).
- `IosRecorderConfiguration`, `IosAudioCategoryOption.ALLOW_BLUETOOTH`, `IosAudioCategoryOption.DEFAULT_TO_SPEAKER` (conditional import/use).

### 3.3 APIs present but unused

- `AudioRecorder` constructor event/config wiring in app code: `on_state_change`, `on_upload` never set; `configuration` default never customized at construction (config passed per start).
- `start_recording(upload=...)` / streaming upload path completely unused.
- `on_stream` event handling unused (explicitly disabled).
- `AudioEncoder.PCM16BITS` unused (and therefore no PCM stream/WAV-wrap flow).
- `AudioEncoder.AACELD`, `AACHE`, `AMRNB`, `AMRWB` unused.
- `AndroidRecorderConfiguration` fields unused except `audio_source` (no `use_legacy`, `mute_audio`, `manage_bluetooth` exposure).
- Most `AndroidAudioSource` values unused (only `VOICE_RECOGNITION`; no MIC/DEFAULT_SOURCE explicit selection, CAMCORDER, VOICE_COMMUNICATION, UNPROCESSED, etc.).
- Most `IosAudioCategoryOption` values unused (no MIX_WITH_OTHERS, DUCK_OTHERS, ALLOW_AIRPLAY, INTERRUPT_SPOKEN_AUDIO_AND_MIX_WITH_OTHERS, OVERRIDE_MUTED_MICROPHONE_INTERRUPTION; ALLOW_BLUETOOTH_A2DP not set though plugin default includes it).
- `AudioRecorderConfiguration` defaults/fields not surfaced: `bit_rate` only set for some modes, but no user control; no explicit `sample_rate`/channels choices beyond preset; no device UI selection workflow beyond loading IDs; no Android/iOS config UI.
- `InputDevice` type imported/used indirectly only as returned objects; no richer device UX.
- `AudioRecorderState`, `AudioRecorderStateChangeEvent` unused.
- `AudioRecorderUploadSettings`, `AudioRecorderUploadEvent` unused.
- `cancel_recording()` is only used in unmount cleanup (not exposed as user action during active recording).
- No use of `is_paused()`/`is_recording()` for state reconciliation beyond local start/pause flows.

## 4. Gaps / opportunities for full utilization (capture/mic flow)

High-value, evidence-based opportunities (mapped to current capture screen behavior):

1. **Expose encoder capability matrix in UI** (`is_supported_encoder` already available): pre-probe all encoders (`WAV/OPUS/AACLC/AACELD/AACHE/AMRNB/AMRWB/FLAC/PCM16BITS`) per platform/device session and disable unsupported chips. Current code probes only selected encoder and falls back to WAV (`capture_screen.py:906-917`).
2. **Real device selection UX** (`get_input_devices`, `InputDevice.id/label`): app already loads devices (`_load_mic_devices`) but the recording flow only passes `mic_device` if set; expose picker and refresh (including Bluetooth/headset changes). Consider storing selected device id/label.
3. **State-driven UI via `on_state_change`** (`AudioRecorderState*`): subscribe to recorder state changes instead of only local booleans; reconciles external interruptions/cancellations and makes pause/resume/stop robust.
4. **Live PCM stream / waveform / level meter** (explicitly noted as not wired): set `on_stream`, record with `AudioEncoder.PCM16BITS` in a streaming mode, compute amplitude/visual waveform from `AudioRecorderStreamEvent.chunk` (raw PCM16 bytes, sequence/bytes_streamed available). This is the main missing "full utilization" feature for mic UX; docs confirm PCM16BITS is required for streaming.
5. **Streaming-to-file (WAV container) pipeline**: for PCM stream mode, wrap raw PCM16 chunks into WAV when a playable file is needed (docs give this pattern). Could preserve live meter and produce final artifact.
6. **Pause/resume/cancel UX completeness**: pause/resume exists; cancel is only unmount cleanup. Add explicit "discard/cancel recording" action using `cancel_recording()` and surface state transitions.
7. **Android-specific capture controls**: expose `AndroidRecorderConfiguration` options already modeled by plugin — `audio_source` (voice/camcorder/unprocessed/voice_communication etc.), `manage_bluetooth`, `mute_audio`, `use_legacy` for problematic devices. Current app only sets `VOICE_RECOGNITION` for voice preset.
8. **iOS-specific capture controls**: expose `IosAudioCategoryOption` choices. Current app hardcodes `[ALLOW_BLUETOOTH, DEFAULT_TO_SPEAKER]` but omits plugin default `ALLOW_BLUETOOTH_A2DP` and other options (mix/duck/AirPlay/interruption override) that may matter for capture scenarios.
9. **Config surface exposure**: allow sample rate / channels / bit rate / DSP toggles to be user-visible where meaningful; current code hardcodes rates/bitrates per codec and always passes DSP booleans from state but has limited preset strategy.
10. **Upload/streaming-to-server (optional)**: `AudioRecorderUploadSettings` + `on_upload` support direct PCM16 chunk upload (PUT/POST, headers, file_name, progress/bytes_uploaded/error). Not needed for local-only capture flow, but relevant if cloud capture/transcription is added; must honor "raw PCM16 bytes, no container" contract.
11. **Better post-start validation / error mapping**: app already checks `is_recording()` after start; could also listen for `on_state_change` and report encoder/device-specific failures more precisely.
12. **Path/return semantics**: keep current workaround for Dart path handling (pass bare filename) but also capture/inspect `stop_recording()` returned path/Blob URL; on web this is required. Current flow assumes local file path exists.

## 5. Notes / constraints to carry into implementation

- `start_recording()` raises `ValueError` if non-web non-streaming call lacks `output_path` (Python) and Dart also returns `false` when output path is missing on non-web.
- `start_recording()` raises `ValueError` when streaming is requested with encoder != `PCM16BITS`.
- Streaming means either `upload` is provided or `on_stream` handler is set.
- `stop_recording()` returns `None` for streaming sessions; non-streaming returns local path or web Blob URL.
- `has_permission()` may request permission (doc and Dart call `hasPermission()`), so call it from user-initiated flow.
- `get_input_devices()` maps platform device IDs/labels; Python returns `list[InputDevice]`.
- DSP flags (`suppress_noise/cancel_echo/auto_gain`) are best-effort and may lower volume (per type docs).
- Android `use_legacy` trades features for stability; `mute_audio` affects other audio streams and is restored on stop but remains on pause/resume.
- iOS options have OS-version caveats (some options iOS 9+/10+/14.5+ per enum docs).
- Package README states Linux encoding provided by `fmedia`; Flet/record docs mention `parecord/pactl/ffmpeg` for record Linux backend — verify runtime dependency on target Linux image before relying on Linux recording.
