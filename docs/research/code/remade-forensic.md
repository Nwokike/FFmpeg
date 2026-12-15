# Remade FFmpeg Forensic Study — Reusable Assets

The abandoned Remade FFmpeg experiment (Apache-2.0 app wrapping a limited Rust engine)
was mined for UX, design, packaging and operational ideas. Only app-level ideas are
reusable; its engine/bindings/limitations are discarded.

## Reusable UX / design

- **Semantic theme helper discipline** (`remade-ffmpeg/src/core/theme.py`, `tokens.py`):
  dark-first studio palette with named helpers (`bg`, `surface`, `card`, `border`,
  `text_dim`, status colors, hero gradient, card shadow, pill/button styles) so screens
  never hardcode hex values. Breakpoint/token vocabulary (`WINDOW_COMPACT_MAX`,
  `RADIUS_CARD/SHEET/INPUT`, `POSTER_HEIGHT=210`).
- **Stable shell + content host** (`remade-ffmpeg/src/app_shell.py`): shell built once;
  content swaps in place; chrome/nav/banner synced without full-page rebuild; persistent
  banner slot (mounted once) avoids ad reload churn; jobs chip + running banner.
- **Unified source chooser sheet** (`components/source_sheet.py`): one context-aware sheet
  for Files/Camera/Microphone/URL with trust copy ("read on this device, nothing uploaded")
  and per-tool kind filtering.
- **Media hero / poster components** (`components/media.py`, `media_preview.py`):
  unified poster/placeholder/fact chips; preview lifecycle (`video_uri`, `stop_video_safely`).
- **UI primitive kit** (`components/ui.py`): card/section/kv/chip/stat/icon_tile/empty/
  loading/error/field/switch_row/screen/action_bar + formatters.
- **Job/result sheets** (`components/job_sheet.py`, `result_sheet.py`): adaptive bottom-sheet
  job list; rich result preview (image/video/audio), savings stats, Save/Share/Open/Retry/Done.
- **Console notebook UX** (`screens/console.py`): command cells with plan/run/discard,
  output pane, copy/clear/delete, Ctrl+Enter/Shift+Enter.
- **Onboarding 3-slide structure**, searchable **Help center**, **License dialog**,
  grouped **Settings** IA, searchable **History** with segmented filters.
- **Copywriting qualities**: plain, honest, reassuring ("Nothing is uploaded", explicit
  engine-limit statements, actionable error messages). Rewrite for FFmpeg/PyAV reality.

## Reusable technical / packaging ideas

- Controller/shell separation; stale-request guard for async media adoption; poster cache
  keyed by content; serial async job queue with worker-thread progress marshalled to UI;
  active-job persistence/recovery; wakelock + foreground notification lifecycle.
- AdService lifecycle hardening: UMP consent fail-closed, cooldown-shared interstitial,
  banner slots mounted once, diagnostics; UpdateService host allowlist + "failed check !=
  up-to-date" semantics; storage tiering and media I/O fallbacks.
- Packaging/release scripts: Linux `.deb`/`.rpm`/`.tar.gz`, Windows portable zip + Inno
  Setup `.iss` + optional Authenticode, checksum generation, release notes from changelog,
  ELF 16KB alignment checks, third-party source bundle generator, CI identity/AdMob guards.
- Test patterns: screen smoke harness with fake controller/page; assert no Python `set`
  leaks into Flet control trees (`_sets_in` walk).

## Do not port

- Remade engine bindings (`services/engine_service.py`, `native/`, PyO3 crate), `Targets`
  semantics, its engine-limit copy (no concat/progress/subtitle burn-in etc.), pycache or
  `.flet` runtime artifacts committed in its tree.

## License

Remade is Apache-2.0; this repo ships GPL-3.0-or-later for the combined FFmpeg build.
Apache-2.0 code/assets may be reused in GPL-3.0-or-later with attribution/NOTICE kept.
