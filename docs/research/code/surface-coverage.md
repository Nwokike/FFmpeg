# FFmpeg app surface coverage (av 19.0.2) — exhaustive 1:1 UI gap report

## Scope and sources (read-only)

- Read in full: `docs/research/apis/av-core.md` (337 lines), `docs/research/apis/av-media.md` (539 lines), `docs/full-ffmpeg-plan.md` (321), `docs/engine-architecture.md` (209), `docs/ability-matrix.md` (328), `docs/ffmpeg-capability-gaps.md` (65).
- Inspected app source: `src/core/engine_probe.py`, `src/services/engine_service/{__init__,builders,capability,graphs,logs,ops_audio,ops_container,ops_convert,ops_extract,ops_network,ops_subtitles,options,resolve,safety,sizing,subtitles}.py`, `src/services/{job_model.py,job_dispatch.py,job_queue.py}`, `src/screens/*.py` (19 screens), `src/components/{encoder_options/{model,panel,__init__}.py,studio.py,job_card.py,...}`, `src/core/constants.py`, `tests/test_ability_matrix.py`, `tests/test_capability_schema.py` (+ related tests referenced by grep).
- Runtime-confirmed on the installed wheel (`.venv`, av 19.0.2 / FFmpeg 9.0.2, build identity `cbcc9a8fb0e4`): `codecs_available=553`, `filters_available=455`, `formats_available=418`, `bitstream_filters_available=50`, frame `SideData.Type` members=32, `hwdevices_available=['cuda','qsv','drm','amf']` (this Linux build), `av` public symbols=102, `ContainerFlags` 14, `Stream.Disposition` flags present, `PacketSideData` types 44 (per av-media map), `VideoFormat` names 238.

Product rule (from task): the app must be a 1:1 UI over the installed `av` (PyAV 19.0.2) public API — everything `av` can do must be reachable in the app, every option/field/format/codec/filter/error exposed, nothing added and nothing less, identical behavior on phone/desktop, derived at runtime from the wheel, no hardcoded capability lists.

## 1) Executive count (distinct av public API areas / what is reached)

Method: counted the mapped public surface (av-core + av-media inventories) as distinct API areas/members. "Any app usage" = referenced in `src/` (not tests-only). "UI path" = reachable through a screen/control/action (not merely probe/log/internal). "Engine-internal only" = used by engine/probe/command parser but no user control. "Unused & unexposed" = no src usage and no UI.

| Area (av surface) | Distinct mapped members (approx, from maps) | Any app usage | UI path (user-reachable) | Engine-internal only | Unused & unexposed |
|---|---:|---:|---:|---:|---:|
| Top-level/entry (`av.open`, enumerations, version/device/log/error exports) | 20 | 9 | 3 (open inputs/outputs; Engine Info shows versions/encoders/filters/formats/devices count) | 6 | 11 |
| Container/InputContainer/OutputContainer + Flags | 58 | 24 | 6 (pick file, mux/copy/remux/chapters-copy, metadata copy, set_chapters copy) | 18 | 34 |
| Streams container + Stream/Video/Audio/Subtitle/Attachment/Data stream | 52 | 18 | 4 (stream list/selection in streams/remux/cut/extract/gif; language/disposition edit in remux; attachment copy) | 14 | 34 |
| Codec/CodecContext (base+video+audio+subtitle) + options schema + flags | 120 | 28 | 8 (codec pickers; encoder option panel generic+private typed controls; bit_rate/rate/pix_fmt/width/height/sample_rate/layout via presets/panel) | 20 | 92 |
| HWAccel/HWDevice/HWConfig/device types | 18 | 4 | 1 (toggle "hardware decode" on/off; Engine Info lists hw devices) | 3 | 14 |
| Filters (Filter/Graph/FilterContext/Link + registry) | 35 | 12 | 2 (8 fixed effects in Filters screen; filter-name validation in command parser) | 10 | 23 |
| Frames/Packets (Frame/VideoFrame/AudioFrame/Packet/PacketSideData/PictureType) | 62 | 11 | 1 (thumbnail/frame extraction output) | 10 | 51 |
| Audio helpers (AudioResampler/AudioFifo/AudioLayout/AudioFormat/AudioChannel) | 26 | 7 | 0 | 7 | 19 |
| Video helpers (VideoReformatter/VideoFormat/Interp/Colorspace/ColorRange) | 18 | 4 | 0 | 4 | 14 |
| Subtitles (SubtitleSet/AssSubtitle/BitmapSubtitle/SubtitleCodecContext/plane) | 28 | 3 | 2 (extract/mux/burn subtitle files as ops) | 1 | 25 |
| Side data (frame SideData/Type/Container, MotionVectors, VideoEncParams) | 36 | 0 | 0 | 0 | 36 |
| Bitstream filters (registry + BitStreamFilterContext) | 4 | 2 | 0 | 2 | 2 |
| Devices (DeviceInfo, enumerate_input/output_devices) | 6 | 2 | 0 (probe only; no open/select device UI) | 2 | 4 |
| Index/Buffer/Plane/Opaque/Dictionary/Rational/Utils | 28 | 2 | 0 | 2 | 26 |
| Logging | 16 | 2 | 0 | 2 | 14 |
| Errors/exceptions/ErrorType | 70+ (60+ exception classes + ErrorType/err_check/make_error/maps) | 6 types handled | 0 (messages surface as strings; no typed mapping) | 6 | 64+ |
| **Total (distinct areas)** | **~597 mapped members / 17 areas** | **~134 (22%)** | **~27 (5%)** | **~107 (18%)** | **~463 (77%)** |

Notes: counts are member-level rollups from the two API maps (not line counts). "UI path" is strict: a schema-driven encoder-option panel counts as exposing codec options generically, but only where that panel is actually mounted. The installed wheel exposes far more *instances* than members (553 codecs / 455 filters / 418 formats / 50 BSFs / 238 pixel formats) — runtime-instance coverage is reported below.

**Runtime instance coverage (wheel truth):**

| Instance class | Wheel count (runtime) | Surfaced in UI as selectable catalog | Notes |
|---|---:|---:|---|
| `av.codecs_available` | 553 | No (curated subsets) | Probe enumerates; UI uses hardcoded/preferred lists and per-screen codec choices. |
| `av.filter.filters_available` | 455 | No (8 effects) | `constants.EFFECTS` = 8; filters screen exposes those 8. |
| `av.formats_available` | 418 | No (curated containers) | Screens have fixed container/format tables. |
| `av.bitstream_filters_available` | 50 | No | Used only internally for record Annex-B. |
| Frame `SideData.Type` | 32 | No | No side-data UI. |
| `PacketSideData` literal types | 44 | No | No packet side-data UI. |
| `HWDeviceType` members | 15 (enum) / 4 available on this build | Partial (boolean only) | Probe lists available; UI only toggles hw decode. |
| `ContainerFlags` | 14 | No | No flags UI. |
| `VideoFormat` names | 238 | No | No pix_fmt catalog UI. |

## 2) Comprehensive coverage matrix (by av surface area)

Status legend: **Full** = exposed generically/end-to-end; **Partial** = some paths exist, important parts missing; **Engine-internal** = used but not user-controllable; **Unused** = no use.

### 2.1 Entry / open (`av.open`)

| av API (av-core 2.1/2.4) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `av.open(file, mode, ...)` read mode | Partial | `src/services/engine_service/builders.py:93-100,366-374,635-643` opens inputs `"r"` with `format/timeout/options/hwaccel`; `src/services/engine_service/ops_extract.py:48,236,399,522,568`; `ops_container.py:104,373,445,479,572,574,689,691`; `ops_audio.py` / `ops_subtitles.py:62-64`; probe `src/core/engine_probe.py:392,635,1037,1055`. | **Important.** No general UI for mode/format/streaming open; app picks mode per op. |
| `format` override | Partial (engine) | builders pass `spec.format`; command parser resolves format (`command_parser/primitives.py`); probe sets muxer. | No UI field to force input demuxer/muxer format string. |
| `options` / `container_options` split | Partial | builders pass `options=...` and output `options=job.output.options` (`builders.py:99,104,371,641`); container options wired for convert/compress/cut/extract_audio/gif (`ops_convert.py:356,395`, `ops_audio.py:185`, `ops_extract.py:180,370`). | **Important.** Only muxer/container options as free-form k/v in some screens; no demuxer/input option UI; no separation explained. |
| `timeout` (scalar/tuple) | Partial (engine) | `InputSpec.timeout` default `(5.0,15.0)` (`job_model.py:24`); used in builders; record/network ops use timeout. | No UI to set open/read timeout. |
| `io_open` custom callback | Unused | no reference. | **Medium/important for 1:1.** Needed for custom IO/segmented sources; app uses httpx fallback instead. |
| `buffer_size` | Unused | no reference. | Low-medium (relevant to custom file-like IO). |
| `hwaccel` (decode) | Partial | `options._hardware_decode`/probe hw devices (`options.py:20-37`); `InputSpec.hwaccel` (`job_model.py:25`); builders pass it. | **Important.** UI exposes only a boolean "hardware decode" (`convert_screen.py:525,634-646`, `cut_screen.py:492,570-573`) — no device selection, no options/flags, no allow_software_fallback control, no encode hwaccel. |
| `av.time_base` | Engine-internal | `builders/ops_*` use for seek/metadata. | No UI exposure (fine). |

### 2.2 Container / InputContainer / OutputContainer

| av API (av-core 2.4) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `InputContainer.decode()` | Partial (engine) | `builders.py` decode loops; `ops_extract.py/ops_container.py`. | No generic decode-frame UI / frame-step inspector. |
| `InputContainer.demux()` | Partial (engine) | copy/remux/record paths (`builders.py` packet path, `ops_network.py`, `ops_container.py`). | No user-selectable demux packet stream filtering beyond internal selectors. |
| `InputContainer.seek(offset, ..., backward, any_frame, stream)` | Partial | `_safe_seek` (`safety.py`, used in builders seek path), cut/trim uses `seek_s`; probe uses seek. | **Important.** No UI for seek mode (backward/any_frame/stream/time_base units/keyframe snap control exposed only implicitly for cut copy). |
| `flush_buffers()` (codec/containers) | Unused/engine only | not surfaced; builders drain codecs. | No manual flush control. |
| `InputContainer.duration/size/bit_rate/start_time/start_time_realtime` | Partial | `probe_media` reads duration/size/bit_rate/start_time/metadata/chapters (`builders.py:1015-1179`). | Read-only in probe/result; no editable container timing metadata. |
| `metadata` read/write | Partial | copied on encode (`builders.py:112-113`) and copy paths (`builders.py:666-674`); remux can set metadata (`ops_container.py:46,85`). | **Important.** No general metadata editor UI (only limited remux params; no key/value editor). |
| `chapters()` / `set_chapters()` | Partial | copy chapters on encode/copy (`builders.py:114-118,740-761`); `probe_media` reads chapters. | **Important.** No chapter editor UI (create/edit/delete/re-time/title/lang). `CHAPTERS_SKIP` exists only internally (`job_model.py`). |
| `dumps_format()` | Unused in app UI | test uses it (`tests/test_encoder_option_panel.py` context only). | Useful diagnostics view missing. |
| `OutputContainer.add_stream(codec, ...)` | Partial | builders add video/audio streams with selected args (`builders.py:139-236`, `ops_container.py:377-393`, `ops_extract.py:240`). | **Important.** Generic add-stream (arbitrary codec/kwargs/options/hwaccel/template-less) not exposed; only preset-driven. |
| `add_stream_from_template()` | Partial | used for remux/concat-copy/record/subtitle mux (`builders.py:701-733`, `ops_network.py:543`, `ops_subtitles.py:71-76`). | No UI to choose template-copy per stream with full option control. |
| `add_mux_stream()` (pre-encoded passthrough) | Unused | no reference. | **Important for 1:1 mux/packet-level workflows.** |
| `add_data_stream()` | Unused | no reference. | Missing (data stream authoring). |
| `add_attachment()` | Partial | `builders.py:678-695` supports attachments; `ops_container.py` accepts `add_attachments`. | **Partial UI gap:** remux path can carry attachments internally but no attachment manager UI (add/remove/name/mimetype). |
| `mux()` / `mux_one()` | Engine-internal | `_MuxClamp` wraps mux (`safety.py`); builders use mux/mux_one. | No packet-level mux tool. |
| `start_encoding()` | Engine-internal | `builders.py:240`. | Correct internal use; not a UI gap. |
| `supported_codecs` / `default_*_codec` | Probe/internal only | probe reads `default_video/audio_codec`, `supported_codecs` (`engine_probe.py:504-507,523`). | **Important.** Not used to drive UI pickers/validation; UI still uses curated/hardcoded format/codec tables (see §4). |
| `flags` (`ContainerFlags`) / `container_options` / `open_files` / `io_open` / `buffer_size` | Unused | no UI; not set. | Missing expert controls (gen_pts/ign_idx/discard_corrupt/fast_seek/custom IO...). |
| `bit_rate` (input) / `file` / `name` | Read/internal | probe_media/name use. | Minor. |

### 2.3 Stream & StreamContainer

| av API (av-core 2.5, av-media 2.7) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `StreamContainer.best/get/audio/video/subtitles/data/attachments` | Partial | manual selection `_select_stream` (`sizing.py`) and direct `inp.streams.*`; no `.best()`/`.get()` UI. | No explicit "best"/by-id selection UI. |
| `Stream.index/id/type/time_base/duration/start_time/frames` | Partial (read) | `probe_media` reads index/type/duration/frames/rate/time_base metadata (`builders.py:1031-1092`). | Read-only display; no editable time_base/id/index remap controls. |
| `Stream.metadata/language` | Partial | copied on template (`builders.py:709-720`); remux can edit language/title (`ops_container.py:69-71,86`). | **Important.** No full per-stream metadata editor. |
| `Stream.disposition` (all flags) | Partial | copied/edited as int (`builders.py:711-717`); probe enumerates flags (`safety._disposition_flag_names`, `builders.py:1067-1072`); remux accepts disposition edit. | **Important.** No full disposition flag UI (default/forced/hearing_impaired/attached_pic/etc.) except limited remux param plumbing. |
| `Stream.discard` | Unused | no reference. | Missing demux discard policy control. |
| `Stream.codec_tag` | Unused | no reference. | Missing (important for remux/compat). |
| `Stream.profile/profiles` | Read in probe only | `engine_probe.py`/codec schema; not per-stream UI. | Missing. |
| `Stream.average_rate/base_rate/guessed_rate` | Partial | used for fps (`builders.py`, `ops_extract.py/ops_convert.py`); probe_media stores rate. | No UI choice among rate modes. |
| `Stream.index_entries` / `IndexEntries.search_timestamp` | Unused | no reference. | Missing keyframe/index inspector & seek-by-index-entry. |
| `VideoStream.sample_aspect_ratio/display_aspect_ratio` | Read-only | probe_media reads SAR/DAR (`builders.py:1052-1055`). | No set/override UI. |
| `VideoStream.set_display_rotation/set_display_matrix` | Partial | rotation handled via metadata/OutputSpec/display-matrix copy paths in remux/copy flows (`ops_container.py:80`, builders copy path); no direct UI control calling `set_display_rotation/set_display_matrix`. | **Important gap:** no direct display-matrix/rotation editor control beyond preset rotation field. |
| `AudioStream` rate/channels/layout | Partial | used in builders/probe. | No full layout/channel-layout picker from schema. |
| `SubtitleStream` | Partial | listed/probed/extracted/muxed/burned. | No subtitle codec/stream object editing UI. |
| `AttachmentStream.name/mimetype/data` | Partial | add_attachment supports name/mime/data (`builders.py:678-695`); extraction copies. | No attachment browser/editor. |
| `DataStream` (`add_data_stream`, demux) | Unused | no DataStream class usage; only stream container has `.data`. | Missing. |

### 2.4 Codec / CodecContext / options

| av API (av-media 2.1-2.3) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `Codec(name, mode)` / `codecs_available` | Partial/engine | probe enumerates (`engine_probe.py:427-455`); resolver/validators use. | UI does not expose full codec catalog; pickers use curated lists. |
| `Codec` metadata (type, long_name, modes, frame/audio rates, formats, hw_configs, capabilities, properties, intra_only/lossless/lossy/experimental, delay) | Engine-internal (probe) | `engine_probe.py:503-571` collects. | **Important.** Exposed only indirectly in Engine Info/option schema; no browsable codec catalog UI. |
| `Codec.create()` / `CodecContext.create()` | Engine-internal | options/resolve/capability use `CodecContext.create`. | No direct "open codec context" inspector. |
| `CodecContext.open(strict)` | Unused explicit | av opens internally; no strict toggle. | Low-medium expert control. |
| `encode/decode/encode_lazy/parse/flush_buffers` | Engine-internal | builders use decode/encode/flush patterns; parse not used. | **Important for 1:1.** No parse/transcode-low-level/packet-inspector workflows. |
| `supported_options` generic+private + `CodecOption` schema | **Mostly full (engine+UI mechanism)** | probe builds schema (`engine_probe.py:540-571`), options validated (`options.py:101-160`), panel renders typed controls (`components/encoder_options/panel.py`, `model.py`), mounted on convert/compress/cut/extract_audio/gif screens. | **Gap:** not mounted on all encode-capable paths uniformly (e.g. concat re-encode, burn_subtitles encode, remux has no encoder; record copy-only). Also only encoder options, not decoder options. |
| `CodecContext` fields (bit_rate, max/min_bit_rate, rc_buffer_size, bit_rate_tolerance, flags/flags2, qscale, thread_count/thread_type, time_base, gop_size, max_b_frames, qmin/qmax, refs, profile/level, pix_fmt, width/height, rate/framerate, sample_rate/layout/format/channels/frame_size, global_quality, compression_level, extradata, stats_in/out, skip_frame, pkt_timebase, etc.) | Partial | some set by builders (`builders.py` sets width/height/pix_fmt/bit_rate/time_base/rate/options, audio rate/layout/sample_rate); others only via option panel string options. | **Important.** No structured controls for many fields; no decoder-side context controls; no extradata/stats/codec_tag/low-level tuning UI beyond option strings. |
| `profiles/level` | Partial | schema/options may include; no dedicated selector. | Minor given panel, but no friendly profile/level picker. |
| `HW accel on codec context` (`is_hwaccel`, hwaccel create) | Partial | probe/options know hwaccel; decode hwaccel selectable boolean. | No encoder hwaccel, no codec hwconfig selection. |

### 2.5 Filters

| av API (av-media 2.8, av-core 2.4 graph mention) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `av.filter.filters_available` / `Filter` registry | Partial | probe collects (`engine_probe.py:479`); engine validates (`graphs.py:279-307`, command parser `primitives.py:120`). | UI exposes 8 effects only; no filter catalog/browser. |
| `Filter.description/flags/inputs/outputs` | Engine-internal | `filter_description()` (`graphs.py`), probe/command parser. | No UI showing pads/flags/description catalog. |
| `Graph()` add/add_buffer/add_abuffer/link_to/configure/push/pull/vpush/vpull | Engine-internal/partial | `graphs.py`, `ops_audio.py`, `ops_container.py`, `builders.py` build fixed graphs. | **Critical for 1:1.** No generic graph builder/editor, no arbitrary node wiring, no vpush/vpull, no graph threads/hw_device UI. |
| `FilterContext.init/link_to/process_command/push/pull` | Minimal | init used indirectly? `graph.configure()`/node use; no `process_command`. | **Important.** No runtime filter command UI (`zmq`/`sendcmd`-style process_command), no dynamic reconfigure. |
| `Graph.set_audio_frame_size` | Engine-internal | used in audio chains (`graphs.py`/builders). | No user control. |
| `FilterLink`/pads | Unused | no reference. | No topology inspection. |
| Named buffers/sinks (`buffer`/`buffersink`/`abuffer`/`abuffersink`) | Engine-internal | fixed graph construction. | No generic named endpoint graph. |
| 455 installed filters reachable | **No (UI)** / partial (engine can use some internally) | only 8 curated effects (`constants.py:73-109`, `filters_screen.py:30-91`) + internal palette/loudnorm/overlay/xfade/aresample/scale/crop/transpose/setpts/atempo etc. | **Critical gap:** 447+ filters have no UI path; command parser translates -vf/-af but Terminal is still limited/translation-based. |

### 2.6 Frames / Packets

| av API (av-media 2.4, 2.5) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `VideoFrame` construct/reformat/pts/time_base/pict_type/save | Partial engine | `ops_container.py` creates black frames (`av.VideoFrame`), `builders.py`/graphs reformat; extract ops save frames. | No frame inspector/editor; no user control of reformatter (interpolation/colorspace/range/primaries/trc). |
| `VideoFrame.from_* / to_ndarray/to_image/from_dlpack/save` | Unused | no reference. | Missing import/export/frame tools. |
| `VideoFrame.side_data/rotation/metadata/color_* /interlaced_frame/make_writable` | Unused | no reference. | **Important for 1:1 (HDR/rotation/motion vectors).** |
| `AudioFrame` from/to_ndarray/planes/layout/format/rate/pts | Engine-internal | fifo/resample/builders. | No frame-level audio tools. |
| `Packet` pts/dts/duration/time_base/stream_index/is_keyframe/is_corrupt/pos/size | Engine-internal | copy paths manipulate pts/dts/time_base/stream_index. | No packet inspector. |
| `Packet.side_data` / `PacketSideData` | Unused | no reference. | **Important.** No packet side-data read/write UI. |
| `Packet.rescale_ts` | Engine-internal/manual | manual rescale logic in builders/ops; no direct `rescale_ts` call observed. | Minor. |
| `Packet.decode()` convenience | Unused | no reference. | Minor. |

### 2.7 Audio

| av API (av-media 2.6) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `AudioResampler(...)` | Engine-internal | `builders.py` creates resampler (`av.AudioResampler`); options limited. | No UI for resampler options (dither/precision/cutoff/matrix_encoding/filter_size/phase_shift/linear_interp) or graph aresample options. |
| `AudioFifo` | Engine-internal | builders use for fixed-frame encoders. | No diagnostics/control. |
| `AudioLayout`/`AudioFormat`/`AudioChannel` catalogs | Unused | no reference. | **Important.** No layout/format picker from installed wheel; layout is hardcoded strings (`stereo/mono`). |
| `AudioFrame.planes`/ndarray | Unused | no reference. | Missing. |

### 2.8 Video

| av API (av-media 2.7) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `VideoReformatter.reformat(...)` (interpolation, src/dst colorspace/range) | Engine-internal minimal | used indirectly? builders/graphs use frame reformat; explicit `VideoReformatter` import in builders. | **Important.** No UI for interpolation/colorspace/range/primaries/trc conversion. |
| `VideoFormat` catalog/components | Probe/internal | encoder format checks in probe; not UI. | No pixel-format browser/selector from schema. |
| `Colorspace/ColorRange/Interpolation` enums | Unused | no reference. | Missing. |
| Rotation/display matrix/HDR metadata | Partial | rotation field exists in some ops; remux display-matrix copy logic. | No full display-matrix/HDR metadata editor. |

### 2.9 Subtitles

| av API (av-media 2.9) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `av.open` subtitle streams / demux | Partial | extract/mux/burn use av.open/streams (`ops_subtitles.py:62-79`). | Limited to file ops. |
| `SubtitleSet/AssSubtitle/BitmapSubtitle` object API | Unused | no direct class usage. | **Important for 1:1.** No subtitle rect/ASS/bitmap inspection or editing. |
| `SubtitleCodecContext.decode2/encode_subtitle` | Unused | no reference. | No subtitle encode/decode tool. |
| Burn-in (`subtitles`/`ass` filter) | Partially blocked by build | filters screen/ops depend on available filters; ffmpeg build lacks libass (`docs/ffmpeg-capability-gaps.md`). | Capability correctly absent on this build, but UI should be schema-driven over actual filter availability. |

### 2.10 Side data

| av API (av-media 2.10) | Status | Evidence | Missing / importance |
|---|---|---|---|
| Frame side data container/types (`SideData.Type`, DISPLAYMATRIX, MASTERING_DISPLAY_METADATA, DOVI*, MOTION_VECTORS, VIDEO_ENC_PARAMS, etc.) | Unused | no `side_data` usage in src. | **Important.** No read/write/display for HDR, rotation matrix, motion vectors, DOVI, timecode, captions metadata. |
| Packet side data (44 types) | Unused | no usage. | **Important.** No packet sidedata inspection/editing. |
| MotionVectors.to_ndarray / VideoEncParams | Unused | no usage. | Niche but part of av surface. |

### 2.11 Bitstream filters

| av API (av-core 2.12) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `bitstream_filters_available` | Probe only | `engine_probe.py:483`. | No UI catalog. |
| `BitStreamFilterContext(filter, in_stream/out_stream).filter/flush` | Engine-internal | `builders.py:774-779` applies BSF for record (`bsf_codecs`); `ops_network.py:570`. | **Important.** No user-selectable BSF chain/options UI; only implicit Annex-B fix for recording. |

### 2.12 Devices & protocols

| av API (av-core 2.7, 2.1) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `enumerate_input_devices()` / `enumerate_output_devices()` / `DeviceInfo` | Probe-only | `engine_probe.py:822-840`. | **Important.** No device picker/open UI (camera/mic/screen/capture devices). |
| Device open as input/output (`av.open` format/device) | Unused | no UI path. | Missing capture device workflows (except separate Flet capture screens not wired to av device demux). |
| Protocol probing/availability | Probe + ad hoc | probe `_probe_protocol` (`engine_probe.py`), `options._tls_available()` uses probe (`options.py:73-90`); `ops_network._open_network_input` routes https based on TLS (`ops_network.py`). | No protocol catalog UI; no per-protocol option UI. |
| http/https/rtmp/rtsp/tcp/udp/hls/dash/file/pipe/etc. | Partial | HLS/https record/download special-cased (`ops_network.py` has HLS parser/fetch, record). | **Important.** Protocol behavior is op-specific, not a generic source-open surface. |
| TLS/auth/headers/timeouts | Partial | timeout passed; TLS measured. | No headers/auth/tls/cert/proxy option UI (would be avformat options). |

### 2.13 Index/Buffer/Plane/Opaque/Rational/Dictionary/Utils

| av API | Status | Evidence | Missing / importance |
|---|---|---|---|
| `IndexEntries.search_timestamp` / `IndexEntry` | Unused | none. | Niche inspector/seek aid. |
| `Buffer`/`Plane`/`MemoryView` | Unused | none. | Low-level/zero-copy tooling only. |
| `Opaque` | Unused | none. | Internal/advanced. |
| `Dictionary` | Unused | app passes plain dicts. | No dict inspector (not needed). |
| `AVRational` | Minimal | `_av_rational` in logs (`logs.py:64-71`), tests. | No rational editor. |
| `utils` / `get_include()` / `library_meta` | Unused | none. | Diagnostics only. |

### 2.14 Logging

| av API (av-core 2.11) | Status | Evidence | Missing / importance |
|---|---|---|---|
| `set_level` / `Capture` | Engine-internal | `logs.py`/probe sets WARNING and captures. | No user log-level control. |
| `get_level/get_last_error/log/set_libav_level/set_skip_repeated/restore_default_callback` | Unused | no reference. | **Medium.** No diagnostics panel controls/log capture view. |

### 2.15 Errors/exceptions

| av API (av-core 2.10) | Status | Evidence | Missing / importance |
|---|---|---|---|
| Typed FFmpeg errors (`FFmpegError` and subclasses, `ErrorType`, errno/tag) | Partial | catches `FFmpegError` (`graphs.py:10`, `builders.py:15`, `ops_container.py:12`), `InvalidDataError` (`logs.py:84`), `TimeoutError/InvalidDataError` (`resolve.py:148-172`), `UnknownCodecError` (`safety.py:54`), protocol test expects `ProtocolNotFoundError`. | **Important.** No structured mapping from av.error hierarchy to UI categories/actions; most failures become generic strings. No ErrorType/errno/strerror/log display. |

### 2.16 Hardware (decode/encode, desktop/Android)

| av API | Status | Evidence | Missing / importance |
|---|---|---|---|
| `hwdevices_available` / `HWDevice` / `HWAccel` | Partial | probe lists devices (`engine_probe.py:39-41,592-596`); options picks device for decode (`options.py:20-37`); boolean toggle in convert/cut screens. | **Important.** No device/options/flags selection; no encoder hwaccel; no per-codec `hardware_configs` UI. |
| `Codec.hardware_configs` / `HWConfig` | Probe-only | `engine_probe.py:512-522`. | No UI. |
| Android reality | Partially handled | build pins mbedtls/fam; doc states mediacodec/vulkan/opencl not enabled/drivable (`ffmpeg-capability-gaps.md`). | Must remain runtime-gated by probe; no hardcoded "available on Android" claims. |

### 2.17 Demux/decode/encode/mux generic primitives

| Capability | Status | Evidence | Missing / importance |
|---|---|---|---|
| Arbitrary input -> decode -> filter graph -> encode -> mux | Partial (preset jobs) | `builders.run_encode_job`/`run_copy_job` (`builders.py`) + `Job` model (`job_model.py`) + dispatch (`job_dispatch.py:25-99`). | **Critical.** Can only express pre-baked op presets; no user-composed arbitrary graph/stream map/codec option set across all streams. |
| Arbitrary stream mapping / multi-input/multi-output | Partial | concat has multi-input; remux can drop/copy/edit some streams. | No generic `-map`-equivalent UI/model; no multi-output. |
| Arbitrary packet-level remux/BSF chains | Partial | record uses BSF internally; copy jobs copy packets. | No generic packet pipeline/BSF chain UI. |
| Generic option set at every layer (container/codec/stream/filter/bsf/protocol) | Partial | encoder option schema + free-form muxer options. | Missing demuxer/filter/BSF/protocol/decoder/stream option schemas and UI. |

## 3) Per-area status summary (condensed)

- **Fully exposed (or close):** encoder AVOptions schema rendering/validation (generic+private) for mounted encode screens (`engine_probe.py` schema + `options._supported_encoder_options` + `components/encoder_options/*` + convert/compress/cut/audio/gif screens). This is the strongest 1:1 surface.
- **Partially exposed:** `av.open` basic read/write; input seek (internal); container metadata/chapter copy; stream selection/copy; remux metadata/disposition/language/attachment edits (param-level, limited UI); muxer options (free-form key/value); hardware decode boolean; filter graph fixed presets; HLS/network record/download; probe/Engine Info catalog counts.
- **Engine-internal only:** demux/decode/encode loops, monotonic PTS, mux clamp, BSF for record, AudioFifo/AudioResampler, VideoReformatter, filter graph assembly, logging capture, protocol/codec probing, bitstream/format/codec schemas.
- **Unused & unexposed (high-value):** generic filter graph editor (all 455 filters/options), decoder options, demuxer/protocol options, BSF option UI, packet/frame side-data inspection/editing, subtitle object APIs, data streams, add_mux_stream, device enumeration/open UI, chapter editor, full metadata editor, disposition flag editor, index entries, `process_command`, arbitrary stream mapping, custom `io_open`, logging controls, typed error inspector.

## 4) Extra/invented things not av abilities (and disposition)

| Item | Evidence | Not av | Recommendation |
|---|---|---|---|
| Curated tool/format/codec tables and labels | `src/core/constants.py` (`AUDIO_FORMATS`, `LOSSLESS_AUDIO_FORMATS`, `VIDEO_CONTAINERS`, `IMAGE_CONTAINERS`, `EFFECTS` 8 items, presets/CRF ladders); screen-local maps (`convert_screen.py:26-165`, `compress_screen.py:52-87`, `audio_screen.py:28-95`, `extract_screen.py:187-414`, `join_screen.py:31-138`, `streams_screen.py:54-138`, `filters_screen.py:30-103`, `result_screen.py:35-370`, `home_screen.py:45-117`) | Yes (product curation) | Keep as **generic presets/templates** layered over a schema-driven Job model; never block non-curated codecs/formats/filters/options. Derive defaults from probe (`default_*_codec`, `supported_codecs`, rates/formats). |
| Hardcoded probe preference lists / required filters / protocol list | `src/core/engine_probe.py:64-113` (`REQUIRED_FILTERS`, `OPTIONAL_FILTERS`, `PREFERRED_VIDEO_ENCODERS`, `PREFERRED_AUDIO_ENCODERS`, `PROTOCOLS`) | Yes | Remove/replace with full-wheel enumeration + capability tests; keep only "smoke" sets as tests, not capability gates. |
| Fixed audio-format encoder map / container matrix assumptions | `engine_probe.py:279-287` `AUDIO_FORMAT_ENCODERS`; capability/resolve container checks | Yes | Derive from `ContainerFormat.default_*_codec` + `supported_codecs` + codec mode/type. |
| Duplicate label maps (`_VIDEO_LABELS`, `_WM_POSITIONS`, extension sets) | `compress_screen.py:52`, `cut_screen.py:81`, `join_screen.py:57`, duplicated WM positions in filters/convert | Yes | Collapse to one display-label layer; keys must come from schema. |
| Command parser emulation tables | `src/services/command_parser/*` (translator; validates by schema but still op-shaped) and Terminal screen | Partial emulation layer | Keep as convenience "ffmpeg command -> Job" translator, but make it target the generic Job/option schema (real ffmpeg syntax) and remove refusals where av can express it; not a separate capability model. |
| HLS custom parser/downloader via httpx | `ops_network.py:10-560` (playlist parse, segment download, httpx fallback) | Yes (app workaround) | Keep only as capability-gated fallback when probe says no native TLS/protocol; prefer native `av.open` for generic URLs/protocols. |
| Fixed 8-effect filter UI | `src/core/constants.py:73-109`, `filters_screen.py` | Yes | Replace with schema-driven filter catalog + generic filter-node editor; keep these 8 as presets. |
| Preset ladders (CRF/quality/resolution/bitrate) | `constants.py`, compress/audio screens | Yes | Keep as presets; values should be suggested from codec option schema/defaults where possible. |
| MJPEG/thumbnail extraction hand paths | `ops_extract.py`, `graphs.py` `_mjpeg_bytes` | Uses av but bespoke workflow | Keep as preset jobs over generic decode/reformat/encode-frame pipeline. |
| Job queue/history/update/ad UI | `services/job_queue.py`, history/update components | Product plumbing (not av) | Keep (orthogonal), but job payload should be generic Job spec. |

## 5) Root blocking architecture issues preventing 1:1 exposure

1. **Op-shaped dispatch, not capability-shaped dispatch.** `main.py` builds closures over `JOB_DISPATCH` (`_build_job_dispatch`, `job_dispatch.py:25-99`) for a fixed op set (`convert/compress/cut/extract_audio/remux/create_gif/concat/record/...`). Adding a new av capability means adding code, not schema data.
2. **Job model is encode/copy-preset oriented, not full av graph/stream model.** `job_model.py` models one output, optional video/audio chain, limited selectors and metadata/chapter/attachment fields; no generic multi-output, no arbitrary stream map, no data/subtitle stream authoring, no per-stream codec contexts for all types, no filter graph topology object, no BSF chain, no demuxer options.
3. **Filter system is hardcoded.** `graphs.py` builds named fixed effects (`_build_video_filter_graph` supports specific effect ids); `constants.EFFECTS` has 8 entries; `filters_screen.py` offers those 8 only. 455 filters and their options/commands/pads are not surfaced.
4. **Codec/container selection is curated in screens.** Screens contain hardcoded container/codec/bitrate/aspect/format tables (see §4). Probe has `supported_codecs/default_*_codec` but UI does not bind to it.
5. **No generic option schema plumbing outside encoder options.** Encoder options are schema-driven (good). Missing equivalent schemas/UI for: demuxer/container input options, muxer private options (av lacks introspection; needs manual/validated entry), decoder options, filter options, BSF options, protocol options, stream disposition/metadata editors.
6. **No object inspectors/editors for rich av objects.** Packets, frames, side data, chapters, index entries, attachments, device info, codec descriptors, hw configs are not represented as UI-editable models.
7. **Engine API is "do op" functions, not composable primitives.** `ops_*.py` export task functions; generic builders exist (`run_encode_job/run_copy_job`) but are only fed by preset mappers. No public "build graph", "apply BSF", "inspect stream", "edit chapters/metadata" primitives.
8. **Command parser is translation layer with fixed op targets.** `services/command_parser/*` validates some names against probe but maps to known op plans; cannot represent arbitrary av pipelines.
9. **Device/protocol surfaces absent from UI model.** Probe enumerates devices/protocols, but there is no source type model (file/device/url/pipe/custom IO) in screens/job model.
10. **Testing is strong for sampled runtime abilities but not schema-complete parity.** `tests/test_capability_schema.py` checks schema integrity for codecs present; `tests/test_ability_matrix.py` covers many concrete abilities but has many skips and is not a bidirectional "every exposed control == every av member/option" assertion across all areas (filters/bsf/side data/devices/protocol options/stream fields not covered by parity tests).

## 6) Concrete target architecture for full coverage

### 6.1 Generic schema layer (derived from av at runtime, cached by build identity)

Build one `AvSchema` (cached like probe, keyed by `_ffmpeg_build_identity()` + av version) containing:

- **Entrypoint schema:** `av.open` args (mode/format/options/container_options/timeout/buffer_size/io_open descriptor/hwaccel).
- **Formats:** for each `ContainerFormat` name: is_input/is_output/extensions/flags/no_file/default_video/audio/subtitle_codec/supported_codecs (from probe+av). 
- **Codecs:** for each codec name+mode: type, long_name, capabilities/properties, rates/formats/profiles, hw_configs, full generic+private `CodecOption` schema (already partly done by `engine_probe.py:540-571`).
- **Filters:** for each filter: description, flags, input/output pads (type/name), option schema (via avfilter option introspection where available; else args string + help metadata).
- **BSFs:** names + option schema.
- **Protocols/devices:** probe-derived availability; device enumeration results.
- **Pixel/sample formats, channel layouts, color enums, dispositions, side-data types, error classes/ErrorType, log levels.**
- **No hardcoded capability lists** (only display labels/ordering hints).

### 6.2 Generic Job/Graph/Stream model

Replace op-specific params with a versioned generic spec (JSON-safe, persisted by job queue/history):

- `SourceSpec`: kind=file/url/device/pipe/custom_io, path/url, demuxer, demuxer_options, timeout, hwaccel, stream_selection.
- `InputSpec[]`: multiple inputs.
- `StreamMapSpec[]`: input selector -> output slot; actions copy/encode/drop; per-stream metadata/disposition/language/codec_tag/time_base.
- `DecoderSpec` per input stream: codec override, decoder options, hwaccel/device.
- `FilterGraphSpec`: nodes/edges or ffmpeg-like chain segments with typed args; buffer/abuffer params from stream; sink outputs; graph-level threads/hw_device; command hooks.
- `EncoderSpec`: codec, options (schema-validated), bit_rate/pix_fmt/rate/size/layout/profile/level/etc.
- `BSFSpec[]` per packet stream.
- `OutputSpec`: muxer, muxer_options, container metadata, chapters, attachments, data streams, format flags.
- `ExecutionSpec`: progress policy, seek/window, dry-run/inspect, log level.

Keep current `Job` as a compiled/internal form; current presets compile to this generic spec.

### 6.3 Generic UI control factory patterns

- Reuse `components/encoder_options/*` pattern for **all option schemas**: codec encoder/decoder, filter, BSF, muxer/demuxer (muxer may be free-form schema-less but same control row UX), protocol/source options.
- Control mapping (already proven): bool->Switch, choice->Dropdown, bounded numeric->Slider+readout, flags->checkbox group, other->TextField with help/default.
- Add catalog browsers: Codecs, Formats/Muxers/Demuxers, Filters (with pads/options), BSFs, Devices, Protocols, Pixel/Sample formats, Layouts, Side-data types, Errors/Log levels.
- Add inspectors/editors: stream table (all fields), metadata key/value, disposition flags, chapters, attachments/data streams, packet/frame side-data.
- "Advanced/raw" panel always available: raw option dict editor (validated) so no av option is unreachable even before a bespoke widget exists.
- Presets are named `JobSpec` templates; selecting a preset fills the generic model but every field remains editable.

### 6.4 Catalog/explorer IA

- Home/Tools becomes catalog-driven: Transcode, Remux/Copy, Inspect, Filters/Graph, Subtitles, Streams/Metadata, Devices/Capture, Protocol/Network, Frames/Packets (advanced), Logs/Diagnostics.
- Each screen binds to schema sections, not hardcoded constants. Engine Info becomes a schema browser (wheel truth).
- Terminal remains, but as "raw ffmpeg command -> generic JobSpec" plus direct option passthrough.

### 6.5 Presets layer on top (no hiding)

- Keep existing workflows as presets: Convert, Compress, Cut, Extract Audio, GIF, Remux, Concat, Record, Subtitles burn/mux, Probe.
- Preset = prefilled `JobSpec` + compact UI; "Show all options/streams/graph" expands to generic editors.
- No preset may reject a codec/format/filter present in schema.

### 6.6 Completeness/parity test strategy

1. **Schema == wheel (bidirectional):** for each area, assert exposed schema names/options are exactly the set reported by installed av (`codecs_available/filters_available/formats_available/bitstream_filters_available`, option names per codec/filter/bsf, disposition/side-data enums, container flags, hw device types). Fail on missing and on stale extras.
2. **No-hardcoded-capability lint:** AST/source test forbids codec/filter/format/protocol literal allowlists outside label/preset data; allow only schema lookups.
3. **Round-trip JobSpec validation:** every schema option can be serialized into JobSpec and accepted by builder validation (or rejected with the wheel's own error category).
4. **Live ability matrix (existing pattern):** extend `tests/test_ability_matrix.py` beyond encode/mux to decode, demux, filters, bsfs, side data read/write, stream metadata/disposition/chapter edits, device enumeration/open where supported, protocol open, packet/frame operations.
5. **UI smoke parity:** for each schema catalog item count, assert UI model/catalog provider returns same count (headless tests).
6. **Cross-platform gate:** same tests run on Linux wheel and Android wheel artifact; only capability-gated skips (missing device/protocol/hwaccel) allowed, reported.

## 7) Phased implementation list (highest coverage impact first)

1. **Schema foundation (unblocks everything).** Extend `engine_probe.py` into a full `AvSchema`: all codecs (dec+enc), filters+options/pads, formats+defaults+supported_codecs, bsfs+options, pix/sample formats/layouts, dispositions/side-data enums, protocol/device catalogs. Cache by build identity. (Deletes hardcoded preference/matrix lists.)
2. **Generic JobSpec + validator.** Evolve `job_model.py` into generic source/stream-map/filter-graph/encoder/bsf/output spec; keep old ops as preset compilers. Route dispatch through generic spec, not op-name-only branches.
3. **Bind pickers to schema (quick UI coverage win).** Replace hardcoded codec/container/format tables in convert/compress/audio/extract/join/streams screens with schema-driven selectors; use `default_*_codec`/`supported_codecs` for compatibility.
4. **Generic option panels everywhere.** Mount encoder option panel on all encode paths (concat re-encode, burn, subtitles encode where applicable); add decoder option panel; add muxer/demuxer option panels (free-form validated) and BSF option panel.
5. **Generic filter graph editor.** Replace 8-effect fixed UI with filter catalog + node chain builder (name + args from schema), graph validate/configure preview, process_command hook; keep 8 effects as presets.
6. **Stream/metadata/chapter/attachment/disposition editor.** Full per-stream metadata/disposition/codec_tag/language UI; chapter editor; attachment/data-stream manager; wire to copy/encode jobs.
7. **Source/protocol/device model.** Generic source picker (file/URL/device/pipe/custom IO); device enumeration UI; protocol options; remove httpx special-case when native TLS/protocol available (capability-gated).
8. **Frame/packet/side-data inspectors.** Read-only inspectors first (packet flags/pts/dts/side data, frame props/side data, motion vectors/HDR metadata), then edit/mux paths for side data where av allows.
9. **Low-level tools.** Bitstream filter chains, parse/flush/debug, index viewer, logs/level/error-type diagnostics panel, dumps_format view.
10. **Parity tests and hardcoded-list lint.** Add bidirectional schema==wheel tests for all areas, AST lint for literal capability lists, expand ability matrix to filters/bsf/side-data/devices/protocols/stream edits; gate Android/desktop on same schema tests.

## 8) Evidence index (key references)

- Schema/probe: `src/core/engine_probe.py:34-113,279-287,392-571,675-906` (preference lists, format/codec/filter enumeration, encoder option schema, muxer matrix, device enumeration).
- Generic builders: `src/services/engine_service/builders.py:93-260,366-820,1015-1179` (run_encode_job/run_copy_job, metadata/chapters/attachments/disposition/BSF, probe_media).
- Option validation: `src/services/engine_service/options.py:20-160` (`_hardware_decode`, `_supported_encoder_options`, numeric/value validation).
- Option panel: `src/components/encoder_options/panel.py:1-220`, `src/components/encoder_options/model.py`.
- Job model/dispatch: `src/services/job_model.py:1-120`, `src/services/job_dispatch.py:25-99`, `src/main.py:35,714-745,1168`.
- Fixed filters: `src/services/engine_service/graphs.py:267-360`, `src/core/constants.py:73-109`, `src/screens/filters_screen.py:30-120`.
- Curated tables: `src/screens/convert_screen.py:26-165`, `src/screens/compress_screen.py:52-87`, `src/screens/audio_screen.py:28-95`, `src/screens/extract_screen.py:187-414`, `src/screens/join_screen.py:31-138`, `src/screens/streams_screen.py:54-138`, `src/screens/result_screen.py:35-370`.
- Network/HLS workaround: `src/services/engine_service/ops_network.py:10-560`.
- Capability/resolve/safety: `src/services/engine_service/capability.py:23-180`, `src/services/engine_service/resolve.py`, `src/services/engine_service/safety.py:54-120`.
- Tests: `tests/test_capability_schema.py`, `tests/test_ability_matrix.py`, `tests/test_encoder_option_panel.py`, `tests/test_command_parser.py`.
- Runtime (installed wheel): `av==19.0.2`, FFmpeg 9.0.2, 553 codecs / 455 filters / 418 formats / 50 BSFs / 32 frame side-data types / 44 packet side-data types / 238 video formats / 14 container flags / hwdevices `[cuda,qsv,drm,amf]` on this Linux build.
