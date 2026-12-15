# Engine ops audit (`engine_service/ops_*` + graphs/subtitles)

## 1. Scope

Line-by-line audit of the assigned engine operation modules (3,229 LOC total) plus relevant tests and architecture intent.

| File | LOC |
|---|---:|
| `src/services/engine_service/ops_audio.py` | 191 |
| `src/services/engine_service/ops_container.py` | 773 |
| `src/services/engine_service/ops_convert.py` | 401 |
| `src/services/engine_service/ops_extract.py` | 584 |
| `src/services/engine_service/ops_network.py` | 656 |
| `src/services/engine_service/ops_subtitles.py` | 166 |
| `src/services/engine_service/graphs.py` | 361 |
| `src/services/engine_service/subtitles.py` | 97 |
| **Total (scope)** | **3,229** |

Also read for context/contract: `src/services/engine_service/builders.py`, `options.py`, `resolve.py`, `safety.py`, `logs.py`, `job_model.py`, `docs/engine-architecture.md`.

Tests consulted (existence + content skim/read where relevant): `tests/test_subtitles_engine.py`, `tests/test_subtitles.py`, `tests/test_filters_v2.py`, `tests/test_audio_effects.py`, `tests/test_chain_sizing.py`, `tests/test_remux_dossier.py`, `tests/test_hls_record.py`, `tests/test_https_stream.py`, `tests/test_e2e_real_media.py`, `tests/test_concat.py`, `tests/test_crossfade.py`, `tests/test_record.py`.

Architecture intent (from `docs/engine-architecture.md`): ops are presets over generic `run_encode_job`/`run_copy_job`; capability is measured (no hardcoded tables); Terminal/filter/codec/options are FFmpeg-native (`FilterChain` nodes handed to `av.filter.Graph.add`, encoder options validated by wheel schema); TLS routing is measured; record cancel keeps partial output; concat/copy/record semantics are builder-owned.

## 2. Per-file findings (by severity)

### `src/services/engine_service/ops_convert.py` (401 LOC)

**Medium — unreachable dead code / stale return.** `compress_to_target` returns the job result at `ops_convert.py:296` and then has a second `return output_path` at `ops_convert.py:298` that can never execute. Dead code; suggests a refactor leftover and confuses the function contract.

**Medium — `RESOLUTION_LADDER` constant is dead; ladder is hardcoded.** `RESOLUTION_LADDER` is declared at `ops_convert.py:29` but never referenced. The actual ladder is duplicated as literal thresholds/widths at `ops_convert.py:256-261` (`<400000 -> 854`, `<1000000 -> 1280`). Two sources of truth (one dead) invites drift.

**Medium — `target_size_mb` is not validated (nonsense/negative bitrate).** `compress_to_target` computes `target_bits`/`total_bitrate` directly from `target_size_mb` (`ops_convert.py:243-249`) with no guard for `<= 0`, `NaN`, or absurdly small values. A zero/negative target yields negative/zero `video_bitrate` (then only floored by `VIDEO_BITRATE_FLOOR` for video, but `audio_bitrate` can become the min-clamped share of a non-positive total) and a confusing encode. The UI may constrain this, but the engine op is an untrusted boundary.

**Medium — fractional FPS is truncated, unlike the rest of the engine.** `compress_to_target` sets `fps = int(float(v_stream.fps or 30))` (`ops_convert.py:264`), dropping NTSC fractional rates (30000/1001 -> 29). `options._exact_rate`/builder paths preserve fractional rates; this is an inconsistent special case that can produce A/V drift or duration drift on 29.97/59.94 sources.

**Low — audio codec/bitrate/layout are hardcoded in compress/cut-reencode.** `compress_to_target` forces audio to AAC 64-128kbps stereo (`ops_convert.py:246-293`); `_cut_reencode` forces AAC stereo (`ops_convert.py:399`); `_concat_reencode` likewise (container/ops, below). No container-aware codec choice, no source-layout preservation, no encoder options. This is a bespoke policy, not schema-driven.

**Low — convert drops audio silently when `audio_codec` is falsy.** `convert` only appends an audio stream when `audio_codec` is truthy (`ops_convert.py:198-213`); `""`/`None` means "no audio" (comment mentions `-an`) but there is no explicit validation/logging. Easy to lose audio by accidental falsy value.

**Low — filter/scale precedence is complex and partly duplicated.** `convert` computes the output geometry override as `pad > crop_rect > explicit scale` (`ops_convert.py:170-179`) while also passing `crop_aspect`/`rotation` and building a graph that itself applies crop/pad/transpose (`graphs._build_video_filter_graph`). Builder also computes crop dims from `crop_aspect` when no explicit scale (`builders.py:211-220`). The split of responsibility (graph mutates pixels, builder declares encoder size) is intentional but fragile: a new transform added to one side and not the other will silently mis-size frames. Also `crop_aspect` is applied in the graph *after* pad (`graphs.py:175-179`) — padding then cropping the padded frame is likely wrong for combined pad+aspect cases.

**Low — no cancel/pause before probing in `compress_to_target`.** `convert` delegates to builder (builder handles pause/cancel), but `compress_to_target` probes the source first (`ops_convert.py:242`) and does no explicit pause/cancel check before that work.

**Nit — hardcoded preset/CRF policy.** `compress_to_target` hardcodes `preset="fast"` (`ops_convert.py:281`); `_cut_reencode` hardcodes `crf=20/preset=fast` (`ops_convert.py:395`); convert defaults `crf=23/preset=medium` (`ops_convert.py:38-39`). Reasonable defaults, but they are policy baked into ops rather than exposed as measured/defaulted schema.

### `src/services/engine_service/ops_audio.py` (191 LOC)

**High — loudnorm measurement leaks the container and is not cancellable.** `_measure_loudnorm` intentionally never closes the container because `av.filter.loudnorm.stats` "takes ownership" and closing would double-free (`ops_audio.py:20-39`). That trades a possible crash for a guaranteed fd/native-resource leak per loudnorm run. It also ignores `cancel_event` and runs a full decode pass before extraction starts (`ops_audio.py:94-99`), so a long loudnorm measurement cannot be stopped/paused.

**Medium — wasted work / ordering: loudnorm runs before confirming audio exists.** `extract_audio` performs the loudnorm pass (`ops_audio.py:94-99`) before probing and before raising "No audio stream found in source media" (`ops_audio.py:119-121`). A video-only file pays a measurement pass before failing.

**Medium — channel/layout fallback is hidden and lossy.** When `channels` is not 1/2, code forces output layout to source-channel-clamped mono/stereo (`ops_audio.py:122-128`): multi-channel input (5.1/7.1) becomes stereo/mono unless the caller passed `layout`. The docstring advertises `layout` wins over `channels` but does not document this collapse. This is a hardcoded downmix policy.

**Low — `bitrate_kbps`/`sample_rate` not validated.** Negative/zero bitrate or sample rate are passed through (bitrate becomes `bitrate_kbps * 1000`, `ops_audio.py:174`; sample_rate cast directly, `ops_audio.py:130`). Engine/builder may fail later, but the error is less actionable.

**Low — broad exception swallowing in loudnorm probe.** Any exception falls back to dynamic single-pass (`ops_audio.py:34-38`). This is safe-but-silent degradation (logged as warning) and can mask real input/decoder bugs.

**Low — always-on resample/FIFO.** `StreamSpec` is always created with `audio_fifo=True` and `audio_resample=True` (`ops_audio.py:177-178`) even when no resampling/effects are needed. Not wrong, but a hidden policy/cost.

**Nit — hardcoded PCM special case.** Bitrate omitted only for `pcm_s16le` (`ops_audio.py:174`). Correct for PCM, but another format-specific special case.

### `src/services/engine_service/ops_container.py` (773 LOC)

**High — concat re-encode always adds an audio stream even when source has no audio.** `_concat_reencode` computes `fa = first.audio_stream` and derives sample_rate/layout from it, but unconditionally appends an audio `StreamSpec` (`ops_container.py:316-333`). For video-only inputs this creates an output audio stream with no corresponding source audio selection guarantee (builder will try to select/map audio). This is a correctness risk for video-only concat.

**High — crossfade audio uses manual DTS/PTS clamping that bypasses `MuxClamp` (and is inconsistent with video).** Video packets go through `mux_clamp.mux(out, enc_pkt)` (`ops_container.py:403-404`, `671-672`), but audio packets are manually clamped against local `last_audio_packet_dts/pts` then muxed directly (`ops_container.py:417-423`). `_MuxClamp` is per-container/per-stream-index and would handle this uniformly; the split logic duplicates state, risks divergence, and means audio/video are not governed by one mux-safety policy.

**Medium — concat copy/re-encode loses metadata/chapters/attachments/subtitles by design but also by omission.** Both paths set `OutputSpec(metadata=False)` and `chapters=CHAPTERS_SKIP` (`ops_container.py:273-277`, `335`). Re-encode path builds only first video + one AAC audio stream (`ops_container.py:316-333`), dropping subtitle/data/attachment/additional-audio streams. Copy path delegates to builder but also disables metadata/chapters. This may be intentional for "join", but it is a capability loss (not exposed/controlled).

**Medium — copyability check is shallow (can false-positive stream-copy concat).** `_concat_copyable` compares stream type layout, video codec/size/fps, audio codec/channels/sample_rate only (`ops_container.py:231-256`). It ignores pixel format/profile/level/time base, audio layout string/sample format, subtitle streams, multiple audio/video streams beyond the first MediaInfo video/audio, and container/timebase incompatibilities. A "copyable" decision can still produce broken concat or desynced output on edge media.

**Medium — crossfade is a bespoke manual pipeline (duplication / missing builder guarantees).** `_concat_crossfade` opens/muxes/encodes manually (`ops_container.py:355-553`) instead of `run_encode_job`/`run_copy_job`: no `OutputSpec.options`, no metadata/chapters, no container option passthrough, no encoder-option passthrough beyond video crf/preset/bf, no subtitle/data/attachment handling, no generic progress model beyond coarse per-clip progress. This duplicates timestamp/encode/drain concerns the architecture says belong to builders.

**Medium — crossfade assumes `first.video_stream` non-None after gate.** Gate checks first has video (`ops_container.py:199-201`) but `_concat_crossfade` dereferences `first.video_stream.fps/width/height` unguarded (`ops_container.py:357-361`). Safe only via current call path; direct call would crash obscurely.

**Medium — crossfade audio path assumes frame sample rate matches out_rate.** `enc_audio` sets `frame.time_base = Fraction(1, out_rate)` and computes pts from `out_rate` (`ops_container.py:406-423`) without verifying/resampling frame sample rate. `acrossfade` usually aligns, but mismatched/variable audio would desync.

**Medium — `extract_attachments` basename collision + no sanitization beyond basename.** Attachments are written to `out_dir / Path(name).name` (`ops_container.py:121-124`), which prevents path traversal (good) but silently overwrites when two attachments share a name; no collision-avoidance suffix. Also writes every non-empty attachment fully with no size guard.

**Low — concat probes all inputs eagerly (O(n) opens) and no per-probe cancel.** `concat` probes every path (`ops_container.py:156`) before deciding mode; no cancel check in that loop.

**Low — crossfade accepts only `cut`/`crossfade` and rejects others late with ValueError.** (`ops_container.py:170-173`) OK, but the capability/gating is local, not schema-reported.

**Low — `_concat_copyable`/gate use only first audio/video stream.** Multi-audio/multi-video files can be misclassified.

**Nit — `remux` passes `rotation` through even for non-video or conflicting display-matrix cases.** Builder/job owns actual behavior; op is thin (good), but no local validation for legal values (90/180/270) beyond whatever downstream applies.

### `src/services/engine_service/ops_extract.py` (584 LOC)

**High — `extract_frames` deletes the whole output directory on cancel.** On cancel it calls `_discard_cancelled(output_dir, directory=True)` (`ops_extract.py:89-91`), which `shutil.rmtree`s the directory. If the caller passed an existing/shared directory, cancellation destroys unrelated files.

**Medium — `create_gif` requests a palette graph but forces output pix_fmt `rgb8`.** `create_gif` builds a palette graph (`palettegen`/`paletteuse`, `ops_extract.py:137-167`) but sets the output stream to `codec="gif", pix_fmt="rgb8"` (`ops_extract.py:181-189`). Paletteuse typically outputs pal8; rgb8/pal8 mismatch is a contract smell and may degrade quality or force conversions depending on builder behavior.

**Medium — `read_cues` only reads `rect.dialogue`; may miss plain text subtitle rects.** It extracts cue text only from `dialogue` (`ops_extract.py:433-441`) and ignores `text`/ASS-rect variants exposed differently by PyAV. Image-based rects are detected (`bitmap`) but plain-text rect shapes without `dialogue` can produce dropped cues / "No text cues found".

**Medium — `read_cues` falls back to stream 0 on out-of-range index (silent wrong track).** Out-of-range `stream_index` logs warning and resets to 0 (`ops_extract.py:398-405`) instead of failing loudly; caller may export/burn the wrong language track.

**Medium — sequence export leaves partial frames on cancel/failure.** `export_sequence` raises `InterruptedError` on cancel (`ops_extract.py:253-255`) but does not clean up already-written `frame_%05d.*` files. It also opens/writes manually (bespoke path) rather than builder-managed output lifecycle.

**Medium — `thumbnail_sheet` can leave temporary pattern files on error.** It writes to an internal pattern then renames first image and unlinks extras (`ops_extract.py:359-378`); if an exception occurs before cleanup, `_000`/`_001` leftovers remain. No cancel_event parameter.

**Medium — `thumbnail_strip` cache has no invalidation beyond path/mtime_ns/size and no size bound.** Cache key includes path+mtime_ns+size+width+times (`ops_extract.py:512-517`) and stores under `get_cache_dir()/thumbs_*` (`ops_extract.py:516`) with no eviction/TTL/size cap. Stale cache dirs can accumulate indefinitely.

**Low — `thumbnail_strip` / `keyframe_times` swallow broad exceptions.** Thumbnail strip logs and skips bad frames (`ops_extract.py:546-548`); keyframe_times returns `[]` on any exception (`ops_extract.py:587-589`). Good for UI resilience, but hides decode/index defects.

**Low — `extract_frames` trusts `frame.time` and source ordering.** Uses `t >= timestamps[idx]` (`ops_extract.py:64-67`); with reordered/B-frame timestamps or missing times this can skip/misselect frames. Also no `KeyError`/bounds issues, but selection is heuristic.

**Low — no validation for `fps/width/colors/loop_count/cols/rows/every_n` edge values.** Many values are clamped ad hoc (`fps`, `colors`, `every_n`, `cols*rows`), but `width<=0`, `cols<=0/rows<=0` can still produce odd filter args or tiny/invalid outputs (some guarded, some not).

**Low — `export_sequence` progress total estimate is rough.** Uses `vs.fps or 25` (`ops_extract.py:270`) regardless of actual source/filters; progress can jump.

**Nit — `create_gif` passes `mux_options` (including loop) through OutputSpec options (good), but `palettegen`/`paletteuse` availability is not pre-gated.** It catches graph build failure and falls back (`ops_extract.py:160-167`), which is defensive.

### `src/services/engine_service/ops_network.py` (656 LOC)

**High — HLS parser ignores init segments / EXT-X-MAP (fMP4/CMAF HLS will break).** `_parse_hls_playlist` collects only media/variant URIs (`ops_network.py:49-71`) and never handles `#EXT-X-MAP:URI=...`. For fMP4 HLS, segments require the init segment; downloading only `.m4s` parts yields undecodable data. Also no `EXT-X-BYTERANGE` support.

**Medium — HLS master recursion is one level only.** Both `estimate_hls_segments` and `_download_hls_segments` resolve a master to one media playlist and then parse it once (`ops_network.py:168-189`, `ops_network.py:231-241`). Nested/indirect master structures would be mishandled.

**Medium — duplicate playlist fetch / wasted network in HLS fallback.** `_open_https_via_httpx` sniffs the initial response and, for HLS, discards it then calls `_download_hls_segments` which fetches the playlist again via `_hls_fetch_text` (`ops_network.py:324-366`). Extra request and extra failure surface.

**Medium — HLS duration cap depends on EXTINF presence.** `_download_hls_segments` uses `content_s += durations[idx]... else 0.0` (`ops_network.py:267-269`); playlists missing/irregular EXTINF can bypass `max_duration_s` until segment-count/size/deadline stops it.

**Medium — plaintext HTTP URLs are downloaded to a temp file by the httpx fallback path only in HTTPS cases, but native path has no size cap.** `_open_network_input` only uses httpx for https-no-TLS or https TLS failure/no-streams (`ops_network.py:401-433`); plain HTTP/native-capable URLs go directly to `av.open` with no app-side download cap. `max_hls_download_mb` is only enforced in the httpx/HLS fallback path, so the setting is not a general network safety cap.

**Medium — `_is_tls_failure` is stringly-typed/broad.** It matches `"certificate" in text or "tls" in text` (`ops_network.py:371-379`), which can misclassify errors and trigger unnecessary fallback downloads.

**Low — `estimate_hls_segments` issues one HEAD per segment sequentially.** (`ops_network.py:190-206`) Can be slow on long playlists; no cancel/progress.

**Low — `record()` validates URL only by presence of `://`.** (`ops_network.py:464-465`) Accepts unsupported/odd schemes that later fail less clearly (though many are caught).

**Low — cleanup_path unlink is best-effort but swallows all OSError.** (`ops_network.py:514-517`) Reasonable, but can leave temp files on permission issues with no warning.

**Low/Design — `_record_from` is a legacy bespoke copy loop still exported, duplicating `run_copy_job`.** `_record_from` (`ops_network.py:519-656`) manually implements demux/filter/BSF/zero-base/mux/flush/cancel semantics already represented by `run_copy_job`. Production `record()` uses `run_copy_job` (`ops_network.py:501-513`), while tests and service exports still use `_record_from`. Behavior drift risk (e.g., metadata/attachments/chapters/options handling, pause semantics, error mapping) is real.

**Low — `_record_from` forces `touch(exist_ok=True)` on output.** (`ops_network.py:655`) Even a zero-packet/failed capture leaves an empty file; this preserves "output exists" contract but can also leave meaningless artifacts.

**Nit — `record()` passes `InputSpec(format=container_format)` for the URL.** (`ops_network.py:503`) Usually harmless, but mixes "muxer/container format" naming with input probing.

### `src/services/engine_service/ops_subtitles.py` (166 LOC)

**High — cancel leaves partial muxed output behind; no discard/pause.** `mux_subtitles` raises `InterruptedError` on cancel (`ops_subtitles.py:99-100`) but never removes `output_path` and never calls `_pause_hook`. Contrast with other ops that use `_discard_cancelled`.

**Medium — sidecar stream selection is blind (`side.streams[0]`).** (`ops_subtitles.py:80-84`) No check that the sidecar has a subtitle stream, that index 0 is subtitle, or that its codec is compatible. Non-subtitle sidecars produce confusing failures.

**Medium — packet timestamps/timebases are not normalized during manual mux.** In both the source-copy loop (`ops_subtitles.py:86-93`) and sidecar-copy loop (`ops_subtitles.py:95-104`), packets are muxed after only assigning `pkt.stream = out_s` (and skipping empty/undated packets). There is no `rescale_ts`/zero-base/timeline alignment. This relies on template compatibility and can break on mismatched timebases or sidecars whose packet timing doesn't match target expectations.

**Medium — burn-in can create an enormous filter graph (one drawtext node per cue).** `burn_subtitles` builds `nodes = [("drawtext", ...), ...]` for every cue (`ops_subtitles.py:149-158`) and passes them as one chain. Long subtitle files can produce huge graphs/arg strings and poor performance or FFmpeg failures.

**Medium — unescaped/unsafe filter argument values for color/path-like values.** Text is escaped via `_drawtext_escaped` (`ops_subtitles.py:152`), but `color` is interpolated raw (`fontcolor={color}`) and `fontfile={_FONT}` is unescaped (`ops_subtitles.py:151-152`). `graphs._build_video_filter_graph` has the same `fontfile` issue (`graphs.py:256-260`). Malformed values can break filter parsing; special chars in font path are fragile.

**Low — no container_options/encoder_options for burn path video encoding.** `burn_subtitles` accepts `container_options` but not encoder options and hardcodes video to "cap_fps=False" with no CRF/preset control (`ops_subtitles.py:160-176`).

**Low — uses direct `container.close()` not `_close_container()`.** (`ops_subtitles.py:107-110`) Close errors can mask original failures and differ from engine safety policy.

### `src/services/engine_service/graphs.py` (361 LOC)

**High — `movie`/`fontfile` filter arguments are not escaped (path injection / parse breakage).** Watermark path is passed as `movie=filename={wm_path}` (`graphs.py:287`) and drawtext uses `fontfile={_FONT}` (`graphs.py:256`); neither escapes FFmpeg filter-argument metacharacters (`: \ ' , [ ] ;` etc.). Paths containing these chars can break the graph or alter filter parsing.

**Medium — `drawtext` in convert graph does not verify font file exists.** Burn path checks `_FONT.is_file()` (`ops_subtitles.py:134-135`), but `graphs._build_video_filter_graph` only checks filter availability (`graphs.py:243-269`) and will emit a drawtext node pointing at a missing font.

**Medium — `available_filters()` caches an empty set on failure forever.** On exception it logs and sets `_FILTERS_AVAIL = set()` (`ops_graphs?` actually `graphs.py:324-335`), so transient probe issues permanently disable filter-gated features for process lifetime.

**Medium — frame rebase/PTS assumptions are narrow.** `_rebase_pts` rescales only when both timebases exist (`graphs.py:51-60`); if `dst_tb` is None or source tb missing, it just assigns tb and leaves pts as-is. That is safe in current use but easy to misuse.

**Low — `_atempo_factors` rounding can accumulate drift.** Factors are rounded to 6 decimals (`graphs.py:77`); chained factors may not equal the requested speed exactly.

**Low — `_pull_ready` retries only 8 EAGAINs.** (`graphs.py:80-91`) May return `None` under backpressure/filter buffering; callers handle None, but a slow filter could drop frames.

**Low — `_crop_dims`/crop_rect/pad lack defensive bounds.** `_crop_dims` handles bad aspect strings (`graphs.py:missing?` see 210-214 area) but crop_rect/pad values are minimally validated (`cw>=2/ch>=2`, `pw>=2/ph>=2`) and not clamped to frame bounds (`graphs.py:155-171`).

**Nit — watermark overlay format/alpha behavior is implicit.** Uses `overlay` with `format=auto` (`graphs.py:281-294`); no explicit alpha/pixel-format normalization beyond movie/scale.

### `src/services/engine_service/subtitles.py` (97 LOC)

**Medium — writers do not escape/sanitize subtitle payloads for target formats.** SRT/VTT/ASS writers emit cue text verbatim except ASS newline conversion (`subtitles.py:73-96`). SRT cues containing blank lines/index-like lines, VTT cues containing `-->`, or ASS text containing formatting/control sequences are not sanitized.

**Low — negative/NaN times only partially normalized.** Formatters clamp negative to 0 (`subtitles.py:23-52`) but do not handle `NaN`/`inf` (would propagate into odd formatting/math errors).

**Nit — ASS header is fixed/hardcoded.** (`subtitles.py:55-70`) Sensible default, but not derived from source style/video size.

## 3. Done well (keep)

- **Thin preset model over generic builders.** `convert`/`compress`/`cut`/`remux`/`concat` copy+reencode/audio extract mostly delegate to `run_encode_job`/`run_copy_job` with declarative `Job` specs (`ops_convert.py:151-218, 266-296, 344-400`; `ops_container.py:76-92, 268-336`; `ops_audio.py:170-191`). This matches the architecture intent and centralizes mux/timestamp/drain behavior.
- **Encoder options are validated through the wheel schema.** Ops merge user options last and pass through `_supported_encoder_options(...)` (`ops_convert.py:188-213, 279-285, 392-397`; `ops_audio.py:179-182`; `ops_container.py:320-323`; `ops_extract.py:185`; `ops_subtitles.py:173`).
- **Measured codec resolution.** Ops resolve codecs via `_resolve_or_raw`/`_resolve_video_codec`/`_pick_video_encoder` and format-derived audio codec (`ops_convert.py:134, 201-212, 263, 389`; `ops_container.py:317, 383`; `ops_extract.py:296`; `ops_audio.py:92`). No hardcoded encoder capability table in these ops.
- **Filter graph nodes are FFmpeg-native strings.** `convert` passes Terminal-style `(name, args)` nodes directly as `FilterChain(nodes=...)` (`ops_convert.py:136-147`), and graph builder uses FFmpeg filter names/arg syntax (`graphs.py:123-295`).
- **Good defensive checks around real-world failures.** Examples: loudnorm fallback (`ops_audio.py:34-38`), missing-audio rejection (`ops_audio.py:119-121`, `ops_extract.py:46-49, 229-231, 328-330`), HTML error-page detection for HLS segments (`ops_network.py:123-132`), cap/size/timeout/cancel handling for HLS (`ops_network.py:148-156, 255-266`), safe seek/decode helpers (`ops_container.py:453-495, 589-675`), attachment basename sanitization (`ops_container.py:121-123`).
- **Cancellation/cleanup exists in most file-producing paths.** `extract_frames`/`thumbnail_strip`/`read_cues`/concat/crossfade/remux/record have cancel behavior (`ops_extract.py:58-91, 414-416, 489-492`; `ops_container.py:541-552, 620-742, 755-773`; `ops_network.py:305-308, 619-622`). Record intentionally keeps partial output (`ops_network.py:619-623`; tests pin this).
- **Pure/testable effect ordering.** `_audio_effect_nodes` is isolated and unit-tested (`ops_audio.py:41-66`, `tests/test_audio_effects.py`).
- **Subtitles engine is honest about capability limits.** Clear MP4/mov_text refusal and drawtext/font gating (`ops_subtitles.py:67-78, 128-136`), with tests (`tests/test_subtitles_engine.py`).
## 4. 1:1 `av` surface assessment

### What these ops use (direct PyAV/FFmpeg surface)

- **Containers / demux-mux:** `av.open` for input/output in extract/network/subtitles/crossfade (`ops_extract.py:52, 219, 236-237, 395, 531; ops_network.py:422, 437, 572-573; ops_subtitles.py:70-72`), plus builder-driven open elsewhere.
- **Streams / codec contexts:** `container.streams.audio/video/subtitles/attachments`, `add_stream`/`add_stream_from_template` in bespoke paths (`ops_extract.py:240-247, 397; ops_container.py:391-399, 569-580; ops_subtitles.py:74-85, 540-551 in network record helper`), and `stream.codec_context.decode2` for subtitle decode (`ops_extract.py:422`).
- **Filter graph:** `av.filter.Graph`, `add_abuffer/add_buffer/add`, `link_nodes/link_to`, `configure`, `push/pull` in `graphs.py` and ops (`graphs.py:271-295, 299-320; ops_audio.py:152-168; ops_extract.py:140-158; ops_container.py:651-695, 738-773`).
- **Filters used explicitly:** `loudnorm` stats (`ops_audio.py:15,29`), `abuffer/abuffersink/buffer/buffersink`, `volume/afade/atempo`, `fps/scale/split/palettegen/paletteuse`, `tile`, `drawtext`, `movie/overlay/alphamerge`, `crop/eq/hqdn3d/nlmeans/atadenoise/unsharp/hflip/vflip/yadif/pad/transpose/setpts`, `acrossfade`.
- **Packets/frames:** `demux/decode`, manual packet PTS/DTS manipulation, BSF (`av.BitStreamFilterContext`) in legacy `_record_from` (`ops_network.py:557-568, 583-652`), frame reformat/save (`ops_extract.py:71-77, 260-265, 544`).
- **Muxing options/metadata:** container options passed through specs; `out.metadata.update`; `out.mux`; `start_encoding`/flush patterns are mostly in builders, but manual in extract/network/crossfade.
- **Other av surfaces:** `av.time_base`, `av.codecs_available`, `av.filter.filters_available` (graphs), `av.VideoFrame` for alpha ramp (`ops_container.py:683-689`), `av.error.FFmpegError`.

### Where ops bypass the generic Job/builder model (bespoke)

- `ops_network._open_https_via_httpx` / `_download_hls_segments` / HLS parsing is a custom network stack (httpx) rather than av-only IO (`ops_network.py:29-370`).
- `ops_network._record_from` is a full manual demux-mux loop duplicating `run_copy_job` (`ops_network.py:519-656`) and is still exported/test-used.
- `ops_container._concat_crossfade` (+ `_xfade_window`, `_acrossfade_window`) is a bespoke encode/mux/filter timeline engine (`ops_container.py:337-773`), not a Job preset.
- `ops_extract.extract_frames`, `export_sequence`, `thumbnail_strip`, `keyframe_times` are manual demux/decode loops (`ops_extract.py:29-95, 200-282, 497-589`).
- `ops_subtitles.mux_subtitles` is a manual stream-copy mux loop (`ops_subtitles.py:42-111`).
- `ops_extract.create_gif` supplies a graph builder but relies on builder; still has custom palette/option shaping.

### Capabilities unimplemented or not 1:1-exposed in this scope

- **Container/global metadata editing in these ops is partial:** only `remux` exposes `metadata`/`stream_edits`/attachments/chapters/faststart (`ops_container.py:39-92`). Convert/cut/compress/gif/concat/crossfade/record do not expose metadata/chapters/disposition/attachments controls.
- **Stream disposition/language/track metadata:** only remux path carries/edits them (`Job.stream_edits/add_attachments/keep_attachments`). Extract/concat/convert/cut cannot select by disposition or preserve/edit tags generically.
- **Attachments:** extract/list exists (`extract_attachments`) and remux can add/keep; no generic "keep/drop/add" on other copy/encode ops, no cover-art aware controls.
- **Chapters:** remux can replace; extract/convert/cut-reencode/compress/gif/concat/record do not expose chapter edit/preserve choices (many hardcode off/skip).
- **Subtitles:** only sidecar mux to mkv/webm and burn-in; no subtitle stream copy from input->output in general convert/remux-like encode path, no mov_text re-encode path, no codec conversion, no style preservation/ASS styling, no bitmap OCR (explicitly refused), no subtitle selection in convert/cut/concat.
- **Bitstream filters:** only hardcoded record BSF map for h264/hevc Annex-B (`ops_network.py:505-509`) and legacy `_record_from` equivalent. No generic BSF selection/exposure (`Job` supports `bsf_codecs`, but ops don't surface it).
- **Data streams / attachments / multiple audio streams:** concat re-encode/crossfade drop to one video + one audio; compress/cut re-encode force one audio stream/layout; generic stream mapping beyond remux is absent.
- **Filters/options:** convert accepts `video_filter`/`audio_filter` raw nodes (good) but other ops do not (except extract_audio has `audio_filter`). No filtergraph serialization/introspection round trip, no per-filter option schema UI in this layer.
- **Resampling/audio:** exposed only via extract_audio `channels/sample_rate/layout` and implicit builder resample. No explicit resampler options, dithering, channel-mixing matrix, sample format selection.
- **Video:** no generic pix_fmt/colorspace/range/primaries/transfer, no HDR metadata, no sidedata/display-matrix edits except remux rotation and convert rotation/crop/pad/overlays.
- **Network inputs:** no headers/auth/cookies/user-agent/proxy/timeout/reconnect options exposed through ops; `network_options()` is builder-side but not parameterized here. HLS/DASH support is bespoke and incomplete (no EXT-X-MAP/BYTERANGE/decryption/low-latency/variant selection by user).

### Duplication vs generic builder functionality

Functions that duplicate builder concerns and could collapse further:

- `ops_network._record_from` duplicates `run_copy_job` (demux, stream mapping, BSF, zero-base DTS/PTS, clamp/mux, drain, cancel/keep semantics, progress). Should be deleted or reduced to a thin test seam over `run_copy_job`.
- `ops_container._concat_crossfade` duplicates encode/mux/drain/PTS policy/audio resample timing/cleanup. Harder to fully genericize (overlay+alphamerge+acrossfade windows), but the output/encoder/mux loop could still be builder-hosted (e.g., a scripted frame source or a specialized builder mode).
- `ops_extract.extract_frames` / `export_sequence` / `thumbnail_strip` reimplement demux/decode/seek loops; a small "decode frames" iterator helper would remove repeated seek/decode/cancel boilerplate.
- `ops_subtitles.mux_subtitles` manually does copy-remux for a narrow case; could be expressed as a generic copy job with an extra sidecar input + stream-selection rules.
- Hardcoded per-op audio/video policy (`compress_to_target`, `_cut_reencode`, `_concat_reencode`, crossfade) duplicates "pick codec/fps/size/rate/layout/options" decisions that could be data-driven presets.

## 5. Prioritized concrete recommendations

1. **P1 — Fix cancel/resource leaks and unsafe cleanup.** 
   - `ops_audio._measure_loudnorm` (`ops_audio.py:20-39`): add cancellable measurement path and ensure no fd leak (redesign around explicit ownership/close contract or a worker process / isolated helper that can be terminated safely).
   - `ops_extract.extract_frames` (`ops_extract.py:89-91`): do not `rmtree` caller-supplied output dir on cancel; remove only files this run created (track names) or require an engine-owned temp dir.
   - `ops_subtitles.mux_subtitles` (`ops_subtitles.py:95-110`): add pause hook, discard partial output on cancel/exception, and use `_close_container` in `finally`.

2. **P1 — Correctness fixes in concat/audio paths.**
   - `_concat_reencode` (`ops_container.py:316-333`): only add audio stream when `fa` exists; preserve source channels/layout/sample rate where possible.
   - `compress_to_target` (`ops_convert.py:242-296`): validate `target_size_mb > 0` and finite; use `_exact_rate` (or source rational) instead of `int(float(fps))`; remove dead `return output_path` and dead `RESOLUTION_LADDER` or use it.
   - `read_cues` (`ops_extract.py:398-441`): fail loudly on out-of-range stream index (or make fallback opt-in); support non-`dialogue` text rects where PyAV exposes them.

3. **P1 — Harden HLS/network behavior.**
   - `_parse_hls_playlist`/`_download_hls_segments` (`ops_network.py:29-71, 210-283`): handle `EXT-X-MAP` init segments, BYTERANGE, and encrypted-key cases more explicitly; consider rejecting unsupported fMP4 HLS loudly.
   - `estimate_hls_segments`/`_download_hls_segments` (`ops_network.py:157-283`): avoid duplicate playlist fetch in `_open_https_via_httpx` (`ops_network.py:348-366`) and add total timeout/cancel-aware HEAD sizing.
   - `_is_tls_failure` (`ops_network.py:371-379`): narrow matching to known FFmpeg/TLS markers to avoid accidental fallback.

4. **P2 — Remove/contain bespoke duplicate pipelines.**
   - Delete or internally route `ops_network._record_from` (`ops_network.py:519-656`) through `run_copy_job`; keep a test-only shim if needed.
   - Refactor `ops_container._concat_crossfade` (`ops_container.py:337-773`) to isolate the timeline/filter math but reuse common output/option/cleanup/mux-clamp utilities (or a builder extension). At minimum, route audio through `_MuxClamp` consistently.
   - Factor common "open input, maybe seek, decode frames, cancel/pause" iterator from `extract_frames`/`thumbnail_strip`/`keyframe_times`/`read_cues` (`ops_extract.py`).

5. **P2 — Make stream/container handling schema-driven and lossless where requested.**
   - `mux_subtitles` (`ops_subtitles.py:70-111`): select the actual subtitle stream, validate codec/container compatibility up front, rescale packet timestamps to output time_base, and support mov_text path when the wheel can encode it (capability-driven).
   - `remux`/concat/cut/copy paths: expose/propagate metadata/chapters/attachments/stream selection consistently (Job already has fields for many).
   - `concat` copyability (`ops_container.py:231-256`): include pix_fmt/profile/time_base/sample_fmt/layout and multi-stream signatures; when uncertain, prefer safe re-encode with explicit notice.

6. **P2 — Filter/arg safety and graph scalability.**
   - Escape/quote `movie=filename` and `fontfile` (`graphs.py:256-260, 287-292`; `ops_subtitles.py:151-152`) with FFmpeg filter-escaping rules.
   - `burn_subtitles` (`ops_subtitles.py:149-158`): avoid one drawtext node per cue for large files; chunk cues or render via ASS/subtitles path when available, or generate timed text segments differently.
   - `available_filters()` (`graphs.py:324-335`): do not permanently cache an empty set on transient failure.

7. **P3 — API/UX consistency cleanup.**
   - Validate numeric inputs (`target_size_mb`, bitrate/sample rate/channels/fps/width/cols/rows/colors/loop_count`) at op entry with clear `ValueError`s.
   - Unify progress/cancel/pause behavior across all manual loops (`export_sequence`, `thumbnail_sheet`, `estimate_hls_segments`, `mux_subtitles`).
   - Replace hidden defaults with explicit, schema-described policy: audio downmix in `extract_audio` (`ops_audio.py:122-128`), forced AAC/stereo in compress/cut-reencode/concat-reencode, hardcoded CRF/preset values.
   - Add tests for the identified gaps: video-only concat re-encode/crossfade, out-of-range subtitle stream index (should error), cancel during loudnorm, extract_frames cancel into preexisting dir, HLS EXT-X-MAP playlists, mux_subtitles cancel cleanup, and crossfade audio monotonicity through shared mux clamp.

## Evidence notes

- No source files were modified; this report was written to `docs/research/code/engine-ops.md` only.
- Line citations above refer to current workspace files under `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/services/engine_service/`.
