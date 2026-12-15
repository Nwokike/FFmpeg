# Modern Studio UI/UX Benchmarks (Flet 1.1.4)

Research compiled for the FFmpeg app redesign. Sources: official Material 3/Android
adaptive-layout guidance, VS Code workbench UX guidelines, and product patterns from
DaVinci Resolve, Adobe Premiere, CapCut, HandBrake, OBS Studio, Figma, Linear, Raycast,
Lightroom Mobile, and Procreate.

## 1. Benchmark patterns worth adopting

| Product | Pattern | Why it reads "big studio" | FFmpeg mapping |
|---|---|---|---|
| DaVinci Resolve | Project/dashboard home + dedicated workspaces (Cut/Edit/Color/Deliver) | Clear entry point, task workspaces, heavy power behind modes | Home → Studio dashboard; tools grouped by intent; one shared engine |
| Premiere / After Effects | Left media/bin, center preview, right inspector, bottom timeline/queue | Multi-pane scales from simple to pro without new screens | Supporting-pane inspector on wide; bottom sheet on compact |
| CapCut | Preset-first start, big preview, one-tap tool strip, destination presets | "Make something now" + pro controls one tap away | Presets first, advanced collapsed; destination presets (WhatsApp/Discord) |
| HandBrake | Preset drawer + summary + tabs (Video/Audio/Subtitles/Advanced) + queue | Trusted power tool: presets first, full control reachable | Tabbed workspace sections; capability-gated controls |
| OBS Studio | Dockable panels; everything is a panel/dock | Extensible pro workspace | Inspector/Jobs/Console/Logs panels; registry contributions |
| Figma / VS Code / Raycast | Command palette, inspector, contribution points, consistent action model | Plugin-first while cohesive | Plugin harness registry drives Home, search, menus, command palette |
| Linear | Command palette (Cmd+K), dense-but-readable lists, calm dark theme | Speed + status clarity + craft | Command palette backed by registry; calm, high-contrast surfaces |
| Lightroom Mobile / Procreate | Big canvas, bottom tool strip, contextual sliders, before/after | Mobile pro: one surface, tools contextual | Preview top, mode strip (`SegmentedButton`/chips), controls below |

## 2. Visual direction: "Signal Studio"

- Dark-first calibrated-monitor palette + one confident green accent; warm-neutral light mode.
- Surfaces/roles: dark `surface #0E1116`, `surfaceContainerLow #15181D`, `surfaceContainerHigh #1E232B`, `outline #2B323C`, `onSurface #EDF1EC`, `onSurfaceVariant #A7B1A7`, `primary #7ED37A`, `onPrimary #062107`, `primaryContainer #1C3A1A`; light `surface #F7F8F6`, `primary #2F7D2F`, etc. Semantic warning/info/media accents stay app-level tokens.
- Typography roles: `titleLarge` 22/600, `titleMedium` 16/600, `bodyMedium` 14/400, `bodySmall` 12/400, `labelLarge` 14/600, `labelMedium` 12/500. Monospace only for logs/commands/raw metadata.
- Spacing 4/8/12/16/24/32/40; radius 12 inputs/chips, 16 cards, 24 hero/sheets; touch targets ≥ 48dp.
- Motion: fast 120ms state, standard 200ms swap, emphasized 320ms; `AnimatedSwitcher`, `Hero`, subtle container animations.
- Anti-patterns: action avalanches, jargon-first labels, mode switches that reshuffle whole forms, color-only status, hidden blocking warnings, long ungrouped forms.

## 3. Navigation & chrome

- Compact (<600dp): bottom `NavigationBar` (Home / Jobs / Settings); content single column; secondary actions in bottom sheet/popup.
- Medium (600–839dp): `NavigationRail` + content; optional supporting pane.
- Expanded (≥840dp): collapsible sidebar (existing `adaptive_nav.py` pattern) + content + inspector pane; desktop menus (`MenuBar`, `ContextMenu`), `WindowDragArea` where useful.
- Chrome slots: top app bar/context header; contextual workspace toolbar; primary content; right inspector (properties/format/options); bottom/status bar with engine identity, active job count/progress; jobs tray/banner.
- Command palette: `SearchBar`-based launcher indexing tools, recent media, actions, presets (registry-backed).

## 4. Tool workspace template

1. Media summary card (poster + name + key facts).
2. Goal-first presets / modes (`SegmentedButton`, chips).
3. Essentials card (3–5 controls).
4. Advanced (`ExpansionTile` collapsed) — full option panels, raw filter chains, muxer options.
5. Output summary / command preview.
6. Sticky primary Start button + inline capability warning.

## 5. Screen blueprints

- **Home dashboard:** Import hero + source row (Files/Camera/Mic/Stream), search, grouped tool catalog from plugin registry, recent jobs, engine status.
- **Engine Info:** tabbed schema browser (Overview / Encoders / Decoders / Filters / Formats / BSFs / Streams+Side-data / Errors+Logs) with search and per-codec option inspector (implemented).
- **Jobs:** segments Active/Done/Failed/All; card list with status chip+icon, progress, primary action + overflow menu; list-detail on wide.
- **Dossier:** tabs Overview/Streams/Metadata/Chapters/Raw; `DataTable`/`ListTile`; copy/export actions.
- **Result:** success header, preview/compare via `SegmentedButton`, size stats, primary Save + Share/Open, kind-gated "do more" chips.
- **Settings:** grouped ListTiles (Appearance, Performance, Storage, Notifications, Extensions & Presets, Diagnostics, About).

## 6. Plugin/dock-inspired cohesion

- One contribution contract: `ToolContribution`, `ScreenContribution`, `PanelContribution`,
  `CommandContribution`, `ActionContribution`, `PresetContribution` (implemented in `src/plugins`).
- Registry drives Home, search, command palette, nav metadata, capability gating, and command ops.
- Stable slots: plugin controls live in panels/inspector/actions; they never invent navigation chrome.
- Data-only user presets/macros in app-data/presets JSON; no dynamic code loading on Android.

## Top 10 highest-impact adoptions

1. Theme roles/tokens consolidation (remove per-widget hex; fix light-mode badges) — partially done.
2. Dashboard Home with import hero + search + registry catalog — search + registry done.
3. Tool workspace template applied across Convert/Compress/Cut/Join/Extract/Filters/Audio.
4. Jobs activity model: nav badge + banner + Jobs screen with overflow actions.
5. Right inspector/supporting pane on wide, bottom sheet on compact.
6. Command palette backed by the plugin registry.
7. Motion: `AnimatedSwitcher` for mode swaps, `Hero` media transitions.
8. Dossier as tabbed structured report.
9. Result success/export panel with compare and next actions.
10. Registry-driven tools/commands/presets driving all navigation surfaces.
