# FFmpeg AV — UI/UX & Visual Design Audit (Flet 1.1.2 / Material 3)

**Scope:** exhaustive visual + interaction audit of the shipped Flutter/Flet UI, grounded in source and the `screenshots/` set.  
**Code read:** `src/core/theme.py`, `tokens.py`, `styles.py`, `constants.py`, `assets.py`; `src/app_shell.py`; `src/components/{adaptive_nav,studio,brand_header,empty_state,job_card,jobs_banner,tool_job_status,banner_ad,offline_banner,update_dialog,encoder_options/*}`; every screen under `src/screens/` (home, convert, compress, cut, join, extract, filters, audio, capture, streams, probe, result, history, settings, terminal, engine_info, onboarding, license_view).  
**Screenshots reviewed (by filename, representative set):** `home_light_mobile.png`, `home_dark_mobile.png`, `convert_formats_mobile.png`, `compress_targets_mobile.png`, `extract_tracks_mobile.png`, `filters_stack_mobile.png`, `audio_studio_mobile.png`, `cut_timeline_dark_mobile.png`, `join_clips_mobile.png`, `dossier_dark_mobile.png`, `streams_live_mobile.png`, `result_video_mobile.png`, `capture_mic_mobile.png`, `history_dark_mobile.png`, `settings_light_mobile.png`, plus `source_picker_mobile.png`, `result_audio_mobile.png`. (Note: image-binary rendering was not surfaced back through the Read tool in this session; critique below is anchored to the actual layout code that produces these screens and to the README-cited captures.)  
**API reference consulted:** `docs/research/apis/flet-controls.md` (Flet 1.1.2, 168 controls / 520 classes; confirmed controls: `NavigationBar/NavigationRail`, `SegmentedButton`, `Chip`, `ExpansionTile/ExpansionPanelList`, `AlertDialog/BottomSheet/SnackBar/Banner`, `Tabs/TabBar`, `SearchBar`, `Dropdown/DropdownM2`, `Slider/RangeSlider`, `ProgressBar/Ring`, `Card/Container/ListTile`, `Image`, `AnimatedSwitcher`, `Dismissible`, `DataTable`, `ContextMenu/MenuBar/PopupMenuButton`, `DatePicker/TimePicker`, `Cupertino*` adaptive family). `docs/research/apis/flet-runtime.md` exists in the vault.

---

## 1. Current design system audit

### 1.1 Palette (`core/theme.py`, `core/constants.py`)
- **Brand/core:** `PRIMARY=#3C8038` (FFmpeg green), `PRIMARY_DARK=#2E6B2A`, `PRIMARY_LIGHT=#5BA656`, `PRIMARY_CONTAINER_{DARK=#1E3E1C,LIGHT=#E2F4E0}`. Surfaces: dark `KIRI_DARK_BG=#0F1114`, `KIRI_DARK_2=#1A1D22`; light `#FAFAFA`. Accents: `ACCENT_BLUE/AMBER/RED/CYAN/PURPLE` (`theme.py:22-26`).
- **Status/special:** `SUCCESS_GREEN=#2E7D32`, `DANGER_RED=#D32F2F`, `BADGE_RUNNING_*`, `BADGE_ERROR_*`, `SCRIM_STRONG/SOFT`, `STAGE_BLACK=#000000`, `TERMINAL_BG_*`, `LOG_INK`, `DOT_INACTIVE_*` (`theme.py:28-45`).
- **Material 3 scheme:** real `ColorScheme` is built for light/dark (`AppTheme.get_light_theme/get_dark_theme`, `theme.py:51-136`) with `use_material3=True` and `color_scheme_seed=PRIMARY` (seed inert while scheme explicit — comment notes this). Dark scheme uses tuned roles (`primary=#7BC477`, containers, surface_container ladder `#090B0D..#2D333D`).
- **What works:** brand green is consistent; dark surfaces have a deliberate ladder; nav bar indicator uses the primary container (`NavigationBarTheme` in both themes). Status colors are centralized.
- **Inconsistencies / drift:**
  - **Two parallel color systems.** Screens/components mostly bypass `ft.Theme`/`ColorScheme` roles and hardcode hex tokens (`PRIMARY`, `TEXT_MUTED_*`, `KIRI_DARK_2`). Result: the Material theme exists but most UI is manually painted, so theme changes don’t flow uniformly (e.g. `card_container` uses `KIRI_DARK_2`/`KIRI_LIGHT_BG`, not `surfaceContainer*`).
  - **Hardcoded/one-off colors:** `history_screen.py:108,120` uses `color="#FFFFFF"` for dismiss background icons; `home_screen.py` builds `bgcolor=f"{color}22"` / border `f"{PRIMARY}55"` (alpha-by-string-concat, not `ft.Colors.with_opacity`); `adaptive_nav.py:70,138` uses `ft.Colors.with_opacity(0.2/0.12, PRIMARY)` (mixed idioms); `terminal_screen.py` mixes `TERMINAL_BG_*` with `LOG_INK`.
  - **`styles.status_badge` default** hardcodes dark container (`bg_color=PRIMARY_CONTAINER_DARK`, `styles.py:74-99`) — wrong in light mode unless caller overrides; `job_card` does override, but the default is a footgun.
  - **Muted text is custom** (`TEXT_MUTED_DARK=#8A92A0/LIGHT=#6B7280`) rather than `on_surface_variant`, so contrast is not role-guaranteed per-surface.
  - **Accent semantics are ad hoc.** Blue/amber/cyan/purple/red are assigned per tool/group by taste (home groups, result/status) with no documented semantic map (info vs warning vs media-kind).

### 1.2 Typography (`tokens.py`, usage)
- **Scale:** `FONT_2XS=10, XS=11, SM=12, MD=14, LG=16, XL=20, 2XL=24, 3XL=28` (`tokens.py:22-29`). Icons `16/20/24/32/48`.
- **Usage reality:** many screens ignore the scale and hardcode sizes/weights: `screen_header` uses `size=20` literal (`components/studio.py:171`); onboarding uses `FONT_2XL`/`FONT_MD`; result uses `FONT_LG/MD/SM/XS`; engine_info/terminal hardcode `size=12` monospace; home hero uses `size=44` icon and `FONT_LG` title.
- **No type roles.** There is no `display/headline/title/body/label` mapping (Material 3 type scale) and no `Theme.text_theme` customization. Weight is sprinkled (`W_500/600/BOLD/W_700`) inconsistently (`settings.py:284 "W_700"`, others `BOLD/W_600`).
- **Readability/density:** body copy is often `FONT_SM=12`/`FONT_XS=11` for dense metadata (dossier, chips, hints) — small on phone, especially for secondary text on tinted backgrounds. Several blocks use `max_lines=1 + ELLIPSIS` (file names) which is good, but long helper paragraphs (compress/audio/filters) wrap in narrow columns with no max line length.

### 1.3 Spacing, radius, elevation (`tokens.py`, `styles.py`)
- **Spacing:** 4/8/12/16/24/32 scale exists (`SPACE_2XS..2XL`) and is mostly used; but many literal paddings/margins remain (`Padding.symmetric(horizontal=SPACE_XS, vertical=SPACE_SM)`, `Margin.only(...)`, `padding=ft.Padding.only(left=SPACE_LG)` in dismiss bg `history_screen.py:113`).
- **Radius:** `8/12/16/24/999` tokens; cards default `RADIUS_LG=16` (`styles.card_container`). Actual use mixes `RADIUS_MD/LG`, `border_radius=12` literal (`tool_job_status.py:65`), and pill `999`.
- **Elevation/depth:** almost flat. `card_container` is a tinted `Container` with a 1px border, no shadow/elevation (`styles.py:38-46`). `Card`/`SurfaceTint`/Material elevation is not used. Hierarchy relies on border + slight surface tint only — modern but risks “grey boxes on grey” (especially dark mode).
- **Layout constants:** `BUTTON_H=48, STAGE_H=240, PREVIEW_SM_H=180, THUMB_STRIP_H=160, DIALOG_W/H` exist but are unevenly applied (most buttons hardcode `height=48` directly; `STAGE_H` used in result/cut/streams, but capture uses `STAGE_H`/custom).

### 1.4 Iconography
- **Set:** Material icons throughout (`ft.Icons.*`), generally rounded/outlined mix. Brand mark is SVG `icon.svg` tinted via `ft.Image(..., color=..., color_blend_mode=ft.BlendMode.SRC_IN)` (brand_header, onboarding, settings) — good and consistent.
- **Consistency:** mostly coherent (rounded for actions, outlined for some nav/states). Minor drift: a few filled vs rounded variants mixed per screen; tool tiles use colorful icons on tinted squares (good) but status/inline icons vary size (`12` in badge, `16/18/20/24/32/40/44/48`).
- **Semantics:** icons are decorative in most places; key affordances lack explicit `semantics_label` except onboarding hero (`onboarding_screen.py:150-162`) and a few tooltips.

### 1.5 Motion & feedback
- **Motion is minimal.** Real animations: onboarding dot `animate=ft.Animation(200, ft.AnimationCurve.EASE_OUT)` (`onboarding_screen.py:115`), sidebar width `animate=ft.Animation(ANIM_NORMAL, ft.AnimationCurve.EASE_OUT)` (`adaptive_nav.py:151`). Theme toggle swaps instantly (`main.py` / settings set `page.theme_mode` + `page.update()`).
- **Missing modern motion:** no `AnimatedSwitcher` for screen/state transitions, no `Hero` for media/result/poster, no page/route transition theming (`Theme.page_transitions_theme` not set), no animated progress reveal/morph, no shimmer/skeleton for probe/loading (just `ProgressRing`/text), no pressed-state elevation/scale beyond default ink.
- **Feedback:** `SnackBar` used for confirmations/errors; `ProgressBar/ProgressRing` for jobs; disabled buttons for gated actions. Good: destructive clear-history uses confirm dialog + UNDO snack (`history_screen.py`). Gaps: no haptic cues, no success celebration on result, no inline field validation styling beyond snack, no skeletons for thumbnails/dossier.

### 1.6 Theming / light+dark
- **Mechanism:** `AppTheme.get_light_theme/get_dark_theme` applied; `is_dark_mode()` resolves SYSTEM via `page.platform_brightness` (`theme.py:139-170`); theme cycled Dark→Light→System (`brand_header.py` / settings segmented button). Both persist.
- **Good:** dark palette is considered (not inverted light). `NavigationBarTheme` customized per mode.
- **Gaps:** no `Theme.text_theme`, `page_transitions_theme`, `scrollbar_theme`, `input_decoration_theme`, `chip_theme`, `slider_theme`, `snack_bar_theme`, `divider_theme` — controls fall to Material defaults, which clashes with the hand-tuned surfaces. Light mode cards use `KIRI_LIGHT_BG` (nearly page bg) with light border = low separation.

### 1.7 Accessibility (code-observable)
- **Positives:** many `tooltip`s (icon buttons, chips), `semantics_label` on onboarding hero/brand icon, `text_align`/wrapping in places, `SafeArea` for top inset, nav clearance spacer in scrolls.
- **Issues:** icon-only actions depend on tooltip (not always a sufficient accessible name on mobile); color-only status cues (green/amber/red badges + colored chips) with small text; `FONT_XS/2XS` (10-11px) used for critical metadata; contrast risk: muted text on tinted containers (`TEXT_MUTED_DARK #8A92A0` on `#1A1D22` is borderline for small text), amber/red text on tinted chips; no explicit focus order/keyboard traversal design; `Dismissible` delete background has icon but no text label (`history_screen.py:103-133`); charts/imagery have no alt semantics; no minimum touch-target audit (some icon buttons default 40 but dense rows exist).

### 1.8 Platform adaptation
- **Good foundations:** single-view shell with manual nav stack (no Navigator underflow, `app_shell.py` docstring), `window_class` breakpoints (compact/medium/expanded, `adaptive_nav.py:47-55`), compact=bottom `NavigationBar` / medium=`NavigationRail` / expanded=collapsible sidebar (`app_shell.py:339-381`), content max width capped (`CONTENT_MAX_W=1100`), `ResponsiveRow` for home tool grid, `ListView` scroll + bottom clearance spacer (`home_screen.py:292-296`).
- **Gaps:** tool screens are all single-column `ListView` even on desktop (no two-pane master/detail, no side inspector for probe/result, no wider form layout) — expanded window just centers a narrow column. No keyboard shortcuts / `MenuBar` / `ContextMenu` surfaced for desktop. No pointer/hover affordances. File workflows assume mobile pickers; drag-drop not evident.

---

## 2. Screen-by-screen UX / visual critique

### Home / dashboard (`screens/home_screen.py`, screenshot `home_light_mobile.png`, `home_dark_mobile.png`)
- **Purpose:** front door — pick media, jump to a tool, see recent jobs.
- **Layout:** hero “Choose media to begin” card (tinted green, dashed-feel border) + source row (Files/Camera/Mic/Stream icon buttons) + engine status line + “Tools” grouped by intent (Create/Shape/Analyze/Capture) in `ResponsiveRow` tiles + `BannerAdView` + Recent Jobs.
- **Strengths:** clear single primary CTA; tools grouped by intent (better than flat alphabet); adaptive grid cols (`xs:12 sm:6 md:4 lg:3`); recent jobs reuse `job_card_view`; ad slot isolated.
- **Friction / visual issues:** hero is a big empty tinted box — feels like a placeholder, not a premium “drop zone”; source row icons are small/low-contrast labels (`FONT_XS` muted) and look like secondary debris under the hero. Tool cards are uniform grey bordered boxes with small colored icon + 2-line description — visually monotonous, low information scent (no counts/capability badges/recent use). “Tools” section header (`section_header`) repeats “Grouped by what you want to do” but the grouping is already obvious; redundant copy. The engine status is a tiny muted line (“Probing…”/ready) — easy to miss, yet it gates Start elsewhere. Recent Jobs collapses to an empty-state card that restates the hero CTA. No search/quick-jump (8+ tools). No “continue last job / resume draft”.

### Convert (`screens/convert_screen.py`, `convert_formats_mobile.png`)
- **Purpose:** transcode container/codec/quality/resolution.
- **Layout:** header + media summary card + format chips (`chip_group`) + container `Dropdown` + video codec dropdown (hidden for image/audio) + CRF slider + resolution dropdown + advanced encoder `ExpansionTile` + muxer rows + Start.
- **Strengths:** capability-gated codecs/containers (wheel-measured, not hardcoded lists); media summary card gives context; pair-compatibility reason blocks Start; presets (`_apply_preset` web/chat/archive).
- **Friction:** form is a long undifferentiated stack of “section_header + control” blocks — no visual grouping into cards/steps, so it reads like a settings dump. `Dropdown` for container/codec feels dated and hides options; chips/dropdown mixed idiom. CRF shows a raw number (`Quality (CRF) — lower is sharper • 23`) — expert jargon, no visual quality/size hint. Resolution dropdown repeats “(1920x1080)”. “Advanced encoder settings” exposes a huge schema panel (good power) but is visually heavy and undiscoverable. No output estimate, no before/after summary, no preset gallery with recognizable targets (Social/Archive/Original/Audio-only) as primary choices.

### Compress (`screens/compress_screen.py`, `compress_targets_mobile.png`)
- **Purpose:** hit a target size.
- **Layout:** header + summary (with target chip) + job row + codec chips + advanced panel + muxer rows + kind gate + preset chips (WhatsApp/Discord/Email/Small) + size `Slider` + before/after summary card + Start.
- **Strengths:** clearest task framing of all tools (target-size mental model); presets map to real-world intents; before/after estimate with savings %; kind gate message is plain.
- **Friction:** codec chips + advanced encoder panel + muxer rows appear before the main task (target) — cognitive load inversion; users want “how small?” first. Slider is continuous 2-80 MB but label is small; no visual gauge of “will fit”. Estimate text is dense/small (`FONT_XS` muted). Two separate status concepts (probing ring, running job row) stack.

### Cut (`screens/cut_screen.py`, `cut_timeline_dark_mobile.png`)
- **Purpose:** trim with preview.
- **Layout:** header + summary + trim bounds card (START/CLIP LENGTH/END) + live video scrub preview + thumbnail strip + `RangeSlider` + mode (Stream Copy / Frame-accurate) + (re-encode options) + Start.
- **Strengths:** the most “editor-like” screen — has a real timeline mental model (bounds, thumbs, range slider, keyframes, scrub preview). Copy vs re-encode explained.
- **Friction/visual:** preview is a dark box; thumb strip/keyframe markers are functional but small. RangeSlider handles on mobile are fiddly for precise trim (no nudge +/- buttons, no timecode text fields). Mode choice is chips but consequences (speed/accuracy) could be clearer. No waveform for audio. The “Verify frame”/scrub affordances are buried.

### Join (`screens/join_screen.py`, `join_clips_mobile.png`)
- **Purpose:** merge clips in order.
- **Layout:** header + “Files to Join” + Add Files + list of clip cards with up/down/remove + output options (container, transition cut/crossfade, fade) + codec + Start.
- **Strengths:** explicit ordering (deterministic up/down, not drag); clip cards show duration/size; crossfade gate reasoned (`_crossfade_reason`); per-file probe.
- **Friction:** no drag-reorder (`ReorderableListView`/`ReorderableDragHandle` exist in 1.1.2 but unused); no thumbnails per clip; no total timeline preview; add-flow errors surface as snacks (easy to miss). “Join {n} clips” summary is plain. Transition options (cut/crossfade) are underexplained visually.

### Extract (`screens/extract_screen.py`, `extract_tracks_mobile.png`)
- **Purpose:** pull audio/frames/GIF/subtitles.
- **Layout:** mode chips (gated) + per-mode controls (audio format/bitrate, frame count/mode, GIF fps/width/duration/start/palette/dither/loop, subtitles format/stream/action/shift) + encoder options + Start.
- **Strengths:** mode availability derived from real media/engine (disabled with reason) — excellent honesty; rich GIF/subtitle options; lossless-aware.
- **Friction:** mode switch changes the whole form below (jarring, no transition); GIF controls are a long slider stack with technical terms (palette/dither/loop) and no live preview. Frames “stills vs sheet” needs visual explanation. Subtitle burn/extract split is compact but easy to miss.

### Filters (`screens/filters_screen.py`, `filters_stack_mobile.png`)
- **Purpose:** speed/volume/rotation/crop/scale/EQ/denoise/sharpen/watermark.
- **Layout:** header + summary + job row + availability warning + speed chips + volume slider + rotation chips + crop/scale + brightness/contrast/sat sliders + denoise/sharpen + watermark picker/position/size + Start.
- **Strengths:** capability-gated per filter (missing filter hidden with note); prunes gated-off params so history is honest; watermark position preset.
- **Friction:** longest, most form-like screen — a wall of sliders with no preview, no before/after, no reset-per-section, no numeric readout affordance beyond label. “Playback Speed” chips and sliders mixed; EQ has three unlabeled-feel sliders in sequence. Watermark flow is opaque (pick image, then position/scale) with no thumbnail of chosen watermark. No video preview canvas; user edits blind.

### Audio Studio (`screens/audio_screen.py`, `audio_studio_mobile.png`)
- **Purpose:** loudness master / format / resample / gain-fades.
- **Layout:** header + summary + job row + kind gate + audition player (tempo/pan) + loudness preset chips + gain/fade sliders + channel layout + sample rate + format + encoder options + muxer rows + bitrate + Start.
- **Strengths:** loudness presets mapped to real targets (YouTube/Podcast/Broadcast) — good domain language; audition before encode; gain/fade explicit.
- **Friction:** audition block is visually busy (play + tempo slider + pan chips) and competes with master controls. “Pan L/C/R” for audition is ambiguous (preview pan vs output). Format/bitrate/advanced panels stack deep; no output loudness/format summary card. Like others, long single column.

### Capture (`screens/capture_screen.py`, `capture_mic_mobile.png`)
- **Purpose:** camera photo/video or mic recording into pipeline.
- **Layout:** mode switch (photo/video/mic), camera preview/stage, capture controls, mic device/codec/DSP options, after-capture card.
- **Strengths:** honest platform gating (desktop fallback); permission rationale flow; live camera with torch/lens/zoom/quality when supported; mic records to file with format presets.
- **Friction:** control-dense (mode + camera controls + zoom + quality + mic DSP/codec/device) — mobile ergonomics risk, many small toggles. After-capture handoff card competes with “return to tool” routing. No capture gallery/history strip. No visual recording meter/waveform (noted in code: no PCM stream wired).

### Streams (`screens/streams_screen.py`, `streams_live_mobile.png`)
- **Purpose:** watch live HTTP/HLS and record.
- **Layout:** URL field + Check size + format chips + duration chips + live player stage + record/stop controls + preflight/cap card.
- **Strengths:** strong “stage is the tool” model (paste-to-play, live preview, record beside player); cap/preflight honesty; REC pill over video; Stop keeps capture.
- **Friction:** URL entry is bare (no recent URLs, no paste button affordance, no validation state beyond enable/disable); preflight/cap messaging is wordy; stage empty state is plain. No stream metadata (resolution/codec/bitrate) surfaced once playing.

### Probe / Media Dossier (`screens/probe_screen.py`, `dossier_dark_mobile.png`)
- **Purpose:** inspect streams/metadata/chapters; remux copy.
- **Layout:** header + poster + general specs card + stream cards (toggles/language) + attachments extract + metadata tags editor `ExpansionTile` + chapters editor `ExpansionTile` + save-copy options (container/faststart/rotation) + raw diagnostics monospace + actions.
- **Strengths:** the richest information screen; real stream disposition/language/rotation; editable metadata/chapters; remux with stream selection; share report. This is closest to exposing av’s surface.
- **Friction:** visually dense and developer-shaped (raw diagnostics dump, key/value tag rows, chapter start/end numeric fields). Stream cards are uniform; no color coding per type legend beyond icon tint. Editors are powerful but form-heavy on mobile. No quick “copy value”, no tree overview, no side-by-side compare.

### Result (`screens/result_screen.py`, `result_video_mobile.png`, `result_audio_mobile.png`)
- **Purpose:** preview output, compare, save/share.
- **Layout:** preview (video with Output/Original segmented + fullscreen, or audio player, or image) + output stats card (sizes/delta) + Save/Share + Open Folder/Copy Command + Return.
- **Strengths:** compare toggle (Output/Original) is a great UX touch; audio player with seek/loop/duration; shows size delta; copy ffmpeg command (power user). Honest fallback when preview unavailable.
- **Friction:** success moment is under-celebrated (plain “Output File / COMPLETED” card). No thumbnail/poster hero, no share targets, no “open in…” / “re-run with tweaks”. Actions are a stack of equal-weight buttons; primary next action unclear (Save vs Share vs Return). Compare is only segmented toggle (no swipe/slider compare).

### History / Jobs (`screens/history_screen.py`, `history_dark_mobile.png`)
- **Purpose:** queue + past jobs.
- **Layout:** header (count, Clear All) + search field + Now Processing section + dismissible job cards + empty state.
- **Strengths:** swipe-to-delete with UNDO; search/filter; separates active vs history; destructive clear confirms and states scope.
- **Friction:** search is plain `TextField` (not `SearchBar` control). Job cards carry lots of small text and many icon buttons when completed/running (share/save/view/delete/retry/pause/cancel) — cramped on mobile. No grouping by date, no status filter chips, no bulk actions, no thumbnails. “History & Jobs” mixes two mental models in one tab.

### Settings (`screens/settings_screen.py`, `settings_light_mobile.png`)
- **Purpose:** preferences, storage, notifications, diagnostics, licenses, about.
- **Layout:** stacked section cards: Appearance (segmented), Performance (switch), Storage & Cache, Max stream download, Notifications, Diagnostics (activity/engine info/self-test), About + links/licenses.
- **Strengths:** self-test and engine inspector are valuable/power-user-honest; cache shows size; HLS cap editable; license viewer.
- **Friction:** long scroll of similar-looking bordered cards; low visual hierarchy between “normal setting” and “diagnostic/power” areas. About duplicates version/update entry points. Engine counts/subtitles small/muted. No icons grouping by category beyond row icons; no danger styling for destructive cache clear.

### Terminal (`screens/terminal_screen.py`)
- **Purpose:** expert ffmpeg command entry.
- **Layout:** back row + banner card (mode chip “Expert / AI locked”, help) + command section (multiline field, Run) + history chips + pending plan confirm card + output log.
- **Strengths:** honest plan/confirm model; locked AI mode explained (not dead-end); history; monospace log; validates against real build.
- **Friction:** visually developer-terminal (black-ish log, monospace, dense). “AI — locked” is a small text button easy to miss/misread. Multiline field + Run + plan card flow is cognitively heavy on mobile. No command templates/examples picker (only help dialog text).

### Engine Info (`screens/engine_info_screen.py`)
- **Purpose:** capability report.
- **Layout:** back row + header + card with progress/text report + Refresh.
- **Strengths:** simple, honest.
- **Friction:** raw monospace dump — not scannable; no sections, no search/filter, no copy/share. Duplicates Settings “Open Engine Inspector”.

### Onboarding (`screens/onboarding_screen.py`)
- **Purpose:** intro + explicit terms consent.
- **Layout:** swipeable slide (hero icon, title, description), dots, Back/Continue/Get Started + terms checkbox on last slide.
- **Strengths:** explicit consent (no skip) — legally/ethically correct; swipe + dots; brand SVG hero; scroll-safe.
- **Friction:** only 3 generic slides, no product preview/screenshots, no capability showcase. Visually plain (centered text on blank surface). Dots are tappable but tiny.

### Auxiliary: license (`license_view.py`), dialogs/sheets (`update_dialog`, `components/studio.adaptive_sheet`)
- License view is a functional text/expansion list (developer-appropriate). `adaptive_sheet` correctly switches BottomSheet (phone) vs AlertDialog (desktop) — good pattern, underused elsewhere. Update dialog renders markdown; link allowlist is good.

---

## 3. Information architecture & navigation assessment

### Current IA
- **Top-level tabs (3):** Home / Jobs / Settings (`AppShell._TAB_NAMES`, bottom bar on compact; rail/sidebar on wider). Jobs tab = History screen (`app_shell.py:332-338`).
- **Tool views (routed, not tabs):** convert, compress, cut, extract, filters, audio, probe (Dossier), engine_info, result, capture, streams, join, terminal (`ACTIVE_VIEWS`).
- **Entry model:** Home hero -> file picker -> tool; tool tiles either open directly (capture/streams/join/engine_info) or request media then route to tool; result is a terminal destination; onboarding gates first run.
- **State coupling:** `app_state.current_media_path/info` is a single global “current media” (shared across tools) — simple but brittle for multi-file tasks (Join correctly owns a local list; others assume one file).

### What works
- Grouping on Home by intent (Create/Shape/Analyze/Capture) is the right instinct.
- Adaptive nav (bar/rail/sidebar) is structurally sound.
- System back mapping is careful (`_system_back`).

### Problems
- **Tool discovery is shallow but taxonomy is muddled.** “Analyze” mixes Extract/Dossier/Engine (different mental models). Capture/Streams separated but both are “acquire”. Terminal is undiscoverable (no Home entry, only route). Engine Info appears as both a tool tile and Settings action.
- **The app exposes engine power (encoder options, muxer options, remux, stream disposition, metadata/chapters) but hides it behind generic long forms.** Power users can’t see “everything av can do”; casual users drown in options.
- **Single-file assumption vs real workflows.** No project/session, no “current media” persistent header across tools, no queue-of-intents. Join is an exception; batch/compare/export presets absent.
- **Jobs/History conflation.** One tab for active queue + history; notifications banner also jumps there. Status is fragmented (banner, per-screen `tool_job_row`, jobs tab).
- **No global search/command palette.** 12+ destinations + growing av surface needs quick find.

### Proposed IA / navigation (mobile + desktop)

**Navigation model (adaptive):**
- **Mobile compact (<=599dp):** `NavigationBar` with 4 destinations max: **Home**, **Tools** (or **Studio**), **Jobs**, **Settings**. Keep bottom bar; use `ft.FloatingActionButton` (or primary hero) for “Import/Capture”. Avoid 5+ tabs.
- **Medium/Expanded (>=600dp):** `NavigationRail` (extended when wide) / collapsible sidebar (existing pattern) with sections: *Studio* (Home, Library/Recents), *Create* (Convert, Compress, Cut, Join), *Enhance* (Filters, Audio), *Inspect* (Dossier, Extract, Streams), *Capture* (Camera/Mic), *System* (Jobs, Settings, Engine/Terminal). Rail labels on medium; full sidebar on expanded.
- **Secondary navigation:** inside a tool, use top `AppBar`-style header (back + title + context actions) and `TabBar`/`SegmentedButton` for sub-modes (already partially used) — but make modes real tabs where content is large (Extract modes; Dossier tabs).

**Product IA (map to real jobs):**
1. **Home / Studio** — “New” (import file / capture / URL / recent) + recent projects/jobs + suggested actions for last media.
2. **Media workspace (contextual):** when media is loaded, show a persistent media header (poster, name, key facts, change) and action chips: Convert / Compress / Trim / Filters / Audio / Extract / Inspect. This makes “media in → transform” explicit.
3. **Tools catalog** (searchable) — every capability, searchable by task (“make GIF”, “remove audio”, “normalize loudness”, “burn subtitles”, “remux”).
4. **Jobs** — active queue + history, filterable.
5. **Inspect / Engine** — Dossier + Engine capabilities + Terminal (advanced) as one “Under the hood” area.
6. **Settings**.

**How to expose every av ability without a wall of knobs (progressive disclosure):**
- **Layer 0 (preset cards):** task-first choices (“WhatsApp 16 MB”, “YouTube 1080p”, “Podcast -16 LUFS”, “GIF preview”). 1 tap.
- **Layer 1 (essentials):** 3-5 primary controls visible (format, quality/size, key toggle) in a “Quick” panel.
- **Layer 2 (Advanced, collapsed):** grouped accordions (`ExpansionTile`/`ExpansionPanelList`) by category (Video / Audio / Container / Metadata / Filters) — default collapsed, remember per tool.
- **Layer 3 (All options / Expert):** the existing capability-driven `EncoderOptionPanel` + muxer rows + Terminal command preview; searchable. Label as “All encoder options (from this build)”.
- **Cross-cutting:** “Command preview” (show ffmpeg/av plan) on advanced screens; “Reset to recommended”; per-control help tooltip.
- **Routing rule:** never show a control the probed engine/media cannot support (already mostly done) — but present disabled-with-reason inline, not only at Start.


## 4. Concrete modern design direction (implementable in Flet 1.1.2)

### 4.1 Named visual concept
**“Signal Studio”** — a dark-first, cinema-clean media workshop with FFmpeg green as the signal color. Metaphor: *a calibrated monitor in a small studio* (deep neutrals, crisp type, green = active/safe/ready, amber = processing, red = destructive/live). Modern, not neon; confident, not skeuomorphic. Light mode is the same system on “paper” surfaces (warm off-white, not pure clinical white).

### 4.2 Refined design tokens (proposed)

**Color roles (map to `ft.Theme` / `ColorScheme` + a small app token layer):**
| Role | Dark | Light | Use |
|---|---|---|---|
| `primary` | `#7ED37A` (lifted green for contrast) | `#2F7D2F` | key actions, active nav, progress |
| `onPrimary` | `#062107` | `#FFFFFF` | text on filled primary |
| `primaryContainer` | `#1C3A1A` | `#DDF3D8` | selected chips, tinted hero |
| `surface` | `#0E1116` | `#F7F8F6` | page bg |
| `surfaceContainerLow` | `#15181D` | `#F1F3F0` | cards |
| `surfaceContainerHigh` | `#1E232B` | `#E8EBE7` | raised/inputs |
| `outline` | `#2B323C` | `#D6DDD4` | borders/dividers |
| `onSurface` | `#EDF1EC` | `#161A16` | primary text |
| `onSurfaceVariant` | `#A7B1A7` | `#566156` | secondary text (>=4.5:1 on surfaces) |
| `error` | `#FF8A80` / container `#5C1A18` | `#C62828` | errors/destructive |
| `warning` (custom token) | `#F6C76A` | `#A76A00` | running/attention |
| `info` | `#7CC7F6` | `#1565A0` | inspect/metadata |
| `mediaAccent` | `#7C8CFF` | `#4B5BD6` | audio/capture accent sparingly |

Implementation: keep `core/theme.py` as the single source but **drive components from theme roles** (`Theme.color_scheme` / `ft.Colors` role lookups) instead of hex constants per widget. Keep a tiny `AppColors` extension only for warning/info/media semantics (or map to `tertiary/secondary`). Replace alpha-string hacks with `ft.Colors.with_opacity()`.

**Typography (Material 3 roles, set via `Theme.text_theme` / `TextTheme`):**
- Display/headline not used; keep compact.
- `titleLarge` 22/600 (screen title), `titleMedium` 16/600 (section/card), `bodyMedium` 14/400 (body), `bodySmall` 12/400 (supporting), `labelLarge` 14/600 (buttons), `labelMedium` 12/500 (chips/meta).
- Monospace only for logs/commands/raw metadata (`font_family="monospace"` or `ft.TextThemeStyle` override) — never for UI labels.
- Minimum body/supporting on mobile: 12px only for tertiary metadata; actionable text >=14px.

**Spacing/radius/elevation:**
- Spacing scale keep 4/8/12/16/24/32/40. Add `SPACE_3XL=40` for page sections.
- Radius: 12 (inputs/chips), 16 (cards), 24 (hero/sheets), pill for badges/buttons where appropriate.
- Elevation: level 0 default (bordered), level 1 for active/hovered card (`surfaceContainerHigh` + subtle shadow), level 2 for dialogs/bottom sheets. In Flet: `Container(shadow=ft.BoxShadow(...), bgcolor=surfaceContainer*)` or `Card(elevation=...)` selectively.

**Motion (Flet-real):**
- Durations: fast 120ms (state), standard 200ms (expand), emphasized 320ms (screen/hero). Curves: `EASE_OUT`, `EASE_IN_OUT`.
- Use `ft.Animation` on containers, `AnimatedSwitcher` for content swaps, `PageTransitionTheme` (`CUPERTINO`/`FADE_UPWARDS` as fit) in `Theme`, `expand`/`opacity` animated toggles. Respect reduced motion by disabling nonessential animations when platform signals (if exposed) / keep subtle.

### 4.3 Component patterns (Flet controls to standardize)
- **App scaffolding:** `ft.SafeArea` + `NavigationBar` (compact) / `NavigationRail` (medium) / custom collapsible sidebar (expanded) — keep, but drive colors from theme. Consider `ft.AppBar` inside views for tool headers (or keep custom header but align metrics).
- **Primary CTA:** `ft.FilledButton` (primary action) + `ft.OutlinedButton` (secondary) + `ft.TextButton` (tertiary). One primary per screen section.
- **Cards:** `ft.Card` or `card_container` restyled to use surface roles; `ft.ListTile` for rows (jobs, settings, stream entries) to get consistent leading/trailing layout.
- **Selection:** `ft.SegmentedButton` for 2-5 mutually-exclusive modes (output format, mode, compare). `ft.Chip` (filter/select) for tag-like multi/single sets but limit row length; use `ft.Dropdown`/`DropdownM2` for long enumerations (codecs/containers) with search-like affordance where possible.
- **Progressive disclosure:** `ft.ExpansionTile` / `ExpansionPanelList` for “Advanced settings”, “Metadata”, “Raw diagnostics”. Default collapsed.
- **Forms:** group into “Setting cards” (title, description, control). Use `ft.Slider` with value label + optional numeric `TextField` for precision (time/CRF/bitrate).
- **Feedback:** `ft.SnackBar` (transient), `ft.Banner` (persistent inline warning like offline/probe), `ft.AlertDialog` (confirm destructive), `ft.BottomSheet` (mobile action sheets/pickers) via existing `adaptive_sheet`.
- **Media preview:** `ft.Image` poster, `Video`/`Audio` players, `ft.Stack` overlay for REC/controls, `ft.Container(clip_behavior=ClipBehavior.ANTI_ALIAS)`.
- **Empty/loading:** skeleton `Container` placeholders + `ft.ProgressRing/Bar`; `empty_state_view` upgraded with action hierarchy.
- **Data display:** `ft.DataTable` for stream/codec matrices (desktop) with `ListTile` fallback on mobile; `ft.Tabs` for Dossier sections.
- **Menus (desktop):** `ft.PopupMenuButton` / `ft.ContextMenu` for job actions (save/share/copy command/delete) to declutter cards.

### 4.4 Screen-level wireframe/layout proposals (ASCII)

**Home (compact mobile)**
```
[SafeArea]
[ Brand  FFmpeg AV            (Update) (Theme) (Gear) ]
[ Offline banner? ][ Jobs banner: "Processing Convert: foo.mp4  42% [||][x]" ]
┌──────────────────────────────────────────────────────┐
│  IMPORT MEDIA (hero card, primaryContainer tint)     │
│  [ +  Choose a file ]  "video, audio, image"         │
│  ( Files ) ( Camera ) ( Mic ) ( Stream )   status ●  │
└──────────────────────────────────────────────────────┘
Recent / Continue
[thumb] beach.mp4  1080p·H264·12MB   [Convert again >]
Tools  [Search 🔎]
[Create]  [Convert] [Compress]
          [Trim]    [Join]
[Enhance] [Filters] [Audio]
[Inspect] [Dossier] [Extract] [Streams]
[ Engine capabilities > ]
Recent jobs (2)                               [See all]
[ job card ... ]
[ bottom spacer for nav ]
[Bottom NavigationBar: Home | Jobs | Settings]
```

**Home (expanded desktop)**
```
[Sidebar: Logo/Studio | Home | Convert.. | Jobs | Settings | collapse]
[Header: Import media / Search command palette]
[Hero left (import + drop) | Right: engine status + recent media]
[Tool catalog grid 3-4 cols, grouped sections]
[Recent jobs table/list]
```

**Tool screen pattern (Convert/Compress/Audio/…)**
```
[← Convert]  [media name]                     [Change]
┌ Media summary: [poster] beach.mp4  00:42  1080p  48MB ┐
│ Mode/Preset (SegmentedButton / preset cards)          │
│  [Social] [High quality] [Small file] [Custom]        │
├─ Essentials card ─────────────────────────────────────┤
│ Format  [MP4 ▾]   Video [H264 ▾]  Audio [AAC ▾]      │
│ Quality CRF  [----o------] 23  "Balanced"             │
│ Resolution  [Original ▾]                              │
├─ ▸ Advanced (encoder options, muxer, metadata)        │
├─ ▸ Command / plan preview                             │
└───────────────────────────────────────────────────────┘
[Estimated output ~18MB • MP4/H264+AAC]  [Start Convert]
```

**Cut (timeline-first)**
```
[← Trim] beach.mp4
[Video preview stage 16:9]
[thumbnail strip with keyframe markers]
00:12.4 [====|---------|====] 01:08.0   Duration 00:55.6
[Start -0.1 +0.1] [End -0.1 +0.1] [Split at playhead]
Mode: (• Stream copy fast) ( ) Frame-accurate
[▸ Re-encode options]
[Export trim]
```

**Dossier (Inspect)**
```
[← Media Dossier]  [Share report] [Change]
[Poster]  beach.mp4  MP4  48MB  00:42  8.2 Mbps
Tabs: [Overview] [Streams] [Metadata] [Chapters] [Raw]
Streams: (ListTile/DataTable)
 #0 VIDEO h264  1920x1080 30fps  [kept ✓] [lang ▾]
 #1 AUDIO aac   stereo 48kHz     [kept ✓]
Actions: [Save streams copy] [Extract attachments]
```

**Result (success moment)**
```
[✓ Export complete]            [Open folder] [Copy cmd]
[Preview / Compare: Output | Original]
┌ Result card: beach_converted.mp4  18.2 MB  ↓62%  MP4/H264  ┐
[Save to device]  [Share]  [Open in tool ▾]  [Done]
```

### 4.5 Signature interactions/animations (Flet 1.1.2)
- **State/mode swap:** `ft.AnimatedSwitcher(content=..., transition=ft.AnimatedSwitcherTransition.FADE, duration=200, reverse_duration=120)` when switching Extract mode / result compare / onboarding slide content.
- **Hero media:** `ft.Hero(tag=f"media-{path}", content=Image/thumbnail)` from summary card to result/dossier preview (supported in 1.1.2 core).
- **Bottom sheets:** use existing `adaptive_sheet` for mobile pickers (codec chooser, preset picker, stream actions, “open in tool”). `BottomSheet(show_drag_handle=True)` already used.
- **Progress:** `ft.ProgressBar` with animated value + `ft.ProgressRing` for indeterminate; animate job card state color via `AnimatedSwitcher` or container `animate`.
- **Job completion:** small celebratory check (animated scale/opacity via `Container.animate_scale/animate_opacity` or `AnimatedSwitcher`) — no confetti needed.
- **Reorder clips:** `ft.ReorderableListView` + `ft.ReorderableDragHandle` for Join (controls exist in 1.1.2) replacing up/down buttons on mobile.
- **Context actions:** `ft.ContextMenu` / `ft.PopupMenuButton` on job cards and dossier values (copy, share, reveal).
- **Nav transitions:** set `Theme.page_transitions_theme` (platform-adaptive). Within single-view shell, animate body content swap with `AnimatedSwitcher`.
- **Chips/filters:** `ft.Chip` selected animation is native; keep.

### 4.6 Concrete Flet 1.1.2 controls/properties to use
- **Navigation/layout:** `NavigationBar`(+`NavigationBarDestination`, `label_behavior`), `NavigationRail`/`NavigationRailDestination`(extended on wide), `SafeArea`, `ResponsiveRow`, `Row/Column/Stack/Container`, `ListView`, `ExpansionTile`/`ExpansionPanelList`, `Divider/VerticalDivider`, `Tabs`/`TabBar`/`TabBarView` for dossier sub-sections.
- **Inputs:** `SegmentedButton`+`Segment` (modes), `Dropdown`/`DropdownM2` (long lists), `TextField` (URL/timecode), `Slider`/`RangeSlider`(label, divisions), `Switch`, `Checkbox`, `Chip`, `SearchBar` (tool/codec search), `FilledButton/OutlinedButton/TextButton/IconButton/FloatingActionButton`.
- **Display/feedback:** `Card`, `ListTile`, `Image`(fit, border_radius, color_blend_mode), `ProgressBar`/`ProgressRing`, `SnackBar`(+`SnackBarAction`), `Banner`, `AlertDialog`, `BottomSheet`, `Badge`, `Tooltip`, `Markdown`, `SelectionArea`, `DataTable`(desktop), `Text`(theme styles).
- **Motion:** `AnimatedSwitcher`, `Hero`, `Animation`/`animate_*` on `Container`, `theme.page_transitions_theme`.
- **Utility:** `ContextMenu`/`PopupMenuButton`/`MenuBar` (desktop), `Clipboard`, `FilePicker`, `Dismissible` (keep, add label), `ShaderMask`/`Shimmer` (loading polish, optional).
- **Theming API:** `ft.Theme(color_scheme=..., text_theme=..., navigation_bar_theme=..., page_transitions_theme=..., use_material3=True)`.
- **Constraints:** keep single-view shell (no `page.views` push) — Flet 1.1.2 supports it but the code intentionally avoids Navigator underflow; preserve Python `@ft.component`/observable state model.


## 5. Per-screen redesign recommendations (prioritized)

**Priority legend:** P0 = trust/clarity/usability or “looks broken”; P1 = major perceived-quality lift; P2 = polish/delight.

### Home (`home_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Make the hero a real import surface (stateful: empty / probing / ready) with one unmissable primary action and secondary sources. | `Container` hero with `FilledButton("Choose file")`, secondary `OutlinedButton`/icon row for Camera/Mic/Stream; show engine-ready chip (`status_badge`/`Chip`) not muted sentence. |
| P0 | Reduce card sameness; add information scent (what it does / key capability). | Tool tiles: include 1-line capability hint (e.g. “H264 · MP4 · GIF”) or “works on video”; use `ListTile`-like structure inside card; keep `ResponsiveRow`. |
| P1 | Add “Recent media” (last opened) + “Continue” distinct from “Recent jobs”. | Horizontal `Row(scroll=AUTO)` of poster cards (`Image` + name) using `poster_bytes`. |
| P1 | Add tool search/filter (client-side). | `SearchBar` or `TextField(prefix_icon=SEARCH)` filtering tool groups. |
| P2 | Subtle `AnimatedSwitcher` when recent jobs appear; `Hero` from poster to tool. | `AnimatedSwitcher`, `Hero`. |

### Convert (`convert_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Reorder: Preset/goal first, essentials second, advanced collapsed. | `SegmentedButton` for presets (Web/Chat/Archive/Custom); essentials card; `ExpansionTile("Advanced encoder settings")` collapsed (already exists) moved below. |
| P0 | Replace raw CRF jargon with human label + numeric. | `Slider` plus `Text` mapping (Smaller↔Sharper) and numeric readout; keep exact CRF in advanced. |
| P1 | Group Format/Video/Audio into one “Output” card; use `Dropdown` consistently; show compatibility inline. | `card_container`/`Card` section; inline warning `Banner`/`Text` for `start_blocked_reason` near controls (not only at Start). |
| P1 | Show output summary before Start. | Summary row: container, codecs, resolution, est. note. |
| P2 | Command/plan preview (read-only). | `ExpansionTile("Command preview")` with `Text(monospaced, selectable=True)`. |

### Compress (`compress_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Move codec/advanced below target controls. | Order: target preset chips → size slider → estimate card → (Advanced: codec/muxer) → Start. |
| P0 | Make “fits?” unmistakable. | Big before/after card (keep) with color-coded delta and `ProgressBar`-style gauge (target vs original). |
| P1 | Presets as primary selectable cards/chips with icons (WhatsApp/Discord/Email). | `SegmentedButton` or selectable `Chip`s with icons; keep custom slider. |
| P2 | Show bitrate/resolution consequence as human text only in details. | Move “below ~1 Mbps…” into expandable “How this works”. |

### Cut (`cut_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Add precise time entry + nudge. | `TextField` for start/end (mm:ss.ms) with +/- `IconButton`s; keep `RangeSlider`. |
| P1 | Make mode consequence explicit. | Two selectable cards (`ListTile`-style) for Stream copy vs Frame-accurate with pros/cons. |
| P1 | Surface keyframe info visually. | Label keyframe markers legend; keep thumbnails. |
| P2 | Add waveform for audio-only cuts (future) / larger touch handles. | Flet canvas (`core/canvas`) or precomputed image strip; bigger slider thumb via theme. |

### Join (`join_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Add visible empty state with “Add clips” primary CTA when <2. | `empty_state_view` + `FilledButton`. |
| P1 | Replace up/down with reorderable list on mobile. | `ReorderableListView` + `ReorderableDragHandle` (Flet 1.1.2). |
| P1 | Show per-clip thumbnail + total output timeline. | `poster_bytes` per row; summary “Total 3 clips • 02:14”. |
| P1 | Explain crossfade availability inline. | Disabled option with reason text (already computed) shown under option, not only snack. |
| P2 | Clip trim handles (advanced). | Later; keep simple merge first. |

### Extract (`extract_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Make mode switch obvious and stable. | `SegmentedButton` for Audio/Frames/GIF/Subtitles (disabled with tooltip) instead of chips row; content swap with `AnimatedSwitcher`. |
| P1 | Per-mode “quick preset” then details. | e.g. GIF: “Short preview / Medium / High quality” presets setting fps/width/duration. |
| P1 | GIF preview / frame preview. | Show selected start frame thumbnail; for GIF show estimated size warning. |
| P2 | Subtitle: show stream language/name prominently. | `Dropdown` listing streams with language/codec labels. |

### Filters (`filters_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Add live/near-live preview or at least static frame preview with “apply preview” note. | `Image` preview (poster frame) + “Preview not real-time on device” note; future frame-render endpoint. |
| P0 | Group into cards: Timing / Color / Geometry / Audio / Overlay with reset. | `ExpansionTile` per group; per-group “Reset”. |
| P1 | Add numeric values and reset-to-default on sliders. | Slider + trailing `Text` value + “Reset” icon; double-tap/default marker. |
| P1 | Watermark preview. | Show chosen watermark thumbnail and position overlay mock (simple `Stack`). |
| P2 | Preset looks (“Warm”, “B&W”, “Sharpen”). | Chips mapping to EQ/denoise/sharpen sets. |

### Audio Studio (`audio_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Separate “Preview (no encode)” from “Output settings”. | Two cards: Audition card and Mastering card; label pan as “Preview balance (L/C/R)”. |
| P1 | Make loudness target the hero choice with plain-English outcome. | Big selectable preset cards with LUFS and use-case. |
| P1 | Collapse format/encoder/muxer into “Output format (advanced)”. | `ExpansionTile`. |
| P2 | Simple level meter (when PCM stream available) / waveform placeholder. | Defer; keep honest. |

### Capture (`capture_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Simplify default controls: big shutter/record + mode; tuck quality/DSP behind “Settings”. | Primary capture FAB/button; `BottomSheet`/`ExpansionTile` for advanced (DSP, codec, device). |
| P1 | Clear recording state. | REC pill + elapsed timer + pause/stop distinct (`FilledButton` stop red). |
| P1 | After-capture card: primary “Use in…” actions (Convert/Trim/Audio/Save). | Action chips/buttons with kind gating. |
| P2 | Show mic level/waveform when PCM wired; camera grid overlay toggle. | Future; honest note now. |

### Streams (`streams_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Make URL + Watch primary; Recording secondary but obvious. | `TextField` with paste/clear suffix; primary `FilledButton("Watch")`, secondary `FilledTonalButton("Record")`. |
| P1 | Show stream status metadata. | “Connected / buffering / error” chip; duration/format when known. |
| P1 | Recent URLs. | Small history list (`ListTile`s) stored locally. |
| P2 | Remember last format/duration. | Persist in settings. |

### Probe / Dossier (`probe_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Split into tabs/sections (Overview / Streams / Metadata / Chapters / Raw). | `Tabs` / `TabBar`+`TabBarView` or `SegmentedButton` switching content (Flet 1.1.2). |
| P1 | Render streams as structured rows. | `ListTile` on mobile; `DataTable` on wide screens for stream matrix. |
| P1 | Make raw dump copyable/collapsed by default. | `ExpansionTile("Raw diagnostics")` collapsed; Copy button. |
| P2 | Inline copy for values (codec, bitrate, path). | `IconButton(copy)` / `ContextMenu`. |

### Result (`result_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Celebrate success clearly; one primary next step. | Success header with icon + “Saved/Ready”; primary `FilledButton("Save to device")`, secondary Share/Open folder. |
| P1 | “Do more with this file” actions. | Chips/buttons: Trim, Convert, Extract audio, Open Dossier (kind-gated). |
| P1 | Richer compare. | Keep segmented; add side-by-side on wide screen; optional before/after slider later. |
| P2 | Show command/params used. | Collapsed details. |

### History / Jobs (`history_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Separate Active vs History (or filter chips). | `SegmentedButton` All/Active/Done/Failed or two sections with clear headers. |
| P0 | Declutter job card actions. | Primary action + overflow `PopupMenuButton` (share/save/delete/retry/copy). |
| P1 | Use `SearchBar` and add date grouping. | `ft.SearchBar` or styled field; group by Today/Yesterday. |
| P2 | Thumbnail per job (poster) and swipe actions both directions labeled. | `poster_bytes`; Dismissible background text. |

### Settings (`settings_screen.py`)
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P0 | Group into clear categories with consistent rows. | `ListTile`-based settings rows: Appearance / Playback & Performance / Storage / Notifications / Advanced / About. |
| P1 | Move diagnostics (logs/engine/self-test) under “Advanced/Diagnostics”. | `ExpansionTile` or subpage. |
| P1 | Clarify destructive actions. | Cache clear with confirm + bytes; danger tint. |
| P2 | Add “Reset onboarding / What’s new”. | TextButton. |

### Terminal / Engine Info
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P1 | Terminal: add example command chips and clearer plan panel. | Clickable example `Chip`s; plan as structured card (inputs/outputs/flags) not only log lines. |
| P1 | Engine Info: structured sections + copy. | Group by codecs/encoders/filters/formats; `ExpansionTile`s; Copy button. |
| P2 | Merge Engine Info into Dossier/Settings > Diagnostics to reduce duplicate routes. | Route alias kept for deep links. |

### Onboarding
| P | Recommendation | Concrete Flet/layout |
|---|---|---|
| P1 | Add product value visuals (real screenshots/illustrations) and 1 capability slide. | `Image` or composed preview cards. |
| P2 | “Pick a file to start” CTA on final slide (after accept) that triggers picker post-onboarding. | Store intent, run after consent. |


## 6. Accessibility, localization-ready copy, responsive breakpoints, dark mode, performance

### Accessibility
- **Contrast:** audit all muted text on tinted surfaces; raise `TEXT_MUTED_DARK` to ~`#B3BDB3` on `#15181D` / use `onSurfaceVariant`. Ensure badge/chip text meets 4.5:1 (small text) or 3:1 (large). Avoid amber-on-light-yellow and green-on-green low-contrast pairs.
- **Touch targets:** minimum 48x48dp for icon-only controls (`IconButton` default is close but verify dense rows: job card actions, chip rows, up/down in join). Add padding where needed.
- **Semantics/labels:** add `tooltip`/`semantics_label` to all icon-only buttons; label Dismissible backgrounds (“Delete job”); mark decorative images `semantics_label=None` where appropriate; ensure progress bars expose value semantics.
- **Text scaling:** avoid fixed-height text containers for multiline content; allow `Text` to wrap; test large font accessibility setting (no clipped `max_lines=1` on critical actions).
- **Color independence:** pair status color with icon+label (already partly done: “COMPLETED” badge) — keep consistent; never rely on red/green alone.
- **Focus/keyboard (desktop):** logical tab order; visible focus ring (theme `focus_color`); `Shortcuts`/hotkeys for common actions (Import, Start, Cancel, Search).
- **Motion:** keep animations subtle; consider disabling AnimatedSwitcher/Hero when reduced-motion requested (platform hook if available).

### Localization-ready copy
- **Externalize strings:** move UI strings into a single catalog (even simple dict/module) — currently hardcoded across screens. Avoid concatenated sentences with embedded values in awkward positions.
- **Avoid jargon in primary UI:** “CRF”, “muxer”, “stream copy”, “disposition”, “moov atom”, “LUFS” — keep but add plain labels/tooltips (“Quality (smaller file ↔ sharper)”, “Fast start for web playback”).
- **Pluralization/units:** use formatted counts (`1 clip / 2 clips`), locale-aware sizes/times; keep units separate.
- **Date/time:** history timestamps should be localized/relative (“Today 14:32”).
- **Error messages:** user-actionable, no raw exception strings as primary text where avoidable (some screens show `exc`).
- **RTL readiness:** use padding/margin start/end semantics where Flet allows; avoid left/right-only icon assumptions (chevrons/back).

### Responsive breakpoints (align with tokens)
- **Compact (<=599):** bottom `NavigationBar`, single-column, full-width cards, BottomSheets, stacked action buttons.
- **Medium (600–839):** `NavigationRail`, two-column tool layout where sensible (form + summary/preview), dialogs instead of sheets.
- **Expanded (>=840):** sidebar, max content width 1100, tool workspace split: left = controls (scroll), right = preview/summary/result (sticky) for Convert/Cut/Filters/Result/Dossier.
- **Rules:** never let reading/forms stretch edge-to-edge on wide screens; cap form width ~720px; use `ResponsiveRow` for grids; keep touch targets even on desktop.

### Dark mode
- Keep dark as “studio default” but make light equally deliberate.
- **Dark:** avoid pure black surfaces except video stage (`STAGE_BLACK`); use elevation via lighter surface containers, not shadows alone. Borders low-contrast (`outlineVariant`).
- **Light:** increase card separation (white card on `#F3F5F2` background, or border + subtle shadow). Ensure primary green darkened for text/icon contrast (`#2F7D2F` on white passes).
- **Images/video:** stage remains black; thumbnails get subtle border.
- **Don’ts:** no hardcoded `#FFFFFF` text except on truly dark/colored badges (fix history dismiss icon to use `on_error`-equivalent).

### Performance / rendering (Flet-specific)
- **Lazy build (already good):** shell branches by `active_view`/tab so only active screen constructs (`app_shell.py` comment). Keep this.
- **Lists:** Jobs/history use `Column` in a scroll view — fine for small lists; if history grows, switch to `ListView`/virtualized pattern. Dossier stream cards same.
- **Thumbnails:** `poster_bytes` caches by (path, mtime) (`studio.py`) — good; also avoid re-decoding in build loops; consider async load + placeholder.
- **Heavy option panels:** `EncoderOptionPanel` uses `maintain_state=False` and collapsed by default — good; keep.
- **Avoid rebuild storms:** don’t set state per keystroke for expensive trees (already using refs for option values/muxer rows in places). Debounce search/filter.
- **Images:** set explicit size (`width/height`) to prevent layout jank (already mostly done); use `fit=BoxFit.COVER/CONTAIN` consistently.
- **Update discipline:** batch `page.update()`; avoid per-control updates in loops. `Jobs banner` rebuilds on queue change — OK but keep cheap.
- **Media players:** stop/release on unmount (result/capture/streams already do) — preserve.

## 7. Prioritized design roadmap

### Wave 1 — maximum perceived quality (1–2 passes)
1. **Design tokens & theme plumbing:** unify on `ColorScheme` roles + type scale in `core/theme.py/tokens.py`; remove hardcoded hex in components; fix `status_badge` default/light contrast; standardize button heights/radii via tokens.
2. **Home hero + navigation polish:** redesign hero (real CTA hierarchy, ready/probing state), clean tool cards, add Jobs badge semantics, improve empty states. (Files: `home_screen.py`, `brand_header.py`, `app_shell.py`.)
3. **Tool screen template:** shared layout (media summary + preset/essentials card + Advanced collapsed + sticky Start/summary). Apply to Convert + Compress first.
4. **Result success moment:** clearer success state, primary Save CTA, “do more with this file” actions, polished compare.
5. **Typography/spacing cleanup:** replace literal sizes with roles/tokens; raise small muted text contrast.

### Wave 2 — workflow clarity
6. **Cut timeline UX:** time fields + nudge, mode cards, clearer keyframe legend.
7. **Extract/Filters/Audio restructure:** segmented modes, grouped cards, advanced collapsed, preset-first.
8. **Dossier tabs + structured streams:** Tabs/segments, DataTable/ListTile rows, raw dump collapsed.
9. **History/Jobs cleanup:** active/history filter, overflow menu on job cards, search bar.
10. **Capture/Streams simplification:** primary actions prominent, advanced tucked away, after-capture routing.

### Wave 3 — full system & delight
11. **Motion system:** `AnimatedSwitcher` for mode/content swaps, `Hero` media, themed page transitions, subtle state animations.
12. **Desktop layout:** split-pane tool workspace (controls + preview) on expanded widths; `ContextMenu`/`PopupMenuButton`/keyboard shortcuts.
13. **Search/command palette + tool catalog.**
14. **Join reorderable + clip thumbnails; stream recent URLs.**
15. **Accessibility pass:** semantics labels, focus, contrast verification, large-text test.
16. **Localization scaffolding:** string catalog extraction.

## Evidence index (key file:line refs)
- Theme/tokens: `src/core/theme.py:51-136` (ColorSchemes + nav themes), `139-170` (`is_dark_mode`); `src/core/tokens.py:4-53` (scales/constants); `src/core/styles.py:20-75` (`card_container`, `section_header`, `status_badge` dark-default); `src/core/constants.py:65-175` (brand IDs/palette).
- Shell/nav: `src/app_shell.py:75-155` (`_shell_body` SafeArea), `197-267` (`_build_navigation_bar`), `320-405` (dashboard chrome branch/rail/sidebar/content cap); `src/components/adaptive_nav.py:47-152` (`window_class`, rail, sidebar animate).
- Shared components: `src/components/studio.py:87-128` (`chip_group`), `141-179` (`screen_header` hardcodes 20px), `182-199` (`adaptive_sheet`), `214-307` (`poster_bytes`, `media_summary_card`); `src/components/job_card.py:138-236` (dense action buttons); `src/components/jobs_banner.py:69-167`; `src/components/empty_state.py:12-45`.
- Screens: `home_screen.py:89-220` (hero/grouped grid), `257-297` (scroll + ad + recent); `convert_screen.py:96-170` (capability-gated options) and form stack; `compress_screen.py:164-335` (target-first but codec/advanced-before-target ordering issue); `cut_screen.py:137-235` (scrub/verify), `374-675` (timeline UI); `join_screen.py:60-140` (crossfade gate), `289-450` (list + add); `extract_screen.py:41-125` (mode availability), `170-360` (mode UI); `filters_screen.py:73-170` (filter gating), `210-360`; `audio_screen.py:73-210` (audition), `286-520`; `probe_screen.py:61-140` (report + editors), `210-520` (streams/metadata/chapters/raw); `result_screen.py:229-360` (player mount), `370-560` (preview/compare), `660-840` (actions); `history_screen.py:31-175` (dismiss+undo/search); `settings_screen.py:83-360` (theme/engine/cache/diag); `terminal_screen.py:55-200` (plan/confirm); `onboarding_screen.py:59-176`.
- Hardcoded-style evidence: `history_screen.py:108,120` (`#FFFFFF`); `tool_job_status.py:65` (`border_radius=12`); many screens `height=48`; monospace dumps in settings/probe/engine_info/terminal.
- Motion evidence: only `onboarding_screen.py:115` and `adaptive_nav.py:151` animate; no `AnimatedSwitcher`/`Hero` usage.
- Screenshots (visual reference names): `screenshots/home_light_mobile.png`, `home_dark_mobile.png`, `convert_formats_mobile.png`, `compress_targets_mobile.png`, `extract_tracks_mobile.png`, `filters_stack_mobile.png`, `audio_studio_mobile.png`, `cut_timeline_dark_mobile.png`, `join_clips_mobile.png`, `dossier_dark_mobile.png`, `streams_live_mobile.png`, `result_video_mobile.png`, `capture_mic_mobile.png`, `history_dark_mobile.png`, `settings_light_mobile.png`.

**Bottom line:** the codebase has solid functional bones (capability-gated engine truth, honest flows, adaptive nav, single-view shell) but the visual layer is a “themed form stack”: manual hex styling over a partial Material scheme, little hierarchy/motion, and power features exposed as long technical forms. The fastest path to “modern, beautiful, design-forward” is to consolidate tokens into the Flet theme, introduce a reusable tool-workspace template (preset → essentials → advanced), and add a few high-signal moments (hero import, result success, compare, timeline polish) before expanding surface area.
