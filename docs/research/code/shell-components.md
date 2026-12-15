# Shell / Main / Shared Components Audit

## Scope
Line-counted audit target (every line read):

| File | Lines |
|---|---:|
| `src/main.py` | 1292 |
| `src/app_shell.py` | 396 |
| `src/components/adaptive_nav.py` | 152 |
| `src/components/banner_ad.py` | 54 |
| `src/components/brand_header.py` | 119 |
| `src/components/empty_state.py` | 38 |
| `src/components/encoder_options/__init__.py` | 23 |
| `src/components/encoder_options/coerce.py` | 134 |
| `src/components/encoder_options/panel.py` | 235 |
| `src/components/encoder_options/rows.py` | 423 |
| `src/components/job_card.py` | 338 |
| `src/components/jobs_banner.py` | 157 |
| `src/components/offline_banner.py` | 32 |
| `src/components/studio.py` | 297 |
| `src/components/tool_job_status.py` | 70 |
| `src/components/update_dialog.py` | 101 |
| **Total** | **3861** |

Relevant tests reviewed: `tests/test_job_queue.py`, `tests/test_encoder_option_panel.py`, `tests/test_flet_type_contract.py`, `tests/test_flet_config_contract.py`, `tests/test_ad_service.py`, `tests/test_notifications.py`, `tests/test_routes.py`, `tests/test_theme_and_onboarding.py`, `tests/test_reactivity.py`, `tests/test_ui_components.py`, `tests/test_update_dialog.py`, `tests/test_all_screens_render.py` (+ spot checks in `src/state/controller_ctx.py`, `src/state/service_ctx.py`, `src/core/state.py`, `src/core/theme.py`, `src/services/job_queue.py`).

## Per-file findings

### `src/main.py` (1292)

#### Critical / Bug
- **Progress UI pipeline is wired to the wrong queue (dead progress updates).** `src/main.py:66-78` defines global `_PROGRESS_QUEUE` and `_emit_progress()` writes to it; `src/main.py:676-700` defines a different local `_progress_events` and `_drain_progress()` reads from `_progress_events` (`asyncio.to_thread(_progress_events.get)`), but `_post_progress()` emits to `_PROGRESS_QUEUE` (`:685`). No producer writes `_progress_events`. Result: drain never receives progress, so running-job percent/status text in the observable path, `state.jobs = list(state.jobs)` refresh (`:697`), and tray `job_notify.update_job(...)` (`:700`) are not driven by progress events. Worker progress is effectively dropped. The shutdown sentinel also goes to the wrong queue (`_post_progress(None,...)` -> `_emit_progress` -> `_PROGRESS_QUEUE`).
- **Process-isolation progress has same broken channel.** Isolated child/parent bridge pushes progress into `_PROGRESS_QUEUE` (`src/main.py:1231-1240`) while the only drain reads `_progress_events` (`:689`). Even if isolation is enabled, UI progress would not drain.
- **Unused process-isolation feature is half-wired/dead.** `JOB_PROCESS_ISOLATION = False` (`:64`) is never consulted; `_isolated_runner_factory()` (`:1281-1287`) and `_execute_isolated()` (`:1185-1279`) are never used. `src/main.py` always uses `_job_runner` directly (`:739`). Dead code increases maintenance surface and hides that the "isolation" path is not actually selectable.
- **Potential duplicate async function definition in source text (`_ad_then_nav`).** Around `src/main.py:514-525` the `pick_media_for` action-ad branch contains `async def _ad_then_nav():` followed by another `async def _ad_then_nav():` line in the captured source (same scope/indent). This is at minimum a confusing shadowing/duplication smell and should be verified against the real file formatting; if truly duplicated, it indicates an edit artifact.

#### High
- **Worker mutates observable Job fields off the UI thread without notification.** `_job_runner` sets status/message via `_set_worker_field` (`object.__setattr__`, `:703-706`, `:710-713`) and `_apply_run_fields` also uses `object.__setattr__` (`:82-125`). This avoids Flet-thread observer hazards (good intent), but there is no corresponding UI-thread publication for these field changes except start/finish whole-state updates. Combined with the broken drain, live status/percent can become stale.
- **Completed jobs always force navigation to Result, overriding caller intent.** `start_job()` supports `return_to` (`:835-860`) and comments call out Streams keeping watch while recording (`:828-834`), but `_finish_job_ui()` unconditionally does `navigate("result")` on completion (`:743-757`). A record started from Streams will be yanked to Result on completion.
- **`_refresh_view()` is dead code.** Defined at `:670-674` but never referenced; stale comment suggests old routing.
- **System-back ownership is split and partly speculative.** `main` sets `page.on_view_pop = _on_system_back` and also mutates `page.views[0].can_pop = False` (`:1104-1114`). Comments admit client behavior is not verifiable (`:1109-1111`). This is fragile across Flet runtime changes; the shell itself already provides a no-pop model.
- **No protection against duplicate service registration for wakelock/connectivity.** UrlLauncher/Clipboard are deduped (`:299-305`), but wakelock and connectivity are appended unconditionally (`:311-312`). Safe today (single boot), but brittle if boot flow changes.

#### Medium
- **Global `on_error` snack throttling uses time but no re-entrancy guard around UI calls.** `src/main.py:237-259` throttles to 10s (good) but still calls `show_snack` from framework error path; if snack/update triggers another error, behavior depends on show_snack implementation.
- **`_on_brightness_change` ignores event payload but signature accepts `_`.** Minor; fine.
- **`finish_onboarding` only flips state/storage; no explicit navigation/update.** (`:539-545`) This relies on observable rebuild; acceptable given tests, but means boot flow correctness depends on AppState context subscription integrity.
- **History restore inserts at front when index invalid.** `restore_job` uses captured index else 0 (`:908-920`); delete-undo for unknown index moves item to top (small UX inconsistency, but safe).
- **`clear_history`/restore paths have no failure feedback on storage errors.** `_persist_history()` writes storage directly; storage failures are not surfaced.
- **`toggle_pause_job` gives no user feedback on miss.** Only logs warning (`:794-802`); cancel/delete give snackbar/logging.
- **`delete_job` gives no UI feedback on miss.** (`:895-906`).
- **`_run_transfer` dialog identity check is thoughtful, but transfer exceptions bubble.** Callers catch and show snack (`:957-977`), which is good; but no distinction between user cancel and real failure from media_io APIs (depends on service contract).
- **`share_result`/`save_result` assume local path exists/readable.** No pre-check for missing output; relies on media_io return values.
- **`check_update` and startup `_silent_update_check` can race.** Both can set `state.update_available/update_data` and one shows dialog while other silently updates (`:979-1006`, `:1051-1060`). Minor state/UI race.
- **`_load_engine_capabilities` swallows probe errors after warning.** (`:1062-1074`) Acceptable fallback, but leaves UI in "unknown capabilities" state with no user-visible diagnostic.
- **`_startup_prune` catches broad exceptions.** (`:1076-1093`) Reasonable for startup hygiene.
- **`pick_media_for` camera mode for convert/audio/probe is hardcoded to photo (`cam_mode = "video" if ... else "photo"`, `:623-643`).** For `convert`/`audio`/`extract`/`probe` (tools that accept video), camera offers only Photo, not Video; this hides a valid capture path. Product rule says expose abilities/options.
- **Hardcoded UI/business constants in controller.** High-value op set (`:806-812`), timeout/prune age `24.0` (`:1091`), window defaults 1280x800/min 960x640 (`:273-277`), poll/timeout values throughout.

#### Low / Nit
- **Import inside function:** `from app_shell import clamp_tab` (`:134`) and `from services.engine_service import _discard_cancelled` (`:1255`).
- **`_apply_run_fields` marks cancelled state for InterruptedError and also for cancel_evt in generic Exception.** Slight duplication but harmless.
- **`_on_connectivity_change` schedules async task without error handling wrapper.** Task itself catches.
- **`_on_lifecycle` depends on event.state.value string names.** Fragile to Flet enum/string changes.
- **`show_update_dialog` assumes `state.update_data` exists.** If called incorrectly, passes None (which is handled by dialog builder as "current version" mode) - potentially confusing.

#### Security / permissions / lifecycle notes
- Consent-before-ads ordering is explicitly correct (`_ads_boot` awaits `gather_consent()` before `preload_interstitial()`, `:1043-1049`).
- Permission handler is guarded by platform and try/except (`:335-351`).
- URL launching delegated to `UrlLauncher` service (not `page.launch_url`); update dialog separately enforces allowlist.
- Lifecycle handler releases wakelock on background and reacquires on resume only when active job exists (`:366-380`).

### `src/app_shell.py` (396)

#### Critical / Bug
- **No hard crash found in branch rendering, but unknown view fallback mutates global state during render.** `src/app_shell.py:382-387` logs, sets `state.active_view = "dashboard"`, then renders Home. Mutating global state during component render is a side-effect smell and can create render-order surprises.

#### High
- **`_sync_chrome` mutates `page.views[0]` and calls `page.update()` inside effect.** (`:283-310`) This is intentional for Flet nav-bar API, but it is an imperative escape hatch: effect writes external mutable UI state and triggers update. The guard for selected index/count reduces loops, but it remains fragile.
- **`_sync_chrome` dependency list includes `len(app_state.jobs)`.** (`:312-316`) This rebuilds nav when count changes (needed for badge), but because Flet observation is object-granular, effect also re-runs on unrelated AppState changes through rerender; mostly harmless, still noisy.
- **`set_last_nav_job_count` called during effect.** (`:301`) State update inside effect can schedule another render; guarded by equality check.
- **`_system_back` (shell) swallows Home-root back with no feedback/exit behavior.** (`:318-327`) Matches "never kill the single-view app" comment, but UX on Android may feel unresponsive at root.

#### Medium
- **Two sources of tab truth historically existed; code now centralizes on global `selected_tab` (good) but still mirrors both aliases.** `set_active_tab` writes `app_state.selected_tab` and `state.selected_tab` (`:263-267`). Redundant but defensive.
- **`initial_view` is captured from global state once via `use_state(initial_view)`.** (`:236-243`) Corrected by `_adopt_global_view()` effect, but relies on effect timing.
- **Dashboard top safe-area/chrome behavior is custom and comments indicate prior bug class.** `_shell_body` uses top-only SafeArea and zero-height spacer for tool screens (`:98-129`) to avoid nested-scroll flex collapse. This is a deliberate hack around layout constraints; needs regression coverage on small devices.
- **Expanded/medium chrome width math is hardcoded.** (`:347-360`) Uses `min(CONTENT_MAX_W, max(600, width - SIDEBAR_EXPANDED_WIDTH - 120))`; magic `120` and fixed assumptions can misfit narrow desktop windows.
- **No explicit loading/placeholder for unknown-but-transient states.** Unknown `active_view` falls back to Home silently after log.

#### Low / Nit
- **`_should_show_onboarding` takes app_state but reads only one field.** fine.
- **`_build_navigation_bar` default arg reads global `state` (`:155-158`) though callers pass app_state.**
- **`logger` imported as named `AppShell` logger, but module-level `logging` also imported.** Minor.

#### UI / design assessment
- **Good shell structure:** clear separation of banners (full width) vs content gutter (`_shell_body`, `:90-147`).
- **Adaptive navigation is present:** compact bottom bar, medium rail, expanded collapsible sidebar (`:328-361`, `components/adaptive_nav.py`).
- **Modernization gaps:** no animated view transitions; no persistent navigation badges on rail/sidebar (only bottom bar badge); no compact/medium top app bar variants; no keyboard/focus traversal affordances beyond default controls; expanded sidebar has no brand/footer/action area.
- **Responsiveness risk:** fixed content max width and manual `120px` deduction may produce cramped or oddly wide layouts on intermediate sizes.

### `src/components/adaptive_nav.py` (152)

#### High
- **No job badge/count parity across form factors.** Bottom NavigationBar gets job badge in `app_shell.py:176-207`, but rail (`build_navigation_rail`, `:58-71`) and sidebar (`build_sidebar`, `:74-152`) have no queue count indicator. Mobile gets status cue; desktop/medium does not.

#### Medium
- **Sidebar selection rows are clickable Containers, not semantic nav controls.** (`:106-133`) Works visually, but accessibility/keyboard semantics are weaker than `NavigationRail`/`NavigationBarDestination`.
- **Collapse button tooltip present but no explicit semantics/state announcement beyond icon/tooltip.** (`:88-99`).
- **Hardcoded colors/opacity values in component.** `indicator_color` opacity `0.2`, selected bg opacity `0.12`, white `#FFFFFF` (`:69`, `:82`, `:132`).

#### Low / Nit
- **`window_class` returns compact for unknown width.** (`:47-55`) sensible fallback.
- **`footer` slot exists but unused by shell.** Potential extension point.

### `src/components/banner_ad.py` (54)

#### High
- **Rerender coupling to whole AppState object.** `use_app_state()` subscribes component to AppState; comment (`:20-25`) notes this is object-granular, not field-granular. Any unrelated state change can rerender ad slot. This is avoidable churn around ad view mounting.

#### Medium
- **Collapsed/ready logic depends on `getattr(banner_ctrl, "height", 0) == 0` sentinel.** (`:36-45`) This couples UI to service implementation detail.
- **No explicit error telemetry/UI state; exceptions swallowed to collapse.** (`:33-35`) acceptable for ads, but hides repeated failures.
- **No accessibility label/semantics; ad is visual-only.** (expected for ad controls, but note.)

#### Low / Nit
- **Returns invisible zero-size containers when ineligible.** Simple and safe.

### `src/components/brand_header.py` (119)

#### Medium
- **Hardcoded product subtitle and spacing/icon sizes.** `"Mobile Media Studio"`, fixed `34x34` icon, fixed paddings (`:31-107`).
- **Theme icon mapping includes SYSTEM but tooltip says "Dark → Light → System" cycle only indirectly.** (`:41-49`) Minor copy mismatch risk if cycle order changes.
- **`page = ft.context.page` captured but only used for theme resolution.** harmless.
- **Update chip button uses fixed height `32` and custom colors.** (`:54-67`) visually specific; may not scale with text scaling.

#### Low / Nit
- **Observable read `_ = app_state.update_available` is explicit and documented.** (`:39`) good.
- **No fallback when SVG asset missing/bad.** relies on image control behavior.

### `src/components/empty_state.py` (38)

#### Medium
- **Pure function, not a component.** Fine for simple rendering, but cannot subscribe to theme/state itself; callers must pass `is_dark`.
- **Hardcoded vertical rhythm/icon size from tokens only; no max width.** Long subtitles may look sparse on desktop.

#### Low / Nit
- **Clean, reusable, no dead code.**

### `src/components/encoder_options/__init__.py` (23)

#### Low / Nit
- **Simple re-export surface.** No logic bugs observed. `__all__` matches imports.

### `src/components/encoder_options/coerce.py` (134)

#### Medium
- **Coercion is permissive and can silently preserve invalid text.** For int/float parse failures it returns original text (`:112-123`); FFmpeg/av will reject later. This is defensible but means UI does not validate early.
- **`coerce_option` treats bool before numeric type checks.** Correct because bool is subclass of int in Python (`:101-110`).
- **Flag coercion accepts comma/+ mixed input but not `-flag` semantics beyond lstrip in list case.** (`:124-133`) acceptable.
- **`set()` always stores coerced wire string even for empty/unknown values.** (`OptionValues.set`, `:66-71`) empty becomes `""`; caller uses `as_dict()` to drop empties.

#### Low / Nit
- **Type buckets/constants are clear and centralized.** (`:10-39`).
- **`format_number` handles ints/floats/NaN-like conversion fallback.** (`:88-98`).

### `src/components/encoder_options/panel.py` (235)

#### High
- **Container key/value rows lose in-progress edits unless blur/submit occurs.** `ContainerOptionRows` binds `value=key/value` from props and commits on `on_submit`/`on_blur` only (`:159-199`). Typing then causing parent rerender/rebuild can discard uncommitted text. There is no `on_change` local state.

#### Medium
- **`ExpansionTile(maintain_state=False)` trades state for perf.** (`:126-137`, `:225-234`) Good for large option trees, but resets local control state/search interactions when collapsed/reopened (and can amplify the uncommitted-input issue above).
- **`_reset_all` mutates shared `OptionValues` then bumps reset tick.** (`:140-146`) Correct for remount; relies on key change.
- **Search/scope state is local only; not persisted per codec.** Expected.
- **No virtualization/pagination for large option sets.** `ft.Column` renders all filtered rows (`:122-124`); can be heavy for big codecs on low-end devices.

#### Low / Nit
- **Helpful empty-state copy when schema missing.** (`:87-92`).
- **Accessibility: search field has hint/icon but no explicit label.**

### `src/components/encoder_options/rows.py` (423)

#### High
- **Flags checkbox state can desync after toggle because no rerender is triggered.** `_flags_row` computes `selected` from render-time `value` (`:298-337`), keeps a local `local = {"wire": value}` dict, toggles and calls `on_change(local["wire"])` which updates `OptionValues` but does not force component rerender. On subsequent renders, stale prop `value`/local reconstruction can disagree with actual checkbox internal state.
- **`_touch()` swallows all page update exceptions.** (`:52-55`) Prevents crashes but can hide real UI update failures.

#### Medium
- **Slider readout is mutated imperatively (`readout.value = ...; _touch()`).** (`:170-191`) Works in Flet imperative controls but bypasses declarative state.
- **Dropdown/text/slider reset path uses callback or `_touch()`.** (`:395-401`) If `on_reset` not supplied, state mutation may not re-render parent; panel supplies `on_reset` so main use is safe.
- **No validation/error styling for invalid numeric/text input.** Invalid values are coerced later.
- **Very wide controls for phone (`_CONTROL_WIDTH = 170`).** (`coerce.py:41`) can crowd small screens when labels are long.

#### Low / Nit
- **Type dispatch is broad and explicit.** (`option_row`, `:374-451`) covers bool/enum/flags/bounded numeric/text fallback.
- **Uses tooltips for reset buttons.** good.

### `src/components/job_card.py` (338)

#### High
- **Action busy guard does not represent real async completion.** `_guarded` schedules controller fire-and-forget action and releases guard after fixed `2.0s` (`:130-173`). If share/save finishes earlier/later or fails asynchronously, UI state is inaccurate.
- **Share/Save error handling only catches synchronous scheduling errors.** Async failures inside controller tasks are not caught here.

#### Medium
- **Pause-state fallback reads `job.status_message == "Paused"`.** (`:120-129`, `:217-226`) String-coupled fallback if queue missing; brittle.
- **`_view_result()` mutates global `state.last_completed_job` directly and navigates.** (`:263-268`) Cross-module global side effect.
- **Job card subscribes to whole AppState indirectly? No, component takes `job` and uses controller/services contexts.** But it reads queue/service dynamically.
- **No confirmation for destructive remove/delete in card (history remove).** Remove uses icon only.
- **Filename/path rendering assumes local filesystem paths.** `Path(job.input_path).name` can be odd for URLs/empty values (guarded partially).

#### Low / Nit
- **Good: no whole-card click; explicit "View result" action avoids accidental navigation.** (`:309-315`).
- **Good: progress uses shared `clamped_progress` and shows both bar and percent.** (`:274-308`).
- **Dead/unused params: none obvious; `is_dark` is used.**

### `src/components/jobs_banner.py` (157)

#### Medium
- **Banner is keyed by `active_job` arg but also reads `app_state.jobs` for queue count.** (`:45-57`, `:118-129`) Correct but means caller must pass active job consistently.
- **Paused fallback uses status-message string when queue missing.** (`:59-67`).
- **`_clamped_pct` duplicates clamp logic from `job_card.clamped_progress` (different return type).** (`:32-42`) small drift risk.
- **Container is clickable and also contains buttons/text button with own handlers.** Potential event bubbling/accidental navigation depending on Flet control behavior.
- **Hardcoded labels/colors and margin values.** (`:151-156`).

#### Low / Nit
- **Good: record jobs show `REC` and indeterminate bar when no duration.** (`:79-149`).
- **Good: pause hidden for record jobs.** (`:139-146`).

### `src/components/offline_banner.py` (32)

#### Medium
- **Hardcoded English copy claims "Local media processing works 100% offline."** (`:21-29`) This is product messaging; may be stale if any feature requires network.
- **Fixed colors (`ACCENT_AMBER`, `STAGE_BLACK`) may not adapt to theme contrast preferences beyond chosen palette.**

#### Low / Nit
- **Simple and safe; no dead code.**

### `src/components/studio.py` (297)

#### High
- **Global thumbnail cache has no eviction (`_THUMB_CACHE`).** (`:42`, `:206-226`) Unbounded memory growth across long sessions/many media files.

#### Medium
- **`poster_bytes` swallows all thumbnail generation exceptions.** (`:218-225`) acceptable fallback but invisible failures.
- **`media_summary_card` stats file on render (`Path(path).stat().st_size`).** (`:249-251`) can do I/O in render path; failure caught. For remote paths/non-files behavior may be odd.
- **`adaptive_sheet` chooses dialog/bottom sheet by width only (`>=600`).** (`:188-203`) ignores platform/modal behavior nuances.
- **`adaptive_sheet` uses `page.show_dialog` for BottomSheet too.** (`:197-203`) may be intended in this Flet version; confirm against runtime.
- **Chip group defaults to horizontal scroll, not wrap.** (`:95-103`) good for phones, but can hide options off-screen without obvious affordance.

#### Low / Nit
- **Good reusable primitives (chip group, header, adaptive sheet, media summary card).**
- **`_fmt_size`/`_fmt_duration` handle missing values.**

### `src/components/tool_job_status.py` (70)

#### Medium
- **Imports theme constants inside function.** (`:27-35`) unusual style; avoids import cycles but hides dependencies.
- **Hardcoded explanatory copy "A job is already running..."** (`:64-66`).
- **No pause/resume affordance here, unlike job card/banner.** Inconsistent controls (may be intentional simplification).
- **Uses `clamped_progress` and op title; no cancel confirmation.**

#### Low / Nit
- **Small, focused component.**

### `src/components/update_dialog.py` (101)

#### High
- **Remote markdown is rendered with link handling, but only allowlisted https domains are launched.** This is good security posture (`:22-75`). No open-redirect/deep-link launch hole observed.

#### Medium
- **Uses `page.run_task(url_launcher.launch_url, url)` without awaiting; failures after scheduling are not surfaced except launcher internal behavior.** (`:70-75`).
- **If no URL launcher service, shows snackbar and logs warning.** Good.
- **`build_update_dialog` accepts `url_launcher: Any`.** Untyped; minimal contract.
- **Markdown uses `GITHUB_WEB` extension and `selectable=True` (good).** No sanitization beyond markdown renderer/link allowlist.

#### Low / Nit
- **Mandatory updates omit Close button (modal).** expected.
- **Dialog width/height fixed (`400x300`).** may feel cramped on large screens / tight on small.

## UI / design assessment (cross-cutting)

- **App shell navigation:** Single-view branch model is clear and avoids Router stack complexity. Dashboard uses compact bottom nav + medium rail + expanded sidebar. Back behavior maps to in-app navigation instead of exit (`app_shell.py:318-327`, `main.py:983-1035`).
- **Adaptive nav behavior:** Good breakpoint split via `window_class` (`adaptive_nav.py:47-71`). Medium/expanded use left chrome; compact uses NavigationBar. Missing parity: job badge/count appears only on bottom bar, not rail/sidebar.
- **Banners/ads placement & consent:** Offline and jobs banners are full-width above content (`app_shell.py:117-129`); ad slots collapse when ineligible (`banner_ad.py:27-52`). Consent is gathered before interstitial preload (`main.py:1043-1049`). Interstitial on natural result-exit boundary is a reasonable placement choice (`main.py:489-518`).
- **Brand header:** Clean brand+status+actions row with theme cycle, settings, and update CTA (`brand_header.py:32-118`). Could use stronger hierarchy/spacing system for desktop and accessibility labels.
- **Empty states:** Reusable centered pattern exists (`empty_state.py:11-38`); visually simple but not rich (no illustration/secondary guidance slots beyond action).
- **Job cards/status:** Card has clear status badge/progress/actions (`job_card.py:56-338`); jobs banner gives global running state (`jobs_banner.py:45-156`); tool row gives local running state (`tool_job_status.py:16-69`). Inconsistency: pause/resume appears in card/banner but not tool row; cancel semantics differ for record.
- **Option panel design:** Good progressive disclosure via `ExpansionTile` and "touched only" value model (`panel.py:39-137`, `coerce.py:45-86`). Search/scope controls are useful. For large schemas, all rows render at once and edits can be lost in key/value rows.
- **Update dialog:** Functional and safe link allowlist (`update_dialog.py:22-101`), but visually basic fixed-size dialog.
- **Desktop vs mobile adaptation:** Some responsive behavior exists (rail/sidebar/window class, adaptive sheet). Gaps: no desktop-specific command surfaces, no multi-pane jobs/detail view, no keyboard shortcuts, no wide-screen layout optimization for tool forms beyond centered content width.

## Dependency / Flet utilization

- **Used Flet/runtime features:** `@ft.component` component model (`app_shell.py`, cards/banners/header), `ft.use_state`/`ft.use_effect`/`ft.use_context` (`app_shell.py`, `panel.py`), `page.render` single-root mount (`main.py:1074-1096`), `page.run_task` for async/background UI work (`main.py` many), dialogs/snackbars (`main.py`, `update_dialog.py`), `SafeArea` (`app_shell.py`), `NavigationBar`/`NavigationRail` (`app_shell.py`, `adaptive_nav.py`), `ExpansionTile`, form controls (`encoder_options/*`), `Markdown` (`update_dialog.py`), service registration (`UrlLauncher`, `Clipboard`, `Wakelock`, `Connectivity`, permission/recorder services).
- **Flet-extensions/services used:** `flet_audio_recorder` (`main.py:36-42`, service registration), `flet_permission_handler` (`main.py:44-50`, `335-351`), connectivity/wakelock services (`main.py:307-380`), URL launcher/clipboard services (`main.py:296-306`), notifications via custom `JobNotificationService` (`main.py:353-365`, `700`, `744`). Ads/update/media/storage/engine are app services (not Flet extensions) wired through context.
- **Underused/missed Flet 1.1.2 opportunities:** no `PubSub`/shared reactive message bus (not required here), no `AnimatedSwitcher`/view transition polish, no `ResponsiveRow`/breakpoint layout primitives, no `SelectionArea` in text-heavy result/log surfaces, no `Tooltip`/semantics coverage on custom clickable containers (sidebar rows), no centralized theme-mode controller object beyond manual state+page sync, no use of `page.client_storage` (app uses custom storage service), no explicit keyboard shortcuts/focus management.
- **APIs to verify at runtime (not proven wrong by tests):** `page.show_dialog`/`page.pop_dialog`/`page.render`/`page.on_view_pop`/`page.views[0].can_pop` are used consistently in code/tests stubs but are version-sensitive in Flet; runtime smoke on Flet 1.1.2 is required. `BottomSheet` shown via `page.show_dialog` (`studio.py:197-203`) should be validated on device.

## Done well

- **Single-view shell architecture is coherent.** `app_shell.py` keeps one root view and swaps branches by state (`:236-395`), with explicit `ACTIVE_VIEWS` guard (`:51-68`) and tests pinning no-Router/no-back-stack (`tests/test_routes.py`).
- **Back navigation is mapped to in-app state instead of app exit.** Main and shell both defend against pop/exit (`main.py:983-1035`, `app_shell.py:318-327`).
- **Consent before ads preload is correctly ordered.** (`main.py:1043-1049`) and ad service tests cover consent gating (`tests/test_ad_service.py`).
- **Job queue semantics are solid and tested.** FIFO, cancel pending, cancel running, pause/resume, reconcile ignoring runner, shutdown cleanup (`services/job_queue.py`, `tests/test_job_queue.py`).
- **Thread-safety intent is documented and mostly followed.** Worker uses `object.__setattr__` for Job mutations; UI-thread publication goes through scheduled coroutines/state list replacement (`main.py:703-741`).
- **Defensive UI error handling.** Global error handler with throttling (`main.py:237-259`), safe lifecycle shutdown scheduling (`main.py:1015-1035`), defensive nav sync (`app_shell.py:303-310`).
- **Update link allowlist is a strong security control.** `is_allowed_launch_url` blocks non-https/non-project hosts (`components/update_dialog.py:22-75`, `tests/test_update_dialog.py`).
- **Encoder option model is cleanly separated.** Schema coercion/value storage/UI rows are split (`encoder_options/coerce.py`, `rows.py`, `panel.py`) with tests for wire format and control dispatch (`tests/test_encoder_option_panel.py`).
- **Good reuse primitives.** `chip_group`, `screen_header`, `adaptive_sheet`, `media_summary_card` centralize repeated UI patterns (`components/studio.py`).
- **Banner/component contracts are test-pinned.** Flet type contract and config contract tests exist for common footguns (`tests/test_flet_type_contract.py`, `tests/test_flet_config_contract.py`).

## Prioritized concrete recommendations

1. **Critical: fix progress queue wiring in `main.py`.**
   - Target: `main._post_progress`/`_drain_progress`/`_emit_progress`/shutdown (`:66-78`, `:676-701`, `:1018-1023`, `:1231-1240`).
   - Use one queue only (either make `_drain_progress` read `_PROGRESS_QUEUE`, or make `_emit_progress`/isolated bridge write `_progress_events`). Add a unit/integration test that a worker progress callback updates `job.progress` and triggers tray update.

2. **Critical: remove or wire process isolation deliberately.**
   - Target: `JOB_PROCESS_ISOLATION`, `_isolated_runner_factory`, `_execute_isolated` (`:64`, `:1185-1287`).
   - Either wire behind a config flag and test it, or delete until ready. Dead half-feature hides real behavior.

3. **High: make job terminal/progress state publication consistent across threads.**
   - Target: `_job_runner`, `_apply_run_fields`, `_drain_progress` (`:703-741`, `:82-125`).
   - Keep worker-thread mutation non-notifying, but publish snapshots on UI thread (e.g., schedule a coalesced `state.jobs = list(state.jobs)` / specific job refresh) when status/progress changes.

4. **High: respect `return_to` on completion or make completion navigation explicit by op.**
   - Target: `_finish_job_ui`/`start_job` (`:743-757`, `:828-860`).
   - For record/jobs started with `return_to`, consider returning to origin with a "View result" CTA/snackbar instead of forced `navigate("result")`.

5. **High: fix source-choice capability mapping.**
   - Target: `pick_media_for` (`:580-667`).
   - Allow Camera video mode for tools that accept video (`convert`, `audio`, `extract`, `probe` as appropriate) instead of photo-only fallback; keep tool-specific restrictions for compress/cut/filters.

6. **Medium: add eviction/size cap for thumbnail cache.**
   - Target: `studio.poster_bytes` / `_THUMB_CACHE` (`:42`, `:206-226`).
   - Use `functools.lru_cache`-style bounded cache or manual max entries.

7. **Medium: harden encoder option row editing state.**
   - Target: `ContainerOptionRows` (`panel.py:159-224`) and `_flags_row` (`rows.py:287-361`).
   - Add local controlled state + `on_change` for key/value rows, or force rerender on flags change/reset tick. Avoid losing typed-but-uncommitted input.

8. **Medium: unify progress clamping/formatting helpers.**
   - Target: `job_card.clamped_progress` (`job_card.py:39-49`) and `jobs_banner._clamped_pct` (`jobs_banner.py:32-42`).
   - Move to one shared util to prevent drift.

9. **Medium: improve adaptive nav status parity and accessibility.**
   - Target: `adaptive_nav.build_navigation_rail/build_sidebar` (`:58-152`), `app_shell._sync_chrome` (`:283-361`).
   - Add jobs badge/count indicator to rail/sidebar; consider semantic labels/focus styles for sidebar rows.

10. **Medium: reduce imperative view mutations / confirm Flet API contracts.**
    - Target: `main._mount_ui`/`page.views[0].can_pop` (`:1074-1114`), `app_shell._sync_chrome` (`:283-310`), `studio.adaptive_sheet` (`:188-203`).
    - Add runtime smoke tests for Flet 1.1.2 `show_dialog/pop_dialog/show_bottom_sheet/render/can_pop` behavior on desktop+Android.

11. **Low: clean dead code and small UX gaps.**
    - Target: `main._refresh_view` (`:670-674`), unused isolation symbols, string-based paused fallback (`job_card.py:120-129`, `jobs_banner.py:59-67`), no-feedback `delete_job/toggle_pause_job` misses (`main.py:794-906`).
    - Remove dead paths or wire them; add snackbars for missed actions where appropriate.

12. **Low: externalize/harden hardcoded UI constants.**
    - Target: window sizes (`main.py:273-277`), prune age (`:1091`), high-value ops (`:806-812`), widths/margins in shell/components.
    - Move to shared tokens/config where they represent product policy or layout system values.

## Evidence notes (selected)

- Progress queue mismatch: `src/main.py:66-78`, `676-701`, `1231-1240`.
- Isolation dead wiring: `src/main.py:64`, `739-742`, `1185-1287`.
- Return-to override: `src/main.py:828-860`, `743-757`.
- Consent before preload: `src/main.py:1043-1049`.
- Nav adaptive classes: `src/components/adaptive_nav.py:47-152`, `src/app_shell.py:328-361`.
- Jobs badge only bottom nav: `src/app_shell.py:176-207`; no badge in `adaptive_nav.py:58-152`.
- Update URL allowlist: `src/components/update_dialog.py:22-75`; tests `tests/test_update_dialog.py`.
- Encoder option coercion/reset model: `src/components/encoder_options/coerce.py:45-133`; `panel.py:71-146`; `rows.py:287-361`.
- Thumbnail cache unbounded: `src/components/studio.py:42`, `206-226`.
