# Screens Audit (`src/screens/*`)

## Scope
Line-by-line audit of the 7 requested screen files, plus supporting components/core they directly use and the tests that pin their behavior.

| File | Lines |
|---|---:|
| `src/screens/home_screen.py` | 299 |
| `src/screens/convert_screen.py` | 494 |
| `src/screens/compress_screen.py` | 325 |
| `src/screens/cut_screen.py` | 667 |
| `src/screens/join_screen.py` | 419 |
| `src/screens/extract_screen.py` | 607 |
| `src/screens/filters_screen.py` | 568 |
| **Total (scope)** | **3379** |

Supporting files read for context (not line-audited in full): `src/components/studio.py` (308), `src/components/tool_job_status.py` (60), `src/components/encoder_options/panel.py` (202), `src/components/encoder_options/rows.py` (360+), `src/components/encoder_options/coerce.py` (259), `src/core/state.py` (315), `src/core/constants.py` (259), `src/core/styles.py` (101), `src/core/tokens.py` (67), `src/core/theme.py` (224), `src/core/engine_probe.py` (840+ inspected), `src/state/controller_ctx.py` (80), `tests/test_all_screens_render.py`, `tests/test_tab_crashes.py`, `tests/test_kind_gates.py`, `tests/test_ability_matrix.py`, `tests/test_encoder_option_panel.py`, `tests/test_ui_components.py`.

Product rule used as audit lens: 1:1 UI over installed `av` (PyAV), identical engine on phone/laptop, every ability/option exposed, no extra/no less, minimal dependencies, modern beautiful UI; dependency APIs (Flet 1.1.2, Flet extensions) fully utilized.

## 1. Per-file findings

### `src/screens/home_screen.py` (299 lines)

**High**
- `home_screen.py:50-138` defines `_TOOL_GROUPS`/tool metadata locally; `home_screen.py:139` defines `_NEEDS_MEDIA = {"convert","compress","cut","extract","filters","audio","probe"}` locally. `src/core/constants.py:205-223` already owns `TOOL_MEDIA_KINDS`/`kind_allowed` as "single source of truth for load-time gating". The two maps can drift (new tool/kind rule added in constants but not in home, or vice versa). `tests/test_kind_gates.py:63-69` only asserts constants cover tools; it does not assert home uses it.
- `home_screen.py:158-163` hero CTA and `home_screen.py:183-190` "Choose file" button both hardcode `ctrl.pick_media_for("convert")`. This biases entry to Convert and hides the "1:1 abilities" surface behind an opinionated default. The hero copy also claims "every tool opens from here" (`home_screen.py:171-176`) which is only indirectly true.
- `home_screen.py:155-158` probe status has only two states (`Engine probed and ready` / `Probing this build's encoders…`). There is no failed/unavailable state; a probe exception leaves the home screen stuck on "Probing…" forever with no recovery affordance.

**Medium**
- `home_screen.py:244-257` recent jobs render `job_card_view(j, is_dark=is_dark)` with no click/open action. The "View All" button (`home_screen.py:277-279`) jumps by hardcoded tab index `ctrl.select_tab(1)`, coupling home to shell tab order.
- `home_screen.py:226-241` builds group blocks by appending the `ResponsiveRow` then inserting the title at `len(group_blocks)-1`. It works but is order-fragile and harder to maintain than building a `(title,row)` pair.
- `home_screen.py:204-205` uses `lambda _e: on_click()` wrapper; `_source` already receives a zero-arg callable. Minor closure noise; not harmful.
- `home_screen.py:270` `BannerAdView(slot="home-recent")` is an extra monetization element in the main content flow. It is product-real but conflicts with "no extra/no less" as a UX principle and adds visual clutter between tools and recent jobs.
- `home_screen.py:163,171,173,183,189,257,293` hardcode pixel sizes (`44`, `44`, `88`) instead of tokens/constants (`BUTTON_H=48` exists in `tokens.py:50`; nav clearance `88` is a magic number).

**Low/Nit**
- `home_screen.py:142-147` `HomeScreen` takes no props but reads global contexts (`ft.context.page`, controller, app state). Fine for Flet component model, but makes isolated reuse harder.
- `home_screen.py:165-199` hero is a clickable `Container` with `ink=True` but no tooltip/semantics; icon-only-ish source buttons have tooltip (`home_screen.py:205`) which is good.
- `home_screen.py:261-266` empty state copy is friendly but static; no mention of supported kinds/formats.
- No `key=` on repeated tool tiles/recent cards; acceptable for this small static list.

**Dead/unused**
- No dead imports. `section_header` is used. All locals are used.

### `src/screens/convert_screen.py` (494 lines)

**Critical/Bug**
- `convert_screen.py:483-494` Start is disabled with `or not available_video` for every mode (`disabled=not media_path or busy or probing or not available_video or start_blocked_reason is not None`). For `media_kind == "audio"` (`convert_screen.py:147-150`) conversion needs an audio encoder, not a video encoder; on a build with audio encoders but no video encoders, audio conversion is wrongly blocked. For image mode it should also gate on a still-image encoder, not any video encoder.
- `convert_screen.py:133-141` `_pick_audio()` resolves the container default with `probe_info.muxer_default_audio.get(chosen_container, "")`. `engine_probe.py` stores muxer defaults keyed by muxer name (`mp4`, `matroska`, `ipod`, ... see `_probe_muxer`/boot muxers), while the UI container key can be `mkv` or `m4a` (`engine_probe.py:924-947` maps container key separately). Result: mkv/m4a default-audio lookup misses and falls back to first verified audio encoder, so the wheel's real default is ignored for those containers.
- `convert_screen.py:126-131` container clamp is derived (good) but stale `container_fmt` state is never normalized. More importantly, `muxer_default_audio` is consulted with the UI key (`chosen_container`) not the resolved muxer name, compounding the mismatch above.

**High**
- `convert_screen.py:151-161` image mode picks `chosen_video` from `still_choices` (`encoder_intra_only ∩ available_video`) but falls back to `v_codec` when none (`chosen_video = ... else v_codec`). The UI shows "no still-image encoders" (`convert_screen.py:390-405`) but the Start gate only checks `not available_video` (`convert_screen.py:491`), not "no still encoder". On a build with non-intra video encoders and no still encoder, a stale/non-still codec can remain selected and Start can be enabled.
- `convert_screen.py:205-214` imports private engine symbols inside render (`from services.engine_service import _encoder_pix_fmt as _fit_pix_fmt`, `from services.engine_service import check_params as _check_params`). Private cross-module coupling; also runs import lookup every render. `_encoder_pix_fmt` is an implementation detail, not a UI contract.
- `convert_screen.py:217-226` param preflight only runs for `media_kind == "video"` and only validates pix_fmt/fps; it does not validate image/audio-specific constraints. Image mode can still pass a non-still encoder through the gap above.
- `convert_screen.py:360-377` `ContainerOptionRows` is always shown. This is useful, but there is no schema/validation/discovery for muxer options (by design in `panel.py:160-169`), so users can enter invalid key/value pairs that fail only at job start.

**Medium**
- `convert_screen.py:35-39` `_IMAGE_CONTAINERS = ("png", "jpg", "webp")` is hardcoded. The comment explains av cannot classify still-image muxers; still, this is an explicit product list that can drift from engine reality/capabilities.
- `convert_screen.py:66-73` `available_audio = list(probe_info.audio_encoder_picks or [])` and later `visible_audio = list(available_audio)` copies again (`convert_screen.py:132`) with no transformation.
- `convert_screen.py:289-297` presets (`_apply_preset`) only set container/crf/res. They ignore codec/fps/audio/encoder options and do not adapt per media kind (setting resolution preset while in image/audio mode is harmless because hidden, but state still changes).
- `convert_screen.py:269-281` scale calculation rounds height to even (`max(2, (round(target_w * src_h / src_w) // 2) * 2)`) but never re-checks resulting height against encoder/muxer constraints or extreme aspect ratios; width is forced to target even when source is smaller? guarded by `src_w > target_w` only.
- `convert_screen.py:301-320` job params always include `crf` for video mode even though CRF UI is hidden for lossless/intra-only codecs (`convert_screen.py:424-444`). Passing CRF may be ignored or semantically odd depending on engine behavior.
- `convert_screen.py:347-355` quick preset chips pass `value=""` so no preset is ever shown selected; users get no state feedback after applying/changing settings.

**Low/Nit**
- `convert_screen.py:71-72` comment says "libx264/libx265/vp9" as examples of old hardcoding - stale explanatory text, not code.
- `convert_screen.py:339` `out_name` uses `chosen_container` as extension. For muxer/container naming mismatches this is usually fine because key was chosen from allowed containers, but extension/label/muxer mapping is split across systems.
- No empty-state CTA when there is no media except summary card; no explicit "pick media" button.
- Dropdown/slider/chips mix has no per-control helper text beyond section headers.

**Dead/unused**
- `from core.tokens import FONT_SM, RADIUS_LG, SPACE_MD, SPACE_SM` includes `RADIUS_LG`? used? (`card_container` uses passed radius; this file passes `RADIUS_LG` in one card: line 398 uses it). Used.
- `codec_family` imported and used. `container_label` used.

### `src/screens/compress_screen.py` (325 lines)

**Critical/Bug**
- `compress_screen.py:233-236` Start is disabled on `probing or not available_video or not kind_ok` but there is no `start_blocked_reason`/pair/param preflight (unlike Convert). Also no check that chosen codec is actually compatible with fixed MP4 output; incompatible encoder options/container options fail only at job start.
- `compress_screen.py:313-325` output container is hardcoded to MP4 (`out_name` forced `.mp4`, no container picker), but `ContainerOptionRows` is exposed (`compress_screen.py:238`) giving the impression muxer settings apply generally. Muxer options are passed as `container_options` to a job that is always MP4.

**High**
- `compress_screen.py:327-333` UI claims `"{chosen_label}/AAC, preset fast, ~8% container headroom."` but job params (`compress_screen.py:204-218`) only set `target_size_mb`, `video_codec`, optional encoder/container options; they do not set audio codec or preset. The AAC/preset-fast claim may be false for the actual engine path.
- `compress_screen.py:164-176` size estimate uses `est_bits = target_mb * 8 * 1024 * 1024 * 0.92` and assumes 15% audio / 128k cap (`compress_screen.py:173-176`), but engine behavior is not guaranteed to match this heuristic. The displayed "~ {est_video_kbps} kbps video + audio" (`compress_screen.py:271`) can mislead.
- `compress_screen.py:188-203` silently returns when probing/no video encoder (`show_snack` only in that case). No user feedback for `busy` or `!kind_ok` tap paths except disabled button; kind gate card exists though.

**Medium**
- `compress_screen.py:116-131` encoder option schema is loaded but only video panel is exposed; there is no audio encoder selection/panel despite the screen making audio claims.
- `compress_screen.py:95-99` `COMPRESS_PRESETS` imported from constants (good), but displayed as chips by value and matched by float proximity (`abs(target_mb - val) < 0.1`, `compress_screen.py:249-255`); custom slider values become "no preset selected" with no explicit "Custom" indicator.
- `compress_screen.py:225-227` savings percent uses original bytes; when original is 0 it shows `already small` fallback (`compress_screen.py:320`) which is odd for unknown-size media.
- `compress_screen.py:141-147` queue-running check duplicates pattern used across screens (`active_job and active_job.is_running`) instead of a shared selector/helper.

**Low/Nit**
- `compress_screen.py:20-33` imports `ACCENT_BLUE/SUCCESS_GREEN/...` directly; no use of tokens for some sizes (`height=48` hardcoded line 309/320 etc).
- No output format/filename preview beyond implicit temp name.
- No warning when target is larger than source except "already small"/negative savings clamped to 0.

**Dead/unused**
- No obvious dead imports. `format_bytes` used.

### `src/screens/cut_screen.py` (667 lines)

**Critical/Bug**
- `cut_screen.py:137-147` scrub mount/readiness state is split across `scrub_ref` and `scrub_ready`. `_mount_scrub` (`cut_screen.py:238-258`) sets `scrub_ready` true in `on_load` but never resets it to false on media change. `_stop_scrub` (`cut_screen.py:162-175`) clears `scrub_ref` but does not clear `scrub_ready`; `_effect_strip` (`cut_screen.py:278-286`) resets thumbs/keyframes/loaded but not `scrub_ready`. After a file switch, UI can render a stale/unmounted `scrub_ref.current` or wrong ready state until the new player loads.
- `cut_screen.py:349-365` when media is not kind-ok, the screen returns early and `ContainerOptionRows` / encoder options / mode chips are never shown (fine) but the early return also means no `tool_job_row`/running-job visibility on this screen for a non-video/audio file. More importantly, the early-return path duplicates header/card UI (`cut_screen.py:361-436`) instead of reusing `screen_header` layout, creating maintenance drift.

**High**
- `cut_screen.py:496-505` range slider hardcodes `divisions=100` regardless of duration. For long media this gives coarse steps; for very short clips it can be jumpy. The old comment says sub-second clips were problematic but no minimum-step strategy is used.
- `cut_screen.py:565-575` keyframe chips are labeled as "keyframe snap points" and "Preview this cut point" but clicking only seeks preview (`_scrub_to(t)`) and does not snap/set start or end. This is misleading for a "Cut & Trim" workflow.
- `cut_screen.py:300-335` start gate requires re-encode path to have probe and available_video (`cut_screen.py:320-329`, also disabled at `cut_screen.py:657-663`). Good. But there is no pair/muxer compatibility validation, and output extension is source extension (`cut_screen.py:332-335`) while re-encode codec may be incompatible with that container.
- `cut_screen.py:593-605` thumbnail row uses `scroll="auto"` (string) instead of `ft.ScrollMode.AUTO` (used elsewhere e.g. `cut_screen.py:569`). Inconsistent Flet API usage; behavior depends on Flet version coercion.

**Medium**
- `cut_screen.py:83-116` clamp effect only clamps start/end down when total duration shrinks; it does not ensure start <= end or a minimum gap after clamp. A pathological state could survive across odd transitions.
- `cut_screen.py:267-276` loading strip catches all exceptions and only logs; UI shows "Thumbnails unavailable" with no retry action.
- `cut_screen.py:238-258` scrub preview is mounted only once per media path and never re-created after `on_error` or failed mount except path change. No user action to retry.
- `cut_screen.py:150-160` seek throttling (`0.3s`) drops seeks silently. Scrubbing feels laggy on precise trim.
- `cut_screen.py:632-656` ContainerOptionRows is shown for both stream-copy and re-encode. For stream-copy it's technically possible but risky/confusing; no explanation.
- `cut_screen.py:238-257` video preview creates `ftv.Video` without explicit sizing controls/aspect policy beyond container; on some aspect ratios/desktop sizes this may letterbox oddly.

**Low/Nit**
- `cut_screen.py:37-43` optional flet_video import guarded (good) but no capability note surfaced except "Preview unavailable on this platform".
- `cut_screen.py:121-123` busy state derived from global active job, not this screen's job. Correct for single-job pipeline but means all tools lock.
- `cut_screen.py:611-615` shows "Stream Copy (Lossless)" even where keyframe snapping is not guaranteed/visible after loading failure; warning is only shown when keyframes list exists.

**Dead/unused**
- `format_bytes` imported and used. No dead imports obvious.

### `src/screens/join_screen.py` (419 lines)

**Critical/Bug**
- `join_screen.py:77-104` crossfade availability depends on `avail` filter set. `avail` starts as `frozenset()` and is set by async `_load_avail()` (`join_screen.py:92-97`); on exception it only logs and leaves empty set. `_crossfade_reason` only checks missing filters when `if avail:` (`join_screen.py:116-120`), so before load completes or when load fails/returns empty, filter-missing gating is skipped and crossfade can be offered as available. That can let users start a crossfade job that fails mid-engine.
- `join_screen.py:193-199` join start blocks crossfade reason and missing chosen_video, but it does not validate container/codec pair except by pre-filtering `join_codecs` through `check_pair(container_fmt, enc, "aac")` (`join_screen.py:79-84`). Audio codec is hard-assumed to be AAC in the pair check, but actual join params (`join_screen.py:213-225`) do not pass audio codec. If engine picks non-AAC audio for some path/container, preflight may be wrong.

**High**
- `join_screen.py:213-225` join job passes `container` as `("matroska" if ext == "mkv" else "mp4")` and hardcodes `fade_s`, `video_codec`, no audio codec, no encoder options, no muxer options. This exposes much less than Convert/Compress/Cut (no container options panel, no encoder option panel, no audio codec choice, no CRF/quality/speed/preset controls for re-encode path).
- `join_screen.py:83-84` `join_codecs = [enc for enc in available_video if pair_ok[enc]]` filters by pair with AAC; for mkv/matroska this may reject valid combos or accept invalid ones depending on engine expectations. Also if list becomes empty, chosen_video becomes "" and start disables, but no explicit reason shown except disabled button.
- `join_screen.py:49-57` `_CONTAINERS = ("mp4","mkv")` is hardcoded presentation list; not derived from `containers_for_kind("video")` / muxer matrix.
- `join_screen.py:134-148` max clips hardcoded to 8 with only snack (`"Capped at 8 clips per join"`). No visible cap in UI before picking.

**Medium**
- `join_screen.py:121-131` crossfade gate rejects any source >1080p (`"sources above 1080p"`). That is a hidden performance/product constraint not explained until after probing; no setting to override.
- `join_screen.py:121-131` requires same fps within 2.0, same audio presence/layout/sample/channels. These are engine realities but surfaced only as a disabled reason string; no remediation actions (normalize/convert suggestion).
- `join_screen.py:92-97` filter availability load failure is silent except log. The screen then behaves as "unknown", not "failed".
- `join_screen.py:166-176` non-video files are skipped during add with snack (good), but mixed image/audio files are not classified for the user beyond "joins need video clips".
- `join_screen.py:353-381` transition chips disable crossfade options with tip when gate reason exists. Good UX, but reason may be stale/optimistic because of `avail` initial-empty issue.

**Low/Nit**
- `join_screen.py:266-305` entry rows have move/remove icon buttons; no drag-drop, no multi-select remove, no "clear all".
- `join_screen.py:359-366` selected value for crossfade is encoded as tuple `("crossfade", fade_s)` while cut is string `"cut"`. Works with chip_group but is a type smell.
- `join_screen.py:408-416` button label uses `f"Join {len(entries) or ''} Clips".replace("  ", " ")` hack.

**Dead/unused**
- `available_filters` imported and used. `check_pair` used. No obvious dead imports.

### `src/screens/extract_screen.py` (607 lines)

**Critical/Bug**
- `extract_screen.py:143-170` mode chip group is rendered with `value=mode` (`extract_screen.py:394`) while availability is computed as `mode_ok` and active mode is clamped into `active_mode` (`extract_screen.py:143-149`). When a previously selected mode becomes unavailable for the current file, the disabled chip can remain the selected value in UI state while actions run on `active_mode`. This is confusing state/UI mismatch.
- `extract_screen.py:575-596` `ContainerOptionRows` is always shown for every extract mode, including frames/sheet/subtitle extraction paths where muxer options are not meaningful. The job always appends `container_options` (`extract_screen.py:291-293`) even for modes that may not use them.

**High**
- `extract_screen.py:323-336` GIF mode sets `mode_codec = "gif"` (`extract_screen.py:334`) and assumes that encoder name exists in schema. This is wheel-derived in effect only when schema has key "gif"; it is still a hardcoded encoder key rather than resolved from probe/capability map.
- `extract_screen.py:210-244` subtitle extraction path: when extracting sidecar, output extension is `vtt` for webvtt (`extract_screen.py:239`) and `unique_temp_name(stem, ext)` is called without dot. Depending on `unique_temp_name` implementation this may produce `namevtt` vs `name.vtt`. (Needs storage_paths confirmation; risk.)
- `extract_screen.py:171-260` burn subtitles hardcodes output to `.mp4`, forces `color='white'` and `position='bottom'` (`extract_screen.py:230-236`), and exposes no font/size/margin/codec options. This is a narrow hardcoded sub-surface despite "every ability/option exposed".
- `extract_screen.py:431-472` frame extraction exposes only JPEG stills and fixed `count`; no format choice (png/webp), no quality, no timestamp mode, no naming pattern, no output directory picker. Frame mode is materially less than engine/file abilities.

**Medium**
- `extract_screen.py:111-120` GIF duration clamp only lowers too-high/too-low values; it doesn't clamp when `gif_start + gif_duration > duration_s` on duration changes except indirectly via slider max. `gif_start` slider clamps max by `duration_s - gif_duration` (`extract_screen.py:552-558`) but the stored `gif_start` state can remain stale until slider interaction.
- `extract_screen.py:509-563` GIF caps (20fps, 640px, 8s) are hardcoded (`extract_screen.py:521-549`, text at `extract_screen.py:566-571`). The rationale is documented (phone CPU), but it is an explicit hidden capability cap; "every ability/option exposed" would require advanced override with warning.
- `extract_screen.py:286-294` encoder options are attached for audio/gif modes only; subtitle burn path (which may encode video) gets no encoder option surface.
- `extract_screen.py:360-376` Start button is disabled for no media/busy/mode unavailable/no subs/audio block reason, but no reason is shown for "mode unavailable" except disabled chip. Good for blocked audio-format case, incomplete for other cases.

**Low/Nit**
- `extract_screen.py:22-28` `extract_mode_availability` is imported/used and tested (`tests/test_kind_gates.py`) - good.
- `extract_screen.py:301-307` lossless audio is based on selected format name in (`wav`,`flac`); this is a small hardcoded list but matches common cases.

**Dead/unused**
- `AUDIO_EXTRACT_FORMATS`/defaults come from constants except local `audio_formats` derived from `can_encode_format` (good). No dead imports obvious.

### `src/screens/filters_screen.py` (568 lines)

**Critical/Bug**
- `filters_screen.py:626-631` "Apply Filters & Render" is disabled only when `not media_path or busy or avail is None`. When filter enumeration fails, code sets `avail = frozenset({_LOAD_FAILED})` (`filters_screen.py:79-81`) so `avail is not None` and the button becomes enabled. The banner says "controls are gated off until it does..." (`filters_screen.py:308-323`), and `_missing()` returns True in failed mode (`filters_screen.py:84-90`), but Start is still enabled. This contradicts the fail-closed message and allows a job that may carry unpruned/unvalidated params.
- `filters_screen.py:183-241` parameter pruning is partial. It prunes eq/denoise/sharpen/watermark when gated/missing (`filters_screen.py:189-217`) but does not prune `speed`, `volume_pct`, `rotation`, `crop`, `scale_width/scale_height` when corresponding filters are unavailable. A failed/limited build can therefore enqueue a job that claims/contains filter params that the engine cannot apply.

**High**
- `filters_screen.py:100-118` `_denoise_backend()` returns "checking…" when `avail is None`, "unavailable" when none found, else first candidate. The UI disables Start while loading (safe), but in load-failed mode (avail contains `_LOAD_FAILED`) it returns "unavailable" and UI shows "No denoise filter in build" (`filters_screen.py:455-467`) which may be false (actual state is "unknown/load failed").
- `filters_screen.py:139-157` watermark picker uses `services.media_io.file_picker.pick_files(...)` directly and imports `picker_files` from services. It bypasses any higher-level media IO abstraction and duplicates bytes/cache handling locally. It also accepts any image then labels button "Choose PNG" (`filters_screen.py:528`) while picker allows `ft.FilePickerFileType.IMAGE`.
- `filters_screen.py:268-306` for non-video media it returns a custom early layout that does not show `tool_job_row` even if a job is running. Other screens generally show live job row.

**Medium**
- `filters_screen.py:56-61` hardcoded local constants (`_CROP_ASPECTS`, `_DENOISE_LEVELS`, `_WM_POSITIONS`) duplicate/overlap constants in `core/constants.py` (`DENOISE_LEVELS`, `CROP_ASPECTS`). The values also differ (`_DENOISE_LEVELS = ("off","low","high")` vs constants `("low","strong")`), indicating drift.
- `filters_screen.py:387-399` crop is gated only on `crop` filter presence; speed/volume/rotation/scale have no availability gate and no "not supported in this build" note. 1:1 av-surface rule means missing capabilities should be explicit per control.
- `filters_screen.py:204-209` denoise value silently becomes "off" when selected backend not in known available backends. That is safe but can drop user intent without notice.
- `filters_screen.py:339-355` brightness/contrast/saturation sliders always render when `eq` exists, but there is no reset-to-neutral control and no numeric readout. Same for sharpen/watermark width.
- `filters_screen.py:160-176` scale only offers 480p/720p and only downscales. No arbitrary scale, no aspect-lock control, no "original" metadata about target dims.

**Low/Nit**
- `filters_screen.py:64-74` state includes many fields but no single "dirty/applied" indicator.
- `filters_screen.py:244-250` catches all exceptions around job start and shows snack; good defensive UI.
- Watermark clear button is tiny text button; no preview of chosen watermark image.

**Dead/unused**
- `filter_description` imported and only used for denoise subtitle text (used). No obvious dead imports.

## 2. UI/design critique (per screen)

### Home (`home_screen.py`)
- **Information hierarchy:** Clear top-to-bottom flow (hero -> source row -> grouped tools -> recent jobs). Good first-run orientation.
- **Visual consistency:** Uses shared tokens and `card_container/section_header` mostly; hardcoded sizes (`44`, `88`) break token discipline slightly.
- **Control density:** Good. Groups reduce scan cost versus one long grid.
- **Mobile ergonomics:** Primary CTA is large; source row scrolls horizontally. Recent list can become long but capped to 3.
- **Clarity/discoverability:** Tool grouping is strong. "Choose file" always routes to Convert, which is discoverable but opinionated and slightly misleading relative to "every tool opens from here".
- **Flet usage:** Good use of `ResponsiveRow` per group and `ListView`. Could use `NavigationBar`/`NavigationRail` integration cues, `FilledTonalButton` for secondary sources, or `Card`/`ListTile` patterns for recent jobs.
- **Modern feel:** Decent; hero card is pleasant. Lacks skeleton/animated probe state and richer recent-job cards/actions.

### Convert (`convert_screen.py`)
- **Hierarchy:** Good sectioning (presets, format, audio, video, quality, resolution, action).
- **Consistency:** Uses studio header/card and chips; mixes chips + dropdowns + sliders.
- **Density:** High but manageable because sections are conditional by media kind. The advanced panels can become very dense.
- **Mobile ergonomics:** Dropdowns/sliders are okay; long encoder option panels may be heavy to scroll.
- **Clarity:** Good media-kind adaptation. Missing explanation when start is blocked for "no video encoder" in audio/image contexts.
- **Discoverability:** Advanced encoder/muxer options are discoverable via expansion tiles; good. No search affordance at screen level except inside panel.
- **Flet controls:** Appropriate (`Dropdown`, `Slider`, `Chip`, `ExpansionTile`). Could benefit from `SegmentedButton` for small mutually exclusive sets (presets/resolution) and `Text` with supporting error container style.
- **Modern feel:** Functional, slightly form-like.

### Compress (`compress_screen.py`)
- **Hierarchy:** Clear: media, codec, advanced, presets, custom target, summary, action.
- **Consistency:** Mostly consistent with studio components.
- **Density:** Good; summary card is useful.
- **Mobile ergonomics:** Slider and chips are touch-friendly.
- **Clarity:** The "AAC, preset fast" claim is potentially false; this harms trust. Fixed MP4 output is not explicit enough.
- **Discoverability:** Container fixed but container options shown - confusing. No format/codec rationale beyond one line.
- **Flet controls:** Could use `SegmentedButton` for presets, `ProgressBar`/visual gauge for size target, and a clearer warning banner component.
- **Modern feel:** Nice summary card; otherwise plain.

### Cut (`cut_screen.py`)
- **Hierarchy:** Strong timeline-first layout (times, preview, range, thumbnails, keyframes, mode, action).
- **Consistency:** Reuses shared components; early "kind not ok" branch duplicates ad-hoc header layout.
- **Density:** Dense but appropriate for trim workflow.
- **Mobile ergonomics:** Range slider is good; thumbnail strip and keyframe chip row need careful touch targets. Preview is fixed 160px.
- **Clarity:** Stream copy vs re-encode explained. Keyframe chips say "snap points" but click only previews; confusing.
- **Discoverability:** Advanced options hidden for stream copy (good). No "set start/end to keyframe" affordance.
- **Flet controls:** Good use of `RangeSlider`, `Video`, `ListView`. Missing `SegmentedButton` for mode, and no transport controls (play/pause/current frame) for preview.
- **Modern feel:** Most "editor-like" screen; still rough around keyframe interaction and loading states.

### Join (`join_screen.py`)
- **Hierarchy:** Good ordered-list workflow.
- **Consistency:** Reuses studio patterns.
- **Density:** Reasonable.
- **Mobile ergonomics:** Reorder uses up/down buttons (reliable on touch). Good.
- **Clarity:** Transition explanation is good. Crossfade reasons are surfaced; but filter-probe race can make this unreliable.
- **Discoverability:** No drag handle, no preview, no per-clip trim, no stream/compatibility report before join.
- **Flet controls:** Could use `ReorderableListView` (if stable in target Flet), `ListTile`, `Dismissible`, `ProgressRing` during probing.
- **Modern feel:** Utilitarian.

### Extract (`extract_screen.py`)
- **Hierarchy:** Mode-first then mode-specific controls; sensible.
- **Consistency:** Uses shared cards/chips/panels.
- **Density:** Can get long in GIF/subtitle modes.
- **Mobile ergonomics:** Many sliders/chips; still scrollable.
- **Clarity:** Mode availability tips are good. But selected disabled mode can appear mismatched (`mode` vs `active_mode`).
- **Discoverability:** Advanced encoder/muxer options exposed. Missing output location/filename controls and subtitle burn styling controls.
- **Flet controls:** Good for current pattern. Could use `SegmentedButton`, `Date/Time`-like duration input, numeric fields next to sliders.
- **Modern feel:** Functional; GIF section feels technical.

### Filters (`filters_screen.py`)
- **Hierarchy:** Clear sections by filter type.
- **Consistency:** Mostly aligned; has local constants that drift from core constants.
- **Density:** High; many stacked sliders.
- **Mobile ergonomics:** Sliders are small-target and numerous; no numeric input companion.
- **Clarity:** Good gating notes when filters missing. Load-failed banner text conflicts with enabled Start.
- **Discoverability:** Watermark is discoverable but limited (PNG label, no preview). No reset, no before/after, no presets.
- **Flet controls:** Could use `CupertinoSlider`/`Slider` with value labels, `TextField` for numeric precision, `ExpansionTile` groups, image preview.
- **Modern feel:** Plain controls list; lacks visual feedback.

## 3. 1:1 av surface assessment (screen vs full `av` schema)

Reference: `core/engine_probe.py` measures codecs/encoders/decoders/filters/formats/protocols/devices/bitstream filters/hw configs/per-encoder option schemas/muxer matrix (`probe()`, `muxer_matrix()`, `containers_for_kind()`). Screens consume only a subset.

### Home
- **Exposes:** tool entry points, recent jobs, probe readiness.
- **Missing/hidden:** no direct access to full capability schema except Engine screen route; no search across all av abilities; no indication of missing encoders/filters/devices/protocols.
- **Homegrown/curated:** tool grouping, tool names/descriptions, `_NEEDS_MEDIA`, hero "convert" default.

### Convert
- **Exposes:** wheel-derived muxer/container choices (`containers_for_kind`), verified video encoders (`video_encoder_picks`), wheel-derived audio encoders (`audio_encoder_picks`), CRF slider, scale presets, encoder option panels (`encoder_option_schema`/`common_encoder_options`), muxer option rows.
- **Hidden/missing:** no codec-specific profile/level/pixel-format/audio-sample-rate/channel-layout controls except through generic option panel (good), but no bitrate/two-pass/rate-control mode UI beyond CRF and generic options; no stream mapping/copy-per-stream; no subtitle/data stream handling; no metadata/chapter/tag editing; no hardware accel selection despite probe collecting hw configs/devices; no per-container muxer option schema (impossible from av, but UI gives no hints/examples); no fps/timebase options; no color range/matrix/transfer; no filter chain.
- **Curated/homegrown:** `_IMAGE_CONTAINERS`, presets (Web 1080p/Chat/Archive MKV), resolution presets fixed to 1080p/720p/480p, CRF 15-35 fixed range.
- **API correctness:** uses `ft.Dropdown`/`ft.DropdownOption`/`ft.Slider`/`ft.Chip`/`ft.ListView` patterns consistent with Flet; no obvious hallucinated Flet symbol. Uses engine private `_encoder_pix_fmt` (wrong boundary).

### Compress
- **Exposes:** target size, wheel-verified video encoder chips, encoder option panel, muxer option rows.
- **Missing/hidden:** output container fixed to MP4; no audio codec/bitrate/sample-rate/channels controls; no CRF/preset selection; no two-pass toggle; no resolution policy control; no stream copy/remux alternatives; no HDR/pixel format control except generic options.
- **Curated/homegrown:** COMPRESS_PRESETS fixed targets, 2-80MB slider, bitrate estimate formula, "AAC/preset fast" text, 720p/480p downscale thresholds described in text.

### Cut
- **Exposes:** start/end range, stream copy vs re-encode, measured re-encode codec choices, encoder option panel, muxer option rows, keyframe list (read-only), thumbnail strip.
- **Missing/hidden:** no keyframe snap action; no frame-accurate in-point/out-point numeric fields; no output container/format choice; no audio codec options; no "copy video / re-encode audio" mixed mode; no chapters/markers; no multi-segment remove/keep list.
- **Curated/homegrown:** 6-thumbnail strip, 12-keyframe cap sampling, 0.3s seek throttle, 100 slider divisions.

### Join
- **Exposes:** ordered file list, hard-cut or crossfade (0.5/1.0s), container mp4/mkv, measured video encoders filtered by AAC+container pair.
- **Missing/hidden:** no audio codec selection, no encoder option panel, no muxer options, no per-clip trim/in-out, no transitions beyond hard cut/crossfade, no re-encode quality controls, no resolution/fps normalization controls, no subtitle/audio track mapping, no concat demuxer/script export.
- **Curated/homegrown:** `_CONTAINERS`, `_FADES`, 8-clip cap, >1080p crossfade refusal, fps delta 2.0 threshold, AAC pair-check assumption.

### Extract
- **Exposes:** audio extraction formats (wheel-gated by `can_encode_format`), audio bitrate, frames count/sheet, GIF fps/width/duration/start/colors/dither/loop, subtitle extract/burn with track selection and shift, encoder option panel for audio/gif, muxer option rows.
- **Missing/hidden:** no audio sample rate/channel layout/codec explicit selection (only format), no frame output format/quality/timestamps, no subtitle burn styling/fonts/margins/codec, no extract specific stream by arbitrary stream index beyond subtitle position, no chapter extraction, no cover art extraction, no data stream export.
- **Curated/homegrown:** GIF hard caps (20fps/640px/8s), frame count 1-20, sheet width fixed 160, subtitle burn color/position fixed, mode names/order.

### Filters
- **Exposes:** speed, volume, rotation, crop aspect, scale 480p/720p, eq (brightness/contrast/saturation), denoise level/backend selection by availability, sharpen amount, watermark image/position/size.
- **Missing/hidden:** no general avfilter graph access (huge gap vs "1:1 av surface"); no filter parameterization beyond selected controls; no audio filters except speed/volume implied; no drawtext/fonts/subtitles styling, no deinterlace, no fps, no transpose variants beyond rotate, no color space/transfer, no loudness normalization (Audio screen exists elsewhere), no format/pix_fmt, no hwupload/hwdownload, no timeline enable expressions.
- **Curated/homegrown:** speed presets, volume 0-250, rotation 0/90/180/270 only, crop aspects 4 presets, denoise 3 levels, sharpen 0-100, watermark positions 5 and width 5-40.

## 4. State/lifecycle/leak notes (cross-cutting)

- **Good pattern:** several screens derive running/busy state from `app_state.active_job` (`convert_screen.py:230-235`, `compress_screen.py:143-148`, `cut_screen.py:120-124`, `join_screen.py:88-91`, `extract_screen.py:96-99`, `filters_screen.py:177-180`) rather than local stuck flags. `tool_job_row` provides consistent live status.
- **Risk:** `join_screen.py` uses local `busy` for async add probing (`join_screen.py:66`, `129-185`) separate from queue busy; good. Others have no local in-flight guard except queue busy.
- **Effect lifecycle:** `cut_screen.py` is the most lifecycle-sensitive. It mounts a real `ftv.Video` and schedules async seeks. The `_is_mounted` guard (`cut_screen.py:124-147`) is defensive and necessary given Flet mount timing. But scrub readiness is not reset on path change (`cut_screen.py:282-286`, `cut_screen.py:162-175`).
- **Global mutable cache:** `components/studio.py:38-204` has module-level `_THUMB_CACHE` with no eviction bound; repeated previews can grow memory for long sessions.
- **Async tasks:** `cut_screen.py` and `join_screen.py`/`filters_screen.py` use `page.run_task(...)` in effects and event handlers. No cancellation token on screen dispose; stale async completions can call `set_*` after navigation (Flet usually tolerates, but can produce noisy logs/state churn).
- **Controller contract:** screens call `ctrl.pick_media_for(...)`, `ctrl.start_job(...)`, `ctrl.cancel_job(...)`, `ctrl.navigate(...)`, `ctrl.select_tab(...)` per `state/controller_ctx.py`. No direct service mutations; mostly clean.
## 5. Validation / safety / accessibility / responsiveness

- **Validation strengths:** Convert blocks impossible codec/container pairs before start (`convert_screen.py:205-228`, `467-476`); extract disables unavailable modes (`extract_screen.py:126-149`, `396-414`); cut/join gate by kind and job availability.
- **Validation gaps:** Compress has no pair/param preflight and fixed MP4 assumptions. Cut re-encode path does not preflight container-vs-codec. Join preflights with AAC assumption only. Filters can start in load-failed state and can enqueue unsupported speed/rotate/crop/scale params.
- **Unsafe/fragile operations:** `cut_screen.py` catches broad exceptions around video seek/screenshot/stop (`cut_screen.py:153-160`, `169-175`, `184-189`, `197-223`); safe for UI but can hide real defects. `filters_screen.py:244-250` broad catch on start.
- **Error/empty/loading states:** Home has no probe-failed state. Cut thumbnail failure degrades to text (`cut_screen.py:539-543`) with no retry. Filters load failure shows banner but contradictory Start enablement. Join filter load failure silent.
- **Accessibility:** icon buttons generally have tooltips (`home source`, cut/join move/remove). Chips/sliders mostly rely on visible labels; sliders lack explicit semantic labels/value text associations beyond nearby text. No keyboard focus/shortcut handling. Color-only status is limited but mostly paired with text.
- **Responsiveness:** Home uses `ResponsiveRow` cols (`home_screen.py:229-235`) good. Other screens are `ListView` columns with mostly vertical controls; OK on mobile but large option panels can be long. No max content width constraint on wide desktop.
- **Dead controls / stale UI risk:** convert preset chips never show selected state (`value=""`). extract selected disabled mode mismatch. cut keyframe chips imply snap but only preview.

## 6. Done well

- `home_screen.py:26-48` uses tokens/theme imports and grouped tool model; clear intent-oriented IA.
- `home_screen.py:164-199` gives a strong single-entry hero and quick source row.
- `convert_screen.py:96-131` derives codec/container choices from probe/wheel and clamps container selection derivedly (no write-back).
- `convert_screen.py:205-228` blocks bad muxer/codec/param combinations before starting a job.
- `convert_screen.py:379-466` hides irrelevant controls by media kind (image/audio/video), directly addressing the reported "image shows video controls" class of bug.
- `compress_screen.py:164-176` size estimate tries to mirror engine headroom (better than naive total bitrate).
- `compress_screen.py:144-148` and other screens use live queue-derived running job state, not local stuck booleans.
- `cut_screen.py:124-147` mount guard for Flet video control is careful and avoids a known crash class.
- `cut_screen.py:506-531` thumbnail strip and keyframe metadata improve trim context.
- `cut_screen.py:339-436` explicit kind gate for non-timeline media avoids meaningless controls.
- `join_screen.py:60-69` uses local list for multi-file join instead of overloading global current media.
- `join_screen.py:129-185` probes files off-thread and skips unreadable/non-video inputs with user feedback.
- `extract_screen.py:24-45` centralizes mode availability as engine-truth function (and tests pin it).
- `extract_screen.py:309-355` derives codec panel from chosen format/encoder schema rather than hand-maintained option forms.
- `filters_screen.py:63-90` has explicit tri-state filter availability model and conservative "missing" helper.
- `filters_screen.py:269-306` blocks non-video media with explanation.
- Across screens: good reuse of `screen_header`, `media_summary_card`, `chip_group`, `tool_job_row`, `EncoderOptionPanel`, and `ContainerOptionRows`.

## 7. Prioritized recommendations (concrete)

### P0 (correctness / trust)

1. **Fix convert Start gating by media kind.** `convert_screen.py:151-161,483-494`.
   - Gate on `available_audio` for audio mode, `still_choices` (or verified still encoder) for image mode, `available_video` for video mode.
   - Add explicit blocked reason text like Compress/Convert pair reason.
   - Target: compute `start_blocked_reason`/`disabled_reason` by kind.

2. **Fix convert muxer-default lookup for container-key vs muxer-name mismatch.** `convert_screen.py:126-141`; cross-check `engine_probe.muxer_default_*` keyed by muxer names (`engine_probe.py:386-414`, `muxers_for_container`).
   - Resolve selected container to muxer entry (`muxers_for_container(chosen_container)`) and use that muxer's name/default codecs.
   - Also use resolved muxer for default-audio resolution and for display/label consistency.

3. **Fix filters "load failed" contradiction.** `filters_screen.py:79-90,308-323,626-631`.
   - Disable Start when `_LOAD_FAILED in avail` (or add explicit "unavailable" state separate from "missing").
   - Change banner copy to "failed to enumerate filters; start disabled" or provide retry.
   - Add `ft.TextButton("Retry filter probe", on_click=...)` and rerun `_load_avail`.

4. **Fix cut scrub readiness on media change/unmount.** `cut_screen.py:137-147,162-175,238-258,278-286,452-478`.
   - `set_scrub_ready(False)` in `_effect_strip` and in `_stop_scrub`/cleanup.
   - On mount failure/on_error, keep placeholder and expose retry.
   - Consider `key=media_path` for preview container.

5. **Fix join crossfade gate when filter probe not ready/failed.** `join_screen.py:66-120`.
   - Represent avail as tri-state (`None` loading, `frozenset()` loaded empty, `frozenset({_LOAD_FAILED})` failed) like Filters.
   - While loading, disable crossfade or mark "checking filters".
   - On load failure, fail closed for crossfade.

### P1 (1:1 surface / missing capability / UX)

6. **Unify media-kind source of truth.** `home_screen.py:139-163`, `core/constants.py:205-223`.
   - Replace `_NEEDS_MEDIA` with `TOOL_MEDIA_KINDS`/`kind_allowed`-driven logic.
   - Derive hero/source actions from same map.

7. **Make Convert/Compress/Join expose real engine choices, not fixed assumptions.**
   - Compress: expose container (at least MP4/MKV/WEBM where valid), audio codec (from probe), preset/quality, and remove misleading static "AAC, preset fast" text (`compress_screen.py:204-218,327-333`).
   - Join: add encoder option panel, muxer options, audio codec choice, and derive containers from `containers_for_kind("video")` (`join_screen.py:49-57,213-225,383-391`).
   - Cut re-encode: validate container/codec pair before start; optionally expose output container.

8. **Fix extract mode state mismatch and subtitle output naming.** `extract_screen.py:141-149,239-245,386-414`.
   - Use `active_mode` as chip value or auto-`set_mode(active_mode)` when clamped.
   - Ensure subtitle extension uses leading dot consistently (`".vtt"`/`.srt`/`.ass`).
   - Hide/disable `ContainerOptionRows` when mode doesn't use muxer options.

9. **Expose missing high-value av abilities (without inventing fake ones).**
   - Convert: add optional bitrate/rate-control mode, fps, pixel format, audio sample rate/channels/layout, stream copy toggles where applicable, hardware accel option when `probe_info.hardware_configs` exists.
   - Filters: add real filter graph/advanced filter string input (validated) plus presets; add numeric readouts/reset for EQ.
   - Extract: frame format/quality, subtitle burn style controls, GIF cap override with warning.

10. **Improve keyframe workflow in Cut.** `cut_screen.py:560-588`.
   - On keyframe chip: actions "Set start", "Set end", "Preview"; or context menu.
   - Show "snap to nearest keyframe" toggle in stream-copy mode.

### P2 (design polish / maintainability)

11. **Tokenize hardcoded sizes and remove duplicated ad-hoc layouts.**
   - Replace `44/48/88/160/52` literals with tokens where appropriate (`home_screen.py:163,183,293`, `cut_screen.py:452-478`).
   - Reuse `screen_header` in cut kind-gate early return (`cut_screen.py:349-436`).

12. **Add explicit blocked-reason banners for every disabled Start.**
   - Standard small component: probing, missing encoder, incompatible pair, wrong kind, no selection.
   - Reuse pattern from Convert's `start_blocked_reason`.

13. **Make async UI resilient.**
   - Add retry for cut thumbnail/probe loads.
   - Guard `set_*` after unmount where feasible; clear loading states on path changes.

14. **Small Flet control upgrades (modern feel, no new deps).**
   - Use `ft.SegmentedButton` for compact exclusive choices (mode, presets, speed/rotation).
   - Use `ft.FilledTonalButton` for secondary actions ("Change", "Pick a video instead").
   - Use `ft.Container` badges/chips with consistent icon+label for status, or `ft.ListTile` for recent jobs.
   - Add subtle `ft.ProgressBar`/skeleton while probing thumbnails/capabilities.

15. **Tests to add (pin these regressions).**
   - Convert start disabled/enabled by media kind when only audio encoders exist.
   - Convert default-audio selection for `mkv`/`m4a` container keys.
   - Filters load-failed disables Start.
   - Cut media change resets scrub readiness and does not show stale preview.
   - Join crossfade disabled while filter availability unknown/failed.
   - Extract selected mode follows active_mode when availability changes.

## Evidence index (quick grep targets)

- Home media/convert bias: `src/screens/home_screen.py:139-163,171-190,270-279`.
- Convert kind/encoder gating + muxer default: `src/screens/convert_screen.py:73-161,205-228,269-320,483-494`.
- Compress fixed MP4/AAC claim: `src/screens/compress_screen.py:204-238,313-333`.
- Cut scrub lifecycle/keyframe UX: `src/screens/cut_screen.py:124-175,238-286,452-543,560-663`.
- Join hardcoded containers/crossfade gate: `src/screens/join_screen.py:49-57,66-120,213-225,353-391,408-416`.
- Extract mode clamp/subtitle/gif caps: `src/screens/extract_screen.py:24-45,141-170,171-245,509-596`.
- Filters tri-state and start contradiction: `src/screens/filters_screen.py:63-90,183-241,308-323,626-631`.
- Shared kind truth: `src/core/constants.py:205-259`.
- Probe-derived schema/muxer matrix: `src/core/engine_probe.py:300-520,759-1015`.
- Tests pinning related behavior: `tests/test_kind_gates.py`, `tests/test_all_screens_render.py`, `tests/test_tab_crashes.py`.
