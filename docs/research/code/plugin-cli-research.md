# Plugin Harness + Professional CLI Research

## Plugin harness ("everything is a plugin")

A small core harness owns lifecycle, state, jobs, storage, permissions, notifications,
updates and rendering slots. Features are contributions registered into registries:

- `ToolContribution`: user-facing tool (id, title, description, icon, group, input kinds,
  view, command names, symbolic capabilities, platforms, keywords).
- `ScreenContribution`, `PanelContribution`, `CommandContribution`,
  `ActionContribution`, `PresetContribution`.
- `PluginManifest` groups contributions; `ContributionRegistry` validates, rejects
  duplicates, evaluates symbolic capabilities against the live probe, and answers queries.
- Built-in contributions are bundled Python manifests (`src/plugins/builtin.py`).
- User "plugins" are **data-only** presets/macros (JSON in app-data/presets), validated
  with unknown-field rejection; no code execution or downloads (Android-safe).
- Symbolic capability syntax: `encoder:NAME`, `decoder:NAME`, `filter:NAME`,
  `format:NAME`, `bitstream_filter:NAME`, `protocol:NAME`, `device:NAME`,
  `capacity:gif|hls|dash|https|network|hardware`, `any_encoder:video|audio|KIND`,
  `any_decoder:KIND`.

Patterns borrowed from VS Code contribution points, Obsidian plugin lifecycles, Blender
`register/unregister`, OBS property schemas, pluggy-style hooks (kept internal), and
Raycast command models. Hard rule: no dynamic JS/Python plugin runtime on mobile.

## Professional CLI

Two surfaces sharing one engine/schema/validator:

1. **Real CLI** (`src/cli/`; `ffmpeg-av` script / `python -m cli`):
   - `plan "<ffmpeg command>" [--json]` — validate and show normalized job.
   - `run "<ffmpeg command>" [--dry-run] [--json] [--progress text|jsonl|none]` —
     execute in-process via job dispatch; structured exit codes (0 ok, 2 usage,
     3 capability, 4 input, 5 execution, 130 cancelled).
   - `probe FILE [--json]`, `capabilities encoders|decoders|filters|formats|
     bitstream-filters|options|summary [--codec NAME] [--json]`,
     `presets [--json]`.
   - No subprocess ffmpeg; no hardcoded capability lists; all schema from installed `av`.
2. **In-app Console/Terminal** (`src/screens/terminal_screen.py`):
   - ffmpeg-syntax translator (existing `services/command_parser`), plan → confirm → run,
     history, output log, schema-derived starter commands; plugin registry command list.

## `av` surface exposure rules

- Options: encoder/decoder schemas from `EngineProbe`; muxer options free-form validated
  at open/mux; filters validated by `av.filter.Filter` and live graph/engine refusal.
- Never silently drop unknown flags; name missing capability in the error.
- Display engine build identity (`av` version + FFmpeg version) in plans/results for
  reproducibility.
