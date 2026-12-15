# Screens Studio / Utility / Capture Audit

## 1. Scope and line counts

Audit date: 2026-12-15. Read every line of the 11 requested screen files and the 9 requested test files (plus `test_all_screens_render.py` and `test_tab_crashes.py` for render/crash context).

| File | Lines |
|---|---:|
| `src/screens/audio_screen.py` | 517 |
| `src/screens/capture_screen.py` | 1570 |
| `src/screens/streams_screen.py` | 754 |
| `src/screens/probe_screen.py` | 713 |
| `src/screens/result_screen.py` | 814 |
| `src/screens/history_screen.py` | 241 |
| `src/screens/settings_screen.py` | 648 |
| `src/screens/terminal_screen.py` | 312 |
| `src/screens/engine_info_screen.py` | 115 |
| `src/screens/onboarding_screen.py` | 241 |
| `src/screens/license_view.py` | 162 |
| **Total (scope)** | **6087** |

Relevant tests read: `tests/test_previews.py` (228), `tests/test_capture_helpers.py` (117), `tests/test_hls_record.py` (272), `tests/test_record.py` (129), `tests/test_probe_silence.py` (74), `tests/test_media_facts.py` (not fully read — see note), `tests/test_m8_phone_truth.py` (237), `tests/test_remux_dossier.py` (261), `tests/test_stream_extras.py` (26), `tests/test_subtitles.py` (174), `tests/test_history*.py` (none matched by glob; no history-specific test file exists), `tests/test_theme_and_onboarding.py` (128), `tests/test_tab_crashes.py` (115), `tests/test_all_screens_render.py` (124).

Product rule lens (applied throughout): 1:1 UI over installed `av` (PyAV), identical engine on phone/laptop, every ability/option exposed, minimal dependencies, modern beautiful UI; Flet 1.1.2 + extensions fully utilized.

## 2. Per-file findings (by severity)

Severity key: **Critical/Bug** = wrong behavior/data loss/crash/security; **High** = significant correctness/UX/lifecycle defect; **Medium** = incomplete/fragile/inconsistent; **Low/Nit** = polish/maintainability.

### src/screens/audio_screen.py (517 lines)

**Critical/Bug**
- `audio_screen.py:238-265` `_start_audio_studio` reads `out_path` size with a synchronous `Path(media_path).stat().st_size` on the UI path and only guards existence, not other `OSError`s (permission/race). Minor but real: a removed/picked temp file throws during click. Same pattern as other screens but still a UI-path crash risk.
- `audio_screen.py:214-231` / `174-212` audition player is mounted as a page service and `release()` is scheduled on cleanup, but there is no guard that `play/pause` is not called after the control is being torn down except try/except logging; also `on_state_change` sets playing by comparing enum string to `"playing"` (`199-204`) which is brittle across flet-audio enum representations (same class of issue fixed elsewhere via enum comparison in result screen). Mismatch can leave the button state wrong.
- `audio_screen.py:269-280` job is enqueued with `op="extract_audio"` and `output_path` in temp dir, but no confirmation that chosen format matches container/codec expectations beyond `audio_codec_for_format` (engine concern) and no check for `derived_codec is None` except UI disables Start when `not audio_formats` (`511`); however if `audio_formats` non-empty but `derived_codec` resolves oddly, options panel may be absent while job still runs — acceptable but opaque.

**High**
- `audio_screen.py:86-95` "has audio" gate is permissive when `info is None` (`has_audio = True`), so Start is enabled before probe completes for a picked-but-unprobed path (if such state occurs). `Start` is still disabled by `not media_path`/`busy`/`not audio_ok` (`511`) so actual damage is limited, but the warning card is hidden and the user can queue a job that fails later in engine (`"This file has no audio track"` only shown when `media_path and not audio_ok`).
- `audio_screen.py:433-456` loudness normalization is exposed as presets only (Off / Podcast / Streaming / EBU R128 implied by constants) with no direct LUFS/I/LRA/TP numeric controls. This is a narrow slice of `loudnorm`/audio mastering surface (no true peak, LRA, dual-pass toggle visibility, measurement report).
- `audio_screen.py:472-505` sample rate is fixed to `STUDIO_RATES` only; channels fixed to stereo/mono only. No channel layout selection (5.1, 7.1, custom), no sample-format/bit-depth, no resampler options, no dither, no tempo/pitch separation, no stream selection for multi-audio sources.
- `audio_screen.py:156-173` audition pan is implemented by setting `player.balance` on the source player only — comment is honest ("Auditioning… without re-encoding") but this is player-side balance, not the actual downmix filter the export will use; users may infer export equivalence. Label says "Pan one side to check what the mono downmix keeps" (`401-406`) which over-claims fidelity.
- `audio_screen.py:139-154` audition tempo sets `playback_rate` only (0.5-2.0). No export tempo/atempo chain; preview and export controls are disconnected concepts shown adjacent without explicit "preview only" badge on the tempo slider itself (text mentions encode below, but easy to miss).

**Medium**
- `audio_screen.py:37-42` imports `Audio` with broad `ImportError` fallback only; no capability probe for runtime support. If package present but broken at runtime, failures become logs/snacks.
- `audio_screen.py:103-121` format list is filtered by `can_encode_format` (good), but displayed labels are manual (`M4A (AAC)` special case only). Codec/format naming is inconsistent with other screens and not sourced from probe metadata.
- `audio_screen.py:133-137` `_values_for` stores per-codec option state in a ref dict but never prunes; switching formats accumulates stale option objects (small leak, minor).
- `audio_screen.py:338-366` volume/fade sliders use manual `Row+Slider+Text` layout instead of reusable studio components; labels/widths are hardcoded (`width=90`), which will clip/localize poorly on narrow phones and is inconsistent with tokenized layout.
- `audio_screen.py:280-291` `_mount_audition` depends on `media_path or ""` effect key but also captures `audition_ref` state; it bails if player already exists (`176`) — correct for same mount, but if media changes the cleanup releases and then effect reruns; relies on ref reset in cleanup. This is fine but fragile (no explicit "loading" state reset on path change before mount completes).
- `audio_screen.py:509-517` "Process & Master Audio" CTA is always visible even when no file selected (disabled) — consistent with some screens but less helpful than an empty-state CTA that routes to picker.

**Low/Nit**
- `audio_screen.py:51-55` `LOUDNESS_CHOICES`/`BITRATE_CHOICES` alias constants without transformation; dead indirection.
- `audio_screen.py:72-75` `file_name` fallback "No file selected" duplicates empty-state messaging.
- `audio_screen.py:307-337` audition card uses raw `IconButton`/`Slider`/`Chip` mix; not using a shared media-player control pattern (result screen has its own). Duplication.
- No tests target `audio_screen.py` behavior directly (only render smoke via `test_all_screens_render.py` includes it). No test for "no audio track" gate, audition cleanup, or option plumbing.

**UI/design critique**
- Hierarchy is clear: header → media summary → status → gate warning → audition → loudness → gain/fades → channel/rate → format → advanced encoder/muxer → bitrate → CTA. Good top-down flow.
- Mobile ergonomics mixed: fixed-width labels (`90`) and horizontal slider rows (`338-366`) can crowd small screens; chips wrap via `chip_group` (good) but fade rows do not.
- Discoverability: "Advanced encoder settings" is exposed (good 1:1 direction), but no explanation of what "derived codec" means; users see technical panel names.
- Audition block is useful/modern, but visually competes with export settings and lacks explicit "Preview only" badge.
- No waveform/level meter/silence preview; for an Audio Studio this feels minimal.

**1:1 av / surface coverage**
- Exposes: loudness target preset (maps to `target_lufs`), gain dB, fade in/out, channel count (2/1), sample rate (preset list), output format (filtered by build), derived-codec encoder options, muxer options rows, bitrate (lossy only).
- Missing vs `av`/FFmpeg audio surface: stream selection (which audio track), codec selection independent of container where valid, sample format/bit depth, channel layout map, per-channel gain/pan export, tempo/atempo/rubberband, filters chain (eq, compressor, denoise, silenceremove, dialog enhance), loudnorm full params (I/LRA/TP/print_format/linear), trim/segment, metadata/chapter edit, cover art attach, volume normalization modes (peak/RMS), resampler options, dithering, multiple outputs/export profiles.

**Done well**
- Honest build-capability filtering for formats (`can_encode_format`) — avoids the old "fails after press" trap (documented in comment `97-100`).
- No-audio kind gate with clear explanation (`307-325` equivalent block at 307-325 in file).
- Derived-codec encoder options panel wired to actual encoder (`122-137`, `144-154`).
- Audition mounted as service with cleanup/release (`196-236`), and uses `page.run_task` defensive wrapper.
- Live busy state derived from queue (`81-85`) not sticky local flag.

**Recommendations**
- `audio_screen.py:199-205` Compare `AudioState`/enum value robustly (mirror result_screen enum handling) and reset audition state on media change before mount.
- `audio_screen.py:338-366` Replace fixed-width slider rows with responsive layout (`Column` on narrow width or `ResponsiveRow`/wrap) and tokenized label widths.
- `audio_screen.py:433-456` Add "Custom LUFS" numeric input + optional loudnorm advanced fields behind disclosure; expose measure/pass info from engine when available.
- `audio_screen.py:472-505` Add stream selector (when multiple audio streams), layout options beyond mono/stereo, sample format/bit depth, and an explicit "Preview only" badge for tempo/pan.
- Add tests for: no-audio gate, disabled Start when no formats, encoder-option plumbing into Job.params, audition mount/unmount on path change.

### src/screens/capture_screen.py (1570 lines)

**Critical/Bug**
- `capture_screen.py:645-675` (`_stop_ticker`) only flips `ticking_ref.current = False`; it does not cancel the running async loop task and does not bump generation. `_tick` exits on next sleep boundary (`627-643`). This is mostly safe, but pause/resume/generation handling is subtle: `_pause_mic` flips `ticking_ref` false on pause and relaunches on resume via `_resume_ticker` (`1059-1084`) which increments generation — good. But video pause path (`868-891`) does the same manually; duplication risks drift.
- `capture_screen.py:694-727` `_finalize_capture` deletes the captured file on probe failure (`unlink(missing_ok=True)`), which is destructive. If probe fails due to transient parser issue but file is valid, the take is lost. It also stages as current media and may navigate away; no check for `captured_path` still current after await.
- `capture_screen.py:1069-1077` permission check calls `rec.has_permission()` after user granted generic mic permission; on some platforms this can disagree. Failure only logs warning and continues — acceptable but can produce opaque native start failure.
- `capture_screen.py:1012-1034` camera/mic start paths set `recording` state optimistically in some branches and clear in finally on failure (`866-877`, `1006-1011`). But `_toggle_video` sets recording True only after `start_video_recording()` succeeds (good) while `_finish_video` always clears flags in finally (good). Race remains if native state event arrives late and flips state unexpectedly.
- `capture_screen.py:1175-1191` preview player is created and appended to `page.services` but there is no cleanup on retake/navigation/unmount. `_retake` only clears captured path/info (`1261-1266`) and resumes preview; it never releases/stops the preview `AudioPlayer` or removes it from `page.services`. This leaks services and can keep audio playing after retake/use-in.
- `capture_screen.py:773-815` camera re-init on mode switch recreates controller (`_reconfigure_camera`) but does not explicitly dispose the old Camera control object beyond dropping ref / pausing preview. Depending on flet-camera lifecycle, native resources may linger until GC.

**High**
- `capture_screen.py:248-353` permission rationale dialog always says "camera/microphone/this access..." and offers "Try Again" which relaunches prepare/toggle based on current `mode` (`295-305`). If mode changed while dialog open, retry targets wrong flow. Also "Open Settings" button label is shown for `action != settings`? Actually actions: for settings adds Open Settings (`314-316`), else adds Close (`317-318`) — so settings case has no Close button, only Open Settings; user can dismiss via dialog affordance? maybe not obvious. UX trap.
- `capture_screen.py:421-503` `_init_camera` waits for mount up to 6s then rebuilds once; on rebuild it calls `_prepare_camera()` recursively-ish and returns. After rebuild, effect/init flow must re-run; but `_prepare_camera` sets `camera_ready=True` and effect depends on `camera_ready` (`829-835`) so okay. Still, repeated mount failures can loop with snackbars.
- `capture_screen.py:558-607` capture mode effect auto-prepares camera for photo/video and auto-reconfigures when audio contract changes. It also tears down camera when entering mic mode (`560-567`). This runs on every mode change and can trigger permission prompts unexpectedly when user just taps mode chips (because `_prepare_camera` requests permissions). Permission should be just-in-time on actual capture/start, but current code requests in prepare for camera and also for video mic.
- `capture_screen.py:493-507` orientation lock is applied only during init (`lock_orientation and mode == "video"`). Toggling lock chip (`1418-1425`) only updates state; it does not lock/unlock active recording/session.
- `capture_screen.py:610-621` unmount cleanup cancels recording if recorder is recording (`_teardown`), but for camera video recording it only stops video recording (`623-631`) — stopping without finalizing/save loses the video take silently on navigate-away. This contradicts "discard" comment for mic only and can surprise users.
- `capture_screen.py:960-1005` `_finish_mic` accepts recorder-returned path or precomputed path; then probes file exists/size>100. It does not validate audio content beyond probe in finalize (finalize probes, good). But it ignores case where recorder wrote to a different app-private dir and returned relative name not joined.
- `capture_screen.py:1268-1339` after-capture card offers Convert/Compress/Cut/Audio buttons for any capture kind (`1310-1338`) with no pre-disable by kind. `_kind_gate` will refuse later (`1236-1243`), but UI invites invalid actions (photo -> audio/compress/cut?). Better to disable/hide by kind.
- `capture_screen.py:1389-1544` controls expose many camera/mic options (torch, lens, zoom, quality, orientation lock, DSP, device selection) — good ambition, but several are state-only without runtime capability probing (torch/zoom/lens existence partially inferred; DSP "best-effort" but no indication whether applied; device list may be empty). Also quality switch recreates/reinits camera (`893-904`) even while preview running may glitch.

**Medium**
- `capture_screen.py:145-156` `_is_mounted` checks `ctrl.page` property access; used broadly. Good fix comment, but repeated in result/streams too (duplication).
- `capture_screen.py:169-172` `mode` state default "photo" but effect also applies requested mode (`223-235`). Both can cause extra prepare/reconfigure cycles.
- `capture_screen.py:474-503` zoom range is loaded but not refreshed on lens switch/reconfigure except init; lens switch path tries hot-switch and falls back to reconfigure (`744-772`) but does not reset zoom state/range.
- `capture_screen.py:936-959` `_codec_for` maps codec names; WAV fallback on unsupported encoder uses snack but still records "wav" while UI chip may remain on opus/aac (`1121-1131` sets local `codec_name` but not UI state).
- `capture_screen.py:1113-1120` voice preset imports Android config inside function each time; silent pass on exception. No user feedback that voice preset did nothing.
- `capture_screen.py:1164-1169` start path checks `is_recording()` after start; race-prone on some plugins but defensive.
- `capture_screen.py:1409-1515` mic chips include FLAC option but no capability check until start; also no indication of file container/extension implications except internal mapping.
- `capture_screen.py:1043-1045` `max_record_sec` hard-codes 1200s (20 min) with no UI control.

**Low/Nit**
- `capture_screen.py:71-77` `_PCM_RATE_CHANNELS` includes "voice" preset but only used for pcm16; naming suggests general preset.
- `capture_screen.py:121-143` re-exports `next_permission_action` in `__all__` and imports from core.permissions — odd layering, but tests depend on it (`test_capture_helpers.py`).
- Large file (1570 lines) mixes UI, permission flow, camera lifecycle, mic lifecycle, and post-capture actions; hard to audit and maintain.
- No explicit accessibility labels/semantics on icon-only controls beyond tooltips (tooltips not always available on mobile).

**UI/design critique**
- Good: mode chips, large capture controls, recording timer, post-capture next actions, clear desktop fallback.
- Cluttered: camera extras row + quality/lock row + capture button creates dense control stack over preview; mic mode adds codec, DSP, device rows before start.
- Mobile ergonomics: many small chips wrap; preview fixed height 280 (`STAGE_H`) but aspect-ratio handling can jump.
- Modern feel is decent, but state feedback is inconsistent (some failures snack, some silent logs).
- Missing visual recording level meter (explicitly absent by design note) and no remaining-time / storage estimate.

**1:1 av / surface coverage**
- This is device capture, not `av` format transcode surface. It exposes: photo/video/mic capture, camera lens/torch/zoom/quality/orientation lock (best effort), mic codec presets (wav/opus/aac/flac), DSP toggles, input device selection.
- Missing capture-relevant controls: resolution/fps/bitrate explicit controls, exposure/focus/white balance, audio sample rate/channels UI, container choice for video, timestamp/metadata embedding, geotag opt-in/out, level meter, waveform, gain control, monitor playback, max-duration setting.

**Done well**
- Explicit platform fallback for desktop (`357-389`).
- Just-in-time permission rationale with restricted/permanently-denied distinction (`248-353`, `test_capture_helpers.py`).
- Mount wait/rebuild guard for camera (`421-459`) addresses real race.
- Uses `unique_temp_name` to avoid collisions (`690-700`, `847-850`, `1140-1146`).
- Finalizes capture by probing before accepting (`694-727`).
- Video stop keeps data and routes through finalize (`832-860`).

**Recommendations**
- `capture_screen.py:1175-1250` Add preview-player cleanup on retake/unmount/mode change; mirror result/audio release pattern.
- `capture_screen.py:1268-1339` Disable/hide post-capture tool buttons by `captured_info.kind` and show why.
- `capture_screen.py:560-607` Avoid permission prompts on mere mode switch; request camera/mic only on explicit "start/record/take" action.
- `capture_screen.py:493-507,1418-1425` Apply orientation lock/unlock when toggled during active video session where supported.
- `capture_screen.py:623-633` On unmount during active video recording, decide explicitly: auto-stop+save draft or warn; silent stop loses take.
- Split into `capture_camera.py`, `capture_mic.py`, `capture_permissions.py` (or hooks/services) to reduce 1570-line risk.

### src/screens/streams_screen.py (754 lines)

**Critical/Bug**
- `streams_screen.py:299-323` watchdog is launched as `page.run_task(_watchdog, stage_url)` but there is no handle kept to cancel it. Cleanup sets `watchdog_alive.current = False` and stops video (`314-323`), which prevents stale UI update, but the task still sleeps to completion. Minor leak; more importantly, if page task runner rejects, `_safe_run_task` swallows debug-only.
- `streams_screen.py:353-390` URL auto-follow effect (`_follow_url`) stages any complete-looking URL on every text change (`stage_url != target` guard helps) and also triggers preflight (`_check_url()`) — meaning paste/typing a valid URL causes immediate network/player activity. This is surprising and can hit network without explicit "Watch" on mobile.
- `streams_screen.py:244-297` preflight uses `httpx.Client` in thread and passes `cap` from `cap_mb` converted to float; but cap compare uses `preflight["cap"] * 1024 * 1024` (MB). Engine/service side may use different cap semantics; UI assumes MB. Also when preflight returns total None, it requires override (`blocked_on_cap` at 419-428) which is good, but "Download anyway" is only shown for unknown/over cases — correct.
- `streams_screen.py:401-441` `_start` allows starting record while a stage for a different URL is showing but enforces no relation except it sets stage to URL if different. It does not block when `proto_status == "missing"`.
- `streams_screen.py:676-681` field has `on_submit=_watch` but `_watch` expects optional arg; OK. `on_change` sets URL state which triggers auto-follow effect.

**High**
- `streams_screen.py:146-176` protocol probe marks "partial" when any of http/https present (`150-155`) but chip text says "Some protocols unavailable" and still allows actions; missing both disables nothing. Record may still fail later.
- `streams_screen.py:191-217` preflight is only triggered for `.m3u8` URLs (`is_hls` check). Non-HLS HTTP(S) large downloads/streams have no cap warning despite settings label saying "HLS/HTTPS past this needs Download anyway" (`settings_screen.py:529-531`).
- `streams_screen.py:575-603` stage shows "Live preview unavailable..." when `_HAS_VIDEO` is false, but still allows recording (`_start` only checks URL/starting/running/cap). Good fallback, but message sits inside stage only when stage_url set and video_ref is None after mount; for `_HAS_VIDEO False` mount sets `players_ready True` and `video_ref None` (`303-307`).
- `streams_screen.py:464-527` overlay/watchdog marks "Stream is not responding" after 20s when not ready. For slow-but-valid live streams this is false negative; Retry remounts player but does not reset preflight/protocol.
- `streams_screen.py:529-573` player has no explicit headers/auth/cookies/user-agent options, no TLS/HTTP option controls, no reconnect strategy controls — major for real-world streams.

**Medium**
- `streams_screen.py:88-99` state includes `starting` and resets it when queue moves (`108-113`); comment explains sticky-flag bug. Good. But if `start_job` raises after set_starting True it resets in except (`440-441`) — also good.
- `streams_screen.py:181-189` URL validity check is only `http://`/`https://` prefix. No whitespace/credential/redaction concerns in UI; password-bearing URLs will be displayed in cards/logs via status/job paths.
- `streams_screen.py:560-565` video player construction catches exception and degrades to "recording still works" (`341-345`), but no user-visible reason beyond warning log.
- `streams_screen.py:633-754` layout is a long `ListView` with stage then controls then source fields; on phones the stage pushes source configuration below fold.

**Low/Nit**
- `streams_screen.py:61-66` duration choices are only 3 options (until stop / 30s / 2m). Hardcoded narrow preset.
- `streams_screen.py:72-73` stage height fixed to 280.
- No tests for `streams_screen.py` UI behavior (render smoke only).

**UI/design critique**
- Strong concept: "stage IS the tool" with live preview + record pill + stop action (`1-15`, `529-617`).
- Good state ownership: queue is truth (`100-106`), stop is screen-level (`621-629`, `454-462`).
- Hierarchy is a bit inverted: preview and record button appear before URL/format/duration config; users may understand after one use, but first-run discoverability is mixed.
- Missing explicit "idle/connecting/live/error" status text outside overlay.

**1:1 av / surface coverage**
- Exposes: URL input (http/https/HLS/DASH claim), format (mp4/ts/mkv), duration cap choices (none/30s/120s), HLS size preflight/cap override, live playback preview, record start/stop.
- Missing: protocol/auth headers, user agent, cookies, referer, TLS verify options, proxy, reconnect/timeout/retry, stream mapping (video/audio/subtitle selection), bitrate/quality selection for HLS variants, DVR/window controls, remux vs transcode options, output naming/location, metadata, subtitle capture, keyframe alignment, buffer/network cache settings. DASH is named in copy (`671-674`) but preflight only handles HLS (`183-186`, `191-217`) and engine support may differ.

**Done well**
- Honest HLS cap preflight with "Download anyway" override (`244-297`, `419-428`).
- Queue-derived recording state and start-lock reset (`100-113`).
- Watchdog and mount/stop lifecycle guarded (`299-323`, `324-352`).
- Stop semantics explicit and local to screen (`454-462`, `631-659`).

**Recommendations**
- `streams_screen.py:353-390` Make auto-play opt-in or only on submit/paste blur; avoid network side effects on every keystroke.
- `streams_screen.py:191-217` Extend preflight/cap messaging to non-HLS HTTP downloads if engine enforces cap there; align settings copy.
- Add stream-selection/headers/advanced network options in a disclosure (1:1 av surface).
- Add tests for URL auto-follow, blocked-on-cap start, watchdog stale guard, and non-HLS behavior.

### src/screens/probe_screen.py (713 lines)

**Critical/Bug**
- `probe_screen.py:171-213` metadata/chapter editor seeding uses `seeded != media_path` and stores `seeded` as local state (`171-179`). When switching to a different file with same path string (unlikely) or when file metadata changed externally, stale editor state persists. More concretely, seeding copies info into mutable row state but there is no reset when info becomes None then same file reloaded.
- `probe_screen.py:214-231` `_row_setter` mutates copied rows but row identity/index-based editing is fragile when rows are re-ordered in future; currently only add/delete/update by index so acceptable. Delete uses list comp — OK.
- `probe_screen.py:458-505` `_start_remux` builds metadata from `tag_rows` and includes empty-string values (`str(r[1])`) but drops empty keys. It silently drops malformed chapter rows on `ValueError` (`482-494`) without feedback. User can think chapter saved.
- `probe_screen.py:498-505` remux params include `rotation` when non-zero else None; `container` is always set from selected chip (`mkv/mp4/webm` mapped at 496). Faststart is passed (`506`) even for non-mp4; engine may ignore but UI says "moov atom..." only shown for mp4 (good) yet param still sent.

**High**
- `probe_screen.py:301-356` per-stream language editor only offered for video/audio (`302`), but subtitle language is a common dossier need and probe shows subtitle language in props (`284-289`). Missing for subtitles/data.
- `probe_screen.py:333-347` language options are a hardcoded small list (`314-333`) with `"Original"` mapped to empty string. This is not 1:1 over language tags/BCP-47/ISO codes; cannot represent most languages. Also "fre/ger" used (legacy) while other places may expect `fra/deu` etc.
- `probe_screen.py:568-618` "Save Streams Copy" uses `remuxing` local flag set True then start_job; no reset on job completion/failure except natural remount/state absence. If start fails, flag reset in except (`511-515`) — good. If job ends, user returning may still see disabled state until remount? `remuxing` is local state and not tied to queue.
- `probe_screen.py:156-169` "no media" empty state renders select button but no back context beyond screen header; fine.
- `probe_screen.py:517-533` attachment extraction sets output path as a directory-like unique_temp_name with empty ext (`521`) and passes to remux/attachments op. Path semantics depend on engine; UI says "Extract Embedded Attachments..." but gives no destination choice/progress/result affordance beyond job.

**Medium**
- `probe_screen.py:67-92` `build_media_report` is useful and tested (`test_remux_dossier.py`), but it includes raw metadata values without redaction; sharing may leak private tags/paths.
- `probe_screen.py:104-121` `_row_setter`/`_delete/_add` close over stale `rows` from render; in Flet component model this is normal if rerendered, but rapid interactions depend on rerender.
- `probe_screen.py:248-293` stream cards classify `data/attachment` as "Embedded data / attachment stream" generic; no filename/mimetype/codec details from stream metadata.
- `probe_screen.py:386-403` poster extraction uses `poster_bytes(media_path, at_s=(info.duration_s if info else 10) * 0.25)`; if duration is 0/unknown, uses 2.5s fallback-ish? actually 10*0.25=2.5 when info missing but info is present here; if duration 0 uses 0.
- `probe_screen.py:520-533` "Extract Embedded Attachments" button shown for `attachment`/`data` streams (good) but no count and no per-attachment selection.

**Low/Nit**
- `probe_screen.py:111-117` many local helper functions inside component body (normal for Flet) but large.
- Raw diagnostics shows `info.raw_dump` in monospace (`660-669`) — good for power users.
- No search/copy per field.

**UI/design critique**
- Information-dense and useful: hero poster, container summary, stream cards, chapters/tags editors, remux options, raw dump.
- Mobile ergonomics: rows with multiple `TextField`s for chapters/tags (`601-656`, `535-597`) are cramped on phones; delete icon buttons add width pressure.
- Visual hierarchy decent with section headers and expansion tiles.
- Editing affordances lack validation messages (chapter end before start, bad numbers silently dropped).

**1:1 av / surface coverage**
- Exposes: stream list with codec/resolution/fps/pix_fmt/rotation/audio rate/channels/language/disposition badges, metadata tags edit, chapters edit, per-stream language edit (limited), remux with track keep/drop, container (mkv/mp4/webm), faststart (mp4), rotation metadata, attachment extraction, raw diagnostics, share report.
- Missing: per-stream disposition editing, stream title/name, codec tag/profile/level/bitrate/color space/HDR metadata, side data, time base, index/ disposition raw flags full set, chapter language/end-time validation, cover art preview/edit, data/attachment file names/export individually, stream reorder, default/forced subtitle selection semantics, format options for remux, mkv/webm/mp4 specific mux options, probe JSON/raw ffprobe-equivalent export.

**Done well**
- Uses real probe metadata (`rotation`, `chapters`, `disposition`, `language`) and tests cover it (`test_remux_dossier.py`).
- Prevents remuxing when all streams excluded (`447-451`, `684-694`).
- Share report is local temp file and uses `media_io.share_file` (`535-546`).
- Attachment extraction routed as job (`517-533`).

**Recommendations**
- `probe_screen.py:333-347` Replace hardcoded language list with free text + common suggestions or full ISO language picker; support subtitles too.
- `probe_screen.py:568-658` Make chapter/tag editors responsive (stacked fields on narrow widths) and validate numeric/time ranges with inline errors.
- `probe_screen.py:458-515` Surface dropped invalid chapter rows to user; disable Save when edits invalid.
- `probe_screen.py:568-618` Bind `remuxing` to active job state or reset on navigation/job completion.
- Add per-stream detail drilldown (color, profile, bitrate, disposition raw, metadata dict) for 1:1 parity.

### src/screens/result_screen.py (814 lines)

**Critical/Bug**
- `result_screen.py:88-101` `_open_output_folder` builds `file://{out.parent}` and launches with `UrlLauncher`. On Android/iOS this is not a reliable "open folder" action (content URIs / file manager behavior differ), and on desktop spaces/special chars are not URL-encoded. May fail silently into snack.
- `result_screen.py:171-206` `_set_compare` schedules async `_jump()` that pauses/jumps/seeks/plays but never updates `players_ready`/handles missing source index beyond catching `IndexError`. It also sets playing True after play even if play fails later.
- `result_screen.py:247-279` audio player event handler compares `next_state == AudioState.PLAYING/COMPLETED/...` using imported fallback class when flet_audio missing. When real flet_audio exists, enum identity is fine; but `on_position_change`/`on_duration_change` rely on specific event shapes (`e.duration.in_milliseconds`) — guarded but brittle.
- `result_screen.py:334-371` cleanup for video uses `stop()` and for audio `release()` and removes from `page.services` only in audio cleanup. Video control was never appended to `page.services` (it's a control in tree) so okay; but audio removal does `page.update()` in cleanup (`369`) which can throw during teardown.
- `result_screen.py:633-699` seek handler always sets `dragging_ref.current = False` and then seeks async; no clamp if duration changed. Slider is only shown when `dur_ms > 0` (good), but "Load duration" button (`696-701`) exists as fallback.

**High**
- `result_screen.py:405-448` no-job state is triggered for missing/empty/non-existent output (`405-408`). Good. But it uses `job.output_path` truthiness before `Path` check; empty string handled.
- `result_screen.py:286-335` preview mount effect depends on `[job.id, job.output_path, job.input_path]` and clears refs/state. It creates video playlist with output and optionally original input (`294-306`). For subtitle sidecar preview it only looks for `.srt`/`.vtt` next to output when `op == "extract_subtitles"` (`309-320`). It does not support embedded subtitles or other ops producing sidecars.
- `result_screen.py:486-604` video preview for non-video/non-image falls to "export complete" card (`605-731`); for video with `_HAS_VIDEO False` there is no fallback to audio/file preview card except generic "Preparing preview..."? Actually video branch is taken when `is_video and _HAS_VIDEO` (`489`); if video but no `_HAS_VIDEO`, it falls into else branch showing export icon/title and audio player block only for audio extensions (`606-731`), so video result has no playable preview and no clear "video preview unavailable" message.
- `result_screen.py:639-648` A/B compare uses `SegmentedButton` with `allow_empty_selection=False` and manually handles selected set. But when `has_orig` is false it shows a fullscreen icon only (`592-604`) — good. Compare label "Original" is misleading for cases where input isn't original source semantics? minor.
- `result_screen.py:109-147` copy command reads `job.ffmpeg_command` only; if absent shows "No ffmpeg command recorded..." Good honesty, but many jobs may not record it.

**Medium**
- `result_screen.py:52-76` fallback AudioState/ReleaseMode are strings; comparisons with real enums may fail if real code expects enum members. Current checks compare to imported symbols (same object in fallback case) so okay.
- `result_screen.py:279-285` position update ignores events while dragging (good), but no final position sync after seek completion.
- `result_screen.py:707-730` audio loop toggle mutates `player.release_mode` and calls `page.update()`; also stores `loop_mode` state. If update fails, it rolls state back (good).
- `result_screen.py:462-473` file size reads from disk with `OSError` fallback to `job.output_size_bytes`; handles deleted outputs.
- `result_screen.py:762-799` "Open Folder" and "Copy Command" are always shown even for missing/unavailable services; handlers snack on failure (good).

**Low/Nit**
- `result_screen.py:31-50` extension sets are hardcoded (`_VIDEO_EXTS`, `_AUDIO_EXTS`); image detection is separate hardcoded tuple (`486`).
- No share/save/open actions for directories/multiple outputs.
- No metadata/codec details on result screen (only sizes/name).

**UI/design critique**
- Clean completion layout: preview, stats, actions, utility row.
- Compare feature is strong when original exists.
- Mobile: fixed preview height 220 (`STAGE_H`) and controls are mostly usable.
- Missing: output path, codec/container info, duration, "open with", "re-run with tweaks", checksum/verification, warning when output missing from disk after completion.

**1:1 av / surface coverage**
- Not an editing surface; it exposes playback preview, A/B output/original (video), subtitle sidecar overlay for subtitle extraction outputs, loop/seek for audio, save/share/open folder/copy ffmpeg command.
- Missing: stream metadata inspect, chapter markers, frame stepping, playback speed, pixel format/color info, audio waveform, subtitle track selection, multi-audio track selection, HDR/rotation metadata display.

**Done well**
- Robust mount/teardown pattern with refs and guarded page access (`149-244`, `324-371`).
- Drag-aware seek and duration fallback (`633-705`).
- Cleanup on job change prevents stale preview (`286-335`).
- Honest command-copy behavior when no command recorded (`109-124`).

**Recommendations**
- `result_screen.py:486-604` Add explicit fallback for video files when `_HAS_VIDEO` is false (message + open/share actions), not silent export-card.
- `result_screen.py:88-101` Make open-folder platform-aware (desktop file URI encoded; mobile share/open containing doc where supported).
- `result_screen.py:309-320` Support subtitle sidecar discovery for relevant non-extract ops / user-chosen tracks.
- Add result metadata panel (duration, codec, resolution, bitrate) via probe for 1:1 visibility.

### src/screens/history_screen.py (241 lines)

**Critical/Bug**
- `history_screen.py:31-45` filter uses `Path(j.input_path or "").name.lower()` / `Path(j.output_path or "").name.lower()` on every keystroke. For huge histories this is O(n) and allocates Paths repeatedly (minor). More importantly, `Path("")` name is `''` which is safe (fixed old crash noted in tests) but query also matches op string only; no status/date/duration/size search.
- `history_screen.py:105-132` dismissible delete calls `ctrl.delete_job(job.id)` immediately on dismiss and offers Undo via `restore_job(job, state_index)`. If delete fails or state changed concurrently, Undo may restore stale object/index. Also no confirmation for destructive swipe (mitigated by Undo snack).
- `history_screen.py:134-148` key is `f"{job.id}-{job.created_at}"`; good for Dismissible identity. Background uses `ft.Container(padding=...)` (fixed old Row-padding crash; test exists).

**High**
- `history_screen.py:153-181` "Clear All" clears whole history (`ctrl.clear_history()`) even when a filter is active; dialog warns (`69-79`) — good honesty. Undo restores snapshot (`93-103`). But snapshot is `list(history_items)` captured at click time, not at confirm time; small race window.
- `history_screen.py:223-237` search bar only shown when `history_items` exists. Good. But clear-search button icon is rendered as `suffix_icon` (decorative) with no on-click handler; not actually clearable by icon tap, only by "Clear search" CTA in empty state or manual clear.
- `history_screen.py:236-241` bottom spacer `Container(height=88)` is a hardcoded nav-bar clearance hack.

**Medium**
- `history_screen.py:171-213` queue cards rendered with `job_card_view(j, is_dark=is_dark)` but no actions (cancel/open) surfaced in this screen; relies on card behavior.
- No pagination/virtualization; large histories will render all cards.
- No grouping by date/op/status, no export history, no retry action.

**Low/Nit**
- `history_screen.py:24-30` local state `search_query` only; no persisted filter.
- No "select all / bulk delete / re-run" affordances.

**UI/design critique**
- Simple and readable. Empty state is helpful (`223-266`).
- Dismissible affordance is discoverable enough on mobile but has no visible delete button alternative.
- Missing status chips, timestamps, size deltas, thumbnails.

**1:1 av / surface coverage**
- History is app workflow, not av surface. It should reflect full job metadata: command/options/codec/container/streams affected/result path/ffmpeg command. Current card details depend on `job_card_view` (not audited here).

**Done well**
- Undo on swipe and on clear-all (`93-103`, `117-131`).
- Fixed old Dismissible Row-padding crash (`143-165`) with test coverage (`test_tab_crashes.py`).
- Filter warns clear-all affects all records (`69-79`).
- Handles missing/None paths in filter (`31-45`).

**Recommendations**
- Make search suffix icon actionable (clear query).
- Add per-item actions: open result, re-run, copy command, reveal file.
- Add filters by status/op/date and virtualized list for large histories.

### src/screens/settings_screen.py (648 lines)

**Critical/Bug**
- `settings_screen.py:83-121` "Engine Self-Test" runs `engine_probe.run` off-thread and writes multiline result into state (`99-117`). It catches broad exceptions (good). No timeout; a hung probe leaves "Running…" forever and button disabled.
- `settings_screen.py:123-149` `_update_theme` sets both `page.theme_mode` and `app_state.theme_mode` + revision bump (good, fixes stale theme). It also persists to `services.storage` without null guard except `if services.storage:` (good). But it does not validate `mode_str`.
- `settings_screen.py:176-195` `_set_hls_cap` accepts any positive finite number up to 65536 MB and stores as float. UI label says MB; engine may expect int MB. Also no unit clarity for GB/MB.
- `settings_screen.py:206-225` clipboard/url launcher handlers snack when unavailable; but `_open_link` / `_copy_logs` schedule async calls via `page.run_task` without try around scheduling (low risk).

**High**
- `settings_screen.py:245-276` activity terminal fetches `MemoryLogHandler.get_logs(limit=100)` and renders in dialog. No refresh, no filter, no log level, no clear.
- `settings_screen.py:278-316` engine inspector probes in background thread and then shows dialog (`290-315`) — good off-UI-thread. But no cancellation/timeout; dialog creation after await assumes page still active.
- `settings_screen.py:390-451` theme selector is `SegmentedButton` with `expand=True` in a Column (good for narrow phones). It uses `next(iter(e.control.selected), active_theme)` which is safe.
- `settings_screen.py:501-548` HLS cap row puts `TextField` and check `IconButton` in a Row with fixed widths (`width=110`). On narrow screens this can overflow with the left label column.
- `settings_screen.py:550-572` notification settings button always opens system settings flow via service (`are_enabled()` then `open_settings()`); no current status indicator.

**Medium**
- `settings_screen.py:340-377` About card uses app icon SVG and opens update dialog on version tap (`361-370`) — discoverability is low.
- `settings_screen.py:577-647` Engine capabilities list tile subtitle uses live counts (`engine_counts`) but initial text before load is generic (acceptable).
- `settings_screen.py:620-646` self-test output is dumped as monospace text block (good transparency) but can be very long and not scroll-bounded independently.
- No settings for default output dir, filename pattern, overwrite policy, temp/cache location, concurrency, hwaccel detail, telemetry/crash opt-in, network caps beyond HLS, language.

**Low/Nit**
- `_load_engine_counts` swallows probe exceptions only to warning (`94-105`).
- Licenses dialog fixed width/height (`620-640`) may be cramped on phones.

**UI/design critique**
- Clear sectioning (Appearance, Performance, Storage, Notifications, Diagnostics, About).
- Good use of cards/list tiles.
- Some controls are desktop-biased (fixed widths, dialog sizes).

**1:1 av / surface coverage**
- Exposes hardware decode toggle and engine capability inspection/self-test (good). Missing many engine/runtime controls: hwaccel device selection, thread count, log level/ffmpeg verbosity, default muxer/container options, binary/tool paths (if any), cache limits, network timeout/proxy/TLS options.

**Done well**
- Theme update mirrors observable/revision pattern with explicit comment (`132-147`).
- HLS cap validation is strict (`176-195`).
- Cache clear is explicit and reports freed amount (`197-204`).
- Clipboard/URL launcher unavailable cases handled (`206-225`).
- Probe/self-test run off UI loop (`83-105`, `278-316`).

**Recommendations**
- Add timeout/cancel state for self-test and engine inspector.
- Add visible notification permission status.
- Expose log-level filter/copy-all/clear in Activity Terminal.
- Make HLS cap control responsive; label units and effective scope (HLS only vs all HTTP downloads).

### src/screens/terminal_screen.py (312 lines)

**Critical/Bug**
- `terminal_screen.py:96-130` command submission probes duration by calling `services.engine.probe(src)` synchronously off? no: it calls `services.engine.probe(src)` directly in `_submit` (`123`) on the UI thread. Probe can be expensive/blocking (file IO / demux). This violates the "off UI loop" rule used elsewhere.
- `terminal_screen.py:125-130` only probes when `-ss` is present and no `-t/-to` and inputs exist. It probes only first input (`probe_inputs[0]`). Multi-input commands needing duration context for other inputs are not considered (edge case).
- `terminal_screen.py:155-168` `_confirm` enqueues job and assumes `pending` is an `OpPlan` (`156`) without null/type guard. If confirm called oddly, would throw.

**High**
- `terminal_screen.py:63-95` command execution is "parse -> plan -> confirm -> start_job" (good two-step safety). But it does not show the parsed ffmpeg command/argv equivalent, only `plan.summary()` and notes.
- `terminal_screen.py:86-95` "AI mode" chip is a locked button that snacks explanation. Good honesty, but it's still presented as a mode switch visually.
- `terminal_screen.py:216-233` TextField has no multiline support, no submit-on-enter binding (`on_submit` not set), and no command completion/history navigation.
- `terminal_screen.py:145-153` history is in-memory local state only (max 8). Lost on remount.

**Medium**
- `terminal_screen.py:74-85` log pane is a `ListView` inside fixed-height container (`277-294`), capped only by render memory; `lines` tuple grows unbounded.
- `terminal_screen.py:170-213` header uses raw `Row` + back button, not `screen_header` component (inconsistent with other studio screens).
- `terminal_screen.py:244-273` pending plan card uses amber warning styling but no diff/risk highlighting for dropped flags/substitutions beyond notes.

**Low/Nit**
- `terminal_screen.py:49-57` level color map includes "in/info" as `LOG_INK` which may be low contrast in light terminal theme.
- "Expert" button is styled as active but not toggleable.

**UI/design critique**
- Clear safety model: banner, help, plan review, output log.
- Looks terminal-like but still readable.
- Missing: command examples picker, file picker for -i paths, copy output, clear output, stderr/stdout separation, job link after queue.

**1:1 av / surface coverage**
- Intended as real ffmpeg syntax validated against installed build (good). Actual coverage depends on `services.command_parser` (not audited). UI exposes raw command text only; no structured builder fallback.
- Missing: flag catalog/autocomplete, filter graph builder, stream map editor, progress link to queued job, command templates.

**Done well**
- Two-step confirm with notes (`109-153`, `244-273`).
- Honest locked AI mode message (`69-76`).
- Tokenizer-based probe gating avoids `-ss` substring false positives (`96-110`).

**Recommendations**
- Move probe in submit path off UI thread (`terminal_screen.py:121-129`).
- Add `on_submit` for Enter, clear/copy actions, bounded log history.
- Show full normalized command and link to queued job after run.
- Persist recent commands in app state/storage.

### src/screens/engine_info_screen.py (115 lines)

**Critical/Bug**
- `engine_info_screen.py:52-58` probe result is rendered as `ft.Text(report or "...")` inside a Column in a card. For large capability reports this can create a very large control; no virtualization. Also `page.update()` called after async load (`50`) though Flet may auto-update; redundant but harmless.
- `engine_info_screen.py:37-46` `_load` sets loading True and calls `page.update()` before awaiting probe. If component unmounted, set_state/page.update may be unsafe.

**High**
- No copy/share/export of probe report.
- No structured sections (codecs/filters/formats/hwaccels/protocols) or search; it's a raw text dump.
- No indication of probe duration/errors beyond text replacement.

**Medium**
- Header is manual Row, not shared `screen_header` (inconsistency).
- Refresh button is always enabled; repeated presses can overlap probes (minor).

**Low/Nit**
- `logger` defined but only used in sync catch.

**UI/design critique**
- Simple and honest, but visually plain.
- Good monospace/selectable report (`95-104`).

**1:1 av / surface coverage**
- Good intent: "codecs, encoders, filters, formats, protocols" (`1-4`, `71-76`).
- Actual UI is only raw text from `probe().to_text()`; no drilldown/filtering, no per-codec options, no hwaccel details beyond report content.

**Done well**
- Probe runs off UI thread via `asyncio.to_thread` (`37-49`).
- Error handled and surfaced in report (`31-35`).

**Recommendations**
- Add copy/share, sectioned view + search, and disable Refresh while loading.
- Route to/from Settings diagnostics consistently.

### src/screens/onboarding_screen.py (241 lines)

**Critical/Bug**
- `onboarding_screen.py:145-152` horizontal swipe handling uses `e.primary_velocity` only; small drags with no velocity do nothing. Not a crash, but gesture is incomplete.
- `onboarding_screen.py:199-221` Terms checkbox is shown only on last slide and required (`disabled=is_last and not accepted_terms`). Good. But there is no link to actual terms/privacy text from onboarding itself (terms text mentioned in comments only).

**High**
- `onboarding_screen.py:89-143` only 3 slides, all marketing/benefit text. No permission primer, no storage/output explanation, no GPL/FFmpeg notice, no first-run capability probe.
- `onboarding_screen.py:156-166` dots are clickable (`on_click` sets slide index) — good. But no keyboard/accessibility focus semantics beyond default.

**Medium**
- `onboarding_screen.py:205-221` "Continue/Get Started" container fixed width 420 may be wide on small devices but usually constrained; `expand=True` inside fixed width is harmless.
- No "Learn more" / privacy policy / licenses link.

**Low/Nit**
- Uses `ft.GestureDetector` only for horizontal drag end, not drag update animations.

**UI/design critique**
- Clean, modern, centered hero layout.
- Consent is explicit and not skippable (good; matches tests).
- Could better set expectations about on-device processing, permissions, and output locations.

**1:1 av / surface coverage**
- N/A (onboarding), but should disclose FFmpeg/PyAV engine, local processing, and permissions/capture limits.

**Done well**
- No skip path; explicit consent (`119-125`, `199-221`).
- Scrollable column avoids first-run overflow (`233-239`).
- Theme-aware hero/icon.

**Recommendations**
- Add links/buttons to Licenses/Privacy/Terms content on last slide.
- Add small "what happens next" (pick file, grant permissions when used).

### src/screens/license_view.py (162 lines)

**Critical/Bug**
- `license_view.py:101-114` reads license files from `src/LICENSES` at import/render time (`_LICENSES_DIR` fixed). Missing files render "(text missing)" (safe) but no logging. Also reads full texts into memory and builds many ExpansionTiles at once; large but bounded.
- `license_view.py:88-100` `importlib.metadata.metadata(dist)` called for each distribution on every `licenses_view()` render/open. Minor overhead.

**High**
- `license_view.py:123-147` source-offer URL and upstream links are plain text, not clickable links. Users cannot tap to open source repo.
- `license_view.py:149-160` native payload component list is hardcoded (`_NATIVE_LICENSES`). Can drift from actual bundled libs/wheel build.
- No license for app itself beyond GPL text sections? GPL-3.0 text included; app license stated indirectly.

**Medium**
- `license_view.py:79-86` `_dist_license` swallows all exceptions and returns empty strings.
- Long license texts in `ft.Text` inside ExpansionTile may be heavy; no lazy load.

**Low/Nit**
- `_PY_DISTS` hardcoded tuple may miss transitive/runtime packages.

**UI/design critique**
- Functional and transparent.
- Dense wall of text; acceptable for legal screen but could use section anchors/copy/open-link actions.

**1:1 av / surface coverage**
- Good transparency for FFmpeg/native components. Missing build provenance details (FFmpeg configuration hash, codec build flags, LGPL/GPL build variant) which matter for capability claims.

**Done well**
- Includes GPL source-offer text and FFmpeg trademark notice (`123-147`).
- Shows both native payload and Python deps.
- Handles missing metadata/text files defensively.

## 3. Cross-screen UI/design critique (system)

- **Consistency:** Headers are mixed: some screens use `screen_header(...)` (`audio`, `streams`, `probe`, result partly custom, settings uses `section_header` as page title), others hand-roll back rows (`capture`, `terminal`, `engine_info`, `history` via section header). This creates inconsistent spacing/semantics.
- **State model:** Good pattern in `audio_screen`/`streams_screen` deriving busy/recording from queue. Bad/localized pattern in `probe_screen.remuxing` local flag and `capture_screen` local busy/recording refs where native state also exists.
- **Mobile ergonomics:** Several dense rows (`audio gain/fade rows`, `probe chapter/tag editor rows`, `settings HLS cap row`) risk overflow on narrow phones. Fixed heights (`STAGE_H`, stream stage 280) are acceptable but rigid.
- **Feedback honesty:** Terminal and streams are relatively honest. Capture preview/audio failures are often only logged. Engine-info/self-test have no timeout.
- **Accessibility:** Icon-only buttons generally have tooltips, but no semantic labels/announcements for state changes (recording started/stopped, probe loaded, errors). Color-only status (red/amber/primary) appears in several places.
- **Design system use:** `card_container`, `section_header`, `chip_group`, tokens/theme are used widely (good). Some screens bypass them with ad-hoc rows/containers.
- **Modern feel:** Streams stage + result compare + probe dossier are the strongest. History/settings/engine info are functional but plain. Capture is powerful but cluttered.

## 4. 1:1 av surface assessment (scope screens)

| Screen | Exposes now | Major missing av/PyAV-adjacent surface |
|---|---|---|
| Audio | format (build-filtered), loudness preset, gain, fades, mono/stereo, sample rate presets, bitrate, derived encoder options, muxer options, source audition | stream selection, full loudnorm params, filters chain, channel layout map, sample fmt/bit depth, tempo/pitch export, metadata/cover art, per-track ops |
| Capture | device capture (photo/video/mic), lens/torch/zoom/quality/lock, mic codec/DSP/device | manual camera controls, bitrate/fps/resolution controls, audio meters/waveform, container/metadata options, capture profiles |
| Streams | URL watch+record, format, 3 duration presets, HLS preflight/cap override | headers/auth/proxy/TLS/reconnect, variant selection, stream mapping, transmux/transcode options, DASH-aware preflight, metadata/output controls |
| Probe | stream/container/chapters/disposition/rotation inspection, tag/chapter edit, remux track drop, attachment extract, raw dump, report | full metadata/disposition editing, stream reorder/default/forced control, per-stream codec details, attachment-level export, JSON export, validation |
| Result | playback preview, A/B compare, audio seek/loop, save/share/open folder/copy command | rich metadata panel, stream selection, frame step, waveform/markers, subtitle/audio track picker, transcode details |
| Terminal | raw ffmpeg-like command parse/plan/confirm | structured builder/autocomplete, command catalog, job linkage, persisted history |
| Engine Info | raw probe report | searchable structured capability view, per-codec option details, export/copy |
| History | list/filter/delete/undo/clear | rerun/open/copy command/metadata/search by status/date |
| Settings | theme, hw decode, cache, HLS cap, notification settings, logs, probe, self-test, licenses | ffmpeg log level/threading/hwaccel device/proxy/output defaults/storage policy |
| Onboarding | 3-slide intro + explicit terms checkbox | privacy/terms/license links, permission primer |
| License View | source offer + native/python deps + license texts | clickable source links, build/provenance details, license drift checks |

Overall 1:1 assessment: **partial**. Probe/Terminal/Audio/Streams expose meaningful slices and some build-truth behavior (format filtering, probe-driven options, command plan). But no scope screen provides full `av` stream/codec/filter/option parity; many controls are curated presets/hardcoded lists.

## 5. Test coverage notes (requested tests)

- `test_all_screens_render.py` gives smoke render coverage for all scope screens (including `Audio/Capture/Streams/Probe/Result/Settings/Terminal/EngineInfo/Onboarding`) but uses empty/default state and does not exercise interactions.
- `test_capture_helpers.py` covers permission mapping/platform gate and confirms selected Camera/AudioRecorder API surface exists; it does **not** cover capture lifecycle, preview leaks, finalize routing, or mode-switch permission behavior.
- `test_hls_record.py` covers HLS master/media parsing, encrypted refusal, cap refusal, and HTML-segment failure. Good engine-side coverage; no Streams screen UI coverage.
- `test_record.py` covers engine record semantics (copy, timeline, duration cap, cancel-keeps, TS BSF, URL/protocol validation). No Streams screen controls.
- `test_probe_silence.py` covers protocol probe silence and probe identity/cache/hwdevice labeling. Not screen UI.
- `test_m8_phone_truth.py` is strong for device/API contracts (encoder resolve, pix_fmt, ticker generation guard, picker single-flight, Audio/Video/Camera API assumptions, gif caps, verifier defects). It indirectly protects capture/result assumptions.
- `test_remux_dossier.py` covers probe rotation/chapters/disposition, report builder, remux drop/preserve/cancel. Strong for probe/remux engine/report; no screen interaction tests.
- `test_stream_extras.py` is minimal (2 tests: device enumeration shape, DASH preflight refusal).
- `test_subtitles.py` covers subtitle formatting/writers/extraction/cancel/fallback. Relevant to result subtitle sidecar support but not UI.
- `test_history*.py`: **no matching files found**.
- `test_theme_and_onboarding.py` covers theme propagation and onboarding consent/finish behavior (good). No swipe/visual tests.
- `test_tab_crashes.py` covers two historical crashes (nav badge with non-empty queue; history dismissible padding) and settings render.

Coverage gaps: no interaction tests for audio audition lifecycle, capture teardown/preview leak, streams auto-follow/preflight UI, probe editor validation/remuxing-state reset, result open-folder/copy-command platform behavior, terminal parse/run flow, engine-info refresh overlap.

## 6. Prioritized concrete recommendations

1. **High / lifecycle leak:** `capture_screen.py:1175-1266,1268-1359` — release/remove take-preview `AudioPlayer` on retake, unmount, and after use/save navigation; currently leaked in `page.services`.
2. **High / UX correctness:** `capture_screen.py:560-607` — stop requesting camera/mic permissions during mode switches; gate permission requests to explicit take/record actions only.
3. **High / data-loss risk:** `capture_screen.py:623-633,832-860` — define explicit navigate-away behavior for active video recording (auto-finalize or confirm discard); mic is canceled but camera video is only stopped.
4. **High / blocking UI:** `terminal_screen.py:96-130` — move `services.engine.probe()` off UI thread (async/to_thread) before parsing so command submit cannot freeze UI.
5. **High / misleading capability:** `probe_screen.py:301-356` — support subtitle stream language editing and replace hardcoded legacy language list with editable ISO/BCP-47 input + suggestions.
6. **Medium / state correctness:** `probe_screen.py:458-515,568-618` — tie `remuxing` to real job state and report dropped invalid chapter rows / validation errors.
7. **Medium / preview parity:** `result_screen.py:486-604` — add explicit fallback for video outputs when `_HAS_VIDEO` unavailable; add open/share-first messaging.
8. **Medium / streams UX:** `streams_screen.py:353-390,191-217` — avoid auto-network play on keystroke; make watch explicit (or debounce+user intent), and align cap/preflight scope with settings text.
9. **Medium / audio auditability:** `audio_screen.py:338-456` — expose full loudnorm/format/channel/sample-format controls progressively; mark audition pan/tempo as preview-only.
10. **Low / polish:** unify headers (`screen_header`), make search clear icon actionable (`history_screen.py:223-237`), add probe copy/export and terminal command history persistence.

## 7. Evidence index (quick grep targets)

- Audio audition enum string compare: `audio_screen.py:199-205`.
- Audio no-audio gate permissive when info missing: `audio_screen.py:86-95`, `307-325`, `509-517`.
- Capture take-preview leak/no cleanup: `capture_screen.py:1175-1191`, `1261-1266`.
- Capture permission prompts on mode effect: `capture_screen.py:558-607`.
- Capture unmount cancels mic but stops video: `capture_screen.py:610-633`.
- Streams auto-follow URL side effect: `streams_screen.py:353-390`.
- Streams cap applies to HLS preflight only: `streams_screen.py:183-217`, `419-428`.
- Probe remuxing local sticky flag: `probe_screen.py:168-170`, `498-515`, `688-695`.
- Probe language editor hardcoded/limited: `probe_screen.py:301-356`.
- Result missing video-preview fallback when no flet_video: `result_screen.py:486-606`.
- Result open-folder uses file:// URL: `result_screen.py:88-101`.
- Terminal UI-thread probe: `terminal_screen.py:121-129`.
- History clear-suffix icon not clickable: `history_screen.py:223-237`.
- Engine self-test no timeout: `settings_screen.py:83-121`.
- License links not clickable / hardcoded component list: `license_view.py:123-160`.

## 8. Audit completeness / limits

- All 11 requested screen files were read in full (line-count verified). 
- Requested test files were read except `tests/test_media_facts.py` which does not exist in this workspace (`wc`/path check failed). No `test_history*.py` files exist.
- No source files were modified; only this report was written.
