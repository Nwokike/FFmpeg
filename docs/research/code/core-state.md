# Core / State / Command Parser Audit

## 1. Scope

Audit target: line-by-line review of assigned core/state/command_parser files, with relevant tests/docs consulted for intent-vs-code drift.

### Files audited (line counts)

Core (`src/core`):
- `src/core/engine_probe.py` — 1094 lines
- `src/core/assets.py` — 26 lines
- `src/core/changelog.py` — 37 lines
- `src/core/constants.py` — 223 lines
- `src/core/logger_handler.py` — 53 lines
- `src/core/net.py` — 24 lines
- `src/core/notify.py` — 90 lines
- `src/core/permissions.py` — 64 lines
- `src/core/state.py` — 262 lines
- `src/core/storage_paths.py` — 340 lines
- `src/core/styles.py` — 95 lines
- `src/core/theme.py` — 170 lines
- `src/core/tokens.py` — 58 lines
- `src/core/versions.py` — 42 lines
- Core subtotal: 2578 lines

State (`src/state`):
- `src/state/controller_ctx.py` — 68 lines
- `src/state/service_ctx.py` — 58 lines
- State subtotal: 126 lines

Command parser (`src/services/command_parser`):
- `src/services/command_parser/__init__.py` — 11 lines
- `src/services/command_parser/primitives.py` — 199 lines
- `src/services/command_parser/plan.py` — 673 lines
- `src/services/command_parser/tokenize.py` — 44 lines
- Command parser subtotal: 927 lines

Assigned total: 3631 lines (wc total 3631 for listed files).

### Tests/docs consulted for intent

- `tests/test_capability_schema.py` (114)
- `tests/test_honesty.py` (94)
- `tests/test_audit_regressions.py` (240)
- `tests/test_command_parser.py` (380)
- `tests/test_version_sync.py` (102)
- `tests/test_flet_config_contract.py` (49)
- `tests/test_kind_gates.py` (102)
- `tests/test_media_kind.py` (55)
- `tests/test_assets.py` (12)
- `tests/test_theme_and_onboarding.py` (107)
- `pyproject.toml` (project/flet config), `version.json` (release feed hold behavior)
- Cross-reference code read: `src/screens/settings_screen.py` (self-test uses `engine_probe.run`), `src/screens/streams_screen.py` (`_probe_protocol`), `src/services/engine_service/options.py` (`_supported_encoder_options`), `src/services/engine_service/resolve.py` (codec/container resolution).

## 2. Per-file findings (by severity)

Severity scale used: Critical/Bug, High, Medium, Low/Nit.

### `src/core/engine_probe.py` (1094)

- **Medium (dead/duplicate code):** `_derive_label()` computes `token = head.split(" ")[0]` twice (`src/core/engine_probe.py:271-273`). Harmless but dead duplicate; indicates copy/paste drift.

- **Medium (workspace side effect / non-temp probe artifact):** `_probe_muxer()` creates probe files in the current working directory (`probe_file = Path(f"probe_probe.{muxer}")`, `src/core/engine_probe.py:483`) and unlinks on close (`src/core/engine_probe.py:516-519`). If process crashes between open and unlink, or if cwd is unexpected/read-only, this leaks/risks collision. It bypasses the app's temp/storage tier contract (`core.storage_paths` is otherwise used for cache).

- **Medium (workspace side effect):** `synthetic_transcode()` writes fixed-name artifacts under `out_dir` passed by caller; `run()` passes `Path(__file__).resolve().parent.parent / "ui-spike"` (`src/core/engine_probe.py:1089`). This writes into the source tree (`src/ui-spike/spike_test.mp4/.jpg`) rather than temp/cache storage. Repeated runs overwrite but still pollute workspace and may fail on read-only installs. Also no cleanup.

- **Medium (capability-matrix omission risk):** `muxer_matrix()` includes a boot/probed muxer only when `entry["video"] or entry["default_video"]` (`src/core/engine_probe.py:722-723`, `739-741`). For a muxer that has empty default video and no video codec list but *is* already present in boot defaults (`name not in p.muxer_default_video` is false), the function skips it and never probes it. That can omit audio-only muxers from matrix if FFmpeg reports empty default video. This would break `containers_for_kind("audio")` / `can_encode_format()` / `muxers_for_container()` for those formats. Evidence: inclusion gate is video-centric; boot muxers include audio formats (`_BOOT_MUXERS` includes mp3/ipod/ogg/opus/flac/wav, `src/core/engine_probe.py:460-473`). Reality depends on wheel-reported defaults (often mp3 has png default video), so this is a latent correctness risk, not a confirmed current failure.

- **Low (API surface / naming):** `_probe_protocol()` is exported as a private alias (`_probe_protocol = probe_protocol`, `src/core/engine_probe.py:655`) and used by `src/screens/streams_screen.py:37,122`. Public `probe_protocol()` already exists (`src/core/engine_probe.py:623`). Keep one public name to avoid “private import” drift.

- **Low (global mutable side effect):** `probe()` mutates module global `_ALL_CODECS` (`src/core/engine_probe.py:433, 436`) and `_measure()` also sets it (`src/core/engine_probe.py:522`). `can_encode()` relies on this side effect (`src/core/engine_probe.py:658-662`). Works, but implicit coupling makes isolated use fragile.

- **Low (cache schema evolution):** disk cache is unversioned except filename (`engine_probe_{av_version}_{ffmpeg_build_identity}_caps6.json`, `src/core/engine_probe.py:385-387`). Adding/removing fields is partially safe because unknown fields are filtered and missing fields fall back to dataclass defaults (`src/core/engine_probe.py:397-409`), but semantic changes to existing field meaning are not versioned. Same for muxer matrix cache (`engine_muxer_matrix_*.json`, `src/core/engine_probe.py:699-705`).

- **Low (broad exception swallowing):** many probe points intentionally catch `Exception` and continue (`_constructible`, codec iteration, option schema extraction, muxer probe, hardware/device enumeration, cache load/save). This matches “never crash probe” intent but can hide real regressions; logs are debug/warning in some places only.

- **Nit (hardcoded-but-FFmpeg constants):** `nofile_flag = 0x0001` and pixel-format heuristic set (`yuv420p/yuv422p/yuv444p/yuv420p10le`) are embedded (`src/core/engine_probe.py:865, 882-884`). These are FFmpeg ABI semantics, not app capability tables, but they are still fixed assumptions.

- **Nit (presentation order list):** `_ENCODER_DISPLAY_ORDER` and `_CONTAINER_DISPLAY_ORDER`/`_MUXER_KEY_PREFERENCE` are hardcoded (`src/core/engine_probe.py:47-61, 957-985`). They are documented as presentation-only; tests do not forbid them. Acceptable if kept strictly non-gating.

### `src/core/assets.py` (26)

- **Low (CWD trust/path ambiguity):** `load_asset_bytes()` searches `Path.cwd() / "assets"` and `Path.cwd() / "src/assets"` before package-root candidates are exhausted by order? Actual order is package (`src_root/assets`), then CWD (`cwd/assets`), then `cwd/src/assets`) (`src/core/assets.py:13-17`). Package-first is good; CWD fallbacks can still load unexpected local file in dev contexts.

- **Nit:** `lru_cache(maxsize=8)` is fine for one icon; no invalidation needed.

### `src/core/changelog.py` (37)

- **No functional bug found.** History is literal by design and covered by honesty/version-sync tests (`tests/test_honesty.py`, `tests/test_version_sync.py`). Fallback behavior in `notes_for()` returns current-version notes then “Release notes unavailable.” (`src/core/changelog.py:35-37`).

### `src/core/constants.py` (223)

- **High (drift / dead duplicated “UI default” tables):** several constants duplicate values that screens also hardcode locally, creating drift risk:
  - `IMAGE_CONTAINERS` exists (`src/core/constants.py:177`) but convert screen defines its own `_IMAGE_CONTAINERS = ("png", "jpg", "webp")` (`src/screens/convert_screen.py:31,91`).
  - `CROP_ASPECTS`/`DENOISE_LEVELS` exist (`src/core/constants.py:211-212`) but filters screen defines `_CROP_ASPECTS` and a different `_DENOISE_LEVELS` (`off,low,high`) (`src/screens/filters_screen.py:31-32`). This is real semantic drift (constants say `low,strong`; screen says `off,low,high`).
  - `STREAM_FORMATS` exists (`src/core/constants.py:219-223`) but streams screen defines `_FORMATS` (`src/screens/streams_screen.py:59-63`).

- **Medium (unused/dead constants):** no in-`src` usage found for `PYTHON_VERSION` (`src/core/constants.py:117`), `DEEP_LINK_SCHEME/HOST` (`src/core/constants.py:77-78`), `DEFAULT_FRAMES_COUNT` (`175`), `IMAGE_CONTAINERS` (`177`), `JOIN_CONTAINERS` (`179`), `EXPORT_VIDEO_EXTS/EXPORT_AUDIO_EXTS/EXPORT_IMAGE_EXTS` (`180-182`), `SIDECAR_SUB_EXTS` (`183`), `SUBTITLE_FORMATS` (`184`), `DENOISE_LEVELS/CROP_ASPECTS/VIDEO_FILTER_CANDIDATES/SHARPEN_FILTER/EQ_FILTER/WM_FILTERS` (`211-216`), `STREAM_FORMATS` (`219-223`). (Some may be intended future/shared API, but currently dead.)

- **Medium (stale identity/build fallback risk):** module-level `APP_VERSION`/`BUILD_NUMBER` are hardcoded defaults then overwritten by `_read_build_from_pyproject()` at import (`src/core/constants.py:17-50`). Good pattern, but fallback values can become stale and silently used on read failure (warning logged only). `test_version_sync.py` mitigates by asserting runtime constants match pyproject.

- **Low (config coupling):** `UPDATE_CONFIG_URL` is hardcoded to a specific GitHub raw URL (`src/core/constants.py:53`), and ad/test IDs are constants. Not a runtime bug; release/config drift is guarded partly by tests.

### `src/core/logger_handler.py` (53)

- **Low (singleton race):** `MemoryLogHandler.__init__` sets `MemoryLogHandler._instance = self` without lock (`src/core/logger_handler.py:25`). If constructed concurrently, last writer wins. Low risk given normal single-handler setup.

- **Low (global mutable state):** class-level singleton and in-memory deque (`src/core/logger_handler.py:16-24`) are process-global; no bounded-bytes limit, only record count.

- **Nit:** `emit()` broad exception falls back to `handleError` (`src/core/logger_handler.py:37-38`) — standard logging handler practice.

### `src/core/net.py` (24)

- **No functional bug found.** `ca_file()`/`network_options()` are minimal and used by engine network ops (`src/services/engine_service/ops_network.py` imports/uses `network_options`).

- **Low (availability assumption):** hard dependency on `certifi.where()` (`src/core/net.py:14,19`) means missing certifi breaks network option construction; dependency is declared in pyproject.

### `src/core/notify.py` (90)

- **Low (Flet API behavior assumption):** on `show_dialog()` RuntimeError "already opened", code calls `page.update(snack)` (`src/core/notify.py:73-82`). This is defensively wrapped, but relies on Flet control-update semantics for an already-displayed dialog instance.

- **Low (message truncation not handled):** very long messages are passed through unchanged; UI may truncate oddly, but not a correctness bug.

- **No crash-path bug found.** Function is intentionally never-raising and returns bool (`src/core/notify.py:28-89`).

### `src/core/permissions.py` (64)

- **Medium (duplicate policy logic):** `next_permission_action()` is intentionally duplicated with capture screen (comment at `src/core/permissions.py:24-27`) and no parity test was found in the audited tests. Drift risk is real.

- **Low (coarse error handling):** `check_permission()` catches all exceptions and returns False (`src/core/permissions.py:61-63`) after logging. Safe default (deny) but hides root cause from caller.

- **Low (type looseness):** `permission`/`handler` typed as `Any`; invalid objects fail at runtime.

### `src/core/state.py` (262)

- **Medium (media-kind misclassification for animated GIF/WebP):** `MediaInfo.kind` returns `"image"` when there is a picture-like video stream, no audio, and (`duration_s <= 0.05` OR format is in `_IMAGE_FORMATS` OR codec is in `_IMAGE_CODECS`) (`src/core/state.py:117-139`). Because `_IMAGE_FORMATS` contains `"gif"` and `"webp"` (`src/core/state.py:66-84`), animated GIF/WebP files with duration > 0.05 and no audio can be classified as `image`. That can wrongly block/route tools via kind gates (e.g., cut/compress/filters refusal; convert image-target bias). Needs product decision, but current logic is format-first for gif/webp.

- **Low (duration heuristic):** the `duration_s <= 0.05` threshold (`src/core/state.py:134`) is a heuristic; very short real videos or odd metadata could be misclassified.

- **Low (mutable global singleton):** module-level `state = AppState()` (`src/core/state.py:233`) is convenient but global mutable state; tests mutate/restore it (see `test_audit_regressions.py`).

- **Nit:** `set_setting()` uses whole-value replacement (good for observable notification) (`src/core/state.py:221-231`).

### `src/core/storage_paths.py` (340)

- **Low (clear_cache scope):** `clear_cache()` deletes only direct children of cache dir (`get_cache_dir().iterdir()`, `src/core/storage_paths.py:159-173`). That is fine given `cache_bytes()` writes top-level files, but it assumes no nested cache structure.

- **Low (prune protections depend on path resolution):** `_is_protected()`/`_keep_paths()` resolve paths (`src/core/storage_paths.py:187-225`); unresolved paths are ignored. Symlink/permission edge cases may make protection conservative or miss a path (missing path => not protected).

- **Low (TOCTOU / stat races):** size accounting and deletion (`_safe_unlink`, `_walk_size`, `_prune_old_entries`) handle `OSError`/`FileNotFoundError` but can under/over-count in racey conditions.

- **Nit / good:** atomic `cache_bytes()` write (`mkstemp` + `fsync` + `replace`, `src/core/storage_paths.py:96-115`), symlink-safe deletion (`src/core/storage_paths.py:120-139`), temp prune is keep-aware (`src/core/storage_paths.py:290-305`).

### `src/core/styles.py` (95)

- **No functional bug found.** Pure UI helpers; uses theme/tokens.

- **Nit:** `card_container()` defaults to dark styling (`is_dark=True`) and border on (`src/core/styles.py:26-49`) — callers must pass actual mode.

### `src/core/theme.py` (170)

- **Low (fallback behavior):** `is_dark_mode()` falls back to `ft.context.page` and then defaults to dark on missing page/exception (`src/core/theme.py:144-169`). Safe against crashes, but can misreport mode in odd contexts.

- **Nit:** theme palette is centralized here; honesty test enforces no raw brand hex outside constants/theme (`tests/test_honesty.py`).

### `src/core/tokens.py` (58)

- **No issues found.** Constants-only design tokens.

### `src/core/versions.py` (42)

- **No functional bug found.** Defensive fallback to `"unknown"` for missing av metadata (`src/core/versions.py:11-41`).

- **Low (type assumptions):** assumes `av.__version__` is string-like and `av.ffmpeg_version_info` is string-like; guarded by `str()` and broad exception.

### `src/state/controller_ctx.py` (68)

- **No functional bug found.** Dataclass default no-op controller methods are explicit and test-covered by audit regressions (`tests/test_audit_regressions.py`).

- **Nit:** `use_controller()` must be called in render body (docstring, Flet context rule) — misuse will raise from Flet, which is expected.

### `src/state/service_ctx.py` (58)

- **No functional bug found.** Sentinel + `RuntimeError` on missing provider is clear and tested (`tests/test_audit_regressions.py`).

- **Nit:** service fields are `Any` (`src/state/service_ctx.py:31-40`), so type safety is runtime-conventional only.

### `src/services/command_parser/__init__.py` (11)

- **No functional bug found.** Re-exports parser API.

### `src/services/command_parser/tokenize.py` (44)

- **Medium (fragile circular import):** imports `_refuse` from `services.command_parser.plan` (`src/services/command_parser/tokenize.py:5`) while `plan.py` imports `tokenize` (`src/services/command_parser/plan.py:23`). This currently works because `plan.py` imports `_refuse` from `primitives` before importing `tokenize`, leaving `_refuse` bound on the partially initialized `plan` module. Fragile during refactors/import-order changes. `_refuse` lives in `primitives.py`; importing it directly would remove the cycle.

- **Low (quoting behavior is intentionally limited):** backslash escapes are not processed (docstring says so). This is correct for Windows-path-preserving behavior but differs from POSIX shell parsing.

### `src/services/command_parser/primitives.py` (199)

- **Medium (broad import-time side effects in validators):** `_check_filter()`, `_probe_encoder()`, `_encoder_takes_option()` import engine/probe modules lazily and perform probing/inspection (`src/services/command_parser/primitives.py:118-199`). Good for cycle avoidance, but parse latency/cost depends on probe availability; errors become CommandError in some paths and passthrough in others.

- **Low (alias resolution nuance):** `_probe_encoder()` returns the requested name when encodable (`return codec`, `src/services/command_parser/primitives.py:178-179`) but returns family member when alias-resolved (`return member`, `src/services/command_parser/primitives.py:185`). Canonicalization is therefore partial; engine resolves again later. Not wrong, but preview/option probing may use non-canonical name.

- **Low (option support check is optimistic on inspect failure):** `_supported_encoder_options()` (engine service) returns requested options when inspection fails; parser relies on it via `_encoder_takes_option()` (`src/services/command_parser/primitives.py:194-198`, `src/services/engine_service/options.py:116-123`). This can accept unknown options in degraded inspect scenarios.

- **Nit:** `_parse_size()` enforces 2-5 digit dimensions (`src/services/command_parser/primitives.py:52-56`) — reasonable guard.

### `src/services/command_parser/plan.py` (673)

- **High (wrong codec context for unknown-flag validation):** unknown non-routed flags are validated against `probe_codec = video_codec_raw or (audio_codec_raw if audio_copy is False else "") or "mpeg4"` (`src/services/command_parser/plan.py:430-443`). For audio-only flows where audio codec is selected (`-vn ... -c:a libmp3lame` / extraction with audio codec) but there is no video codec, unknown options are checked against `mpeg4` (fallback), not the actual target encoder. This can wrongly refuse valid audio-encoder options or wrongly accept options not valid for the actual audio encoder.

- **High (contradictory `-an` + audio filter/stream mapping behavior):** parser stores audio filter (`params["audio_filter"]`) whenever `-af` is present (`src/services/command_parser/plan.py:420-422`) and also records audio stream mapping (`_map_params`, `src/services/command_parser/plan.py:168-192`), but convert path emits `audio_codec=None` when `-an` is set (`src/services/command_parser/plan.py:611`) while still carrying `audio_filter` (`src/services/command_parser/plan.py:619-621`) and `-map 0:a` could still be present. This creates contradictory plans (`-an` but audio filter/map retained).

- **Medium (container/extension mismatch can be hidden):** for audio extraction, parser rewrites output format via `_format_for_audio_codec()` when an explicit audio codec is given (`src/services/command_parser/plan.py:481-487`), but keeps the original output path/extension. This can produce a job whose `format_name` disagrees with output extension (e.g. requested codec not muxable in requested container; function picks another container format name) and may fail later or confuse muxing.

- **Medium (time-range support is uneven by op):** audio extraction and subtitle extraction refuse time ranges (`src/services/command_parser/plan.py:488-498`) with a manual “cut first” message. Real ffmpeg supports trimming in these flows; current behavior is a product limitation, but it is an intentional refusal rather than capability-derived impossibility.

- **Medium (generic `-c copy` / stream-copy semantics are approximated):** parser sets `video_copy` from `-c:v`/`-c` and `audio_copy` only from `-c:a` (`src/services/command_parser/plan.py:333-346`). For `-c copy` with no `-c:a`, copy-remux path is selected (`wants_copy` becomes true), but convert path later notes “`-c:a copy` inside a transcode is not possible — audio re-encoded” only in some cases (`src/services/command_parser/plan.py:624-626`). The model is workable but not a full ffmpeg stream-selection/copy matrix.

- **Low (duplicate validation / dead-ish branch):** `-vn` with non-audio output is refused in audio-extraction branch (`src/services/command_parser/plan.py:476-480`) and again in convert branch (`src/services/command_parser/plan.py:600-604`).

- **Low (hardcoded defaults in parser):** GIF defaults to 15 fps / 480 width and 5s fallback when no range (`src/services/command_parser/plan.py:514-533`); output-less join defaults to mp4 (`src/services/command_parser/plan.py:320-327`). These mirror product defaults but are parser-local literals.

- **Low (no explicit validation for output container/codec pair):** parser validates codec existence and some pix_fmt/encoder options but generally does not preflight muxer+codec compatibility; engine resolves/muxes later.

- **Nit (good):** rejects filter_complex, duplicate single-valued flags, same input/output, empty quoted args, missing input/output, and unknown options with measured encoder option names (`tests/test_command_parser.py` covers many).

## 3. Done well

- **Measured capability model is largely real (`engine_probe.py`)**: enumerates codecs/encoders/decoders/filters/formats/bsfs, builds codec families by AVCodecID, captures per-encoder option schemas (generic+private), and derives muxer defaults/supported codec sets (`src/core/engine_probe.py:64-621`). This aligns with the “no hand-written capability tables” rule.
- **Wheel/build identity cache key is thoughtful**: probe cache key includes av version + ffmpeg build identity hash (`_ffmpeg_build_identity` uses `av.ffmpeg_version_info` and library versions, `src/core/engine_probe.py:365-383`, `445-456`).
- **Safe probe behavior**: most probe steps are guarded and degrade into notes/empty results instead of crashing import/UI (`src/core/engine_probe.py` throughout).
- **Storage tiering is disciplined**: cache/temp separation, atomic cache writes, symlink-safe deletion, recursive prune that preserves kept/protected paths (`src/core/storage_paths.py:67-340`).
- **Notify helper is defensive**: never-raises toast path with stack-collision handling (`src/core/notify.py:28-89`).
- **State model is explicit about observable patterns**: `set_setting()` uses whole-value replacement and comments document list-mutation notification caveat (`src/core/state.py:221-231`).
- **Controller/service contexts have safe defaults/sentinel**: no-provider service context fails loudly with clear RuntimeError; controller methods are no-ops (`src/state/service_ctx.py:45-55`, `src/state/controller_ctx.py:31-64`).
- **Command parser has strong refusal posture**: many invalid/unsupported cases are rejected with actionable messages; tokenizer preserves quoted Windows paths and rejects unterminated/empty quotes (`src/services/command_parser/tokenize.py`, `src/services/command_parser/plan.py`, tests in `tests/test_command_parser.py`).

## 4. 1:1 av surface assessment

### What `engine_probe` measures from av (good coverage)

- Installed wheel versions/build identity: `av.__version__`, `av.ffmpeg_version_info`, `av.library_versions` (`src/core/engine_probe.py:365-383, 520-579`).
- Codec universe: `av.codec.codecs_available`; per name constructs `Codec(name, "r"/"w")` to classify decoders/encoders and canonical encoder names (`src/core/engine_probe.py:525-567`).
- Codec families by AVCodecID (`src/core/engine_probe.py:555-567`).
- Filters/formats/bitstream filters: `av.filter.filters_available`, `formats_available`, `av.bitstream_filters_available` (`src/core/engine_probe.py:579-586`).
- Per-format metadata from `av.ContainerFormat` (`is_input`, `is_output`, extensions, flags, long_name) (`src/core/engine_probe.py:596-611`).
- Per-encoder schema/metadata: video/audio formats, frame rates, audio rates, audio formats, intra_only/lossless flags, hardware configs, supported generic+private options (`src/core/engine_probe.py:613-669`).
- Muxer defaults/supported codec sets via temp `av.open(..., "w")` probing (`src/core/engine_probe.py:481-519, 683-757`).
- Protocol presence via dead-port open and error-shape classification (`src/core/engine_probe.py:623-653`).
- HW devices via `hwdevices_available()` (`src/core/engine_probe.py:689-697`).

### Gaps / risks vs “exactly what installed av/ffmpeg exposes”

- **Not a full ffmpeg CLI option surface:** parser/engine expose selected operations/options, not every ffmpeg CLI flag. This is by design (app uses PyAV), but “Terminal speaks real ffmpeg” is only partial and must remain refusal-honest (tests enforce some of this).
- **Muxer option schema is not measured like encoder options.** `encoder_option_schema` is rich, but muxer/container options are only lightly represented (`container_options` pass-through; only `-movflags` exposed in parser help and accepted specially, `src/services/command_parser/plan.py:366-369, 436-443, 667-669`).
- **`probe_protocol()` probes a fixed list (`http, https, rtmp, tcp, udp`, `src/core/engine_probe.py:41-44`) not the full protocol universe.** HLS/DASH handled via formats (correct) but other protocols are not surfaced.
- **Muxer matrix is extension/container-name based and video-centric inclusion gate** (`src/core/engine_probe.py:722-742`) — possible omission for audio-only muxers in edge builds.
- **No measured per-decoder option schema / per-filter option schema / per-bsf option schema** (only names/availability for filters/bsf; encoder options only).
- **`synthetic_transcode()` validates only one narrow H.264/mpeg4 + JPG path** (`src/core/engine_probe.py:1002-1080`), not broad codec/format surface.

### Capability schema fields: underused / potentially missing

- `EngineProbe.encoder_options` (names only) appears mostly redundant now that `encoder_option_schema` exists (`src/core/engine_probe.py:92-101, 639-667`). Could be derived or removed if unused.
- `encoder_frame_rates` / `encoder_audio_rates` / `encoder_audio_formats` are collected (`src/core/engine_probe.py:621-637`) but no usage was found in the audited core/state/parser files (may be used by UI elsewhere; not confirmed here).
- `format_meta` stores flags/long_name but parser/container selection mostly uses extensions/defaults/muxer support.
- Missing schema that would help 1:1 UI: per-muxer accepted options, per-filter graph/option metadata, per-codec profiles/levels/pix_fmt constraints exposed in a uniform UI schema beyond encoder options, stream-level capabilities for subtitle/data/image codecs.

### Can app-exposed surface be asserted equal to installed av?

- **Partially yes for codec/filter/format/bsf presence and encoder option schemas**: `probe()`/`muxer_matrix()` provide measured inventories. `tests/test_capability_schema.py` asserts encoder/decoder sets and option-schema coverage equal to wheel constructs (`tests/test_capability_schema.py:19-76`).
- **Not fully provable from current schema alone** for end-to-end “every exposed ability/option equals installed av” because:
  - command parser accepts a narrow command subset and hand-routes ops (`plan.py` op routing/flag routing),
  - muxer options are not enumerated,
  - UI choices/defaults are partly product-curated (e.g. image container trio, default orderings),
  - runtime operation support also depends on engine service execution paths not audited in this scope.

### Command parser fidelity to real ffmpeg/av options

- **Good fidelity choices:** tokenization keeps quoted Windows paths; unknown flags are refused with measured encoder option names; filters are validated against `av.filter.Filter`; codec names validated via wheel; time/bitrate parsing is explicit (`primitives.py`, `plan.py`, tests).
- **Fidelity gaps:** not a full ffmpeg grammar (no `-filter_complex`, no full stream-spec semantics, limited muxer options, limited `-c copy` matrix, audio/subtitle extraction refuses trim ranges, output/container-format reconciliation can diverge). Some behaviors are deliberate refusals.
- **Risky mismatch:** unknown-option validation may probe wrong encoder context for audio-only commands (`plan.py:430-443`).

### Dead code / cleanup candidates

- `engine_probe._derive_label` duplicate token assignment (`engine_probe.py:271-273`).
- `engine_probe._probe_protocol` alias (prefer `probe_protocol`) (`engine_probe.py:655`; used by streams screen).
- Unused constants in `core/constants.py` (see findings above), especially duplicates that have diverged (`CROP_ASPECTS`, `DENOISE_LEVELS`, `STREAM_FORMATS`, `IMAGE_CONTAINERS`).
- Potentially redundant `EngineProbe.encoder_options` if `encoder_option_schema` is the canonical source.
- `core/constants.py:PYTHON_VERSION` appears unused.

## 5. Prioritized concrete recommendations

1. **Fix parser unknown-option codec context (High).**  
   Target: `src/services/command_parser/plan.py` around unknown-flag handling (`plan.py:430-443`).  
   Action: choose probe codec by actual operation target (audio extraction / audio-only / selected stream). For audio-only or `-vn` audio outputs, validate against resolved audio encoder; for video transcodes against video encoder; for mixed cases validate per-stream where possible.

2. **Make `-an` / audio-map / audio-filter mutually consistent (High).**  
   Target: `src/services/command_parser/plan.py` (`_map_params`, audio_filter assignment, convert params).  
   Action: if `-an` is set, drop/ignore audio stream maps and audio filters with explicit note or refuse contradictory combo; do not emit audio_filter when audio is disabled.

3. **Remove duplicated/drifting UI-default constants (High/Medium).**  
   Target: `src/core/constants.py`, `src/screens/convert_screen.py`, `src/screens/filters_screen.py`, `src/screens/streams_screen.py`.  
   Action: either wire screens to shared constants or delete dead constants. Resolve semantic drift (`DENOISE_LEVELS` currently conflicts: constants `low,strong` vs filters screen `off,low,high`).

4. **Harden muxer probing artifacts and matrix inclusion (Medium).**  
   Target: `src/core/engine_probe.py` `_probe_muxer()` and `muxer_matrix()`.  
   Action: create probe files under `get_temp_dir()`/`NamedTemporaryFile` in a controlled dir; include muxers when they have any encodable audio/video/default audio support (not only video/default_video gate), especially boot audio muxers.

5. **Make synthetic self-test write to temp/cache, not source tree (Medium).**  
   Target: `src/core/engine_probe.py` `synthetic_transcode()`/`run()` and caller `src/screens/settings_screen.py`.  
   Action: run in `get_temp_dir()` or caller-provided temp dir; clean up artifacts; keep report result only.

6. **Clarify animated GIF/WebP kind classification (Medium).**  
   Target: `src/core/state.py` `MediaInfo.kind`.  
   Action: decide product truth: if animated GIF/WebP should be treated as video-like for cut/compress/filters, detect animation/duration/frames more carefully; if image is intended, document explicitly and align UI text/gating.

7. **Eliminate tokenize/plan circular import (Medium).**  
   Target: `src/services/command_parser/tokenize.py`, `src/services/command_parser/plan.py`.  
   Action: import `_refuse` from `services.command_parser.primitives` in tokenizer (or move refusal helper to a tiny shared module).

8. **Expose/measure muxer option schema if “every option” is required (Medium).**  
   Target: `src/core/engine_probe.py`, parser/engine option plumbing.  
   Action: add measured muxer/container option schema (similar to encoder schema) and surface through UI/command validation; otherwise keep explicit refusal boundaries.

9. **Reduce dead/implicit probe surface (Low).**  
   Target: `src/core/engine_probe.py`.  
   Action: remove duplicate token line; replace `_probe_protocol` alias usage with `probe_protocol`; consider making `_ALL_CODECS` local/derived from probe result.

10. **Add parity/regression tests for identified risks (Low/Medium).**  
    Target: tests.  
    Action: add tests for (a) permission policy parity if still duplicated, (b) parser `-an`+`-af`/unknown-flag audio-encoder context, (c) animated GIF/WebP kind classification, (d) muxer matrix inclusion for audio-only muxers with empty default_video.

## Evidence notes

- Audit performed by direct source inspection of all assigned files (full line ranges read) and targeted supporting tests/code.
- No source files were modified except this report.
- Command parser import cycle was sanity-checked with `PYTHONPATH=src python -c "from services.command_parser.tokenize import tokenize; print(tokenize('ffmpeg -i a b.mp4'))"` (succeeded) and module attribute inspection (`plan._refuse` is from `primitives`).

## Additional notes (evidence)

- `python` import sanity check (with `PYTHONPATH=src`): `services.command_parser.tokenize.tokenize('ffmpeg -i a b.mp4')` succeeded; `services.command_parser.plan._refuse` resolves to `services.command_parser.primitives._refuse` (confirms circular-but-currently-working import path).
- `_probe_protocol` is a private alias still used by `src/screens/streams_screen.py` (`from core.engine_probe import _probe_protocol`); `probe_protocol` is the public function.
- `engine_probe.run()` / `synthetic_transcode()` are used by `src/screens/settings_screen.py` self-test path (off-thread) and write to `src/ui-spike/`.
- Constants usage scan: several constants in `core/constants.py` have no `src/` references (e.g. `PYTHON_VERSION`, `DEEP_LINK_SCHEME/HOST`, `STREAM_FORMATS`, `IMAGE_CONTAINERS` constant itself, `JOIN_CONTAINERS`, `EXPORT_*_EXTS`, `SIDECAR_SUB_EXTS`, `SUBTITLE_FORMATS`, `DENOISE_LEVELS/CROP_ASPECTS/VIDEO_FILTER_CANDIDATES/SHARPEN_FILTER/EQ_FILTER/WM_FILTERS`, `DEFAULT_FRAMES_COUNT`); `DEFAULT_JPEG_FORMAT` is used by `services/job_dispatch.py`.
- No files modified except this report.
