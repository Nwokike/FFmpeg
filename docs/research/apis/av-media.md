# PyAV Media Modules API Inventory (installed `av` 19.0.2)

## 1. Scope / source of truth

- **Package**: `av` (PyAV)
- **Exact installed version**: `19.0.2` (`av.__version__`, `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/av/about.py`)
- **Install path**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/av/`
- **Python**: CPython 3.14 (`abi3` extension modules present)
- **Upstream (metadata)**: homepage `https://pyav.basswood.io`; source `https://github.com/PyAV-Org/PyAV`; bug tracker `https://github.com/PyAV-Org/PyAV/issues` (from installed dist metadata `av-19.0.2`).
- **License**: `BSD-3-Clause` (dist metadata `License-Expression`).
- **Cross-check note**: Upstream metadata points to PyAV-Org/PyAV / pyav.basswood.io. No online source was needed beyond metadata because the installed source (`.py`/`.pyi`/`.pxd`) and runtime introspection (`inspect`/`dir` on the installed `.abi3.so` modules) provided full signatures/attributes for the requested modules. This doc reflects the **installed 19.0.2** API, not a newer upstream revision.

### Files read (every source file in scope)

Codec (`av/codec/`): `__init__.py`, `__init__.pxd`, `codec.py`, `codec.pyi`, `codec.pxd`, `context.py`, `context.pyi`, `hwaccel.py`, `hwaccel.pyi`, `hwaccel.pxd` (not present; inspected module), plus compiled `codec.abi3.so`, `context.abi3.so`, `hwaccel.abi3.so` via runtime introspection.

Filter (`av/filter/`): `__init__.py`, `__init__.pyi`, `__init__.pxd`, `filter.py`, `filter.pyi`, `context.py`, `context.pyi`, `graph.py`, `graph.pyi`, `link.py`, `link.pyi`, `loudnorm.py`, `loudnorm.pyi`, `loudnorm_impl.c`, `loudnorm_impl.h`, plus compiled `.abi3.so` modules inspected.

Frame/packet: `av/frame.py`, `av/frame.pyi`, `av/frame.pxd`, `av/packet.py`, `av/packet.pyi`, `av/packet.pxd`.

Audio (`av/audio/`): `__init__.py`, `__init__.pyi`, `__init__.pxd`, `codeccontext.py/.pyi`, `fifo.py/.pyi`, `format.py/.pyi`, `frame.py/.pyi`, `layout.py/.pyi`, `plane.py/.pyi`, `resampler.py/.pyi`, `stream.py/.pyi` (+ compiled modules inspected).

Video (`av/video/`): `__init__.py`, `__init__.pyi`, `__init__.pxd`, `codeccontext.py/.pyi`, `format.py/.pyi`, `frame.py/.pyi`, `plane.py/.pyi`, `reformatter.py/.pyi`, `stream.py/.pyi` (+ compiled modules inspected).

Subtitles (`av/subtitles/`): `__init__.py`, `__init__.pyi`, `__init__.pxd`, `codeccontext.py/.pyi`, `stream.py/.pyi`, `subtitle.py/.pyi` (+ compiled modules inspected).

Side data (`av/sidedata/`): `__init__.py`, `__init__.pxd`, `sidedata.py/.pyi`, `motionvectors.py/.pyi`, `encparams.py/.pyi` (+ compiled modules inspected).

Also read for context: `av/__init__.py`, `av/about.py`.

## 2. Exhaustive API inventory (media modules)

Notation: properties listed as `name: type` (from stubs/runtime doc where available); methods show signatures; "RW" = settable property.

### 2.1 `av.codec.codec` / `av.codec`

**Module exports** (`av.codec.__init__`): `Capabilities`, `Codec`, `PixFmtLoss`, `Properties`, `codecs_available`, `find_best_pix_fmt_of_list`, `CodecContext` (re-exported). Also `codec`, `context`, `hwaccel` submodules.

**Module functions/constants**:
- `codecs_available: set[str]` — names from `av_codec_iterate()` (codec.py `get_codec_names()`).
- `dump_codecs()` — prints capability table for all codec descriptors/names.
- `dump_hwconfigs()` — prints hardware configs per codec.
- `find_best_pix_fmt_of_list(pix_fmts, src_pix_fmt, has_alpha=False) -> tuple[VideoFormat | None, PixFmtLoss]` — wraps `avcodec_find_best_pix_fmt_of_list`; `pix_fmts` iterable of `str|VideoFormat`, `src_pix_fmt` `str|VideoFormat`; returns best format or `None` and loss flags.
- `UnknownCodecError(ValueError)`.

#### `class Codec` (codec.py / codec.pyi)
`Codec(name, mode='r')` where `mode` is `'r'` (decoder) or `'w'` (encoder). Raises `UnknownCodecError` when not found; `ValueError` for bad mode; `RuntimeError` on mode mismatch.

Constructor: `__init__(self, name, mode="r")`.
Methods:
- `create(self, kind=None) -> CodecContext` (overloads: `kind='video' -> VideoCodecContext`, `'audio' -> AudioCodecContext`, `'subtitle' -> SubtitleCodecContext`, default `CodecContext`).

Properties (read-only unless noted):
- `is_encoder: bool`
- `is_decoder: bool`
- `mode: Literal['r','w']`
- `name: str`
- `canonical_name: str` (`avcodec_get_name`)
- `long_name: str`
- `type: Literal['video','audio','data','subtitle','attachment','unknown']`
- `id: int` (`AVCodecID`)
- `frame_rates: list[AVRational] | None` (supported frame rates)
- `audio_rates: list[int] | None`
- `video_formats: list[VideoFormat] | None`
- `audio_formats: list[AudioFormat] | None`
- `hardware_configs: tuple/list[HWConfig]` (cached)
- `properties: int` (descriptor props bitmask)
- `intra_only: bool` (`AV_CODEC_PROP_INTRA_ONLY`)
- `lossy: bool`
- `lossless: bool`
- `reorder: bool`
- `bitmap_sub: bool`
- `text_sub: bool`
- `capabilities: int` (codec capabilities bitmask)
- `experimental: bool` (`AV_CODEC_CAP_EXPERIMENTAL`)
- `delay: bool` (`AV_CODEC_CAP_DELAY`)

#### `enum Properties(Flag)`
Members/values: `NONE=0`, `INTRA_ONLY=1`, `LOSSY=2`, `LOSSLESS=4`, `REORDER=8`, `FIELDS=16`, `ENHANCEMENT=32`, `BITMAP_SUB=65536`, `TEXT_SUB=131072`.

#### `enum Capabilities(IntEnum)`
`none=0`, `draw_horiz_band=1`, `dr1=2`, `delay=32`, `small_last_frame=64`, `experimental=512`, `channel_conf=1024`, `frame_threads=4096`, `slice_threads=8192`, `param_change=16384`, `auto_threads=32768` (AV_CODEC_CAP_OTHER_THREADS), `variable_frame_size=65536`, `avoid_probing=131072`, `hardware=262144`, `hybrid=524288`, `encoder_reordered_opaque=1048576`, `encoder_flush=2097152`, `encoder_recon_frame=4194304`.

#### `enum PixFmtLoss(IntFlag)`
`NONE=0`, `RESOLUTION=1`, `DEPTH=2`, `COLORSPACE=4`, `ALPHA=8`, `COLORQUANT=16`, `CHROMA=32`, `EXCESS_RESOLUTION=64`, `EXCESS_DEPTH=128`.

### 2.2 `av.codec.context` / `CodecContext`

**Module exports**: `CodecContext`, `ThreadType`, `Flags`, `Flags2`, `OptionType`, `OptionFlags`, `CodecOption`, `CodecOptionChoice`, `CodecOptionSet`, `InvalidDataError` (imported), `packet_sidedata_type_to_literal` (imported), `dataclass`.

#### `class CodecContext`
Runtime-constructed via `CodecContext.create(...)` or `Codec.create()`; direct `__init__` raises `RuntimeError("Cannot instantiate CodecContext")`.

Static/instance construction:
- `create(codec, mode=None, hwaccel=None) -> CodecContext` (overloads return `AudioCodecContext`/`VideoCodecContext`/`SubtitleCodecContext` for typed codec names; accepts `str|Codec`).

Core methods:
- `open(strict: bool = True) -> None` — opens codec; `strict=False` no-ops if already open. Sets default time_base for encoder when unset (video: framerate, audio: 1/sample_rate, else 1/AV_TIME_BASE). Applies `self.options` dict.
- `parse(raw_input: bytes|bytearray|memoryview|None = None) -> list[Packet]` — splits byte stream via parser; copies packet data; propagates parser pts/dts/pos/duration/keyframe.
- `flush_buffers() -> None` — `avcodec_flush_buffers` when open.
- `decode(packet: Packet | None = None) -> list[Frame]` (runtime returns list; typed subclasses narrow to `AudioFrame`/`VideoFrame`/subtitle list). Warning in doc: not thread-safe.
- `encode(frame: Frame | None = None) -> list[Packet]`.
- `encode_lazy(frame: Frame | None = None)` — generator yielding packets.
- `_send_frame_and_recv(frame: Frame | None)` (internal generator).

Properties/mutable fields:
- `name: str` (codec name)
- `type: Literal['video','audio','data','subtitle','attachment']`
- `options: dict[str,str]` (applied on open; updated with remaining options after open)
- `supported_options -> CodecOptionSet` (introspects generic AVCodecContext options + private codec options; does not set options)
- `profile: str | None` (RW; resolved via codec descriptor profiles)
- `profiles: list[str]` (available profile names)
- `level: int` (RW)
- `extradata: bytes | None` (RW; allocates/frees AVCodecContext extradata)
- `extradata_size: int`
- `time_base: AVRational` (RW; encoder-only access enforced by implementation)
- `codec_tag: str` (RW 4-char ASCII tag)
- `global_quality: int` (RW, scaled by FF_QP2LAMBDA)
- `bit_rate: int | None` (RW)
- `max_bit_rate: int | None` (RW, maps to rc_max_rate)
- `min_bit_rate: int | None` (RW, maps to rc_min_rate)
- `rc_buffer_size: int` (RW)
- `compression_level: int` (RW, -1 default)
- `bit_rate_tolerance: int` (RW)
- `bits_per_raw_sample: int` (RW)
- `trailing_padding: int` (RW)
- `stats_in: str | None` (RW; must be set before open; bytes kept alive)
- `stats_out: str | None`
- `thread_count: int` (RW; cannot change after open)
- `thread_type: ThreadType` (RW; accepts int/str/ThreadType; cannot change after open)
- `active_thread_type: ThreadType`
- `skip_frame: Literal['NONE','DEFAULT','NONREF','BIDIR','NONINTRA','NONKEY','ALL']` (RW)
- `flags: int` (RW)
- `qscale: bool` (RW convenience over QP-scale flag)
- `copy_opaque: bool` (RW convenience)
- `flags2: int` (RW)
- `is_open: bool`
- `is_encoder: bool`
- `is_decoder: bool`
- `codec: Codec`
- `pkt_timebase: AVRational` (RW)
- `frame_num: int`
- `initial_padding: int`
- `seek_preroll: int`
- `coded_side_data: dict[PktSideDataT, bytes]` (read-only view of AVCodecContext.coded_side_data)
- `decoded_side_data: dict[FrameSideDataType, bytes]` (read-only view)
- `delay: bool/int-like` (codec delay; stub says bool property on base, runtime returns `ptr.delay` value)
- `is_hwaccel: bool`

#### `enum ThreadType(Flag)`
`NONE=0`, `FRAME=1`, `SLICE=2`, `AUTO=3` (FRAME|SLICE).

#### `enum Flags(IntEnum)` (codec flags, AV_CODEC_FLAG_*)
`unaligned=1`, `qscale=2`, `four_mv=4`, `output_corrupt=8`, `qpel=16`, `recon_frame=64`, `copy_opaque=128`, `frame_duration=256`, `pass1=512`, `pass2=1024`, `loop_filter=2048`, `gray=8192`, `psnr=32768`, `interlaced_dct=262144`, `low_delay=524288`, `global_header=4194304`, `bitexact=8388608`, `ac_pred=16777216`, `interlaced_me=536870912`, `closed_gop=-2147483648`.

#### `enum Flags2(IntEnum)` (AV_CODEC_FLAG2_*)
`fast=1`, `no_output=4`, `local_header=8`, `chunks=32768`, `ignore_crop=65536`, `show_all=4194304`, `export_mvs=268435456`, `skip_manual=536870912`, `ro_flush_noop=1073741824`, `icc_profiles=-2147483648`.

#### `enum OptionType(IntEnum)`
`FLAGS=1, INT=2, INT64=3, DOUBLE=4, FLOAT=5, STRING=6, RATIONAL=7, BINARY=8, DICT=9, UINT64=10, CONST=11, IMAGE_SIZE=12, PIXEL_FMT=13, SAMPLE_FMT=14, VIDEO_RATE=15, DURATION=16, COLOR=17, BOOL=18, CHANNEL_LAYOUT=19, UINT=20`.

#### `enum OptionFlags(IntFlag)`
`ENCODING_PARAM=1, DECODING_PARAM=2, AUDIO_PARAM=8, VIDEO_PARAM=16, SUBTITLE_PARAM=32, EXPORT=64, READONLY=128, BITSTREAM_FILTER_PARAM=256, RUNTIME_PARAM=32768, FILTERING_PARAM=65536, DEPRECATED=131072, CHILD_CONSTS=262144`.

#### Option schema dataclasses
- `CodecOptionChoice(name: str, help: str)`
- `CodecOption(name: str, help: str, type: OptionType|int, is_array: bool, default: str|None, min: float, max: float, flags: OptionFlags, choices: tuple[CodecOptionChoice, ...])`
- `CodecOptionSet(generic: tuple[CodecOption,...], private: tuple[CodecOption,...])`

### 2.3 `av.codec.hwaccel`

**Module exports**: `HWAccel`, `HWConfig`, `HWConfigMethod`, `HWDevice`, `HWDeviceType`, `hwdevices_available`, `weakref` (internal).

**Function**: `hwdevices_available() -> list[str]` (names of built-in HW device types).

#### `enum HWDeviceType(IntEnum)`
`none=0, vdpau=1, cuda=2, vaapi=3, dxva2=4, qsv=5, videotoolbox=6, d3d11va=7, drm=8, opencl=9, mediacodec=10, vulkan=11, d3d12va=12, amf=13, ohcodec=14`.

#### `enum HWConfigMethod(IntEnum)`
`none=0, hw_device_ctx=1, hw_frame_ctx=2, internal=4, ad_hoc=8`.

#### `class HWConfig` (not user-instantiable)
Properties: `device_type: HWDeviceType`, `format: VideoFormat | None`, `methods: HWConfigMethod`, `is_supported: bool` (true when `HW_DEVICE_CTX` method supported).

#### `class HWDevice`
`HWDevice(device_type: str|int|HWDeviceType, device: str|int|None=None, options: dict[str,object]|None=None, flags: int|None=None)`
- Properties: `device_type: HWDeviceType`.
- Mutable attrs: `options: dict[str,object]`, `flags: int`.
- Owns `AVBufferRef` device context; dealloc unrefs.

#### `class HWAccel`
`HWAccel(device_type: str|int|HWDeviceType, device: str|int|None=None, allow_software_fallback: bool=True, options: dict[str,object]|None=None, flags: int|None=None, is_hw_owned: bool=False)`
- Mutable attrs: `options`, `flags`, `allow_software_fallback`, `config: HWConfig | None`.
- Properties: `is_hw_owned: bool`, `device_id: int` (CUDA device index parsed from device string).
- Method: `create(codec: Codec, for_encoding: bool=False) -> HWAccel` (clones accel and initializes hw context for codec; raises if already initialized).
- Internal: `_initialize_hw_context(codec, for_encoding=False)` selects matching HWConfig (device-ctx or frames-ctx for encoding), creates `av_hwdevice_ctx_create`.
### 2.4 `av.frame.Frame` (`av/frame.py`)

Base class for audio/video frames (`alloc`/`free` AVFrame).

Properties (RW where noted): `dts` (int|None, RW; maps `pkt_dts`), `pts` (int|None, RW), `duration` (int, RW), `time` (float|None, computed from pts/time_base), `time_base` (AVRational|None, RW), `is_corrupt` (bool), `key_frame` (bool, RW; maps AV_FRAME_FLAG_KEY), `side_data -> SideDataContainer`, `metadata -> dict[str,str]` (AVFrame metadata), `opaque` (RW; stored via opaque ref).

Methods: `make_writable() -> None` (`av_frame_make_writable`), `__repr__`.

### 2.5 `av.packet` (`av/packet.py`)

#### `PacketSideData` (Buffer)
- `from_packet(packet: Packet, data_type: PktSideDataT) -> PacketSideData` (static).
- `to_packet(self, packet: Packet, move: bool=False)`.
- Properties: `data_type: str` (literal name), `data_desc: str` (FFmpeg name), `data_size: int`.
- Buffer protocol (`update`, `buffer_ptr`, `buffer_size`, readable/writable); `__bool__`.

#### `Packet` (Buffer, Generic[StreamT])
Constructor: `Packet(input: int|bytes|None=None)` — allocates packet; `int` allocates size; bytes-like copies into AVBufferRef-backed packet.

Methods: `decode()` (delegates to `self._stream.decode(self)`; typed overloads by stream type), `rescale_ts(time_base: AVRational) -> None` (`av_packet_rescale_ts`), `has_sidedata(dtype: str/PktSideDataT) -> bool`, `get_sidedata(dtype) -> PacketSideData`, `set_sidedata(sidedata: PacketSideData, move: bool=False)`, `iter_sidedata() -> Iterator[PacketSideData]`.

Properties: `stream` (RW), `stream_index` (RO), `time_base` (AVRational RW), `pts` (int|None RW), `dts` (int|None RW), `pos` (int|None RO), `size` (int), `duration` (int|None RW), `is_keyframe` (bool RW), `is_corrupt` (bool RW), `is_discard` (bool), `is_trusted` (bool), `is_disposable` (bool), `opaque` (RW).

Module helpers: `packet_sidedata_type_to_literal(dtype: int) -> PktSideDataT`, `packet_sidedata_type_from_literal(dtype: PktSideDataT) -> int`.

#### `PktSideDataT` literal values (44)
`palette, new_extradata, param_change, h263_mb_info, replay_gain, display_matrix, stereo_3d, audio_service_type, quality_stats, fallback_track, cpb_properties, skip_samples, jp_dual_mono, strings_metadata, subtitle_position, matroska_block_additional, webvtt_identifier, webvtt_settings, metadata_update, mpegts_stream_id, mastering_display_metadata, spherical, content_light_level, a53_cc, encryption_init_info, encryption_info, afd, prft, icc_profile, dovi_conf, s12m_timecode, dynamic_hdr10_plus, iamf_mix_gain_param, iamf_info_param, iamf_recon_gain_info_param, ambient_viewing_environment, frame_cropping, lcevc, 3d_reference_displays, rtcp_sr, exif, dynamic_hdr_smpte_2094_app5, hevc_conf`.
### 2.6 `av.audio`

**Package exports** (`av.audio.__init__`): `AudioCodecContext`, `AudioFifo`, `AudioFormat`, `AudioFrame`, `AudioLayout`, `AudioResampler`.

#### `class AudioFrame(Frame)` (`av.audio.frame`)
Constructor: `AudioFrame(format='s16', layout='stereo', samples=0, align=1)`.
Static: `from_ndarray(array, format='s16', layout='stereo') -> AudioFrame` (supports formats mapped in `format_dtypes`: `dbl/dblp->f8`, `flt/fltp->f4`, `s16/s16p->i2`, `s32/s32p->i4`, `u8/u8p->u1`; infers layout/channels from shape; handles planar/packed).
Methods: `to_ndarray() -> ndarray` (numpy required).
Properties: `format: AudioFormat` (RW descriptor in stub), `layout: AudioLayout` (RW), `samples: int` (nb_samples), `sample_rate`/`rate: int` (alias; RW via ptr), `planes: tuple[AudioPlane,...]`, plus inherited Frame properties (`pts,dts,duration,time,time_base,side_data,opaque,metadata,is_corrupt,key_frame,make_writable`).

`format_dtypes` dict exposed at module level.

#### `class AudioFormat` (`av.audio.format`)
Constructor: `AudioFormat(name: str|AudioFormat)`.
Properties: `name: str`, `bytes: int` (bytes per sample), `bits: int`, `is_planar: bool`, `is_packed: bool`, `planar: AudioFormat` (self if planar), `packed: AudioFormat`, `container_name: str` (packed-only; `u8`, `s16le/be`, `s32le/be`, `f32le/be`, `f64le/be`; raises for planar/unknown).

#### `class AudioLayout` (`av.audio.layout`)
Constructor: `AudioLayout(layout: str|AudioLayout)`.
Properties: `name: str`, `nb_channels: int`, `channels: tuple[AudioChannel,...]`.
`class AudioChannel` dataclass: `(name: str, description: str)`.

#### `class AudioFifo` (`av.audio.fifo`)
Constructor default (no args).
Methods:
- `write(frame: AudioFrame | None) -> None` — initializes on first frame; validates format/layout/time_base continuity; checks PTS continuity when known.
- `read(samples=0, partial=False) -> AudioFrame | None` — returns frame or None.
- `read_many(samples, partial=False) -> list[AudioFrame]`.
Properties: `format`, `layout`, `sample_rate` (raise AttributeError if uninitialized), `samples` (buffered samples), `samples_written`, `samples_read`, `pts_per_sample`.

#### `class AudioResampler` (`av.audio.resampler`)
Constructor: `AudioResampler(format=None, layout=None, rate=None, frame_size=None, options=None, threads=None)`.
- `format`: target `AudioFormat|str|int|None`
- `layout`: target `AudioLayout|str|int|None`
- `rate`: int
- `frame_size`: output frame size
- `options`: dict passed to `aresample` filter (if provided)
- `threads`: graph threads (0=auto)
Method: `resample(frame: AudioFrame | None) -> list[AudioFrame]` (passthrough when no conversion needed; flushes on `None`; uses filter graph with `abuffer -> (aresample?) -> aformat -> abuffersink`).
Properties: `rate`, `frame_size`, `threads`, `format`, `layout`, `options`, `graph`, `is_passthrough`.

#### `class AudioCodecContext(CodecContext)` (`av.audio.codeccontext`)
Properties: `type='audio'`, `frame_size: int` (RW), `sample_rate/rate: int` (RW aliases), `channels: int` (RO), `layout: AudioLayout` (RW), `format: AudioFormat` (RW), `block_align: int`.
Methods: typed `encode(AudioFrame|None) -> list[Packet]`, `encode_lazy(...) -> Iterator[Packet]`, `decode(Packet|None) -> list[AudioFrame]` plus inherited CodecContext methods.

#### `class AudioPlane(Plane)` (`av.audio.plane`)
No extra public fields beyond Plane/buffer protocol.

#### `class AudioStream(Stream)` (`av.audio.stream`)
Properties: `codec_context: AudioCodecContext`, `frame_size`, `sample_rate`, `bit_rate`, `rate`, `channels`, `type='audio'`, `format`, `layout`.
Methods: `encode(frame: AudioFrame|None) -> list[Packet]`, `decode(packet: Packet|None) -> list[AudioFrame]`.
### 2.7 `av.video`

#### `class VideoFrame(Frame)` (`av.video.frame`)
Constructor: `VideoFrame(width=0, height=0, format='yuv420p')`.

Core properties (RW/RO): `format: VideoFormat`, `width`, `height`, `planes: tuple[VideoPlane,...]`, `pict_type: int` (PictureType value), `colorspace: int`, `color_range: int`, `color_trc: int`, `color_primaries: int`, `chroma_location: int`, `interlaced_frame: bool`, `rotation: int` (from display matrix), `sw_format: VideoFormat|None` (software format for hw frames), `time` (overridden), plus inherited Frame props.

Methods:
- `reformat(width=None, height=None, format=None, src_colorspace=None, dst_colorspace=None, interpolation=None, src_color_range=None, dst_color_range=None, dst_color_trc=None, dst_color_primaries=None, threads=None, **kwargs) -> VideoFrame` (delegates to cached `VideoReformatter`).
- `to_rgb(**kwargs) -> VideoFrame`.
- `to_image(**kwargs)` (PIL Image).
- `to_ndarray(channel_last=False, **kwargs)` (numpy; supports rgb/rgba/gray/yuv formats incl. 10-bit/float as mapped by `supported_np_pix_fmts`).
- `save(filepath: str|Path, **options) -> None` (saves via PNG/JPEG encoder; options forwarded).
- `from_image(img)` static.
- `from_numpy_buffer(array, format='rgb24', width=0)` static.
- `from_ndarray(array, format='rgb24', channel_last=False)` static.
- `from_bytes(data: bytes, width: int, height: int, format='rgba', flip_horizontal=False, flip_vertical=False)` static.
- `from_dlpack(planes, format='nv12', width=0, height=0, stream=None, device_id=None, primary_ctx=None, cuda_context=None, current_ctx=None)` static (CUDA/DLPack path; supports nv12/yuv420p/p010le/yuv444p16le etc.).
- `set_image(img)`.

Module constant: `supported_np_pix_fmts` set.

#### `class PictureType(IntEnum)`
`NONE=0, I=1, P=2, B=3, S=4, SI=5, SP=6, BI=7`.

#### `class CudaContext` (video.frame)
Constructor: `CudaContext(device_id=0, primary_ctx=True, current_ctx=False, cuda_stream=None)`.
Properties: `device_id`, `primary_ctx`, `current_ctx`, `cuda_stream`.

#### `class VideoFormat` (`av.video.format`)
Constructor: `VideoFormat(name: str, width=0, height=0)`.
Properties: `name`, `width`, `height`, `bits_per_pixel`, `padded_bits_per_pixel`, `is_big_endian`, `has_palette`, `is_bit_stream`, `is_planar`, `is_rgb`, `is_bayer`, `components: tuple[VideoFormatComponent,...]`.
Methods: `chroma_width(luma_width=0) -> int`, `chroma_height(luma_height=0) -> int`.
Module: `names: set[str]` of available pixel format names.

#### `class VideoFormatComponent`
Constructor: `VideoFormatComponent(format: VideoFormat, index: int)`.
Properties: `index`, `plane`, `bits`, `is_alpha`, `is_luma`, `is_chroma`, `width`, `height`.

#### `class VideoPlane(Plane)` (`av.video.plane`)
Properties: `line_size`, `width`, `height`, `buffer_size`.
DLPack: `__dlpack_device__() -> tuple[int,int]`, `__dlpack__(*, stream=None)`.

#### `class VideoReformatter` (`av.video.reformatter`)
Method: `reformat(frame: VideoFrame, width=None, height=None, format=None, src_colorspace=None, dst_colorspace=None, interpolation=None, src_color_range=None, dst_color_range=None, dst_color_trc=None, dst_color_primaries=None, threads=None) -> VideoFrame`.

Enums:
- `Interpolation(IntFlag)`: `FAST_BILINEAR=1, BILINEAR=2, BICUBIC=4, X=8, POINT=16, AREA=32, BICUBLIN=64, GAUSS=128, SINC=256, LANCZOS=512, SPLINE=1024, STRICT=2048, PRINT_INFO=4096, FULL_CHR_H_INT=8192, FULL_CHR_H_INP=16384, DIRECT_BGR=32768, ACCURATE_RND=262144, BITEXACT=524288, UNSTABLE=1048576, ERROR_DIFFUSION=8388608`.
- `Colorspace(IntEnum)`: `ITU709=1, FCC=4, ITU601/ITU624/SMPTE170M/DEFAULT=5, SMPTE240M=7, BT2020=9` plus lowercase aliases (`itu709,fcc,itu601,itu624,smpte170m,smpte240m,default,bt2020`).
- `ColorRange(IntEnum)`: `UNSPECIFIED=0, MPEG=1, JPEG=2, NB=3`.
- `ColorTrc(IntEnum)`: `BT709, UNSPECIFIED, GAMMA22, GAMMA28, SMPTE170M, SMPTE240M, LINEAR, LOG, LOG_SQRT, IEC61966_2_4, BT1361_ECG, IEC61966_2_1, BT2020_10, BT2020_12, SMPTE2084, SMPTE428, ARIB_STD_B67, V_LOG`.
- `ColorPrimaries(IntEnum)`: `BT709, UNSPECIFIED, BT470M, BT470BG, SMPTE170M, SMPTE240M, FILM, BT2020, SMPTE428, SMPTE431, SMPTE432, EBU3213, V_GAMUT`.
- `ChromaLocation(IntEnum)`: `UNSPECIFIED, LEFT, CENTER, TOPLEFT, TOP, BOTTOMLEFT, BOTTOM`.

#### `class VideoCodecContext(CodecContext)` (`av.video.codeccontext`)
Properties (RW unless noted): `type='video'`, `width`, `height`, `coded_width` (RO), `coded_height` (RO), `format: VideoFormat|None` (pix_fmt), `pix_fmt: str|None`, `sw_format: VideoFormat|None` (setter by name), `framerate/rate: AVRational` (RW; aliases), `gop_size`, `sample_aspect_ratio: AVRational` (RW), `display_aspect_ratio` (RW), `has_b_frames`, `reorder_depth` (RW; maps has_b_frames), `max_b_frames`, `bits_per_coded_sample`, `color_range`, `color_primaries`, `color_trc`, `colorspace`, `field_order`, `chroma_sample_location`, `refs`, `mb_decision`, `qmin`, `qmax`, `reformatter: VideoReformatter|None`.
Methods: typed `encode(VideoFrame|None) -> list[Packet]`, `encode_lazy(...)`, `decode(Packet|None) -> list[VideoFrame]`.

#### `class VideoStream(Stream)` (`av.video.stream`)
Properties: `codec_context: VideoCodecContext`, `bit_rate`, `max_bit_rate`, `bit_rate_tolerance`, `sample_aspect_ratio`, `display_aspect_ratio`, plus codec-context-mirrored attrs (`format, thread_count, thread_type, width, height, bits_per_coded_sample, pix_fmt, gop_size, has_b_frames, max_b_frames, coded_width, coded_height, color_range, color_primaries, color_trc, colorspace, chroma_sample_location, type='video'`).
Methods: `encode`, `encode_lazy`, `decode`, `set_display_matrix(matrix: Sequence[int]|None)`, `set_display_rotation(degrees: float, hflip: bool=..., vflip: bool=...)`.
### 2.8 `av.filter`

**Package exports** (`av.filter.__init__`): `Filter`, `Graph`, `filters_available`, plus re-exports from context/filter/graph/loudnorm (`*`). `filters_available: set[str]` from `av_filter_iterate()`.

#### `class Filter` (`av.filter.filter`)
Constructor: `Filter(name: str)` (looks up by name; raises `TypeError`/`ValueError`).
Properties: `name: str`, `description: str`, `flags: int`, `inputs: tuple[FilterPad,...]`, `outputs: tuple[FilterPad,...]`.

#### `class Graph` (`av.filter.graph`)
Constructor: `Graph(hw_device: HWDevice|None=None)`.
Properties: `configured: bool` (RW in implementation), `threads: int` (RW; must be set before filters added), `hw_device: HWDevice|None`.
Methods:
- `configure(auto_buffer: bool=True, force: bool=False) -> None` (`avfilter_graph_config`; auto-registers inserted contexts).
- `link_nodes(*nodes) -> Graph` (convenience chain link).
- `add(filter: str|Filter, args=None, **kwargs) -> FilterContext` (allocates filter context, attaches HW device when filter has `AVFILTER_FLAG_HWDEVICE`, inits, registers).
- `add_buffer(template: VideoFrame|VideoStream|None=None, width=None, height=None, format=None, name=None, time_base=None) -> FilterContext` (adds `buffer` source; defaults from template; warns/deprecated default time_base 1/1000 when missing).
- `add_abuffer(template: AudioStream|None=None, sample_rate=None, format=None, layout=None, channels=None, name=None, time_base=None) -> FilterContext` (adds `abuffer`; defaults time_base to 1/sample_rate when missing).
- `set_audio_frame_size(frame_size) -> None` (sets on all `abuffersink` contexts; graph must be configured).
- `push(frame: AudioFrame|VideoFrame|None, at: int = -1) -> None` (push to matching buffer source(s); `None` flushes all buffer/abuffer; `at` selects source index).
- `vpush(frame: VideoFrame|None, at: int = -1) -> None`.
- `pull() -> VideoFrame|AudioFrame` (auto-pulls from single sink; errors if !=1 sink).
- `vpull() -> VideoFrame`.

Behavioral notes (from source): graph auto-registers auto-inserted contexts; push on source/None configures graph first; `process_command`/sink pull require configured graph in relevant paths.

#### `class FilterContext` (`av.filter.context`)
Not user-constructable directly (`_cinit_sentinel` guard).
Properties: `name: str|None`, `filter: Filter`, `graph: Graph` (attribute), `inputs: tuple[FilterContextPad,...]`, `outputs: tuple[FilterContextPad,...]`.
Methods:
- `init(args: str|None=None, **kwargs) -> None` (args string or dict options; cannot pass both; raises on unused kwargs).
- `link_to(input_: FilterContext, output_idx: int=0, input_idx: int=0) -> None`.
- `push(frame: Frame|None) -> None` (buffersrc write for source contexts / None flush; otherwise delegates to linked input).
- `pull() -> Frame` (buffersink get_frame for sink contexts; else delegates to linked output).
- `process_command(cmd: str, arg: str|None=None, res_len: int=1024, flags: int=0) -> str|None` (`avfilter_process_command`).

#### `class FilterPad` / `FilterContextPad` / `FilterLink` (`av.filter.link`)
`FilterPad`: `filter`, `context`, `is_input`, `index`; properties `is_output`, `name`, `type` (`audio`/`video`/`unknown`); equality/hash by underlying pad identity.
`FilterContextPad(FilterPad)`: adds `link -> FilterLink|None`, `linked -> FilterContextPad|None`.
`FilterLink`: properties `graph`, `input -> FilterContextPad`, `output -> FilterContextPad`.

#### `av.filter.loudnorm`
`stats(loudnorm_args: str, stream: AudioStream) -> bytes` — runs loudnorm analysis and returns JSON bytes (appends `print_format=json` if missing). Implemented via C helper; takes ownership details per docstring (copies format context pointer). Also exported as `av.filter.stats`.

### 2.9 `av.subtitles`

#### `class SubtitleSet` (`av.subtitles.subtitle`)
Wraps `AVSubtitle`; iterable/sequence of subtitle rects.
Properties: `format: int`, `start_display_time: int`, `end_display_time: int`, `pts: int` (in `av.time_base`), `rects: tuple[Subtitle,...]`.
Static: `create(text: bytes, start: int, end: int, pts: int=0, subtitle_format: int=1) -> SubtitleSet` (creates ASS/text subtitle set for encoding).

#### `class Subtitle` / `AssSubtitle` / `BitmapSubtitle` / `BitmapSubtitlePlane`
- `Subtitle`: `type: bytes`.
- `AssSubtitle(Subtitle)`: `type` literal `b'ass'|b'text'`; properties `ass: bytes`, `dialogue: bytes`, `text: bytes`.
- `BitmapSubtitle(Subtitle)`: `type=b'bitmap'`; properties `x,y,width,height,nb_colors`, `planes: tuple[BitmapSubtitlePlane,...]`; sequence/iterable over planes.
- `BitmapSubtitlePlane`: properties `subtitle`, `index`, `buffer_size`.

#### `class SubtitleCodecContext(CodecContext)` (`av.subtitles.codeccontext`)
Properties: `type='subtitle'`, `subtitle_header: bytes|None`.
Methods: `decode2(packet: Packet) -> SubtitleSet|None` (full subtitle set), `encode_subtitle(subtitle: SubtitleSet) -> Packet`, plus inherited `decode/encode/parse/flush_buffers/open`.

#### `class SubtitleStream(Stream)` (`av.subtitles.stream`)
Properties: `codec_context: SubtitleCodecContext`.
Methods: `decode(packet: Packet|None=None) -> list[AssSubtitle] | list[BitmapSubtitle]` (passthrough to codec context), `decode2(packet) -> SubtitleSet|None`.

### 2.10 `av.sidedata`

#### `class SideData(Buffer)` (`av.sidedata.sidedata`)
Properties: `type: Type` (frame side-data type enum), buffer protocol (`buffer_ptr`, `buffer_size`, `update`).
`class SideDataContainer(Mapping)`: `__len__`, `__iter__ -> Iterator[Type]`, `__getitem__` accepts `str|int|Type|slice` and returns `SideData` or sequence.

#### `enum Type(Enum)` (frame side data types, 32 members)
`PANSCAN=0, A53_CC=1, STEREO3D=2, MATRIXENCODING=3, DOWNMIX_INFO=4, REPLAYGAIN=5, DISPLAYMATRIX=6, AFD=7, MOTION_VECTORS=8, SKIP_SAMPLES=9, AUDIO_SERVICE_TYPE=10, MASTERING_DISPLAY_METADATA=11, GOP_TIMECODE=12, SPHERICAL=13, CONTENT_LIGHT_LEVEL=14, ICC_PROFILE=15, S12M_TIMECODE=16, DYNAMIC_HDR_PLUS=17, REGIONS_OF_INTEREST=18, VIDEO_ENC_PARAMS=19, SEI_UNREGISTERED=20, FILM_GRAIN_PARAMS=21, DETECTION_BBOXES=22, DOVI_RPU_BUFFER=23, DOVI_METADATA=24, DYNAMIC_HDR_VIVID=25, AMBIENT_VIEWING_ENVIRONMENT=26, VIDEO_HINT=27, LCEVC=28, VIEW_ID=29, THREE_D_REFERENCE_DISPLAYS=30, EXIF=31`.

#### `class MotionVectors(SideData)` / `MotionVector` (`av.sidedata.motionvectors`)
`MotionVectors`: sequence of `MotionVector`; `to_ndarray()` returns structured NumPy array.
`MotionVector` fields/properties: `source, w, h, src_x, src_y, dst_x, dst_y, motion_x, motion_y, motion_scale`.

#### `class VideoEncParams(SideData)` / `VideoBlockParams` (`av.sidedata.encparams`)
`VideoEncParams` properties: `nb_blocks, blocks_offset, block_size, codec_type, qp, delta_qp`; methods `block_params(idx) -> VideoBlockParams`, `qp_map() -> ndarray` (convenience map for MPEG2/H264).
`VideoBlockParams`: `src_x, src_y, w, h, delta_qp`.
`VideoEncParamsType(IntEnum)`: `NONE, VP9, H264, MPEG2` (from stub).

Note: side-data type coverage is 32 `av.sidedata.sidedata.Type` members (frame side data) and 44 `PacketSideData` literal types (packet side data). The user request mentioned "33 side data types"; installed PyAV 19.0.2 exposes 32 frame-side-data `Type` members and 44 packet-side-data type literals.
## 3. Current app usage (this repo)

Searched with `grep -rn "import av|from av" src tests` (2026-12-15).

### 3.1 Direct `av`/PyAV imports (by file)

| File | PyAV usage |
|---|---|
| `src/core/engine_probe.py:34-39` | `import av, av.codec, av.filter`; `from av.codec.hwaccel import hwdevices_available`; probes `av.codecs_available`, `av.formats_available`, `av.filter.filters_available`, hwdevices. |
| `src/core/versions.py:15,29` | imports `av` to read version. |
| `src/services/engine_service/__init__.py:3` | `import av` (re-export for tests patching `services.engine_service.av`). |
| `src/services/engine_service/options.py:8,20,24,109` | `import av`; uses `av.CodecContext.create`, codec properties/capabilities/profiles/options introspection. |
| `src/services/engine_service/graphs.py:9-10,273,298,329,348` | `import av`, `av.error.FFmpegError`; builds `av.filter.Graph()` for preview/effects; inspects `av.filter.filters_available`, `av.filter.Filter(name).description`. |
| `src/services/engine_service/builders.py:14-16,93,102,109,243,259,273-334,366,378,635,659-660,774,791,1029,1033,1068` | core convert pipeline: `av.open`, `av.time_base`, `av.AudioFifo`, `av.AudioResampler`, `av.VideoFrame/AudioFrame`, `av.BitStreamFilterContext`, stream disposition/metadata/codec context usage. |
| `src/services/engine_service/ops_container.py:11-12,104,186,373,445,453,479,483,572,574,589,627,646,689,691,701,738` | `av.open`, `av.filter.Graph`, `av.VideoFrame` for concat/crossfade/cover attachment/mux flows; uses `available_filters`. |
| `src/services/engine_service/ops_audio.py:9-10,22-148` | `av.open` for loudnorm stats + `av.filter.Graph()` for audio effects build; `av.filter.loudnorm.stats`. |
| `src/services/engine_service/ops_subtitles.py:24,62-64` | `av.open` for subtitle sidecar/overlay-related container handling. |
| `src/services/engine_service/ops_network.py:13` | `av` import for network/HLS/DASH-related ops. |
| `src/services/engine_service/ops_extract.py:11` | `av` import for frame extraction. |
| `src/services/engine_service/resolve.py:5` | `av` import (codec/option resolution helpers). |
| `src/services/engine_service/sizing.py:5` | `av` import (frame/size calculations). |
| `src/services/engine_service/safety.py:5,54` | `import av`; catches `av.codec.codec.UnknownCodecError`. |
| `src/services/engine_service/logs.py:9` | `import av` for log/ffmpeg integration. |
| `src/services/engine_service/capability.py:7` | `import av` for capability checks. |
| `src/services/command_parser/primitives.py:120,160` | `import av.filter`, `import av` for filter/codec name validation. |
| `src/screens/filters_screen.py:24` | uses `available_filters, filter_description` (engine_service wrapper over `av.filter`). |
| `tests/*` (selected) | `tests/conftest.py` imports `av`; tests reference `av.open`, `av.time_base`, `av.filter`, `av.codec.hwaccel.hwdevices_available`, `av.stream.Disposition`, etc. (`test_engine.py`, `test_filters_v2.py`, `test_probe_silence.py`, `test_engine_params.py`, `test_subtitles_engine.py`, `test_e2e_real_media.py`, `test_remux_dossier.py`, etc.). |

### 3.2 PyAV media APIs observed as used today

Used (directly observed):
- `av.open(...)` (read/write, format/options/timeout), `container.duration`, demux/decode/mux patterns (`builders.py`, `ops_container.py`, `ops_audio.py`, `ops_subtitles.py`).
- `av.time_base` constant.
- `av.CodecContext.create(...)` and codec metadata (`name/type/capabilities/profiles/options`/descriptor flags) (`options.py`, engine probe).
- `av.codec.hwaccel.hwdevices_available()` / `HWAccel` (`engine_probe.py`, `options.py`).
- `av.filter.Graph()` plus graph methods used in code paths: `add`, `add_buffer/add_abuffer`, `link_to`/node linking, `configure`, `push`, `pull/vpull`, `set_audio_frame_size` (`graphs.py`, `ops_container.py`, `ops_audio.py`).
- `av.filter.filters_available`, `av.filter.Filter(name).description` (`graphs.py`, command parser, probe).
- `av.filter.loudnorm.stats(...)` (`ops_audio.py`).
- `av.AudioFifo`, `av.AudioResampler` (`builders.py`).
- `av.VideoFrame` construction / format usage in concat/crossfade helpers (`ops_container.py`), frame processing in builders/graphs.
- `av.BitStreamFilterContext` (`builders.py`).
- `av.error.FFmpegError` and `av.codec.codec.UnknownCodecError` handling.
- `av.stream.Disposition` flag lookup (`builders.py`).

Not observed in `src/` (or only in tests/comments): most detailed frame/packet/sidedata/subtitle object APIs below.

## 4. Gaps / opportunities for a 1:1 UI over av (media modules)

These are `av` media-surface abilities present in installed 19.0.2 but with no clear UI path in the Flet app today (based on source grep; confirm before implementation).

### 4.1 Codec / encoder-decoder option coverage

- **No generic codec option editor** exposing `CodecContext.supported_options` (`CodecOptionSet` generic+private, typed `CodecOption` schema with min/max/default/choices/flags/is_array). UI currently uses ad hoc option handling; this misses per-codec private options and metadata (runtime/read-only/deprecated/encoding-vs-decoding param flags).
- **No exposure of codec capability/descriptor metadata**: `Codec.frame_rates/audio_rates/video_formats/audio_formats/hardware_configs`, `properties` (INTRA_ONLY/LOSSY/LOSSLESS/REORDER/FIELDS/BITMAP_SUB/TEXT_SUB), `capabilities` flags, `delay/experimental`, `canonical_name/long_name/id`.
- **No direct control surface for many CodecContext fields**: `flags/flags2/qscale/copy_opaque/global_quality/thread_count/thread_type/skip_frame/rc_buffer_size/compression_level/bit_rate_tolerance/bits_per_raw_sample/initial_padding/trailing_padding/seek_preroll/stats_in/stats_out/pkt_timebase/time_base/codec_tag/level/profile/profiles/coded_side_data/decoded_side_data`.
- **No low-level parse/flush UI**: `CodecContext.parse()`, `flush_buffers()`, explicit `open(strict=...)` lifecycle.
- **No decode/encode-lazy inspection mode**: `encode_lazy()` / frame-by-frame packet inspection.

### 4.2 HWAccel

- **No UI to enumerate/select `hwdevices_available()` / `HWDeviceType`** beyond limited probe/options use.
- **No UI for `HWDevice` creation parameters** (`device`, `options`, `flags`) or sharing a device.
- **No UI for `HWAccel` controls** (`allow_software_fallback`, `options`, `flags`, `is_hw_owned`, explicit `device`/device_id, `create(for_encoding=...)`).
- **No per-codec hardware config browser** (`Codec.hardware_configs`, `HWConfig.device_type/format/methods/is_supported`).

### 4.3 Filter graph / filter option coverage

- **Filter discovery is minimal** (name/description). Missing UI for `Filter.flags`, input/output pads (`Filter.inputs/outputs`), pad media types, and graph topology inspection.
- **No generic filter option editor** (filter private options are not introspected like codec options in PyAV API here; but Graph/FilterContext accepts args/kwargs and `process_command` exists).
- **No runtime filter command UI**: `FilterContext.process_command(cmd,arg,res_len,flags)`.
- **No graph-level controls**: `Graph.threads`, `hw_device`, explicit `configure(force=...)`, `link_nodes` visualization, multi-input `push(..., at=)` selection, `vpush/vpull`, `set_audio_frame_size` as user control.
- **No access to filter pad/link graph objects** (`FilterContextPad.link/linked`, `FilterLink.input/output`) for debugging complex graphs.
- **`av.filter.loudnorm.stats` exists but only used in loudnorm path**; no general "analyze then apply" UX for other measurement filters.

### 4.4 Frames (audio/video)

- **VideoFrame**: no UI for `reformat` parameterization (colorspace/range/primaries/TRC/interpolation/threads), `rotation`, `pict_type`, `interlaced_frame`, `key_frame/is_corrupt`, `side_data/metadata`, `make_writable`, `save`/image export, `to_ndarray/from_ndarray/from_bytes/from_image/from_dlpack` tooling.
- **AudioFrame**: no UI for sample-format/layout conversion inspection, `to_ndarray/from_ndarray`, plane-level access, timing/pts editing.
- **No frame side-data viewer/editor** (frame.side_data container).

### 4.5 Packets

- **No packet inspector**: pts/dts/duration/time_base/pos/size/flags (`is_keyframe/corrupt/discard/trusted/disposable`) and opaque.
- **No packet side-data inspector/editor**: `has_sidedata/get_sidedata/set_sidedata/iter_sidedata`, `PacketSideData.data_type/data_desc/data_size`, move/copy semantics.
- **No timestamp rescale tool** (`Packet.rescale_ts`).

### 4.6 Audio resampling / FIFO

- `AudioResampler` is used, but no UI exposes its full controls: `format/layout/rate/frame_size/options/threads`, passthrough state, flush behavior (`resample(None)`).
- `AudioFifo` is used internally; no UI for FIFO diagnostics (`samples/samples_written/samples_read/pts_per_sample`, partial reads, format/layout constraints).

### 4.7 Subtitles

- **No subtitle object inspector**: `SubtitleSet` timing/rects/pts/format; `AssSubtitle` (`ass/dialogue/text`); `BitmapSubtitle` geometry/colors/planes; `BitmapSubtitlePlane.buffer_size`.
- **No subtitle encode path UI**: `SubtitleSet.create(...)`, `SubtitleCodecContext.encode_subtitle()`.
- **No `decode2`/full-SubtitleSet workflow** exposed.

### 4.8 Side data (frame)

- No UI for frame side-data types. Installed frame side-data enum (`av.sidedata.sidedata.Type`) has 32 members: PANSCAN, A53_CC, STEREO3D, MATRIXENCODING, DOWNMIX_INFO, REPLAYGAIN, DISPLAYMATRIX, AFD, MOTION_VECTORS, SKIP_SAMPLES, AUDIO_SERVICE_TYPE, MASTERING_DISPLAY_METADATA, GOP_TIMECODE, SPHERICAL, CONTENT_LIGHT_LEVEL, ICC_PROFILE, S12M_TIMECODE, DYNAMIC_HDR_PLUS, REGIONS_OF_INTEREST, VIDEO_ENC_PARAMS, SEI_UNREGISTERED, FILM_GRAIN_PARAMS, DETECTION_BBOXES, DOVI_RPU_BUFFER, DOVI_METADATA, DYNAMIC_HDR_VIVID, AMBIENT_VIEWING_ENVIRONMENT, VIDEO_HINT, LCEVC, VIEW_ID, 3D_REFERENCE_DISPLAYS, EXIF.
- **Motion vectors**: no UI (`MotionVectors.to_ndarray()`, vector fields source/w/h/src/dst/motion_x/y/scale).
- **Video encoding params side data**: no UI (`VideoEncParams.nb_blocks/block_size/qp/delta_qp/codec_type`, `block_params()`, `qp_map()`; `VideoBlockParams`).

### 4.9 Format/layout/reformatter catalogs

- No UI catalog for `AudioFormat` attributes (planar/packed/container_name/bits/bytes), `AudioLayout` channels, `VideoFormat` components/chroma subsampling/flags, `VideoFormat.names`.
- No UI for `Colorspace/ColorRange/ColorTrc/ColorPrimaries/ChromaLocation/Interpolation` selection backed by enums.

## 5. Evidence / source references

- Package/version: `av/about.py:1`, `av.__version__` runtime.
- Public exports: `av/__init__.py:1-74`.
- Codec: `av/codec/codec.py` (classes/enums/functions, incl. `find_best_pix_fmt_of_list` at end), `av/codec/codec.pyi`, `av/codec/__init__.py`.
- CodecContext/options: `av/codec/context.py` (ThreadType/Flags/Flags2/OptionType/OptionFlags/CodecOption* at ~28-260; `CodecContext.create/open/parse/flush_buffers/decode/encode` and properties through EOF), `av/codec/context.pyi`.
- HWAccel: `av/codec/hwaccel.py`, `av/codec/hwaccel.pyi`.
- Frame/Packet: `av/frame.py`, `av/frame.pyi`, `av/packet.py` (PktSideDataT list lines ~23-66; PacketSideData/Packet through EOF), `av/packet.pyi`.
- Filter: `av/filter/graph.py`, `av/filter/filter.py`, `av/filter/context.py`, `av/filter/link.py`, `av/filter/loudnorm.py`, corresponding `.pyi` files.
- Audio: `av/audio/frame.py`, `format.py`, `layout.py`, `fifo.py`, `resampler.py`, `codeccontext.pyi`, `stream.pyi`, `plane.pyi`.
- Video: `av/video/frame.py` (runtime module), `frame.pyi`, `format.pyi`, `reformatter.pyi`, `codeccontext.pyi`, `stream.pyi`, `plane.pyi`.
- Subtitles: `av/subtitles/subtitle.py/.pyi`, `codeccontext.pyi`, `stream.pyi`.
- Side data: `av/sidedata/sidedata.pyi` (Type enum 0-31), `motionvectors.pyi`, `encparams.pyi`.
- App usage: `grep -rn "import av|from av" /home/Nwokike/.zcode/workspace/default/FFmpeg/src /home/Nwokike/.zcode/workspace/default/FFmpeg/tests`.
