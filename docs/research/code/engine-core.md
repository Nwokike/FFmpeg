# Engine core audit (job model / dispatch / queue / engine_service)

## 1. Scope and method

**Audited (every line read):**
- `src/services/job_model.py` (145 lines)
- `src/services/job_dispatch.py` (278 lines)
- `src/services/job_queue.py` (386 lines)
- `src/services/engine_service/__init__.py` (269 lines)
- `src/services/engine_service/service.py` (200 lines)
- `src/services/engine_service/builders.py` (1200 lines)
- `src/services/engine_service/capability.py` (180 lines)
- `src/services/engine_service/logs.py` (118 lines)
- `src/services/engine_service/options.py` (223 lines)
- `src/services/engine_service/resolve.py` (180 lines)
- `src/services/engine_service/safety.py` (77 lines)
- `src/services/engine_service/sizing.py` (117 lines)

**Also consulted (for intent / pinned behavior / coverage gaps):**
- `docs/engine-architecture.md` (Phases 3–5 intent)
- `tests/test_engine.py`, `tests/test_engine_params.py`, `tests/test_job_queue.py`, `tests/test_job_process.py`, `tests/test_encoder_option_panel.py`, `tests/test_media_io.py`
- `src/main.py` dispatch wiring (lines around 35, 673, 724, 764, 1168)

**Not in scope (only skimmed for cross-reference):** `engine_service/ops_*.py`, `engine_service/graphs.py`, `engine_service/subtitles.py`, `core/engine_probe.py`, UI screens/controllers. Findings below flag where a scoped file's correctness depends on an out-of-scope contract.

## 2. Per-file findings

Severity key: **Critical/Bug** (wrong result / crash / race / data loss), **High** (material correctness or contract break), **Medium** (fragile / misleading / maintainability that risks bugs), **Low/Nit** (style, dead code, small inconsistency).

### 2.1 `src/services/job_model.py` (145 lines)

**Medium — type/contract looseness undermines the "one generic model" claim**
- `job_model.py:42-76` `StreamSpec.selector` is typed `int | str = "best"` but no validation exists; any string other than `"best"` silently falls back to "best" in `_select_stream()` (`sizing.py:88-101`). A typo like `"v:1"` is accepted and misroutes.
- `job_model.py:58-59` `speed` has no guard for `<= 0` / NaN. `builders.py:416-420` computes `eff_rate = max(1, -(-round(target_fps * v_spec.speed * 1000) // 1000)) if need_vfilter and v_spec.speed > 0 else target_fps`; negative speed becomes `target_fps` silently (no speed effect, no error), and zero disables the adjusted-rate branch while still allowing a speed-graph upstream if a chain applies it.
- `job_model.py:66-76` `pts_policy` is free-form string (`"monotonic" | "encoder"` documented in comment only). Unknown values behave as monotonic because checks are equality to `"encoder"` (`builders.py:321-332`).
- `job_model.py:95` `OutputSpec.options` / `metadata` / `chapters` are plain dict/bool with no schema; invalid muxer options only fail at `av.open` / mux time (late, low-context).
- `job_model.py:105-141` `Job` mixes mutually-exclusive modes (`record_mode`, `zero_base`, `timeline_shift`, `drop_indices`, `keep_attachments`, chapters sentinel, multi-input transition fields) with no validation. Impossible combinations are representable (e.g. `record_mode=True` with `video_chain` and encode streams, or `timeline_shift` on encode job where it's never used).

**Medium — sentinel/type ambiguity leaks into runtime logic**
- `job_model.py:99-101, 144-145` `CHAPTERS_SKIP = object()` is identity-compared in `builders.py:797-799` (`if job.chapters is CHAPTERS_SKIP: pass`). But `Job.chapters` is annotated `list[dict] | object | None`, which defeats type checking and allows any object to be treated as "replace chapters" path unless it is exactly `CHAPTERS_SKIP`. A stray truthy sentinel would be iterated as chapters (`builders.py:800-820`).

**Low — mutable defaults are safe but model is not frozen/validated**
- `job_model.py:22-141` uses dataclasses with `default_factory` correctly (no shared-mutable default bug). However, there is no `__post_init__` normalization (path normalization, negative duration/rate clamp, enum validation), so every consumer re-defends ad hoc.

**Low — documentation drift**
- `job_model.py:4-8` module docstring says "The ten hand-written ops..." and describes presets as living in `engine_service.py`; actual dispatch is `services/job_dispatch.py` and op set is larger (14 ops in dispatch). Stale architecture hint.

### 2.2 `src/services/job_dispatch.py` (278 lines)

**High — dispatch/engine signature mismatches (runtime TypeError / silent API drift)**
- `job_dispatch.py:152-166` `_run_record()` passes `max_hls_download_mb=...` to `engine.record(...)`. But the actual `record()` signature in `ops_network.py:435-444` is `(input_url, output_path, container_format=None, duration_s=None, on_progress=None, cancel_event=None)` — no `max_hls_download_mb` parameter. Any record job with this dispatch will raise `TypeError: record() got an unexpected keyword argument 'max_hls_download_mb'`.
- `job_dispatch.py:182-196` passes `keep_attachments=` to `engine.remux(...)`, but `ops_container.remux()` (`ops_container.py:39-52`) has no `keep_attachments` parameter. This is a dead/ignored intent: the user cannot control attachment retention through dispatch/remux API even though `Job.keep_attachments` exists.
- `job_dispatch.py:206-221` passes `colors`, `dither`, `loop_count` to `engine.create_gif(...)`, which matches current `ops_extract.create_gif` (`ops_extract.py:96-110`) — OK. But this confirms dispatch is tightly coupled to op signatures with no contract test covering all ops.

**High — missing dispatch for engine-exposed operations / asymmetry**
- `job_dispatch.py:259-275` dispatch table covers 14 ops only. Engine/service exposes `extract_attachments` (`service.py:198`, `__init__.py` exports it) but there is no `attachments`/`extract_attachments` dispatch entry name consistency beyond `"attachments"` key (`job_dispatch.py:272` maps to `engine.extract_attachments` — OK) while `service` method is `extract_attachments`. Naming is inconsistent but functional. More importantly there is no dispatch for `export_sequence` / `sequence_to_video` / `thumbnail_strip` / probe-style ops, so the "one builder for every FFmpeg operation" claim is not true at the job layer.

**Medium — defaults duplicated / hardcoded in dispatch instead of schema**
- `job_dispatch.py:33-45` repeats defaults (`DEFAULT_*`, `crf=23`, `speed=1.0`, `volume_pct=100`, `rotation=0`, `pad_color="black"`, `fade_in_s=0.0` etc.) that also exist elsewhere (engine signatures / UI). This creates drift risk.
- `job_dispatch.py:55-57` hardcodes `hardware_accel` fallback to `state.settings.get("hardware_accel", True)` but only for convert; record/cut/compress/remux/other paths have no equivalent policy wiring.

**Medium — boolean coercion hides bad input**
- `job_dispatch.py:55-58, 101, 182, 194` uses `bool(p.get(...))` for flags. This silently coerces truthy strings (`"false"`) to True.

**Low — dispatch builds closures eagerly**
- `job_dispatch.py:278` returns a dict of closures capturing locals; all closures are created per job even though one is used. Negligible cost, but it means side-effect-free construction still allocates 14 closures and encourages the "big dispatch function" pattern.

**Low — unknown-op handling is good**
- `job_dispatch.py:281-289` fails loudly on unknown op with `ValueError` naming the op. This is correct and prevents silent no-op success.

### 2.3 `src/services/job_queue.py` (386 lines)

**High — worker thread writes observable job fields directly in some paths**
- `job_queue.py:336-375` worker loop calls `job.status = "pending"` / `job.status_message = "Queued"` in `enqueue()` (`job_queue.py:187-194`) on the caller thread (usually UI) which is fine, but in worker path it uses `_set_worker_field(...)` for most fields (good) except: it never sets `status='running'` / `status_message` itself — that is delegated to runner (`main._job_runner` sets them via `_set_worker_field` per `main.py:724-741` snippet). Queue reconciles terminal states (`job_queue.py:358-375`) using plain `job.status` reads and `_set_worker_field` writes, which is mostly safe.
- `job_queue.py:187-194` `enqueue()` mutates `job.status` / `job.status_message` with plain assignment. This is safe only when called from UI thread; the class doc says worker-thread writes use `_set_worker_field` but does not constrain callers. A non-UI enqueue (e.g. retry from worker/callback context) would notify Flet off-context.
- `job_queue.py:306-313` `cancel()` sets removed pending job terminal fields via `_set_worker_field` and then calls `_notify_finished()` outside lock (good). But `cancel()` can be called from any thread; callback may touch UI.

**High — pause semantics are racy/incomplete for running job state publication**
- `job_queue.py:127-176` pause state is coherent under `_cond`, but queue never publishes job status/message changes for "paused" vs "running". The UI infers paused from `is_job_paused()` (`main` toggles and republishes `state.jobs` list). That works for UI-driven toggles, but engine-side pause (`_pause_hook` in `builders.py:96-106`) only logs; no job status transition to `paused` is recorded. A running paused job remains `running` with stale status message.
- `job_queue.py:295-305` cancelling a running job clears pause event when no global/per-job pause remains (`pause_event.clear()`). Correct for unblocking engine hook. But there is a window where another paused queued job exists in `_paused_ids` but is not the running job; condition is `not self._global_paused and not self._paused_ids` so clear happens only when empty — correct.

**Medium — shutdown can emit duplicate/contradictory terminal callbacks**
- `job_queue.py:206-247` shutdown marks pending jobs cancelled and notifies finished, then sets running cancel event and sets running status_message to `Cancelling...` (worker-thread-safe) without setting status. The worker may later reconcile to cancelled (`job_queue.py:358-366`) and notify finished again. So `on_finished` can be called twice for the same running job during shutdown/race (once by design? no guard). `on_finished` in main removes from jobs/history insertion logic (`main.py:745-763` area) may misbehave on duplicates.
- `job_queue.py:223-231` pending jobs are marked cancelled and `_notify_finished` called for each before waiting for worker. If runner also finishes and worker reconciles, no duplicate for those pending ones (they were removed), but callback still runs.

**Medium — preflight disk-space check is approximate and can false-fail/false-pass**
- `job_queue.py:50-74` `free_space_error()` uses `max(job.original_size_bytes or 0, _MIN_FREE_BYTES)`. It ignores: multi-input jobs (concat), remux/copy growth, image-sequence outputs (directory target), temp/intermediate files, codec expansion, and filesystem where output dir does not yet exist. Also for image extraction `output_path` may be a directory (`extract_frames` passes dir); probing `Path(output_path).parent` checks parent of intended dir, not target filesystem in all cases.
- `job_queue.py:333-341` preflight runs in worker, after job was already marked running only by runner? Actually queue sets current then calls runner after preflight; but it marks failed directly on preflight failure without calling `_on_started`. That means a preflight-failed job never gets start callback (no active-job UI/wakelock bookkeeping) — asymmetric lifecycle.

**Medium — queue has no max size / backpressure / persistence**
- `job_queue.py:181-205` unbounded `_pending` list. Long sessions can accumulate jobs/metadata in memory.
- No persistence/recovery; crash loses queue and in-flight state.

**Low — generation/id bookkeeping is decent**
- `job_queue.py:160-179, 316-332` generation guard prevents stale worker loops after restart. Good.
- `job_queue.py:109-117` pause event is a shared `threading.Event` also used by engine hook (`builders.set_pause_event` in main). This coupling is intentional but global.

**Low/Nit — logging and naming**
- `job_queue.py:46` logger named `"JobQueue"` while other modules use `__name__` / `"EngineService"`. Minor inconsistency.

### 2.4 `src/services/engine_service/__init__.py` (269 lines)

**Critical/Bug — exported name is not imported (import-time AttributeError risk / broken API)**
- `__init__.py:250` exports `"extract_attachments"` in `__all__`, but the import block from `ops_container` (`__init__.py:56-66`) imports `concat, remux` and helpers only — **`extract_attachments` is not imported**. `service.py` *does* import/bind it (`service.py:65, 198`), so `EngineService.extract_attachments` exists, but `from services.engine_service import extract_attachments` / package attribute access will fail with `AttributeError`/NameError depending on access path. This is an actual contract break inside the scoped module.
- Evidence: `__init__.py` top-level namespace never defines `extract_attachments`; only `__all__` mentions it.

**High — giant re-export surface is stale-prone and couples internals**
- `__init__.py:5-173` re-exports a very large set of private helpers (`_HLS_TIMEOUT`, `_INPUT_OPTIONS`, `_MuxClamp`, many `_foo` functions). This makes internal refactors breaking API changes and encourages tests/callers to patch private symbols through this module.
- `__init__.py:175-268` `__all__` includes private names and overlaps with `service.py` exports; two public surfaces (`EngineService` staticmethods and module-level functions) must be kept manually in sync.

**Medium — duplicate/contradictory logger setup in imported module**
- Not in this file, but `__init__.py` imports `logger` from `logs.py` where logger is defined twice (`logs.py:18, 21`). Harmless but noisy.

**Low — `av` imported only for side effect/re-export**
- `__init__.py:3` `import av  # noqa ... re-exported for tests` is intentional but broadens import-time failure surface (PyAV/native load) for any package import.

### 2.5 `src/services/engine_service/service.py` (200 lines)

**Medium — staticmethod facade is manual and drift-prone**
- `service.py:148-200` manually binds staticmethods to imported functions. This duplicates `__init__`'s surface and is easy to forget (as shown by extract_attachments being present here but missing in `__init__` import block). No automated parity check.
- `service.py:173` binds `_HLS_TIMEOUT` / `_HLS_SEGMENT_RETRIES` as class attributes (not staticmethods) while other entries are staticmethods. Minor inconsistency.

**Medium — no validation/adaptation layer**
- `service.py` is a pure pass-through namespace. It cannot enforce shared invariants (e.g. cancel_event type, output path sanitation, option normalization) or provide deprecation shims.

**Low — imports many private symbols unused in class body**
- `service.py:7-146` imports dozens of private helpers/constants only to satisfy re-export expectations? They are not used by `EngineService` methods; they appear to exist so this module acts as another aggregator. Dead within this file's own responsibility.

**Done well**
- The facade does provide one stable lookup object for dispatch (`engine.convert`, etc.) and makes monkeypatching in tests straightforward (`tests/test_job_process.py` patches `main._build_job_dispatch` / uses `EngineService()`).

### 2.6 `src/services/engine_service/builders.py` (1200 lines)

**Critical/Bug — cancelled-encode cleanup can raise and mask cancellation**
- `builders.py:588-601` on cancellation after partial encode: `Path(job.output_path).unlink()` is called without guarding `FileNotFoundError`/permission races after `exists()` check. `run_copy_job()` correctly uses `_discard_cancelled()` (`builders.py:1001-1003`), but `run_encode_job()` does not. A missing/already-removed output turns cancellation into an `OSError` instead of `InterruptedError`.

**Critical/Bug — multi-input encode path can use wrong source stream mapping / undefined behavior for per-input seeking & layout**
- `builders.py:351-373` in multi-input loop, for `fi > 0` it opens/reuses `inp` but then does `_select_stream(inp, v_spec, "video")` and `_select_stream(inp, a_spec, "audio")` using the same `v_spec/a_spec` objects. That is okay for "best" selector, but for index selectors it selects absolute stream indexes from each later input. If later inputs differ, this silently maps wrong tracks.
- `builders.py:360-363` only the first input is seeked (`spec_i.seek_s`) before loop (`builders.py:131-134`); later inputs ignore their own `seek_s`.
- `builders.py:377-384` total duration/progress is computed per input using `inp.duration`, but for multi-input jobs progress is emitted as per-file steps (`builders.py:508-513`) only after each file. Inside-file progress is explicitly disabled for multi-input (`builders.py:501-507` uses `not multi_input`), so long single segments in concat provide no progress.

**High — output container opened before some validations; partial files on early exceptions**
- `builders.py:123-135` output is opened immediately (`av.open(job.output_path, "w", ...)`) before stream validation/build. If later code raises (e.g. missing streams, unsupported option combo, graph build errors before first mux), `finally` closes container (`builders.py:597-600`) but does not remove partial output file. Cancellation path removes file only for cancelled case (`builders.py:591-596`). Failure path can leave a zero/partial muxed artifact.

**High — "one monotonic PTS policy" is not consistently enforced**
- `builders.py:321-347` stamping functions set `frame.time_base = out_tb` and floor/monotonicize. But decode path only rebases when a video graph exists (`builders.py:429-443`): for non-graph encode paths, frames retain source timestamps/time_base and are then restamped. This is mostly okay because monotonic function uses frame.time_base.
- `builders.py:262-304` audio `pts_policy="encoder"` leaves pts None (good) but fixed-frame FIFO path writes the original frame object into FIFO before encode (`builders.py:296-305`), and for audio graph output frames (`builders.py:487-497`) `_stamp_audio` is called before `_encode_audio_frame`; for no-graph case also stamped. OK.
- `builders.py:539-547` when draining video graph, code reformats to output but does NOT call `_rebase_pts`/graph clock normalization; drained frames may carry graph time_base. `_stamp_video` can handle this, but only if candidate pts computed from frame pts/time_base is sane; for encoder-pts policy pts is set None.
- `builders.py:454-477` graph owns size is computed from `declared` and `graph_owns_size` but runtime check only triggers when `graph_owns_size and from_graph` and dimensions mismatch. Cases where graph changes size but chain was not "declared" and no explicit scale was passed rely on post-graph reformat (`builders.py:478-491`) — which silently rescales, contradicting "refuse instead of upscaling silently" comment intent (`builders.py:454-477`).

**High — audio resampler fallback uses variables that may not exist in all branches**
- `builders.py:274-289` resampler fallback references `dst_layout` and `dst_rate` captured from outer scope; `dst_rate` is defined (`dst_rate = out_audio.rate`) but `dst_layout` was conditionally normalized (`if not dst_layout... dst_layout = layout`) — `layout` exists in scope only when `out_audio` block executed and was set (`builders.py:252-258`). In that block it does exist, so safe. But the fallback `av.AudioResampler(layout=dst_layout, rate=dst_rate)` drops `options={"resampler":"soxr"}` (good) yet also drops format/sample_fmt constraints; may change channel layout semantics.
- `builders.py:292-317` when FIFO write fails, it disables FIFO and then falls through to direct encode for the *current* frame only after recursion via `_push_audio(frame)`? No: it catches, sets `audio_fifo = None`, then does not push the current frame again. The frame is dropped in that error case.

**High — copy-path timeline shift / zero-base have edge-case bugs**
- `builders.py:882-900` for timeline shift, when dts is None but pts exists it sets `dts=pts` before rescale/shift; good. But it computes `native_pts/native_dts` after possible rescale (`packet.rescale_ts` happens at 875-881 before shift block at 882-942). That means shift deltas are in output time_base units (intended?) while comment says "native_pts/native_dts" — naming is misleading.
- `builders.py:900-919` shift is initialized per out-position based on previous output pts/dts and current packet's (already-rescaled, maybe zero-based) pts/dts. It never resets across calls except by `pos not in seen_pos` for first packet of that input/position. This assumes monotonic per position and one continuous segment per input.
- `builders.py:855-881` zero-base uses `src_key = packet.stream.index` as base key. For multi-input copy, stream indexes may repeat across different input files (both start at 0/1), so later input packets would reuse first input's base_pts/base_dts and corrupt timestamps. This is a real multi-input correctness risk if `zero_base` is ever combined with timeline-shift/copy paths beyond current preset assumptions.
- `builders.py:943-964` in timeline_shift mode packets are muxed directly (`_out.mux(pkt)`) bypassing `_MuxClamp`, relying on manual monotonic repair. In non-timeline mode clamp is used. This inconsistency means timeline mode can still emit muxer-rejected packets for cases not covered by manual fix (e.g. subtitle/data packets with weird pts).
- `builders.py:972-989` windowing uses DTS/PTS from packet stream time base but compares to `job_window_start` in seconds; then snaps `job_window_start` to keyframe time in seconds. Good. But for audio/subtitle packets before snapped keyframe video start, packets are dropped by `pkt_time < job_window_start` (`984-985`), which can desync start (audio may start later than intended) — maybe acceptable for stream-copy cut but should be explicit.

**High — remux/copy metadata and chapter behavior is under-specified**
- `builders.py:777-796` metadata_set semantics apply only container-level tags. For per-stream edits, disposition is set to `int(value)` without validation (`793-795`); bad values raise and fail whole job.
- `builders.py:823-836` chapters copy (`out.set_chapters(inp.chapters())`) happens after manual chapter replacement block only in else branch (None means copy source). But for replacement (`chapters` list) there is no validation/clamping of start/end/time_base; negative or inverted chapters may be passed through.
- `builders.py:768-776` attachment add reads whole file into memory (`blob = Path(...).read_bytes()`), no size cap.

**Medium — probe_media swallows structure issues and has side effects**
- `builders.py:1052-1200` `probe_media` opens container and demuxes packets for rotation detection (`1143-1153`). It breaks after first decoded video frame but does not seek back; not needed because it closes immediately, fine.
- `builders.py:1116-1134` rotation detection only inspects first decoded frame of best video stream. Variable frame rotation or delayed metadata may be missed.
- `builders.py:1087-1101` bitrate fallback `int((file_size * 8) / duration_s)` can overflow conceptually for huge files in other Python impls? In Python int is big; okay. But duration 0 guard exists.
- `builders.py:1098-1155` stream disposition extraction builds `disp_flags` by iterating all names and masking; for non-flag dispositions or unknown values this is okay. But it sets `s_info.disposition` only when `disp_obj is not None` (it always sets dict maybe empty).
- `builders.py:1171-1181` chapters read swallows exceptions and logs warning, returns partial list.

**Medium — progress accounting is coarse / misleading**
- `builders.py:501-513` encode multi-input progress only updates after each completed input, not during input.
- `builders.py:996-1013` copy path progress uses packet time / total_s, but for timeline-shift multi-input concat total_s is per current input only while label says joining input N/M and branch at 1008-1013 emits a second progress update after file. Progress can jump backward between files.
- `builders.py:979-983` keyframe-snap progress message uses "Start snapped ..." at 0.0 but only if `on_progress` exists and first input; no structured event.

**Medium — global mutable pause hook**
- `builders.py:84-106` `ENGINE_PAUSE_EVENT` is a module global set by `set_pause_event()`. This is process-global state; in worker-process mode child rebinds it (`main._isolated_child_entry`), but any in-process concurrent engine use (tests/tools/future parallelism) would cross-talk.

**Low — dead/underused imports and minor issues**
- `builders.py:10` imports `contextlib` and uses `contextlib.suppress` (ok). `logging` imported but module also uses `logger` from logs; `logging.getLogger(__name__).warning` used at 595 instead of module `logger` (inconsistent).
- `builders.py:382-385` `processed_pts` tracked only for video packets; audio-only timed jobs progress remains based on 0.5 fallback.

**Done well**
- `_discard_cancelled()` is used for copy jobs and handles directories (`builders.py:72-81`).
- `_pause_hook()` checks cancel while paused (`builders.py:101-106`) preventing pause-deadlock on cancel.
- Copy path handles pre-opened containers and closes only non-preopened inputs in finally (`builders.py:699-707, 1015-1017`).
- `_MuxClamp` is applied in most mux sites; packet decode isolates corrupt packets (`logs._decode_packet`).
- Encoder open kwargs / option validation / pixel-format selection are centralized through capability/options helpers.

### 2.7 `src/services/engine_service/capability.py` (180 lines)

**High — `check_params()` is too weak to be a real gate**
- `capability.py:133-180` only checks FPS upper bound against declared max (`want > max(nums) * 1.01`), sample rate membership in global known rates, and pix_fmt presence in declared formats for the given codec. It does not validate: fps lower bound / supported rational list, width/height/level/profile constraints, bitrate ranges, channel layouts, pixel-format compatibility with container/encoder settings actually selected, or codec+container pair beyond `check_pair()`.
- `capability.py:168-176` sample-rate check compares against union of *all* encoder audio rates known in probe (`for rates in caps.encoder_audio_rates.values(): known_rates.update(rates)`) rather than the selected encoder's rates. This can accept rates unsupported by chosen encoder and reject rates that are fine for a specific encoder but absent from union? (union makes false-accept more likely; false-reject unlikely.)
- `capability.py:171-176` message says "unusual" but function returns an error string (hard refusal). Wording/semantics mismatch.

**Medium — `check_pair()` family/alias logic can produce false positives/negatives**
- `capability.py:81-131` if muxer matches exist but no pair matches, it returns a refusal reason based on `video_codec or audio_codec` only; for combined v+a mismatch it blames only the first.
- `capability.py:113-126` it checks both encoder-family intersection and direct membership; this is heuristic. "Unknown container fail OPEN" (`100-104`) is explicit and reasonable, but means unsupported/new containers bypass pair validation.
- `capability.py:111-131` returns reason but never includes which muxer/allowed codecs were considered, making diagnostics poor.

**Medium — `_encoder_open_kwargs()` probes by opening throwaway context indirectly? No: uses codec property only**
- `capability.py:68-79` uses `av.codec.Codec(codec_name, "w").experimental` and returns strict option. It does not actually "open a throwaway context" as comment claims; it only reads property. If experimental is misreported (comment says enum doesn't carry EXPERIMENTAL bit) this won't catch it. The comment and implementation disagree.

**Low — broad exception swallowing**
- `capability.py:42-48, 58-61, 76-79, 160-163` many `except Exception: return fallback/None`. This keeps UI alive but can hide probe/codec inspection bugs.

**Done well**
- `_friendly_codec` delegates to probe labels (no hardcoded table here).
- `_encoder_pix_fmt()` prefers yuv420p then yuvj420p for JPEG family and falls back to declared formats (`capability.py:29-66`) — evidence-based, not platform-hardcoded.

### 2.8 `src/services/engine_service/logs.py` (118 lines)

**High — duplicate logger assignment and inconsistent logger names**
- `logs.py:18, 21` assigns `logger = logging.getLogger(__name__)` then immediately overwrites with `logging.getLogger("EngineService")`. Dead assignment; also means module uses a non-module logger name, breaking normal logger hierarchy/config.
- `logs.py:110-117` logs with module `logger` after decode errors (good), but `builders.py:595` uses `logging.getLogger(__name__)` directly for cleanup warning — inconsistent.

**Medium — native log capture only keeps last line and only on exception**
- `logs.py:29-52` `_native_log_scope` stores only last non-empty line (`lines[-1][:300]`) and attaches only when an exception escapes. Useful but lossy; no capture on success path, no multi-line context.
- `logs.py:38-49` catches `BaseException` and re-raises (good) but only records if `_native_log` is empty. It also depends on `av.logging.Capture()` behavior; if capture object is unusable after exception, suppression hides that.

**Medium — `_decode_packet()` swallows InvalidDataError broadly**
- `logs.py:89-111` catches only `av.error.InvalidDataError` and continues. This is the intended resilience, but it can silently drop many frames/pixels (quality loss) with only a warning log; caller gets no count/metric.

**Low — constants are minimal and clear**
- `logs.py:24-27` `_INPUT_TIMEOUT = (5.0, 15.0)` and `_INPUT_OPTIONS = {"fflags": "+discardcorrupt"}` are centralized (good). But they are not used by every open path outside this package (builders use `spec.timeout/options` from model defaults).

### 2.9 `src/services/engine_service/options.py` (223 lines)

**High — option validation drops incompatible values silently (sometimes acceptable, sometimes surprising)**
- `options.py:111-153` `_supported_encoder_options()` drops unsupported keys and out-of-range/non-numeric values with info logs, returns kept options. This prevents crashes but can silently change user intent (e.g. requested CRF/profile dropped). There is no surfaced warning back to UI/job result.
- `options.py:125-142` if option inspection fails, it returns all requested options stringified (`return {str(key): _wire_option_value(value) ...}`) without validation. That can reintroduce `avcodec_open2` failures on unknown wheels.

**High — `_pick_video_encoder()` raises on missing fallback but is underused / naming misleading**
- `options.py:38-44` "verified encoder, or raise..." but only checks preferred and then resolves fallback. It does not try probe-ordered candidates beyond those two.
- `options.py:47-65` `_exact_rate()` clamps only via default/range not here; clamps to 1..120 are "downstream as before" per comment, but not in this function. Callers must clamp.

**Medium — TLS probe is global cached bool with no invalidation**
- `options.py:68-87` `_TLS_OK` global cache means first probe result sticks for process lifetime. If probe fails transiently at startup (`except Exception: _TLS_OK=False`) it permanently disables native TLS path.
- `options.py:79-85` imports probe inside function (fine) and logs warning on failure.

**Medium — numeric parsing is permissive**
- `options.py:181-200` `_parse_option_number()` accepts `k/m/g` suffixes but not binary suffixes and not negative forms edge cases beyond float parsing; returns float for ints too. Comparison in `_value_fits` allows equality to bounds (`options.py:214-220`), good.

**Medium — wire coercion may surprise for flags/lists**
- `options.py:90-101` booleans become `1/0`; lists become `+`-joined values with leading `+ -` stripped. That fits FFmpeg flag syntax for some options but not all list-like options.

**Low — `_hardware_decode()` is capability-driven but coarse**
- `options.py:18-35` picks first available from hardcoded preference order (`d3d11va,qsv,cuda,vaapi,dxva2`). The set/order is hardcoded (policy), though selection is based on actual availability. Returns `None` on failure (safe).

**Done well**
- Validates option values against measured schema min/max/type (`options.py:156-221`) — this is concrete evidence-based hardening.
- `_wire_option_value` centralizes av string coercion, addressing the known PyAV type issue.

### 2.10 `src/services/engine_service/resolve.py` (180 lines)

**High — alias resolution may hide requested-vs-actual encoder mismatch**
- `resolve.py:39-47` when requested codec is encodable, it returns canonical encoder name (`av.codec.Codec(requested, "w").name or requested`). That is good for execution but means UI/request provenance is lost. Also `codec.name` may normalize unexpectedly.

**Medium — fallback selection is first match in probe order, not "best for container/params"**
- `resolve.py:49-72` chooses first family candidate in `available_video_encoders()/available_audio_encoders()` order. That ignores requested quality/bitrate/pix_fmt/container compatibility and may pick an encoder that exists but is poor/unsupported for later params.

**Medium — `audio_codec_for_format()` uses only first muxer match**
- `resolve.py:96-127` takes `matches[:1]` and prefers FFmpeg default then display-ordered supported. This matches "muxer that will actually write the file" claim, but if `muxers_for_container()` ordering is wrong or context-dependent (profile/options) it can choose a codec that later fails.
- `resolve.py:129-136` returns any supported codec as last resort (`if supported: return supported[0]`) before raising — this may return a codec that is "supported by muxer" but not actually encodable? It filters with `_codec_supports_mode` earlier, so likely encodable; but order may be odd.

**Medium — friendly error mapping is partial and stringly**
- `resolve.py:148-213` special-cases `EngineCapabilityError`, unknown codec, protocol errors, OSError errno 28/122, timeout/invalid data/HTTP classes. Many common failures become generic `str(exc)`; no mapping for permission denied, disk full on other errno values, missing filter, encoder option errors, muxer incompatibility.
- `resolve.py:207-212` appends native log tail if present (good) but can leak low-level/internal details to UI.

**Low — `_resolve_or_raw()` can defer failure into deep execution**
- `resolve.py:84-94` returns raw requested name when resolution fails "so codec-less files must not fail on a codec they never use". This is pragmatic but means invalid codec strings can survive until later and produce less-localized errors.

**Done well**
- Resolution is capability-probed (`_codec_supports_mode`) rather than hardcoded platform tables.
- Error messages include available options from probe (`resolve.py:64-72`).

### 2.11 `src/services/engine_service/safety.py` (77 lines)

**Medium — `_safe_seek()` silently degrades to full decode**
- `safety.py:62-72` catches all `av.error.FFmpegError` on seek and continues from start with warning. This can turn a precise cut/trim into an expensive full decode and can change performance characteristics dramatically on large inputs. Correctness is "usually" preserved only because callers filter by window, but not all callers may expect no-seek.
- No metric/return value indicates fallback happened.

**Medium — `_MuxClamp` mutates packets in place globally per container instance only**
- `safety.py:10-40` clamps pts/dts per stream index monotonically (+1). This fixes muxer rejects but can distort timestamps (drift/compression of timing) when encoder produces badly spaced timestamps. It does not ensure `pts >= dts` except through independent monotonic clamps (it never compares pts to dts). Callers sometimes repair pts<dts separately (copy timeline path does), but generic clamp does not.
- `safety.py:33-39` when dts is None it leaves it None; when pts is None leaves None. Some muxers need both.

**Low — `_close_container()` swallows close exceptions**
- `safety.py:42-52` logs warning and continues. Appropriate to avoid masking original error, but can hide truncated output finalization failures.

**Low — `_unknown_codec_error_type()` import fallback is defensive**
- `safety.py:55-60` handles PyAV layout variance; fine.

**Done well**
- `_disposition_flag_names()` derives from `av.stream.Disposition.__members__` (no hardcoded flag table) (`safety.py:75-76`).

### 2.12 `src/services/engine_service/sizing.py` (117 lines)

**High — geometry inference is intentionally shallow and can misdeclare output size**
- `sizing.py:38-77` `_chain_declared_size()` only understands literal integer args for `scale/crop/pad` and axis swap for `transpose`. It ignores: `scale=-2:720`, expressions, `crop=iw/2:ih`, `scale='min(iw,1280)':-2`, `rotate`, `transpose=...` degrees as non-axis-swap cases? transpose handling assumes any transpose swaps axes (`72-76`) which is wrong for hflip/vflip-like named filters? Actually only matches name `transpose`; for transpose filter values 0-3 some preserve orientation? FFmpeg transpose: 0=90CCW+vflip,1=90CW,2=90CCW,3=90CW+vflip — all 90-degree rotations swap axes. So swap is right for transpose. But other orientation filters (`hflip`,`vflip`,`rotate`) are ignored.
- Returns `None` for unknown expressions, causing builder to keep input geometry and either reformat (possibly unintended scale) or refuse on mismatch (`builders.py:454-477`). That is safe-but-limiting.

**Medium — crop size computation can produce invalid/odd geometry edge cases**
- `sizing.py:10-36` clamps to min 2 and even-aligns by truncating down (`cw = max(2, (cw // 2) * 2)`). For very small sources (<2) this forces 2, which may exceed source dims? It clamps with `min(cw,width)` before even align then after even align does not re-clamp to width. Could produce width 2 when width is 1 (degenerate source) — rare.
- No validation for negative/zero width/height inputs.

**Medium — stream selection fallback is permissive**
- `sizing.py:80-101` invalid selector index or wrong-type stream falls back to best stream silently. This avoids crashes but can process wrong stream.

**Low — `_graph_from_nodes()` supports string or dict args**
- `sizing.py:104-117` assumes audio when first_frame is `av.AudioFrame`, else video buffer. No support for subtitle/data filter graphs. For unknown frame type it takes video path.

**Done well**
- Even-dimension handling is explicit and commented for yuv420p.

## 3. "Done well" (keep)

- **Capability-first codec resolution is real in core paths.** `resolve.py` uses `_codec_supports_mode()` / probe-ordered candidates instead of hardcoded platform codec tables; `capability.py` derives pixel formats and labels from wheel data.
- **Explicit unknown-op failure.** `job_dispatch.py:286-289` raises on unknown op rather than faking success.
- **Queue worker ownership model is documented and mostly disciplined.** `job_queue.py` centralizes mutation under condition, snapshots before callbacks, notifies outside lock, and uses generation to avoid stale worker loops.
- **Pause/cancel coordination exists end-to-end.** Queue pause event is shared with engine (`main.set_pause_event`), `_pause_hook()` checks cancel while paused (`builders.py:101-106`), and shutdown wakes paused worker (`job_queue.py:221-225`).
- **Corrupt packet isolation.** `_decode_packet()` skips `InvalidDataError` per packet and logs context (`logs.py:89-111`).
- **Encoder option validation/coercion is evidence-based.** `_supported_encoder_options()` validates names against generic+private schema and checks numeric ranges (`options.py:111-153`).
- **Copy-job cleanup uses `_discard_cancelled()` consistently.** (`builders.py:1001-1003`).
- **Tests pin important regressions.** There are tests for codec resolution/friendly errors (`test_engine.py`), queue FIFO/cancel/pause semantics (`test_job_queue.py`), worker-process isolation behavior (`test_job_process.py`), option schema/wiring (`test_encoder_option_panel.py`), and parameter/filter handling (`test_engine_params.py`).

## 4. 1:1 av surface assessment (scope-focused)

**What is genuinely used (good 1:1 direction):**
- `av.open` for input/output containers, including `format/options/timeout/hwaccel` (`builders.py:111-130, 669-678, 1068`).
- Stream selection/addition via `container.streams.best`, `add_stream`, `add_stream_from_template` (`builders.py`, `sizing.py`).
- Filter graphs via `av.filter.Graph`, `add_buffer/add_abuffer/add`, `link_nodes/configure`, `push/pull` (`sizing.py`, builders/graphs usage).
- Packet/frame decode/encode/mux, `rescale_ts`, `BitStreamFilterContext`, `AudioResampler`, `AudioFifo` (`builders.py`).
- Codec inspection via `av.codec.Codec`, `CodecContext.create`, `supported_options` (`capability.py`, `options.py`).
- Container metadata/chapters/attachments/disposition/rotation APIs (`builders.py`).
- Hardware decode probing via `av.codec.hwaccel.hwdevices_available()` (`options.py`).

**Where 1:1 is bypassed / underutilized / blocked:**
- **Job schema is not a 1:1 av surface.** `StreamSpec`/`Job` expose a curated subset (fps/scale/crop/rotation/speed/layout/sample_rate/bit_rate/encoder_options) but not arbitrary per-stream/per-container/per-filtergraph configuration (e.g. stream metadata/disposition edits on encode path, bitstream filters generally, side-data, color metadata, time_base control, per-frame filtergraph expressions beyond nodes, subtitle/data stream handling in encode builder).
- **Encoder options are validated against measured schema but dropped silently.** This protects stability but is not transparent 1:1 control; user cannot see "accepted as-is vs dropped vs remapped".
- **Capability checks are shallow.** `check_pair/check_params` do not model many real av constraints (profiles/levels/B-frames/pix_fmt+encoder+container combos/sample_fmt/layout), so "1:1 but safe" is incomplete.
- **Dispatch is hardcoded to 14 ops.** Not schema-driven; adding an av operation requires Python dispatch edits.
- **No generic graph/filter node schema from av.** `sizing._graph_from_nodes` accepts raw `(name, args)` but there is no discovery/validation of filter options/ports; filter correctness is mostly runtime.
- **Packet-copy path does not expose full stream mapping/remap semantics.** It supports drop indices, positional concat mapping, metadata/chapters/attachments basics; not a general `-map`/`-map_metadata`/`-disposition` equivalent.
- **Global pause/event and process-global engine state** (`ENGINE_PAUSE_EVENT`) are not per-job/per-container handles; limits clean embedding/multi-session use.
- **`probe_media` is bespoke and lossy.** It reads selected fields only; does not expose raw stream/container side data, all disposition bits as raw mask, time bases, color/range/mastering, codec tag/profile enums, packet/index info.

**What blocks a true 1:1 schema-driven generic job engine (in this scope):**
1. No formal schema/registry describing operations, parameter types, defaults, and av capability constraints (dispatch is hand-written closures).
2. Model lacks explicit stream mapping objects (input file + stream selector + output stream role) and generic mux/demux option namespaces.
3. Builders contain op-specific behavior branches (record/copy/concat/timeline/zero-base/snap/window/chapters) instead of composable primitives with declared invariants.
4. Validation is split across model/comments/dispatch/resolve/options/capability with inconsistent strictness and silent fallback behavior.
5. Error reporting is not structured (mostly strings), so UI cannot distinguish "unsupported by wheel" vs "invalid user value" vs "I/O/runtime failure".

## 5. Concrete improvement recommendations (ordered by impact)

1. **Fix dispatch/API contract breaks (Critical).**
   - `job_dispatch.py:152-166`: remove or implement `max_hls_download_mb` end-to-end. Either add param to `ops_network.record()` and plumb into `_check_hls_cap`/open path, or stop passing it. Add a dispatch-signature test that calls every dispatch entry with representative params against stubbed engine methods.
   - `job_dispatch.py:182-196`: wire `keep_attachments` through `engine.remux()` (and `ops_container.remux()` signature) or drop it from dispatch/job model.
   - `engine_service/__init__.py:56-66,250`: import `extract_attachments` in the `ops_container` import block (or remove from `__all__`). Add an `__all__`-resolves test (`getattr(module, name)` for every exported name).

2. **Make job execution lifecycle and cleanup deterministic (Critical/High).**
   - `builders.py:591-596`: replace manual unlink with `_discard_cancelled(job.output_path, directory=...)` (and handle record-mode "keep partial" explicitly).
   - `builders.py:123-135` and failure path: ensure partial outputs are cleaned on non-cancel exceptions too (or write to temp then atomic rename on success) to avoid leaving corrupt artifacts.
   - `job_queue.py:206-247,358-375`: add a terminal-notification guard (e.g. "finished_notified" flag/idempotent callback) to prevent duplicate `on_finished` during shutdown/race.

3. **Harden the generic model with explicit validation (High).**
   - Add `Job.__post_init__` / validators in `job_model.py`: validate `kind`, `selector`, `pts_policy`, `speed>0`, `fps` range, `rotation` multiple-of-90, `window` ordering, `sample_rate/channels/bit_rate` positivity, and mutually-exclusive mode combinations.
   - Replace `chapters: list[dict] | object | None` with a typed sentinel wrapper (e.g. `Literal["skip"]`/enum or dedicated class) to restore type safety.

4. **Fix multi-input/copy timestamp edge cases (High).**
   - `builders.py:855-881`: key zero-base state by `(fi, src_key/position)` not just `src_key` to avoid cross-input collisions.
   - `builders.py:351-373`: support per-input `seek_s` and/or explicit per-input stream selectors for multi-input jobs; at minimum document/enforce "best only" for multi-input.
   - `builders.py:943-964`: consider using `_MuxClamp` (or equivalent monotonic+DTS<=PTS repair) in timeline-shift mode too, or prove invariants for subtitle/data streams.

5. **Make option/capability failures observable and schema-driven (High).**
   - `options._supported_encoder_options()` and `resolve/check_*`: return structured diagnostics (accepted/dropped/reason) alongside the filtered dict; surface dropped critical options in job logs/status.
   - `capability.check_params()`: check against selected encoder's declared rates/formats (not union), and report min/max/rational support where available.
   - `options._tls_available()`: cache only successful positive/negative probe results with retry, or allow reset on failure.

6. **Unify logging and worker-safety contracts (Medium).**
   - `logs.py:18-21`: remove duplicate logger assignment; standardize on module logger (`__name__`) or one project logger name consistently.
   - `job_queue.enqueue()`: document/guard thread affinity, or route observable job field mutations through a UI-safe hook when called off-UI.
   - `job_queue` preflight failure: emit a consistent "started/finished" lifecycle or a dedicated "rejected before start" callback.

7. **Reduce surface-area drift (Medium).**
   - Generate or test parity between `EngineService` staticmethods, `engine_service.__all__`, and module exports.
   - Minimize private `_` re-exports from `__init__.py`; keep a small public API and move test monkeypatch targets to stable module paths.

8. **Move toward schema-driven 1:1 job engine (product-direction).**
   - Introduce a declarative op registry (name -> param schema/defaults -> builder function -> capability probe) used by both dispatch and UI option panels.
   - Model explicit `StreamMap` entries (`input_index`, `stream_type`, `stream_index`, `output_role/options`) instead of positional/implicit selection.
   - Expose raw av metadata/time_base/disposition/codec option schemas in probe results and let UI render from schema (no hand-maintained tables/special cases).
   - Separate "plan/validate" from "execute" so unsupported combinations are refused before opening output files.

## 6. Coverage gaps (tests)

- No test covers the **record dispatch signature mismatch** (`job_dispatch` passes `max_hls_download_mb`, `record()` does not accept it). A simple dispatch-to-real-engine smoke test for `record` would catch this.
- No test asserts `from services.engine_service import extract_attachments` works (would catch `__init__` missing import).
- No test for duplicate `on_finished` on queue shutdown with running job.
- No test for copy-job zero-base across multiple inputs where stream indexes collide.
- No test for cleanup-on-exception leaving partial outputs for encode jobs (only cancel cases are tested).
- No test for `check_params()` encoder-specific sample-rate validation or for silent option-drop reporting.

## 7. Bottom line

The core has the right architectural direction (capability-probed PyAV, two generic builders, queue-owned cancellation/pause, corrupt-packet tolerance), but it is **not yet a clean 1:1 schema-driven av engine**. The main risks are contract drift at module boundaries (`__init__` export mismatch, record dispatch signature mismatch), silent coercion/drops (options/params/selectors), and a few lifecycle/cleanup inconsistencies (encode cancel cleanup, duplicate finish callbacks, preflight lifecycle). Fixing the contract breaks and adding validation/diagnostics would deliver the biggest reliability gain without expanding scope.
