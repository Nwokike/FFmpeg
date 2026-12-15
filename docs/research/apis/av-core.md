# PyAV Core API map (av 19.0.2) — core modules only

## 1. Header / scope

- **Package:** `av` (PyAV)
- **Exact installed version:** `19.0.2` (`av.__version__` / `av.about.__version__` both `19.0.2`; `.venv/lib/python3.14/site-packages/av-19.0.2.dist-info/METADATA`)
- **Install path (source of truth):** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/av/`
- **Upstream:** PyAV-Org/PyAV — Homepage https://pyav.basswood.io, Source https://github.com/PyAV-Org/PyAV, Bug tracker https://github.com/PyAV-Org/PyAV/issues (METADATA/PyPI). PyPI release for 19.0.2 uploaded 2026-10-21T03:45:30Z. README (v19.0.2) states "This release supports FFmpeg 9.x".
- **License:** BSD-3-Clause (METADATA `License-Expression: BSD-3-Clause`; license files `LICENSE.txt`, `AUTHORS.py`, `AUTHORS.rst` in dist).
- **Python / platform notes:** Requires Python >=3.12 (METADATA classifiers include 3.12-3.15). Installed venv runs Python 3.14.10 (`sys.version`), package is `abi3` wheel layout (`*.abi3.so`). PyPI/README: binary wheels provided for Linux, macOS, Windows with FFmpeg bundled; conda-forge also supported; source build needs FFmpeg dev files + pkg-config. **No Android notes/support mentioned in README/PyPI metadata.** Practical Android/desktop parity implication: device formats/protocols/codecs are determined by the bundled/linked FFmpeg build (`av.formats_available`, `av.codecs_available`, `av.filter.filters_available`, device enumeration); on Android/Termux builds availability may differ (no avfoundation/dshow/v4l2 expectations portable), and hardware accel/device APIs depend on FFmpeg build.
- **Bundled FFmpeg (runtime, from `av._core`):** `ffmpeg_version_info='9.0.2'`; `library_versions` = libavutil (61,1,102), libavcodec (63,1,102), libavformat (63,1,102), libavdevice (63,1,102), libavfilter (12,1,102), libswscale (10,1,102), libswresample (7,1,102); `av.time_base == 1000000`.
- **Scope of this doc:** core modules only (`__init__`, `about`, `container/*`, `stream`, `format`, `device`, `dictionary`, `rational`, `error`, `logging`, `bitstream`, `buffer`, `index`, `plane`, `opaque`, `utils`, `_core` + top-level constants/enums exposed by these). Codec/filter/frame/packet/audio/video/subtitles/sidedata internals are intentionally not inventoried (only referenced where core signatures/types require them).

### Files read (every source file for scoped modules)

Top-level/core: `av/__init__.py`, `av/__init__.pxd`, `av/about.py`, `av/_core.py`, `av/_core.pyi`, `av/_core.pxd`, `av/bitstream.py`, `av/bitstream.pyi`, `av/bitstream.pxd`, `av/buffer.py`, `av/buffer.pyi`, `av/buffer.pxd`, `av/device.py`, `av/device.pyi`, `av/dictionary.py`, `av/dictionary.pyi`, `av/dictionary.pxd`, `av/error.py`, `av/error.pyi`, `av/error.pxd`, `av/format.py`, `av/format.pyi`, `av/format.pxd`, `av/index.py`, `av/index.pyi`, `av/index.pxd`, `av/logging.py`, `av/logging.pyi`, `av/logging.pxd`, `av/opaque.py`, `av/opaque.pxd` (no `opaque.pyi`), `av/plane.py`, `av/plane.pyi`, `av/plane.pxd`, `av/rational.py`, `av/rational.pyi`, `av/rational.pxd`, `av/stream.py`, `av/stream.pyi`, `av/stream.pxd`, `av/utils.py` (no `utils.pyi`). 
Container: `av/container/__init__.py`, `av/container/__init__.pyi`, `av/container/__init__.pxd`, `av/container/core.py`, `av/container/core.pyi`, `av/container/core.pxd`, `av/container/input.py`, `av/container/input.pyi`, `av/container/input.pxd`, `av/container/output.py`, `av/container/output.pyi`, `av/container/output.pxd`, `av/container/streams.py`, `av/container/streams.pyi`, `av/container/streams.pxd`, `av/container/pyio.py`, `av/container/pyio.pxd` (no `pyio.pyi`).
Compiled modules inspected via venv Python (`inspect`/`dir`/`help`/attribute access): `av._core.abi3.so`, `av.bitstream.abi3.so`, `av.buffer.abi3.so`, `av.device.abi3.so`, `av.dictionary.abi3.so`, `av.error.abi3.so`, `av.format.abi3.so`, `av.index.abi3.so`, `av.logging.abi3.so`, `av.opaque.abi3.so`, `av.plane.abi3.so`, `av.rational.abi3.so`, `av.stream.abi3.so`, `av.utils.abi3.so`, `av.container/core.abi3.so`, `av.container/input.abi3.so`, `av.container/output.abi3.so`, `av.container/streams.abi3.so`, `av.container/pyio.abi3.so`.
Metadata checked: `.../av-19.0.2.dist-info/METADATA`.

## 2. Exhaustive API inventory (core)

### 2.1 `av` package top-level (`__init__.py`)

- `__init__.py` imports `_core` first ("MUST import the core before anything else..." to initialize wrapped lib), then imports `av.logging` (capture side effect), then re-exports selected symbols.
- **Re-exported symbols (`__all__`):** `__version__`, `time_base`, `ffmpeg_version_info`, `library_versions`, `AudioCodecContext`, `AudioFifo`, `AudioFormat`, `AudioFrame`, `AudioLayout`, `AudioResampler`, `AudioStream`, `BitStreamFilterContext`, `bitstream_filters_available`, `Codec`, `codecs_available`, `CodecContext`, `open`, `DeviceInfo`, `enumerate_input_devices`, `enumerate_output_devices`, `ContainerFormat`, `formats_available`, `Packet`, `VideoCodecContext`, `VideoFormat`, `VideoFrame`, `VideoStream`.
- **Not in `__all__` but importable/used by code:** `av.error` (and `from av.error import *` behavior not used here; module has its own `__all__`), `av.logging`, `av.dictionary.Dictionary`, `av.rational.AVRational` (not re-exported), `av.stream.*`, `av.buffer.Buffer`, `av.index.*`, `av.plane.Plane`, `av.opaque.OpaqueContainer`, `av.utils.*` (internal), `av.about`, `av._core`. (Evidence: `__init__.py`, runtime `dir()`.)
- **`av.open = av.container.open`** (re-exported). Also exposed as `av.container.open`.
- **`av.get_include() -> str`** (`__init__.py`): returns path to bundled `include` dir for building extensions (`<pkg>/include` if exists else `<pkg>/../include`).

### 2.2 `av.about` (`about.py`)
- `__version__ = "19.0.2"`.

### 2.3 `av._core` (`_core.py`, `_core.pyi`, `_core.pxd`)
- Import side effect: `lib.avdevice_register_all()` at module import (`_core.py`).
- **Constants/data:**
  - `time_base: int = lib.AV_TIME_BASE` (runtime value `1000000`).
  - `ffmpeg_version_info: str` (runtime `"9.0.2"`).
  - `library_meta: dict[str, _Meta]` where `_Meta = {version: tuple[int,int,int], configuration: str, license: str}` (`_core.pyi`). Keys populated: `libavutil`, `libavcodec`, `libavformat`, `libavdevice`, `libavfilter`, `libswscale`, `libswresample`.
  - `library_versions: dict[str, tuple[int, int, int]]` derived from `library_meta`.
- **Internal helper:** `decode_version(v)` returns `(-1,-1,-1)` for negative else `(major,minor,micro)` bit-unpacked.
- **pxd externs:** declares `swscale_version/configuration/license` and `swresample_version/configuration/license` (used by `_core.py`).

### 2.4 `av.container` package

#### `av.container.__init__`
- Re-exports: `Container`, `Flags`, `open` from `.core`; `InputContainer`, `OutputContainer` (`__init__.py`). `__init__.pyi` exports `*` from core/input/output.

#### `av.container.core` (`core.py/.pyi/.pxd`)
- **Sentinel:** `_cinit_sentinel` guards direct `Container.__cinit__` construction.
- **Internal timeout/IO helpers (Cython cfuncs):** `interrupt_cb(timeout_info*)` returns 1 on timeout/clock rollback (stashes RuntimeError "Clock has been changed to before timeout start"), 0 otherwise; `pyav_io_open/_gil` adapts custom `io_open(url, flags, options_dict)` to `AVIOContext` via `PyIOFile`, stores in `container.open_files` keyed by opaque int64; `pyav_io_close/_gil` closes custom pyio entries or falls back to `pyio_close_gil`; `_free_chapters()` frees chapter metadata/array.
- **`class Flags(Flag)` (container/core Flags, distinct from `av.format.Flags`):** members with FFmpeg mapping — `gen_pts` (`AVFMT_FLAG_GENPTS`, "Generate missing pts..."), `ign_idx` (`IGNIDX`), `non_block` (`NONBLOCK`), `ign_dts` (`IGNDTS`), `no_fillin` (`NOFILLIN`), `no_parse` (`NOPARSE`), `no_buffer` (`NOBUFFER`), `custom_io` (`CUSTOM_IO`), `discard_corrupt` (`DISCARD_CORRUPT`), `flush_packets` (`FLUSH_PACKETS`), `bitexact` (`BITEXACT`), `sort_dts` (`SORT_DTS`), `fast_seek` (`FAST_SEEK`), `auto_bsf` (`AUTO_BSF`). (Note: `shortest` appears in `.pyi` but is **not** defined in `.py` runtime enum; runtime members observed: 14 members listed above.)
- **`class AudioCodec(IntEnum)`:** PCM codec-id enum (39 members) mapping `none` + PCM variants (`pcm_alaw`, `pcm_bluray`, `pcm_dvd`, `pcm_f16le/f24le/f32be/f32le/f64be/f64le`, `pcm_lxf`, `pcm_mulaw`, `pcm_s16be/s16be_planar/s16le/s16le_planar/s24be/s24daud/s24le/s24le_planar/s32be/s32le/s32le_planar/s64be/s64le/s8/s8_planar`, `pcm_u16be/u16le/u24be/u24le/u32be/u32le/u8`, `pcm_vidc`). Used by core to set `ptr.audio_codec_id` when input format string contains `:<acodec>`.
- **`class Container` (cdef class):** base for Input/Output; not directly constructible (`__cinit__` enforces sentinel and subclass type).
  - Constructor (`__cinit__`, internal): `(sentinel, file_, format_name, options, container_options, hwaccel, buffer_size, open_timeout, read_timeout, io_open)`. Derives mode from subclass (`OutputContainer` => writeable). Sets `name` from `file_` path/`name`/`<none>`. Copies `options`/`container_options` dicts. Parses `format_name` as `"fmt:acodec"` for input audio codec selection. Builds/allocates format context (`avformat_alloc_output_context2` for write; `avformat_alloc_context` for read). Installs interrupt callback when timeout provided (disarmed then set). Sets `AVFMT_FLAG_GENPTS` by default. Sets up Python IO (`PyIOFile`) when `file_` is not a basestring; wires custom IO callbacks when `io_open` provided. For input: applies per-stream options copy, calls `avformat_open_input` under timeout, sets `input_was_opened`; then resolves `self.format` via `build_container_format` if not specified.
  - **Attributes/properties (pyi + runtime):** `name: str`, `file: Any` (PyIOFile or source), `buffer_size: int`, `io_open: Any`, `open_files: Any` (dict), `format: ContainerFormat`, `options: dict[str,str]`, `container_options: dict[str,str]`, `streams: StreamContainer`, `metadata: dict[str,str]` (lazy for output; eager for input after open), `open_timeout: Real|None`, `read_timeout: Real|None`, `flags: int` (get/set, asserts open), `video_codec_id: int` (get/set, asserts open), `input_was_opened: bool` (bitflag), plus `hwaccel` (pxd).
  - **Methods:** `dumps_format() -> str` (asserts open; captures `av_dump_format` via `logging.Capture`); `__enter__() -> Self`; `__exit__(exc_type, exc_val, exc_tb)` closes; `close()` abstract (`NotImplementedError` in base); `chapters() -> list[Chapter]` (asserts open; returns list of dicts with `id,start,end,time_base(AVRational),metadata`); `set_chapters(chapters: list[Chapter]) -> None` (asserts open; frees/rebuilds `AVChapter` array; `count==0` clears); `__repr__()` includes class/file/name.
  - **Internal:** `err_check(value, filename=self.name)`, `set_timeout(timeout)`, `start_timeout()`, `_assert_open()`.
  - **Cython caveats:** no direct Python construction; relies on sentinel; `__dealloc__` frees format context; `flags` is raw AVFormatContext flags bitmask (also manipulated internally for CUSTOM_IO/GENPTS).

- **`Chapter` TypedDict (pyi):** `{id:int, start:int, end:int, time_base:AVRational, metadata:dict[str,str]}`.
- **`Real` alias (pyi):** `int | float | Fraction | AVRational`.

- **`open(...)` (core.py) — main entrypoint.**
  - Signature (docstring): `open(file, mode='r', **kwargs)`.
  - Actual signature (py/pyi): `(file, mode=None, format=None, options=None, container_options=None, buffer_size=32768, timeout=None, io_open=None, hwaccel=None)`.
  - Overloads (pyi): returns `InputContainer` for `mode='r'` or default string/Path; returns `OutputContainer` for `mode='w'`; union for indeterminate.
  - Behavior: validates `mode` in `{None,'r','w'}`; coerces `Path` to `str`; infers mode from file-like `.mode` when mode omitted; defaults to `'r'`; accepts `timeout` as scalar or `(open_timeout, read_timeout)` tuple (len must be 2); constructs `InputContainer` or `OutputContainer` with `_cinit_sentinel` and all params. `hwaccel` passed only to input container (output passes `None`).
  - Doc highlights: `format` autodetect/default; `options` passed to container+all streams; `container_options` container-only; `buffer_size` honored only for file-like objects (default 32768); timeout semantics (open covers connect+header read/write; read covers each demux/mux/close; seekable output files not timed out; mux timeout poisons later mux/trailer); custom `io_open(url, flags, options)` for nested opens (e.g. DASH/customprotocol); `hwaccel` for hardware-accelerated decoding.

#### `av.container.input.InputContainer` (`input.py/.pyi/.pxd`)
- Extends `Container`. Cython final/cclass.
- **`__cinit__`:** for each already-known stream copies input options dict per-stream (`av_dict_copy`), calls `avformat_find_stream_info` under open timeout, wraps each stream with codec context when decoder found (`avcodec_find_decoder` + `avcodec_alloc_context3` + `avcodec_parameters_to_context`; sets `pkt_timebase`; wraps via `wrap_codec_context(..., hwaccel)`); adds `Data/Attachment/Subtitle/Audio/Video/unknown` streams via `wrap_stream`; if hwaccel requested and `not allow_software_fallback` and no accelerated context found raises `RuntimeError("Hardware accelerated decode requested but no stream is compatible")`; caches metadata from `ptr.metadata`.
- **Properties:** `start_time` (us int or None if `AV_NOPTS_VALUE`), `start_time_realtime` (us since Unix epoch or None; doc notes RTSP/RTCP usefulness), `duration` (us int or None), `bit_rate` (int), `size` (bytes from `avio_size` or None when undetermined/non-seekable).
- **`demux(*args, **kwargs)`**: doc signature `demux(streams=None, video=None, audio=None, subtitles=None, data=None)`. Yields `Packet` from selected streams (`streams.get(...)`); yields dummy flush packets at EOF (one per included stream with empty payload but stream/time_base set). Skips packets whose stream index not selected or out of known range in include bitmap; preallocates reusable read packet; applies `read_timeout` per `av_read_frame`; catches EOFError to break. Notes `AVFMTCTX_NOHEADER` may produce new streams (ignored if outside include bitmap). Memory: malloc/free include bitmap, alloc/free read packet.
- **`decode(*args, **kwargs)`**: doc signature same selection form; yields decoded frames by iterating `demux()` and `packet.decode()`.
- **`seek(offset, *, backward=True, any_frame=False, stream=None, unsupported_frame_offset=False, unsupported_byte_offset=False) -> None`**: integer offset required (TypeError otherwise). Offset in `stream.time_base` units if stream given else `av.time_base`. Flags mapped to `AVSEEK_FLAG_BACKWARD/ANY/FRAME/BYTE`; calls `av_seek_frame`; then `flush_buffers()` (flushes each stream codec context). Pyi exposes subset without unsupported flags; runtime accepts them (keyword-only in py signature includes them).
- **`close()` / dealloc:** `close_input()` releases `streams` and calls `avformat_close_input` if opened.
- **Context manager:** inherited.

#### `av.container.output.OutputContainer` (`output.py/.pyi/.pxd`)
- Extends `Container`. Cython final/cclass.
- **Internal:** `arm_write_timeout()` starts write deadline only for unseekable outputs (no pb, or seekable normal => no timeout). `close_output()` flushes buffered packets, writes trailer once under lock/guard (`started and not done`), handles already-closed Python file, closes pb if no custom file and not `AVFMT_NOFILE`, always frees format context and sets ptr NULL; prevents double trailer segfault by setting done flag in finally. Has `_blocking_depth` to block `close()` during in-flight mux.
- **`__cinit__`:** initializes `streams`, extradata bsf dict, buffered packet list, allocates `packet_ptr`.
- **`add_stream(codec_name, rate=None, options=None, hwaccel=None, **kwargs)`**: creates encoding-capable stream. Overloads for audio/video/subtitle/str codec names. Validates container supports codec via `avformat_query_codec`. Allocates codec context and stream. Sets defaults: video (`pix_fmt=YUV420P`, width=640, height=480, bit_rate=0, bit_rate_tolerance=128000, framerate from `rate or 24`, sets `stream.avg_frame_rate/time_base`); audio (`sample_fmt` from supported config[0], bit_rate=0, bit_rate_tolerance=32000, sample_rate=48000 if rate None else rate, default 2ch layout, `time_base` from ctx); subtitle uses `rate` as time_base-like rational/int? (code path sets no special fields except common). Applies `AV_CODEC_FLAG_GLOBAL_HEADER` when container requires. Copies codecpar from context; constructs `CodecContext`/`Stream`, applies `options` and kwargs as attributes. Warns in docs: configure all streams before muxing first packet.
- **`add_mux_stream(codec_name, rate=None, **kwargs) -> Stream`**: mux-only stream with no `CodecContext`; resolves codec by encoder/decoder/descriptor name; validates support; sets codecpar type/id, width/height/avg_frame_rate or sample_rate as applicable; no options arg.
- **`add_stream_from_template(template, opaque=None, **kwargs)`**: copies from template stream. `opaque` defaults True for non-video. If template has no codec context, delegates to `_add_stream_without_codec_from_template` (supports attachment/data only; copies codecpar/time_base/start_time/duration/disposition/metadata). Otherwise copies codec params into new codec context (resets codec_tag to 0, copies time_base, global header flag, copies flags when not opaque), initializes codecpar from context, marks codec context template-initialized (`_ctxflags|=1`), wraps stream.
- **`_add_stream_without_codec_from_template(...)`** internal; rejects non-attachment/data without codec context.
- **`add_attachment(name, mimetype, data) -> AttachmentStream`**: creates codec-less attachment stream, allocates/copies extradata payload (+null terminator) into codecpar.extradata, sets metadata `filename` and `mimetype`; no per-packet muxing.
- **`add_data_stream(codec_name=None, options=None) -> DataStream`**: creates data stream; optional codec by encoder/decoder/descriptor name with format support check; allocates codec context when codec found, sets global header flag, copies codecpar; otherwise sets codec_type DATA and optional codec_id from descriptor.
- **`start_encoding()`**: idempotent (returns if started). Finalizes/open streams (merges container options into codec context options, opens non-template contexts, tracks used options), copies metadata to container, opens output pb if needed (no AVFMT_NOFILE) using `avio_open2` with interrupt callback, writes header (`avformat_write_header`), logs warning for unused options, sets started flag.
- **`mux(packets)`**: accepts `Packet` or sequence.
- **`mux_one(packet)`**: buffers packet for extradata extraction when needed before header; else calls `_mux_one`.
- **`_mux_one(packet)`**: starts encoding, validates stream_index, rebases packet time_base to output stream time_base, refs packet and interleaves via `av_interleaved_write_frame` under timeout/blocking guard.
- **`_buffer_for_extradata(packet)` / `_try_extract_extradata(packet)`**: for global-header mux streams lacking extradata and no codec context, tries `extract_extradata` BSF to capture `AV_PKT_DATA_NEW_EXTRADATA`; buffers packets until resolved; then writes header and flushes buffered packets. Falls back silently if BSF unavailable/fails.
- **Properties:** `supported_codecs -> set[str]` (iterates codecs and queries format support), `default_video_codec`, `default_audio_codec`, `default_subtitle_codec` (from output format codec ids -> name).
- **`close()`**: refuses if `_blocking_depth` active (`RuntimeError` advising timeout on open); else closes output.
- **`__dealloc__`** frees packet.

#### `av.container.streams.StreamContainer` (`streams.py/.pyi/.pxd`)
- Dynamic container over `Stream` objects.
- **Methods/properties:** `__len__`, `__iter__`, `__getitem__(int|slice)`, `video/audio/subtitles/data/attachments` (tuple filters by `stream.type`), `get(*args, **kwargs) -> list[Stream]` (select by int index, Stream object, tuple/list, or dict like `{video:0}` / `{streams:[...]}`; returns all streams when nothing selected), `best(type: Literal["video","audio","subtitle","data","attachment"], /, related: Stream|None=None) -> Stream|None` (wraps `av_find_best_stream`; returns None when empty or not found).
- **Internal:** `add_stream` asserts index contiguity.

#### `av.container.pyio` (`pyio.py/.pxd`, no pyi)
- Internal adapter for Python file-like objects to FFmpeg `AVIOContext`.
- **`PyIOFile(file, buffer_size, writeable=None)`**: detects readable/writable/seekable/read/write/seek/tell/close; chooses seek func only when seek+tell and seekable not false; validates read/write capability; allocates AVIO buffer/context (`avio_alloc_context`), sets `seekable`/`max_packet_size`; `__dealloc__` frees custom iocontext buffer/context.
- Callbacks: `pyio_read`, `pyio_write`, `pyio_seek` (handles `AVSEEK_SIZE` by returning -1; tracks pos; returns tell/pos on seek), `pyio_close_gil` (`avio_close`), `pyio_close_custom_gil` (flush, call file.close if present, detach). Exceptions are stashed via `stash_exception()` across nogil boundaries.

### 2.5 `av.stream` (`stream.py/.pyi/.pxd`)

- **`Disposition(IntFlag)`:** `default(1<<0)`, `dub(1<<1)`, `original(1<<2)`, `comment(1<<3)`, `lyrics(1<<4)`, `karaoke(1<<5)`, `forced(1<<6)`, `hearing_impaired(1<<7)`, `visual_impaired(1<<8)`, `clean_effects(1<<9)`, `attached_pic(1<<10)`, `timed_thumbnails(1<<11)`, `non_diegetic(1<<12)`, `captions(1<<16)`, `descriptions(1<<17)`, `metadata(1<<18)`, `dependent(1<<19)`, `still_image(1<<20)`, `multilayer(1<<21)`.
- **`Discard(IntEnum)`:** `none=AVDISCARD_NONE`, `default=AVDISCARD_DEFAULT`, `nonref=AVDISCARD_NONREF`, `bidir=AVDISCARD_BIDIR`, `nonintra=AVDISCARD_NONINTRA`, `nonkey=AVDISCARD_NONKEY`, `all=AVDISCARD_ALL`.
- **`wrap_stream(container, c_stream, codec_context) -> Stream`** (cfunc): selects `VideoStream`/`AudioStream`/`SubtitleStream`/`AttachmentStream`/`DataStream`/`Stream` by `codecpar.codec_type`, bypasses normal `__cinit__` sentinel.
- **`class Stream`** (cdef): represents one stream in container; attribute access for unknown attrs is delegated to codec_context via `__setattr__` (convenience setter). Not manually instantiable.
  - Constructor guard: `__cinit__` raises `RuntimeError("cannot manually instantiate Stream")` unless sentinel.
  - Properties/attrs: `name: str|None` (class attr in pyi; base not populated), `container: Container`, `codec: Codec` (pyi), `codec_context: CodecContext` (may be None for mux-only/data/attachment cases), `metadata: dict[str,str]`, `id` (get/set; None sets 0; asserts open), `profiles` (from codec_context or []), `profile` (from codec_context or None), `index`, `options` (pyi; convenience via codec_context), `time_base` (get returns AVRational; set converts via `to_avrational`; asserts open), `average_rate`, `base_rate`, `guessed_rate` (declared in pyi; backed by codec/stream semantics in compiled/runtime class), `start_time` (int|None), `duration` (int|None), `disposition` (`Disposition`), `discard` (`Discard`, get/set), `frames` (`nb_frames`, 0 if unknown), `language` (metadata `language`), `type` (`"video"|"audio"|"data"|"subtitle"|"attachment"|"unknown"`), `codec_tag: str` (pyi), `index_entries -> IndexEntries` (lazy wrapper).
  - Methods/internal: `_init`, `_is_open`, `_assert_open`, `_assert_has_codec_context`, `_finalize_for_output()` (copies metadata to avdict, syncs time_base/codecpar to output stream), `_set_id`.
  - **`__setattr__` behavior:** for `id/disposition/discard/time_base` asserts open and sets stream fields directly; otherwise sets attribute on `codec_context` if present.
- **`class DataStream(Stream)`**: `type` literal data. `name` property returns codec descriptor name for `codecpar.codec_id` or None.
- **`class AttachmentStream(Stream)`**: `name` from metadata `filename`; `mimetype` from metadata `mimetype`; `data -> bytes` copies extradata payload (or `b""`).

### 2.6 `av.format` (`format.py/.pyi/.pxd`)

- **`class Flags(Flag)` (format flags):** `no_file` (`AVFMT_NOFILE`), `need_number` (`NEEDNUMBER`), `experimental`, `show_ids`, `global_header`, `no_timestamps`, `generic_index`, `ts_discont`, `variable_fps`, `no_dimensions`, `no_streams`, `no_bin_search`, `no_gen_search`, `no_byte_seek`, `ts_nonstrict`, `ts_negative`, `seek_to_pts`. (Values observed include 1,2,4,8,64,128,256,512,1024,2048,4096,8192,16384,32768,131072,262144,67108864.)
- **`class ContainerFormat`** (cdef final): descriptor for input/output container format.
  - `__cinit__(name, mode=None)`: if not sentinel, stores name; looks up input (`av_find_input_format`) when mode is None/'r'; looks up output (`av_guess_format`) when mode is None/'w'; raises `ValueError("no container format {name!r}")` if neither found.
  - Properties: `name`, `long_name` (prefers output), `input` (input-only view or None/self), `output` (output-only view or None/self), `is_input`, `is_output`, `extensions` (set union from iptr/optr extensions, comma-split), `flags` (bitmask OR of iptr/optr flags), `no_file` bool, `fixed_framesize` bool (bitmask `0x80000`, "FFmpeg 9 and up").
- **`build_container_format(iptr, optr)`** cfunc.
- **`get_output_format_names()` / `get_input_format_names()`** cfuncs.
- **`formats_available: set[str]`** = output names union input names (runtime count observed 418 in this build).

### 2.7 `av.device` (`device.py/.pyi`)

- **`class DeviceInfo`**: simple data holder.
  - `__init__(name: str, description: str, is_default: bool, media_types: list[str])`.
  - Attributes: `name`, `description`, `is_default`, `media_types`.
  - `__repr__()` => `<av.DeviceInfo {name!r} {description!r}{' (default)' if default}>`.
- **`enumerate_input_devices(format_name: str) -> list[DeviceInfo]`**: finds input format by name else `ValueError("no such input format: ...")`; calls `avdevice_list_input_sources`; on `NotImplementedError` falls back to `_enumerate_via_log_fallback` (opens format with `list_devices=1`, captures INFO logs, parses `[idx] description` lines, classifies video/audio sections). Returns device list with media types from API or fallback.
- **`enumerate_output_devices(format_name: str) -> list[DeviceInfo]`**: finds output format by name else `ValueError`; calls `avdevice_list_output_sinks`; no fallback path implemented (propagates FFmpegError/NotImplementedError as err_check raises).
- **Platform/build caveat:** availability depends on FFmpeg device support. Fallback is specific to formats like avfoundation that log device lists instead of implementing get_device_list.

### 2.8 `av.dictionary` (`dictionary.py/.pyi/.pxd`)
- **`class Dictionary`** (final cdef): mutable mapping-like wrapper over `AVDictionary*`.
  - `__cinit__(*args, **kwargs)`: updates from positional mappings/iterables and kwargs.
  - `__dealloc__`: frees AVDictionary.
  - Mapping ops: `__getitem__`, `__setitem__`, `__delitem__`, `__len__` (`av_dict_count`), `__iter__` (yields keys via `AV_DICT_IGNORE_SUFFIX`), `keys()` returns list, `__repr__()` as `av.Dictionary({...})`.
  - `copy() -> Dictionary` (`av_dict_copy`).
  - `pop(key) -> str`.
  - `update(other=(), /, **kwds)` supports Dictionary (copy), mapping-with-keys, iterable of pairs, then kwargs.
- **`wrap_dictionary(input_)`** cfunc.

### 2.9 `av.rational` (`rational.py/.pyi/.pxd`)

- **`class AVRational`** (final cdef): exact rational stored as two int32s, reduced to lowest terms with positive denominator; denominator 0 allowed (`1/0`, `-1/0`, `0/0` semantics). Falsy when `num==0 or den==0` (covers unset/inf/undef cases).
  - `__init__(num=0, den=1)`: accepts Rational (extracts numerator/denominator when den==1 case optimization) and reduces via `lib.av_reduce(..., INT32_MAX)`; raises `OverflowError` if not reducible to int32.
  - Properties: `num`, `den`, `numerator`, `denominator`.
  - Methods/operators: `__repr__`/`__str__`, `__bool__`, `__float__` (nan for 0/0, +/-inf for x/0), `__hash__` (inf/undef special-cased; finite hashes like Fraction), `__reduce__` for pickling, comparisons (`__eq__`, `__lt__`, `__le__`, `__gt__`, `__ge__`) with special ordering for inf/undef/nan/foreign real/decimal; arithmetic `__neg__`, `__mul__/__rmul__`, `__truediv__/__rtruediv__`, `__add__/__radd__`, `__sub__/__rsub__`. AVRational×AVRational uses FFmpeg `av_mul_q/av_div_q/av_add_q/av_sub_q` (int64 intermediates, reduced/approximated to int32); mixed-type arithmetic promotes to `Fraction`.
  - `from_avrational(q)` cfunc reduces FFmpeg AVRational and returns Python AVRational.
  - `numbers.Rational.register(AVRational)`.
- Cython caveat: constructed values are normalized by `av_reduce`; arithmetic with other rationals may approximate when result exceeds int32 range.

### 2.10 `av.error` (`error.py/.pyi`)

- **Purpose:** FFmpeg/libav error mapping + exception hierarchy.
- **Helpers:** `code_to_tag(code:int)->bytes` (4-byte LE tag), `tag_to_code(tag:bytes)->int` (validates 4-byte), `err_check(res:int, filename=None)->int` (raises mapped exception on negative/res error; returns res when >=0; also drains stashed callback exceptions; attaches last error log when available).
- **Core exception:** `FFmpegError(Exception)` with `errno`, `strerror`, `filename`, `log` (tuple from `av.logging.get_last_error()`/last log), args `[code,message,(filename),(log)]`; `__str__` formats errno/message/filename/last log.
- **Sentinel/callback errors:** `c_PYAV_STASHED_ERROR = tag_to_code(b'PyAV')`; `PyAVCallbackError` maps to this.
- **Bases/categories:** `LookupError(FFmpegError, LookupError)`, `HTTPError(FFmpegError)`, `HTTPClientError(FFmpegError)`, `UndefinedError(FFmpegError)`.
- **Enum:** `ErrorType(IntEnum)` built from FFmpeg spec table + PyAV callback; members include BSF_NOT_FOUND, BUG, BUFFER_TOO_SMALL, DECODER_NOT_FOUND, DEMUXER_NOT_FOUND, ENCODER_NOT_FOUND, EOF, EXIT, EXTERNAL, FILTER_NOT_FOUND, INVALIDDATA, MUXER_NOT_FOUND, OPTION_NOT_FOUND, PATCHWELCOME, PROTOCOL_NOT_FOUND, UNKNOWN, EXPERIMENTAL, INPUT_CHANGED, OUTPUT_CHANGED, HTTP_BAD_REQUEST/UNAUTHORIZED/FORBIDDEN/NOT_FOUND/TOO_MANY_REQUESTS/OTHER_4XX/SERVER_ERROR, PYAV_CALLBACK (27 members total observed). `ErrorType.tag` property returns 4-byte tag; `ErrorType.strerror` returns FFmpeg/PyAV message.
- **FFmpeg-mapped classes (from spec):** `BSFNotFoundError(LookupError)`, `BugError(FFmpegError, RuntimeError)`, `BufferTooSmallError(FFmpegError, ValueError)`, `DecoderNotFoundError`, `DemuxerNotFoundError`, `EncoderNotFoundError`, `EOFError(FFmpegError, builtins.EOFError)`, `ExitError`, `ExternalError`, `FilterNotFoundError`, `InvalidDataError(FFmpegError, ValueError)`, `MuxerNotFoundError`, `OptionNotFoundError`, `PatchWelcomeError`, `ProtocolNotFoundError`, `UnknownError`, `ExperimentalError`, `InputChangedError`, `OutputChangedError`, `HTTPBadRequestError/Unauthorized/Forbidden/NotFound/TooManyRequests/OtherClientError` (HTTPClientError bases), `HTTPServerError(HTTPError)`, `PyAVCallbackError(FFmpegError, RuntimeError)`.
- **Errno-mapped builtin-like classes (also subclass FFmpegError):** `PermissionError`, `BlockingIOError`, `ChildProcessError`, `ConnectionAbortedError`, `ConnectionRefusedError`, `ConnectionResetError`, `FileExistsError`, `InterruptedError`, `IsADirectoryError`, `FileNotFoundError`, `NotADirectoryError`, `BrokenPipeError`, `ProcessLookupError`, `TimeoutError`, `MemoryError`, `NotImplementedError`, `OverflowError`, `OSError` (catch-all remaining errno codes), plus `ArgumentError(FFmpegError, ValueError)` for `EINVAL`.
- **`classes: dict[int, Exception]`** maps error codes to exception classes (runtime observed 158 mapped codes including errno mappings).
- **Internal callback stash:** `stash_exception(exc_info=None)` stores exception in thread-local and returns `-c_PYAV_STASHED_ERROR`; `err_check` re-raises stashed exceptions first.

### 2.11 `av.logging` (`logging.py/.pyi`)

- **Levels/constants:** `PANIC=0`, `FATAL=8`, `ERROR=16`, `WARNING=24`, `INFO=32`, `VERBOSE=40`, `DEBUG=48`, `TRACE=56`, `CRITICAL=FATAL(8)`.
- **Functions:**
  - `adapt_level(level:int)->int` maps FFmpeg levels to Python logging levels (<=FATAL->CRITICAL 50, <=ERROR 40, <=WARNING 30, <=INFO 20, <=VERBOSE 10, <=DEBUG 5, TRACE/other 1).
  - `get_level()` / `set_level(level: int|None)` (default ignores ffmpeg logs by installing no-op callback; int installs callback and threshold; invalid type raises ValueError).
  - `set_libav_level(level)` calls `av_log_set_level` (affects terminal output when PyAV callback disabled/default as documented).
  - `restore_default_callback()` restores FFmpeg default callback.
  - `get_skip_repeated()` / `set_skip_repeated(v)` controls duplicate suppression.
  - `get_last_error() -> tuple[int, tuple[int,str,str] | None]` returns error count and last ERROR log.
  - `log(level, name, message)` sends a log through libav (mostly for testing).
- **`class Capture`**: context manager for capturing logs.
  - `__init__(local=True)` stores into thread-local capture list when local, else global.
  - `__enter__() -> list[tuple[int,str,str]]`; `__exit__` pops capture list.
  - Captured entries are `(level, name, message)`.
- **Internal behavior/caveats:** module configures `libav` logger level to WARNING if not already configured; installs no-op callback by default at import (`lib.av_log_set_callback(nolog_callback)`). Callback formats ffmpeg messages, skips by threshold, suppresses repeats (with repeat summary), records last ERROR for `err_check`, emits to Capture or Python `logging.getLogger("libav.<name>")`. GIL is acquired for Python-side handling.

### 2.12 `av.bitstream` (`bitstream.py/.pyi/.pxd`)

- **`class BitStreamFilterContext`** (final cdef):
  - `__init__(filter_description: str|bytes, in_stream: Stream|Codec|str|None=None, out_stream: Stream|None=None)`.
    - Parses filter description (`av_bsf_list_parse_str`), initializes (`av_bsf_init`).
    - If `in_stream` is `Stream`, copies codecpar in. If it's `Codec` or codec name string, only sets `par_in.codec_id/type` (enough for codec-specific filters like `h264_mp4toannexb`).
    - If `out_stream` given, copies `par_out` to output stream codecpar and syncs output codec context parameters when present.
  - `filter(packet: Packet|None=None) -> list[Packet]`: sends packet (or flush with None) via `av_bsf_send_packet`, drains received packets until EAGAIN/EOF.
  - `flush()`: resets internal BSF state (`av_bsf_flush`).
  - `__dealloc__` frees BSF.
- **`bitstream_filters_available: set[str]`** (runtime observed 50 in this build).

### 2.13 `av.buffer` (`buffer.py/.pyi/.pxd`)

- **`class Buffer`** (cdef base, supports Python buffer protocol):
  - Internal C methods: `_buffer_size()`, `_buffer_ptr()`, `_buffer_writable()`.
  - `__getbuffer__` fills `Py_buffer`; rejects writable request when not writable.
  - `buffer_size` property (int).
  - `buffer_ptr` property (memory address as int).
  - `update(input)` copies bytes-like buffer into existing buffer; requires writable; validates exact size match.
- **`ByteSource` / `bytesource()`** internal helpers for bytes/bytearray/memoryview/buffer-protocol inputs.
- Cython caveat: no Python-level size/ptr override except C subclass implementation; exact-size update only.

### 2.14 `av.index` (`index.py/.pyi/.pxd`)

- **`class IndexEntry`** (final cdef, not manually instantiable): thin wrapper over copied `AVIndexEntry`.
  - Properties: `pos:int`, `timestamp:int`, `flags:int`, `is_keyframe:bool`, `is_discard:bool`, `size:int`, `min_distance:int`.
  - `__repr__` includes fields.
- **`class IndexEntries`** (final cdef sequence-like view): exposed as `Stream.index_entries`.
  - `__len__()`, `__iter__()`, `__getitem__(int|slice)` (bounds-checked; supports negative int and slice).
  - `search_timestamp(timestamp, *, backward: bool = True, any_frame: bool = False) -> int` wraps `av_index_search_timestamp`; returns index or -1.
  - Raises assertion if container/stream not open.

### 2.15 `av.plane` (`plane.py/.pyi/.pxd`)

- **`class Plane(Buffer)`** (cdef): base for audio/video planes.
  - `__cinit__(frame: Frame, index: int)`.
  - Attributes: `frame`, `index`.
  - `__repr__` shows buffer size and pointer.
  - `_buffer_ptr()` returns `frame.ptr.extended_data[index]`.

### 2.16 `av.opaque` (`opaque.py/.pxd`, no pyi)

- **`class OpaqueContainer`**: manages Python objects attached to FFmpeg opaque/buffer refs.
  - `add(v: object) -> AVBufferRef*` (cfunc): allocates key, creates AVBufferRef with `key_free` callback that pops object on release.
  - `get(name) -> object|None`, `pop(name) -> object|None` by key pointer.
- **Module singleton:** `opaque_container = OpaqueContainer()` (internal; used for keeping Python refs alive across FFmpeg-owned buffers/callback lifetimes).
- Cython caveat: key is per-buffer uint64, not `id(v)`; free callback acquires GIL.

### 2.17 `av.utils` (`utils.py`, no pyi)

Internal Cython helpers (not public API in `__all__`): `_decode`, `avdict_to_dict(input) -> dict`, `dict_to_avdict(dst, src)`, `to_avrational(frac, input AVRational*)`, `check_ndarray(array, dtype, ndim)`. Uses UTF-8 with surrogateescape for dict conversions.

## 3. Current app usage (this repo)

Searched `/home/Nwokike/.zcode/workspace/default/FFmpeg/src` and `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests` for `av` core symbols.

### Used core APIs (file:line)

- `import av` / top-level module use: `src/core/engine_probe.py:34,585,629,634,635,644,762,822,833,1037,1055`, `src/core/versions.py:15,29`, `src/services/engine_service/__init__.py:3` (re-export for patching), `src/services/engine_service/graphs.py:9`, `src/services/engine_service/options.py:8`, `src/services/engine_service/sizing.py:5`, `src/services/engine_service/logs.py:9`, `src/services/engine_service/resolve.py:5`, `src/services/engine_service/ops_extract.py:11`, `src/services/engine_service/ops_container.py:11`, `src/services/engine_service/ops_subtitles.py:24`, `src/services/engine_service/ops_audio.py:9`, `src/services/engine_service/ops_network.py:570` (`av.BitStreamFilterContext`), `src/services/engine_service/capability.py:7`, `src/services/engine_service/builders.py:14,774` (`av.BitStreamFilterContext`), tests many (`tests/conftest.py:21,64`, `tests/test_capability_schema.py:14`, `tests/test_convert_dts.py:20,39,58`, `tests/test_concat.py:19`, `tests/test_filters_v2.py:7,56`, `tests/test_encoder_option_panel.py:215,217,407,409`, `tests/test_https_stream.py:8,118`, `tests/test_probe_silence.py:9,69`, `tests/test_e2e_real_media.py:19,109,120`, `tests/test_engine_params.py:26`, `tests/test_remux_dossier.py:34/40`).
- `av.open(...)` (core): `src/core/engine_probe.py:392,635,1037,1055`, `src/services/engine_service/builders.py:93`, `src/services/engine_service/ops_extract.py:48,236,399,522,568`, `src/services/engine_service/ops_container.py:104,373,445,479,572,574,689,691`, `src/services/engine_service/ops_subtitles.py:62,63,64`, `src/services/engine_service/ops_audio.py:26` (+ more in builders/other ops not all shown by first grep slice), tests: `tests/conftest.py:23`, `tests/test_convert_dts.py:33,50,60,67`, `tests/test_concat.py:22`, `tests/test_filters_v2.py:56`, `tests/test_encoder_option_panel.py:217,409`, `tests/test_e2e_real_media.py:109`.
- `av.time_base`: `src/core/engine_probe.py:1063`, `src/services/engine_service/ops_extract.py:55,249,527`, `src/services/engine_service/ops_container.py:453,483,589,701`, `tests/test_e2e_real_media.py:120`.
- `av.ffmpeg_version_info`: `src/core/engine_probe.py:284`, `src/core/versions.py:31`.
- `av.library_versions`: `src/core/engine_probe.py:290,487`.
- `av.formats_available`: `src/core/engine_probe.py:481` (via `_find_attr`), `tests/test_probe_silence.py:69`.
- `av.bitstream_filters_available`: `src/core/engine_probe.py:483`.
- `av.ContainerFormat`: `src/core/engine_probe.py:495` and probe format metadata use.
- `av.logging` (`set_level`, `Capture`): `src/core/engine_probe.py:585,634`, `src/services/engine_service/logs.py:35,9`.
- `av.error.*` / exception types: `src/services/engine_service/graphs.py:10`, `src/services/engine_service/logs.py:84` (`InvalidDataError`), `src/services/engine_service/resolve.py:148,156,158,172` (`error.TimeoutError/InvalidDataError` and dynamic lookup), `src/services/engine_service/ops_container.py:12`, `src/services/engine_service/builders.py:15`, `tests/test_https_stream.py:118` (`ProtocolNotFoundError`).
- `av.AVRational`: `src/services/engine_service/logs.py:64,66,69,70`, `tests/test_engine_params.py:29`.
- `av.BitStreamFilterContext`: `src/services/engine_service/ops_network.py:570`, `src/services/engine_service/builders.py:774`.
- `av.enumerate_input_devices` / `av.enumerate_output_devices`: `src/core/engine_probe.py:822,833`.
- Container/stream methods/properties (core): `out.set_chapters`/`inp.chapters()` `src/services/engine_service/builders.py:116,740,758,1126`, `tests/test_remux_dossier.py:40,168`; `out.start_encoding()` `src/services/engine_service/builders.py:240`; `out.add_stream_from_template(...)` `src/services/engine_service/ops_network.py:543`, `src/services/engine_service/ops_subtitles.py:71,76`, `src/services/engine_service/builders.py:701,707`; `out.add_attachment(...)` `src/services/engine_service/builders.py:678,689`, tests `tests/test_e2e_real_media.py:684`; `container.dumps_format()` used by encoder option panel tests (`tests/test_encoder_option_panel.py:407+` context); `InputContainer.decode/demux/seek/streams` used broadly in engine services/tests.
- `Disposition` (stream enum): `tests/test_remux_dossier.py:34`.

### Core APIs present but not used by app/tests (gaps/no UI path today)

- `av.get_include()`.
- `av.about.__version__` direct import (app uses `av.__version__`).
- `av.dictionary.Dictionary` (no direct use; app passes plain dict options).
- `av.error` rich hierarchy beyond selected exceptions: `FFmpegError` attributes (`errno/strerror/filename/log`), `ErrorType` enum/tag/strerror, HTTP/EOF/Exit/External/InputChanged/OutputChanged/BSF*/Decoder*/Demuxer*/Encoder*/Filter*/Muxer*/Option*/ProtocolNotFound*/Unknown/Experimental/PatchWelcome/Bug/BufferTooSmall/PyAVCallback and errno-mapped classes, `code_to_tag/tag_to_code/err_check/classes`.
- `av.logging` controls beyond set_level/Capture: `get_level`, `set_libav_level`, `restore_default_callback`, `get_skip_repeated/set_skip_repeated`, `get_last_error`, `log`, level constants.
- `av.container.Flags` / `Container.flags` bitmask manipulation; `Container.video_codec_id` setter/getter; `Container.container_options`/`open_files`/`io_open`/`buffer_size` introspection; `Container.dumps_format()` not used in app UI/services (only test context).
- `av.open` advanced args not surfaced in UI: `mode` default inference behaviors, `format` override, `options`/`container_options` split (used partially), `buffer_size`, `timeout` tuple (used), custom `io_open`, `hwaccel` (not used), container format selection `"fmt:acodec"`.
- `InputContainer` rich metadata/properties: `start_time_realtime`, `size`, `bit_rate`, `duration/start_time` (duration/start used indirectly in some places), `demux` selection forms (`video=`, tuple, data/attachment streams) not generally exposed.
- `OutputContainer`: `add_stream` full kw/options/hwaccel/rate semantics; `add_mux_stream`; `add_stream_from_template` opaque/kwargs; `add_data_stream`; `add_attachment` (used) but no UI; `mux`/`mux_one` direct packet muxing (engine uses); `start_encoding` (used); `supported_codecs`, `default_video_codec/default_audio_codec/default_subtitle_codec`.
- `StreamContainer.best()` not used by app (app selects manually).
- `Stream` properties/controls not surfaced: `id` set/get, `profiles/profile`, `index_entries`, `base_rate/average_rate/guessed_rate`, `disposition`/`discard` setters (Disposition imported in tests only), `language` setter via metadata, `time_base` setter, `frames`, `codec_tag`/metadata mutation behavior, `__setattr__` proxy to codec_context.
- `DataStream`/`AttachmentStream` typed access (`name/mimetype/data`) not exposed in UI.
- `av.format.Flags`, `ContainerFormat` rich properties (`extensions/flags/no_file/fixed_framesize/is_input/is_output/input/output`) only lightly probed.
- `av.DeviceInfo`/device enumeration used only in probe; no UI for selecting/opening device streams.
- `av.rational.AVRational` class features (zero-denom inf/undef semantics, arithmetic, comparison/hash) only minimally used.
- `av.bitstream.bitstream_filters_available` and `BitStreamFilterContext.filter/flush` used internally only (builders/network); no user-facing BSF chain UI.
- `av.buffer.Buffer`/`Plane`/`IndexEntry`/`IndexEntries.search_timestamp` not used.
- `av.opaque` entirely internal.
- `av.utils` internal.
- `av._core.library_meta` not used (only `library_versions`/`ffmpeg_version_info`).

## 4. Gaps / opportunities for a 1:1 UI over av (core scope)

### Container open / transport / demux
- Expose `av.open()` full parameter surface: read/write mode, explicit format, container_options vs per-stream options, buffer_size (file-like IO), timeout scalar/tuple, custom `io_open` callback (for custom protocols/DASH-like segmented IO), hwaccel selection for decode. (Source: `container/core.py:open`.)
- Expose container flags (`av.container.Flags`) and raw `container.flags`; `video_codec_id`; metadata read/write; chapter read/edit (`chapters/set_chapters` with id/start/end/time_base/metadata). Current app only copies chapters in some paths.
- Expose `dumps_format()` output for diagnostics.
- Input probing surface: `start_time`, `start_time_realtime` (RTSP/RTCP camera-clock alignment), `duration`, `bit_rate`, `size` (None for non-seekable), `streams` full metadata/disposition/language.
- Seek controls: offset units by selected stream time_base vs av.time_base, backward/any_frame toggles, stream selection; expose unsupported frame/byte seek flags only as expert/debug (FFmpeg support format-dependent; pyav warns not supported by any known format).
- Demux controls: stream selection by index/type, audio/video/subtitles/data/attachments, and `StreamContainer.best()` auto-pick.

### Output/mux/remux
- Stream creation paths: `add_stream` (codec, rate, options, hwaccel, kwargs like width/height/bit_rate/time_base/pix_fmt etc via setattr), `add_mux_stream` (pre-encoded passthrough), `add_stream_from_template` (remux/copy with opaque flag), `add_data_stream`, `add_attachment(name,mimetype,data)`.
- Mux lifecycle: explicit `start_encoding()`/header timing constraints, `mux`/`mux_one` packet-level control, interleaved write behavior, trailer/close behavior and timeout caveats.
- Expose `supported_codecs` and default codec names per container (`default_video_codec/audio_codec/subtitle_codec`).
- Expose metadata and chapter authoring on output containers.

### Streams / timing / disposition
- Per-stream full controls: `id`, `time_base` (get/set), `index`, `type`, `frames`, `duration/start_time`, `average_rate/base_rate/guessed_rate`, `language`, `metadata`, `disposition` flags, `discard` policy (`none/default/nonref/bidir/nonintra/nonkey/all`), `profile/profiles`, `codec_tag`, `codec_context` presence, `index_entries` and timestamp search.
- Attachment/data stream inspection: attachment `name/mimetype/data` bytes; data stream codec/name.

### Formats/devices/bitstream/index/buffers
- Format discovery: `av.formats_available`, `ContainerFormat` properties (name/long_name/extensions/flags/no_file/fixed_framesize/input/output views).
- Device discovery/open: `DeviceInfo` fields and `enumerate_input_devices`/`enumerate_output_devices`; note fallback parsing from logs for avfoundation-like formats and NotImplementedError/unsupported cases.
- Bitstream filters: enumerate `bitstream_filters_available`; configure `BitStreamFilterContext(filter_description, in_stream, out_stream)`, run `filter(packet|None)` and `flush()` (packet-level UI/advanced pipeline).
- Index inspection: `stream.index_entries`, `IndexEntry` fields, `search_timestamp` for fast seek/keyframe navigation.
- Buffer/plane/opaque low-level access: `Buffer.buffer_ptr/buffer_size/update` and `Plane` buffer view; mostly for advanced zero-copy/debug tooling.

### Errors/logging/diagnostics
- Surface structured FFmpeg errors (`FFmpegError.errno/strerror/filename/log`), `ErrorType` values/tags, and exception classes (including HTTP/timeout/EOF/protocol/option-not-found etc.) for actionable UI messages.
- Logging controls: level get/set/libav-level/default callback restore, repeated-log suppression, last error capture, log capture context manager, manual `log()`.

### Platform quirks affecting Android vs desktop parity

- **FFmpeg build-dependent surface:** available muxers/demuxers/codecs/filters/devices/protocols come from the linked FFmpeg build (`_core.library_meta`/`library_versions`/`ffmpeg_version_info`, `formats_available`, device enumeration). Android builds may lack desktop device backends (avfoundation/dshow/v4l2) or include different protocol TLS/crypto support.
- **Device enumeration:** `avfoundation` uses log-parsing fallback; other backends may not support list APIs (`NotImplementedError`). Output device enumeration has no fallback.
- **Timeout behavior:** input timeouts use interrupt callback and monotonic clock; output timeout only armed for unseekable outputs (sockets/pipes), not seekable files; timed-out mux poisons further mux/trailer (`container/core.py` + `output.py`).
- **Custom IO:** file-like objects must provide proper read/write/seek/tell/seekable semantics; seekability affects timeout/size and pyio seek behavior.
- **Threading/close caveat:** `OutputContainer.close()` raises if another thread is writing (`_blocking_depth` guard); callback/log capture interacts with GIL/thread-local state.
- **Cython/data-shape caveats:** `AVRational` is int32 reduced/approximated for AVRational×AVRational ops; zero-denom values represent inf/undef; `Dictionary` stores string->string; container/stream objects are not user-constructible; many operations assert container open and map FFmpeg errors via `err_check`.
- **This installed wheel context:** Linux x86_64 abi3 wheel for Python 3.14 (`.../site-packages/av/*.abi3.so`), FFmpeg 9.0.2 libraries bundled/linked as reported by `_core`. The project target is a Flet Android/desktop app, but Android parity depends on delivering a compatible PyAV/FFmpeg build on Android (not evidenced by this Linux venv).

## 5. Online cross-check notes

- PyPI JSON for `av==19.0.2` confirmed version, summary, BSD-3-Clause, Python >=3.12, project URLs, authors, release date 2026-10-21T03:45:30Z, and wheel/platform artifacts (Linux/macOS/Windows, manylinux/musllinux/aarch64/x86_64/armv7l, macOS x86_64/arm64, Windows amd64/arm64). (https://pypi.org/pypi/av/19.0.2/json)
- GitHub raw README for tag `v19.0.2` confirmed "supports FFmpeg 9.x", Python 3.12+, binary wheels on Linux/macOS/Windows, conda-forge, source build requirements; no Android mention. (https://raw.githubusercontent.com/PyAV-Org/PyAV/v19.0.2/README.md)
- Local runtime confirms FFmpeg 9.0.2 library versions and av.time_base=1000000, matching PyAV 19.x/FFmpeg 9.x claim.
- DDGS text search tool returned an MCP error in this environment; no conflicting online docs were used beyond PyPI/GitHub raw.
