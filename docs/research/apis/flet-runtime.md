# flet 1.1.2 — Runtime / Services API map (non-`controls/` focus)

## Header

- **Package**: `flet` (Python SDK for Flet)
- **Version**: `1.1.2` (`.venv/lib/python3.14/site-packages/flet/version.py` -> `flet_version = "1.1.2"`, `flutter_version = "3.47.9"`)
- **Installed package path**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet`
- **Upstream repo (from installed metadata context / common project)**: https://github.com/flet-dev/flet (tag convention `v1.1.2`; `version.from_git()` strips leading `v`). No local git metadata inside site-packages.
- **License**: Apache-2.0 (project license; not duplicated in site-packages file, but consistent with Flet 1.x distribution).

### Scope / source-of-truth note

Primary source of truth is the installed 1.1.2 source under `.venv/.../site-packages/flet`. The prompt asked for "RUNTIME/SERVICES surface (everything except `flet/controls/`)"; because core runtime types live in `flet/controls/` (`page.py`, `base_page.py`, `context.py`, `query_string.py`, `core/window.py`, `services/*`), those files were also read as runtime-surface dependencies. `flet/__init__.py` lazy-exports the public API (PEP 562).

### Files read (every non-`controls/` `.py`, plus runtime-relevant control files)

Non-`controls/` (all 76):
- `.venv/lib/python3.14/site-packages/flet/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/app.py`
- `.venv/lib/python3.14/site-packages/flet/cli.py`
- `.venv/lib/python3.14/site-packages/flet/data_channel.py`
- `.venv/lib/python3.14/site-packages/flet/pytest_plugin.py`
- `.venv/lib/python3.14/site-packages/flet/version.py`
- `.venv/lib/python3.14/site-packages/flet/auth/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/auth/authorization.py`
- `.venv/lib/python3.14/site-packages/flet/auth/authorization_service.py`
- `.venv/lib/python3.14/site-packages/flet/auth/group.py`
- `.venv/lib/python3.14/site-packages/flet/auth/oauth_provider.py`
- `.venv/lib/python3.14/site-packages/flet/auth/oauth_token.py`
- `.venv/lib/python3.14/site-packages/flet/auth/user.py`
- `.venv/lib/python3.14/site-packages/flet/auth/providers/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/auth/providers/auth0_oauth_provider.py`
- `.venv/lib/python3.14/site-packages/flet/auth/providers/azure_oauth_provider.py`
- `.venv/lib/python3.14/site-packages/flet/auth/providers/github_oauth_provider.py`
- `.venv/lib/python3.14/site-packages/flet/auth/providers/google_oauth_provider.py`
- `.venv/lib/python3.14/site-packages/flet/canvas/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/components/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/components/component.py`
- `.venv/lib/python3.14/site-packages/flet/components/component_decorator.py`
- `.venv/lib/python3.14/site-packages/flet/components/component_owned.py`
- `.venv/lib/python3.14/site-packages/flet/components/memo.py`
- `.venv/lib/python3.14/site-packages/flet/components/observable.py`
- `.venv/lib/python3.14/site-packages/flet/components/public_utils.py`
- `.venv/lib/python3.14/site-packages/flet/components/router.py`
- `.venv/lib/python3.14/site-packages/flet/components/utils.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/hook.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_callback.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_context.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_dialog.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_effect.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_memo.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_ref.py`
- `.venv/lib/python3.14/site-packages/flet/components/hooks/use_state.py`
- `.venv/lib/python3.14/site-packages/flet/fastapi/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/connection.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/flet_dart_bridge_server.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/flet_socket_server.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/protocol.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/pyodide_connection.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/session.py`
- `.venv/lib/python3.14/site-packages/flet/messaging/session_store.py`
- `.venv/lib/python3.14/site-packages/flet/pubsub/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/pubsub/pubsub_client.py`
- `.venv/lib/python3.14/site-packages/flet/pubsub/pubsub_hub.py`
- `.venv/lib/python3.14/site-packages/flet/security/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/testing/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/testing/finder.py`
- `.venv/lib/python3.14/site-packages/flet/testing/flet_test_app.py`
- `.venv/lib/python3.14/site-packages/flet/testing/remote_tester.py`
- `.venv/lib/python3.14/site-packages/flet/testing/tester.py`
- `.venv/lib/python3.14/site-packages/flet/utils/__init__.py`
- `.venv/lib/python3.14/site-packages/flet/utils/browser.py`
- `.venv/lib/python3.14/site-packages/flet/utils/classproperty.py`
- `.venv/lib/python3.14/site-packages/flet/utils/deprecated.py`
- `.venv/lib/python3.14/site-packages/flet/utils/deprecated_enum.py`
- `.venv/lib/python3.14/site-packages/flet/utils/environment.py`
- `.venv/lib/python3.14/site-packages/flet/utils/files.py`
- `.venv/lib/python3.14/site-packages/flet/utils/from_dict.py`
- `.venv/lib/python3.14/site-packages/flet/utils/griffe_deprecations.py`
- `.venv/lib/python3.14/site-packages/flet/utils/hashing.py`
- `.venv/lib/python3.14/site-packages/flet/utils/json_utils.py`
- `.venv/lib/python3.14/site-packages/flet/utils/locks.py`
- `.venv/lib/python3.14/site-packages/flet/utils/network.py`
- `.venv/lib/python3.14/site-packages/flet/utils/object_model.py`
- `.venv/lib/python3.14/site-packages/flet/utils/once.py`
- `.venv/lib/python3.14/site-packages/flet/utils/pip.py`
- `.venv/lib/python3.14/site-packages/flet/utils/platform_utils.py`
- `.venv/lib/python3.14/site-packages/flet/utils/slugify.py`
- `.venv/lib/python3.14/site-packages/flet/utils/strings.py`
- `.venv/lib/python3.14/site-packages/flet/utils/typing_utils.py`
- `.venv/lib/python3.14/site-packages/flet/utils/validation.py`
- `.venv/lib/python3.14/site-packages/flet/utils/vector.py`

Runtime-relevant `controls/` files also read (because runtime surface lives there): `controls/page.py`, `controls/base_page.py`, `controls/context.py`, `controls/query_string.py`, `controls/core/window.py`, `controls/services/service.py`, `controls/services/shared_preferences.py`, `controls/services/storage_paths.py`, `controls/services/url_launcher.py`, `controls/services/clipboard.py`, `controls/services/file_picker.py`, `controls/types.py` (enums used by run/page). Services directory inventory inspected (`controls/services/*.py`).

Verification commands used: `python -c "import flet; print(flet.__version__); print(flet.__file__)"`, `inspect.signature(...)` for key runtime symbols, and grep for app usage.
## 2. Exhaustive API inventory (runtime/services/components/auth/testing/utils)

> Signatures/defaults below are taken from installed source (and verified with `inspect.signature` for key symbols). "Behavior" summarizes source behavior; line references are source file:line in the installed package.

### 2.1 App entry / runtime bootstrap (`flet/app.py`)

- `DEFAULT_ASSETS_DIR = "assets"` (line 41). Conventional assets dir; missing this name is unremarkable.
- `DISPLAY_ASSETS_DIR_SUFFIX = "_ASSETS_DIR"` (line 47). Used by `flet run` display URL protocol.
- `AppCallable = Callable[[Page], Union[Any, Awaitable[Any]]]` (line 58). App entrypoint type.

Functions:
- `__configure_logging_from_env() -> None` (79). Reads `FLET_LOG_LEVEL`; applies `logging.basicConfig(level=resolved)` only if valid int level; warns on unknown level.
- `run(main: AppCallable, before_main: Optional[AppCallable]=None, name: str="", host: Optional[str]=None, port: int=0, view: Optional[AppView]=AppView.FLET_APP, assets_dir: Optional[str]=DEFAULT_ASSETS_DIR, upload_dir: Optional[str]=None, web_renderer: WebRenderer=WebRenderer.AUTO, route_url_strategy: RouteUrlStrategy=RouteUrlStrategy.PATH, no_cdn: Optional[bool]=False, export_asgi_app: Optional[bool]=False)` (98). Top-level launcher. Configures logging; if Pyodide -> `__run_pyodide`; if `export_asgi_app` ensures web package and returns FastAPI app from `flet_web.fastapi.serve_fastapi_web_app.get_fastapi_web_app(...)`; normalizes enum strings; runs `asyncio.run(run_async(...))`.
- `async run_async(main, before_main=None, name="", host=None, port=0, view=AppView.FLET_APP, assets_dir=DEFAULT_ASSETS_DIR, upload_dir=None, web_renderer=WebRenderer.AUTO, route_url_strategy=RouteUrlStrategy.PATH, no_cdn=False)` (195). Async launcher. Handles Pyodide; normalizes enums; `FLET_FORCE_WEB_SERVER` or Linux server forces web browser view; env overrides `FLET_SERVER_PORT`, `FLET_SERVER_IP`; resolves assets/upload/page_name; chooses socket server for embedded or FLET_APP/FLET_APP_HIDDEN/None unless forced web; prints/opens app URL via `on_app_startup` (also emits `FLET_DISPLAY_URL_PREFIX` + assets dir line for `flet run`); installs SIGINT/SIGTERM graceful terminate (except embedded); selects transport: dart bridge if embedded + `FLET_DART_BRIDGE_PORT`, else socket server, else web server; waits for terminate event / window process.
- `__get_on_session_created(conn, main, before_main, session_handler)` (361). Returns async `on_session_created(session: Session)` that binds page context, builds session page, optionally marks Linux startup ready, runs before_main/main (await if coroutine), updates page unless components mode.
- `async __run_socket_server(port, main, before_main, blocking, on_startup=None)` (421). Local TCP socket server (`FletSocketServer`) for desktop/embedded sessions.
- `__LockingConnection` (471) + `async __run_dart_bridge_server(port, main, before_main, on_startup=None)` (519). Embedded dart_bridge transport with lock-serialized send, session handoff/restart support via `FletDartBridgeServer` callbacks.
- `async __run_web_server(...)` (611). Starts web server (`flet_web`) for browser-hosted app; wires on_startup.
- `__run_pyodide(main, before_main=None)` (675). Pyodide/browser-embedded run path.
- helpers: `__get_page_name(name)` (693), `__get_assets_dir_path(assets_dir, relative_to_cwd=False)` (708), `__get_upload_dir_path(upload_dir, relative_to_cwd=False)` (767).

Relevant env vars read by app runtime: `FLET_LOG_LEVEL`, `FLET_FORCE_WEB_SERVER`, `FLET_SERVER_PORT`, `FLET_SERVER_IP`, `FLET_DISPLAY_URL_PREFIX`, `FLET_DART_BRIDGE_PORT`.

### 2.2 Public exports / lazy import (`flet/__init__.py`)

- `__version__` eager from `flet.version.flet_version`.
- PEP 562 lazy export map for runtime symbols: `run`, `run_async`, component hooks/decorators (`component`, `use_state/effect/ref/context/callback/memo/dialog`, `on_mounted/on_unmounted/on_updated`, `create_context`, `ContextProvider`, `memo`, `Observable/observable`, `unwrap_component`), router (`Route`, `Router`, `LocationInfo`, `is_route_active`, `use_route_*`, `use_view_path`), controls/types/services/events (`Page`, `BasePage`, `Window`, `AppView`, `WebRenderer`, `RouteUrlStrategy`, `UrlLauncher`, etc.), auth, testing, etc. (see full `__all__` / lazy map in file; large).

### 2.3 Runtime context / auto-update (`flet/controls/context.py`)

- `Context` (class, line ~15): manages page reference and auto-update behavior.
  - `page` property: returns current `Page` from contextvar `_context_page`; raises `RuntimeError` outside running Flet callback.
  - `enable_auto_update()` / `disable_auto_update()`: mutates current `UpdateBehavior` (`_auto_update_enabled`).
  - `enable_components_mode()` / `disable_components_mode()` / `is_components_mode() -> bool`: per-session mode via session (not global singleton) to avoid cross-app interference.
  - `mark_update_called()`, `was_update_called()`, `reset_update_called()`.
  - `auto_update_enabled() -> bool`: `not is_components_mode() and update_behavior._auto_update_enabled`.
  - `reset_auto_update()`: creates fresh `UpdateBehavior` inheriting auto-update setting (but not update-called flag).
- `UpdateBehavior` internal datalike class: `_auto_update_enabled=True`, `_update_called=False`.
- Context vars/singletons: `_context_page`, `_app_update_behavior` (process-wide default), `_update_behavior_context_var`, exported `context = Context()`.
- Design note: module-scope `ft.context.disable_auto_update()` lands on process-wide default; session-scoped behavior avoids mutating other running apps.

### 2.4 Base page / page / multi-view (`flet/controls/base_page.py`, `flet/controls/page.py`)

#### `PageMediaData` (base_page.py dataclass)
Fields: `padding: Padding`, `view_padding: Padding`, `view_insets: Padding`, `device_pixel_ratio: float`, `orientation: Orientation`, `always_use_24_hour_format: bool=False`.

#### `PageResizeEvent` (Event["BasePage"])
Fields: `width: float`, `height: float`.

#### `BasePage` (`@control("BasePage", isolated=True, kw_only=True)`, extends `AdaptiveControl`)
Core page/view container base. Key fields/defaults:
- `views: list[View] = [View()]`
- `theme_mode: ThemeMode|None = ThemeMode.SYSTEM`
- `theme: Theme|None = None`, `dark_theme: Theme|None = None`
- `theme_animation_style: AnimationStyle|None = None`
- `locale_configuration: LocaleConfiguration|None = None`
- `show_semantics_debugger: bool = False`
- `title: str|None = None`
- `enable_screenshots: bool = False`
- `on_resize: EventHandler[PageResizeEvent]|None = None`
- `on_media_change: EventHandler[PageMediaData]|None = None`
- `media: PageMediaData` (default zeros/PORTRAIT)
- `width: Number|None = None`, `height: Number|None = None` (read-only semantics)
- internal `_overlay: Overlay`, `_dialogs: Dialogs`.

Behavior/methods:
- `__resolved_views()` unwraps components; root/top view helpers; raises if empty.
- `update(*controls: Control) -> None`: patches page or specific controls via session patching.
- `add(*controls)`, `insert(at, *controls)`, `remove(*controls)`, `remove_at(index)`, `clean()` mutate root view controls and call `update()`.
- `async scroll_to(offset=None, delta=None, scroll_key: ScrollKey|str|int|float|bool|None=None, duration: DurationValue|None=None, curve: AnimationCurve|None=None)` delegates to root view.
- `show_dialog(dialog: DialogControl)`: adds to dialog stack, wraps dismiss to remove/restore; raises if already open.
- `pop_dialog() -> Optional[DialogControl]`; internal dialog parent/wrapper helpers `_prepare_dialog/_set_dialog_parent/_wrap_dialog_on_dismiss/_restore_dialog_on_dismiss/_remove_dialog`.
- `async show_drawer()`, `close_drawer()`, `show_end_drawer()`, `close_end_drawer()`.
- `async take_screenshot(pixel_ratio: Number|None=None, delay: Duration|int|None=None) -> bytes` (requires `enable_screenshots` behavior on client).
- `async take_animation(name, frame_delays_ms: list[int], pixel_ratio=None) -> list[bytes]`.
- Properties proxying root view: `overlay`, `controls`, `appbar`, `bottom_appbar`, `navigation_bar`, `drawer`, `end_drawer`, `decoration`, `foreground_decoration`, `floating_action_button`, `floating_action_button_location`, `horizontal_alignment`, `vertical_alignment`, `spacing`, `padding`, `bgcolor`, `scroll`, `auto_scroll`, `services`.
- `__contains__(item)` checks root controls.

#### `Page` (`@control("Page", isolated=True, post_init_args=2)`, extends `BasePage`, page.py)
Represents session page.

Constructor/init fields:
- `sess: InitVar[Session]` (required init arg)
- runtime/state fields: `multi_views: list[MultiView]=[]`, `window: Window = Window()`, `route: str = "/"`, `embedded: bool=False`, `web: bool=False`, `pwa: bool=False`, `debug: bool=False`, `wasm: bool=False`, `test: bool=False`, `multi_view: bool=False`, `pyodide: bool=False`
- platform/client: `platform_brightness: Brightness|None`, `client_ip: str|None`, `client_user_agent: str|None`, `platform: PagePlatform|None`, `fonts: dict[str,str]|None`
- events: `on_platform_brightness_change`, `on_locale_change`, `on_app_lifecycle_state_change`, `on_route_change`, `on_view_pop`, `on_views_pop_until`, `on_keyboard_event`, `on_connect`, `on_disconnect`, `on_close`, `on_login`, `on_logout`, `on_error`, `on_multi_view_add`, `on_multi_view_remove`.
- internal `_services: ServiceRegistry`.

Events/dataclasses:
- `RouteChangeEvent(route: str)`.
- `PlatformBrightnessChangeEvent(brightness: Brightness)`.
- `LocaleChangeEvent(locales: list[Locale])`.
- `ViewPopEvent(route: str, view: Optional[View]=None)`.
- `ViewsPopUntilEvent(route: str, result: Any=None, view: Optional[View]=None)`.
- `KeyboardEvent(key: str, shift: bool, ctrl: bool, alt: bool, meta: bool)`.
- `LoginEvent(error: Optional[str], error_description: Optional[str])`.
- `InvokeMethodResults(method_id: str, result: Optional[str], error: Optional[str])`.
- `AppLifecycleStateChangeEvent(state: AppLifecycleState)`.
- `MultiViewAddEvent(view_id: int, initial_data: Any)`.
- `MultiViewRemoveEvent(view_id: int)`.

Key methods/properties:
- `get_control(id: int) -> Optional[BaseControl]`.
- `render(component: Callable[..., Any], *args, **kwargs)` / `render_views(component, *args, **kwargs)`: component-mode rendering via `flet.components.component.Renderer`; replaces root view controls or views, calls `update()`, enables components mode, starts update scheduler.
- `schedule_update()` queues page update in session scheduler.
- `update(*controls)` marks update-called in context and patches selected controls/page.
- `error(message: str)` sends session crash/error message.
- `before_event(e)`: dedupes route events, resolves view for pop/pop-until, updates app visibility for lifecycle state.
- `app_visible` property and `async wait_until_visible()` (parks producers while hidden; HIDE/PAUSE clear event).
- `run_task(handler: Callable[InputT, Awaitable[RetT]], *args, **kwargs) -> TaskFuture[RetT]`: validates coroutine function, schedules on session loop via `asyncio.run_coroutine_threadsafe`, returns `TaskFuture` (awaitable Future wrapper). Completion callback logs un-awaited exceptions.
- `run_thread(handler, *args, **kwargs) -> None`: runs sync handler in executor (or directly on Pyodide) with page context bound.
- `async push_route(route: str, **kwargs) -> None`: invokes client `push_route` (merges query kwargs via `QueryString.post`).
- `navigate(route: str, **kwargs) -> None`: sync convenience `asyncio.create_task(push_route(...))`.
- `async pop_views_until(route: str, result: Any=None) -> None`: trims `views` to destination, updates browser URL, triggers `on_views_pop_until` event; raises `ValueError` if route not found.
- `get_upload_url(file_name: str, expires: int) -> str` delegates to connection.
- `async login(provider: OAuthProvider, fetch_user=True, fetch_groups=False, scope=None, saved_token=None, on_open_authorization_url=None, complete_page_html=None, redirect_to_page=False, authorization: type[AT]|None=None) -> AT`: OAuth flow. Default impl resolved lazily (`AuthorizationService` on non-Pyodide else `Authorization`). Without saved token opens provider URL (web popup / external launch) and stores pending state; with saved token dehydrates/refreshes and triggers `on_login`. Supports `redirect_to_page` hash/path strategies.
- `async _authorize_callback(data)` completes OAuth code/token exchange and dispatches login event; on mobile closes webview / desktop foregrounds window.
- `logout()` clears auth and dispatches `on_logout`.
- properties: `session` (weakref-backed; RuntimeError if destroyed), `query` (`QueryString`), `url`, `name`, `loop`, `executor`, `auth`, `pubsub` (session pubsub client).
- device/app info: `async get_device_info() -> Optional[DeviceInfo]` maps by platform/web (`WebDeviceInfo`, `AndroidDeviceInfo`, `IosDeviceInfo`, `MacOsDeviceInfo`, `LinuxDeviceInfo`, `WindowsDeviceInfo`); `async get_package_info() -> PackageInfo`.
- `async set_allowed_device_orientations(orientations: list[DeviceOrientation])` mobile-only; raises `FletUnsupportedPlatformException` on non-mobile.
- private `__context_wrapper` binds `_context_page` before handler.

#### `TaskFuture(Future[RetT])`
Awaitable future for `Page.run_task()`; awaiting wraps `asyncio.wrap_future(self)`; preserves result/exception/cancel semantics.

#### `ServiceRegistry` (`@control("ServiceRegistry")`)
Internal page service host. `_auto_register=False`; has lock. Methods: `register_service(service)` (index-safe update/restore on pre-send failure), `unregister_services()` (drops unreferenced services by refcount heuristic; Py3.14 threshold 3 else 4), internal update that preserves `update_called` flag. Also snapshot/restore helpers for diff bookkeeping.

### 2.5 Query string (`flet/controls/query_string.py`)

- `UrlComponents`: `_encode_url_component`, `_decode_url_component` (urllib quote/unquote).
- `QueryString(page)` bound by weakref.
  - `get(key) -> str`: returns last non-empty value from parsed query; KeyError if missing.
  - `post(kwargs: dict) -> str`: URL-encoded query string prefixed with `?`.
  - `to_dict` property: parses current `page.route` (splits fragment first) via `parse_qsl`; returns last non-empty values.
  - `path` property: route path without query/fragment.
### 2.6 Session / messaging runtime (`flet/messaging/*`)

#### `Connection` (`messaging/connection.py`)
Base transport abstraction. Properties/fields: `page_name`, `page_url`, `page_base_path="/"`, `route_url_strategy=RouteUrlStrategy.PATH`, `local_data_transport=False`, `loop` (setter/getter), `executor`, `pubsubhub`.
Methods to implement/use: `send_message(message: Message)`, `get_upload_url(file_name, expires) -> str`, `oauth_authorize(attrs: dict)`, `dispose()`.
Data channel hooks: `data_channel_for(channel_id)` (abstract), `send_data_channel_frame(channel_id, payload)`, `unregister_data_channel(channel_id)` (noop default).

#### `Session` (`messaging/session.py`)
Per-client server-side session. Holds connection, page (`Page(self)`), weak control index, pubsub client, store, pending updates/effects, method-call futures.
Key properties: `connection`, `id`, `expires_at`, `index` (weakref map control id -> BaseControl), `page`, `pubsub_client`, `store`, `components_mode` (per-session).
Lifecycle/messaging: `attach_connection`, `dispatch_connect_event`, `connect`, `disconnect(session_timeout_seconds)`, `close()`.
Patch/update: `patch_control(control, prev_control=None, parent=None, path=None, frozen=False)`, `apply_patch`, `apply_page_patch`, `get_page_patch()`.
Event/method dispatch: `dispatch_event(control_id, event_name, event_data)`, `invoke_method(control_id, method_name, args, timeout=None)`, `handle_invoke_method_results(...)`.
Scheduler: `schedule_update(control)`, `schedule_effect(hook, is_cleanup)`, `start_updates_scheduler()` and internal async scheduler/effect cleanup logic. `error(message)` sends `SESSION_CRASHED`.
Internal behavior: auto-update after event when enabled and no explicit update called; unregisters unreferenced services after event.

#### `SessionStore` (`messaging/session_store.py`)
Simple in-memory per-session key-value store (transient across restarts): `set(key,value)`, `get(key)`, `contains_key(key)`, `remove(key)`, `get_keys()`, `clear()`.

#### `protocol.py`
`configure_encode_object_for_msgpack(control_cls)` builds msgpack default encoder for dataclasses/controls/enums/datetime/time/duration/callables; captures prev lists/dicts/classes for diffing unless `_frozen`. `decode_ext_from_msgpack(code,data)` decodes extension types (datetime/time/duration/utf8).
`MessageAction` enum: `REGISTER_CLIENT=1`, `PATCH_CONTROL=2`, `CONTROL_EVENT=3`, `UPDATE_CONTROL_PROPS=4`, `INVOKE_METHOD=5` (+ others in file). Message/body dataclasses define wire protocol (register, patch, invoke, event, session crashed etc.).

#### Transports
- `FletSocketServer` (`messaging/flet_socket_server.py`): local TCP server used by desktop/embedded socket mode.
- `FletDartBridgeServer` (`messaging/flet_dart_bridge_server.py`): embedded dart_bridge transport (`FLET_DART_BRIDGE_PORT`) with direct/native-port messaging and data channel support.
- `PyodideConnection` (`messaging/pyodide_connection.py`): browser/Pyodide connection.

#### `DataChannel` (`flet/data_channel.py`)
Widget-facing dedicated binary transport (separate from control protocol) for bulk bytes (frames/audio/tensors).
- `DataChannelOpenEvent(Event["BaseControl"])`: `channel_name: str=""`, `channel_id: int=0` (fired by Dart).
- `DataChannel` ABC: `on_bytes(handler: Callable[[bytes], None] | None)`, `send(payload: bytes)`, `close()`.
- `_DartBridgeDataChannel`: uses `dart_bridge` native port per channel (high throughput).
- `_ProtocolMuxedDataChannel`: muxes over Flet protocol transport as `[0x01][channel_id:u32 LE][payload]`.
Control-side usage pattern: control declares `on_data_channel_open` handler and resolves channel via `self.get_data_channel(e.channel_id)` (control/service base integration).

### 2.7 PubSub (`flet/pubsub/*`)

#### `PubSubHub` (`pubsub/pubsub_hub.py`)
Thread-safe in-memory pub/sub router. Supports sync/async handlers.
- `send_all(message)`, `send_all_on_topic(topic, message)`.
- `send_others(except_session_id, message)`, `send_others_on_topic(except_session_id, topic, message)`.
- `subscribe(session_id, handler)` global (handler receives `message`).
- `subscribe_topic(session_id, topic, handler)` topic (handler receives `(topic, message)`).
- `unsubscribe(session_id)`, `unsubscribe_topic(session_id, topic)`, `unsubscribe_all(session_id)`.
Internal lock (`threading.Lock` or `NopeLock` on Pyodide), executor/loop support.

#### `PubSubClient` (`pubsub/pubsub_client.py`)
Session-scoped facade bound to session ID:
`send_all`, `send_all_on_topic`, `send_others`, `send_others_on_topic`, `subscribe`, `subscribe_topic`, `unsubscribe`, `unsubscribe_topic`, `unsubscribe_all`.

### 2.8 Components / reactive hooks (`flet/components/*`)

#### Decorator / component model
- `@component(fn)` (`component_decorator.py`): marks callable as component; wrapper extracts `key` kwarg and delegates to current renderer `render_component(...)`; preserves function metadata (`__is_component__`, `__component_impl__`).
- `Component` (`component.py`, `@control("C")`): functional component wrapper. Fields: `fn`, `args`, `kwargs`, `_parent_component`, `_state`, `_contexts`, `memoized`, `_stale`, `visible`, `_b` body. Handles hook cursor/state, observable arg subscriptions, mount/unmount, diff patching via session, memoization (`_state.last_b/args/kwargs`), scheduling updates/effects.
- `Renderer` (`component.py`): tracks render stack/context snapshots; `render`, `render_component`, `set_memo`, `push_context/pop_context`, `with_context`, frame handling.
- `ComponentOwned` (`component_owned.py`): weakref owner base for hook/subscription lifecycle objects; identity equality required (`eq=False` on subclasses too).
- `unwrap_component(c)` (`public_utils.py`): resolves component wrapper chain to rendered payload (`_b`).

#### Hooks
- `use_state(initial: T | Callable[[],T]) -> (value, set_state)` (`hooks/use_state.py`): `StateHook` stores `value`, `subscription`, `version`; subscribes to `Observable` values; setter accepts value or updater fn and schedules component update on shallow change.
- `use_effect(setup, dependencies=None, cleanup=None)` (`hooks/use_effect.py`): `EffectHook` manages setup/cleanup/async task/cancellation/queued operations. `on_mounted(fn)` (deps []), `on_unmounted(fn)` (cleanup only), `on_updated(fn, dependencies=None)`.
- `use_ref(initial_value=None|T|Callable[[],T]) -> MutableRef[T]` (`hooks/use_ref.py`): stable mutable holder `.current` without rerender.
- `use_memo(calculate_value, dependencies=None)` (`hooks/use_memo.py`): memoizes computed value; deps `None` recompute every render, `[]` once.
- `use_callback(fn, dependencies=None)` (`hooks/use_callback.py`): memoized function identity via `use_memo`.
- `create_context(default_value) -> ContextProvider` and `use_context(provider)` (`hooks/use_context.py`): provider pushes value on renderer context stack; `use_context` walks component parent chain for nearest key, subscribes if value is Observable.
- `use_dialog(dialog: DialogControl|None)` (`hooks/use_dialog.py`): portals dialog to page overlay (`page._dialogs`), manages open/patch/dismiss/cleanup semantics across renders and unmount.

#### Observable / memo helpers
- `@observable(cls)` (`observable.py`): mixes `Observable` into class/dataclass.
- `Observable`: subscribes listeners `(sender, field|None)`, notifies on attribute set/del, wraps list/dict into `ObservableList`/`ObservableDict`, manual `notify()`, `__version__` counter.
- `ObservableSubscription`: binds observable to component and schedules component update.
- `ObservableList` / `ObservableDict`: mutation-aware wrappers notifying owner field.
- `memo(fn)` (`memo.py`): wrapper that sets renderer memo flag so component can skip rerender when props unchanged.

#### Router (`components/router.py`)
Declarative routing (React-router-like) for Flet components.
- `Route` dataclass: `path`, `index`, `component`, `children`, `loader`, `outlet`, `modal`, `recursive`.
- `LocationInfo`: `pathname`, `search`, `hash`.
- `Router(routes, not_found=None, manage_views=False)` component; route matching supports dynamic/optional/splat segments, nested/layout routes, index routes, recursive routes, loaders, outlet context, modal routes, and optional view-stack management (`manage_views`).
- Hooks/utilities: `use_route_location()`, `use_route_params()`, `use_route_outlet()`, `use_route_loader_data()`, `use_view_path()`, `is_route_active(path, exact=False)`.

### 2.9 Services / window / controls-surface runtime used by app

#### `Service` base (`controls/services/service.py`)
`@dataclass(kw_only=True)` base for service controls. `_auto_register=True` by default: on `__post_init__` registers itself with `context.page._services.register_service(self)` if page context exists. `init()` is preferred setup hook (service not attached to page during init; use `ft.context.page`).

#### `Window` (`controls/core/window.py`, `@control("Window")`)
Desktop window control (macOS/Windows/Linux). Important fields: `bgcolor`, `width/height`, `top/left`, min/max sizes, `opacity` (validated 0..1), `aspect_ratio`, `brightness`, `maximized/minimized/minimizable/maximizable/resizable/movable`, `full_screen`, `always_on_top/bottom`, `prevent_close`, `skip_task_bar`, `title_bar_hidden/buttons_hidden`, `frameless`, `progress_bar`, `focused`, `visible`, `shadow`, `alignment`, `badge_label`, `icon`, `ignore_mouse_events`, `on_event`.
Methods (async invoke): `wait_until_ready_to_show()`, `destroy()`, `center()`, `close()`, `to_front()`, `start_dragging()`, `start_resizing(edge: WindowResizeEdge)`.
Events/enums: `WindowEventType` (close/focus/blur/hide/show/maximize/unmaximize/minimize/restore/resize/resized/move/moved/leave_full_screen/enter_full_screen), `WindowResizeEdge`, `WindowEvent(type)`.

#### Service inventory (`controls/services/`)
Files present: `service.py`, `shared_preferences.py`, `storage_paths.py`, `url_launcher.py`, `clipboard.py`, `file_picker.py`, `connectivity.py`, `battery.py`, `accelerometer.py`, `barometer.py`, `gyroscope.py`, `magnetometer.py`, `user_accelerometer.py`, `shake_detector.py`, `screen_brightness.py`, `haptic_feedback.py`, `share.py`, `semantics_service.py`, `sensor_error_event.py`, `wakelock.py`, `browser_context_menu.py`.

Notable APIs:
- `SharedPreferences` (`@control("SharedPreferences")`): `set(key, value: str|int|float|bool|list[str]) -> bool` (validates type; Android reserved-prefix caveat), `get(key) -> Optional[value]`, `contains_key(key)`, `remove(key)`, `get_keys(key_prefix) -> list[str]`, `clear()`.
- `StoragePaths` (`@control("StoragePaths")`): async platform path getters; web-unsupported methods raise `FletUnsupportedPlatformException`. Methods include `get_application_cache_directory()`, `get_application_documents_directory()`, `get_application_support_directory()`, `get_downloads_directory()`, `get_external_cache_directories()`/`get_external_storage_directories()` (Android only), `get_library_directory()` (Apple only), `get_external_storage_directory()` (Android), `get_temporary_directory()`, `get_console_log_filename()`. Also documents env vars exposed by running Flet app: `FLET_APP_STORAGE_CACHE`, `FLET_APP_STORAGE_DATA`, `FLET_APP_STORAGE_TEMP`, `FLET_APP_CONSOLE`.
- `UrlLauncher` (`@control("UrlLauncher")`): `launch_url(url, *, mode=LaunchMode.PLATFORM_DEFAULT, web_view_configuration=None, browser_configuration=None, web_only_window_name=None)`, `can_launch_url(url) -> bool`, `close_in_app_web_view()`, `open_window(url, *, title=None, width=None, height=None)`, `supports_launch_mode(mode)`, `supports_close_for_launch_mode(mode)`. Supporting types: `LaunchMode` enum, `WebViewConfiguration`, `BrowserConfiguration`. `OpenUrl` client action binds `UrlLauncher.launch_url` for gesture-safe URL open.
- `Clipboard` (`@control("Clipboard")`): `set(value:str)`, `get() -> Optional[str]`, `set_image(bytes)`, `get_image() -> Optional[bytes]`, `set_files(list[str]) -> bool` (desktop only), `get_files() -> list[str]` (desktop/Android). `CopyToClipboard` client action for gesture-safe copy.
- `FilePicker` (`@control("FilePicker")`): event-driven/action-driven file picking/upload service. Types: `FilePickerFileType`, `FilePickerUploadFile`, `FilePickerFile`, `FilePickerResultEvent`, `FilePickerUploadEvent`. Methods include async `upload(files)`, `get_directory_path(...)`, `pick_files(...)`, `save_file(...)` (see file for full args). Has `on_result` / `on_upload` events. `PickFiles` client action exists.

(Other services in directory follow same `Service` control pattern and expose platform capability methods/events via `_invoke_method`; not all individually expanded here due to scope/budget but are present in inventory.)

### 2.10 Auth (`flet/auth/*`)

- `Authorization` (abstract): `dehydrate_token(saved_token)`, `get_token()`, `get_authorization_data() -> (authorization_url, state)`, `request_token(code)`.
- `AuthorizationService(Authorization)`: OAuth implementation used by `Page.login`. Constructor `(provider, fetch_user, fetch_groups, scope=None)`. Methods include `dehydrate_token`, `get_token`, `get_authorization_data` (uses `oauthlib` WebApplicationClient; state nonce), `request_token` (token exchange via httpx), internal refresh/user/group fetch helpers.
- `OAuthProvider` base: provider config (client id/secret, endpoints, redirect/scopes, user/group fetch hooks) and `_fetch_user/_fetch_groups` extension points.
- Concrete providers: `GitHubOAuthProvider`, `GoogleOAuthProvider`, `AzureOAuthProvider`, `Auth0OAuthProvider` (configured endpoints/scopes/user fetch behavior).
- `OAuthToken`: token fields/serialization (`to_json`/`from_json`).
- `User`, `Group`: user/group model objects.

### 2.11 Testing (`flet/testing/*`)

- `Tester` (`@control("Tester")`, service): programmatic UI test interactions. Methods include `pump`, `pump_and_settle`, `find_by_text`, `find_by_text_containing`, `find_by_key`, `find_by_tooltip`, `find_by_icon`, `find_by_semantics_identifier`, `take_screenshot(name)->bytes`, tap/mouse/drag/long_press/enter_text/wait_until_* style APIs (file contains full set).
- `Finder` dataclass: `id`, `count`, `index=0`; `first`, `last`, `at(index)`.
- `FletTestApp` (`testing/flet_test_app.py`): test harness that runs Python Flet app and Flutter integration tester (TCP/HTTP transports), manages screenshots/golden comparison, pump/settle, app startup/teardown.
- `RemoteTester`: remote tester variant for device/remote mode.
- `pytest_plugin.py` provides pytest integration hook(s) (`ensure_newline`, fixtures/helpers) for `flet_test_app` testing.

### 2.12 Utilities (`flet/utils/*`) relevant to runtime/app authors

- `browser.open_in_browser(url)` used by run.
- env/platform helpers: `get_bool_env_var`, `is_embedded`, `is_linux_server`, `is_pyodide`, `is_mobile`, platform checks.
- network/files: `get_free_tcp_port`, `get_current_script_dir`, path/file helpers.
- packaging/startup: `ensure_flet_desktop_package_installed`, `ensure_flet_web_package_installed` (`utils/pip.py`).
- `from_dict` for device/package info deserialization.
- `classproperty`, deprecated decorators, object patch/diff helpers (`object_model`), locks, string/slug/hash/json utilities.
- `version.py`: `flet_version`, `flutter_version`, `get_flet_version()`, `get_flutter_version()`, git/fvmrc fallback helpers.
## 3. Current app usage (src/ + tests/)

### 3.1 How flet is imported/used

- `import flet as ft` is used broadly across UI and services: `src/main.py:17`, `src/app_shell.py:14`, all screens under `src/screens/*` (e.g. `convert_screen.py:7`, `settings_screen.py:9`, `capture_screen.py:18`, `result_screen.py:8`), components (`src/components/*`), `src/core/state.py:10`, `src/core/theme.py:9`, `src/core/styles.py:7`, `src/core/notify.py:20`, `src/services/ad_service.py:14`, `src/services/media_io.py:14`, `src/services/notification_service.py:43`, `src/state/service_ctx.py:8`, `src/state/controller_ctx.py:9`.
- Type-only/limited imports: `from flet import ConnectivityType` inside `main()` (`src/main.py:321`); third-party extension packages also imported (`flet_audio`, `flet_audio_recorder`, `flet_camera`, `flet_permission_handler`, `flet_ads`, `flet_notifications`, `flet_video`).

### 3.2 Runtime features actually used today

**App bootstrap / lifecycle**
- `ft.run(main, assets_dir=assets_dir)` (`src/main.py:1292`).
- `async def main(page: ft.Page):` (`src/main.py:129`).
- Page property/config usage: `page.platform` (`main.py:140,335`), `page.web` (`main.py:142`), `page.title` (`main.py:147`), `page.theme_mode` read/write (`main.py:711-716`, `settings_screen.py:71,95`), `page.theme`/`page.dark_theme` (`main.py:720-721`), `page.window.min_width/min_height` (`main.py:723-724`), `page.on_app_lifecycle_state_change` (`main.py:376`), `page.on_connect` (`main.py:1121`), `page.on_disconnect` (`main.py:1122`).
- Task scheduling: `page.run_task(...)` used heavily for async startup/work/UI actions (`main.py:184,212,332,363,376,527,669,680,762,808,885,932,938,1014,1023,1024,1026,1031,1050,1059,1068,1083,1104,1106?` and many screens/components e.g. `settings_screen.py:113,175,182`, `filters_screen.py:81,487`, `job_card.py:122`).
- Dialogs: `page.show_dialog(...)` / `page.pop_dialog()` (`main.py:550,554,564,568,608,613,654,656,885,895,903,932,938`; `settings_screen.py:211,231,245,264`; `components/studio.py:164,172`).
- Navigation: no `page.push_route`/Router; app uses custom single-view state navigation. `page.views` is manually replaced/reset in one legacy guard (`main.py:1126-1128` uses `page.views.clear()/append(ft.View(...))` as safeguard; `app_shell.py` is the main single-view shell). `page.update()` used in rare direct places (`components/encoder_options/rows.py:44`, `main.py:1130`).

**Component model (Flet 1.1 reactive style)**
- `@ft.component` is used for the shell and every screen (`app_shell.py:200 AppShell`, all `src/screens/*_screen.py` component functions, `onboarding_screen.py`).
- Hooks used: `ft.use_state` (pervasive), `ft.use_effect` (`app_shell.py:224,310`, `filters_screen.py:81`, `settings_screen.py:80`), `ft.use_context` for app state (`state.py:66` style via `use_app_state`; screens call `use_app_state()`), and `ft.use_ref` in some screens (`join_screen.py:50` etc. not exhaustively listed).
- `ft.context.page` access pattern is used for safe page access outside direct callback arg (`app_shell.py:100,287`, `main.py` patterns, `components/brand_header.py:30`, `components/job_card.py:102`, `core/theme.py:148,162`, `screens/*` get `page = ft.context.page`).

**Controls/services/types in use (selected, runtime-relevant)**
- `ft.Service` base class for custom services: `AdService` (`services/ad_service.py:65`), `NotificationService` (`services/notification_service.py:56`).
- Built-in services used: `ft.FilePicker()` (`media_io.py:44`), `ft.Clipboard()` (`main.py:1011`), `ft.UrlLauncher()` (`main.py:1012`), `ft.AudioRecorder()` (`main.py:355, capture_screen.py`), `ft.PermissionHandler()` (`main.py:354`).
- UI/layout/controls heavily used: `SafeArea`, `Container`, `Column/Row`, `Text`, `Icon`, `Button`, `NavigationBar/Destination`, icons/colors/alignment/padding/borders/animation/theme types. (Control-surface usage is extensive; 1729 `ft.` occurrences in `src/`.)
- Theme/visual runtime types: `ft.ThemeMode`, `ft.Theme`, `ft.ColorScheme`, colors (`ft.Colors`), fonts via `page.fonts`.

**State architecture (app-side, not flet built-in observable)**
- App uses custom dataclass `AppState` + manual listener set (`src/core/state.py`: `subscribe_state`, `notify_state`, `use_app_state` hook around Flet context/state). It does not use `ft.Observable`/`@ft.observable`.
- `ft.use_state` holds local UI state and controller-side copies; app manually propagates selected global changes.

### 3.3 Flet runtime APIs present but NOT used by the app (or barely)

Not used in src/tests (grep-based):
- `page.push_route`/`page.go`-style route stack management (no matches), `page.pop_views_until` (no matches). `page.render(AppShell)` is used once at bootstrap (`src/main.py:1110`); `page.render_views` is not used.
- `ft.Observable`/`@ft.observable`, `ft.memo`/`use_memo`/`use_callback` are not used.
- `ft.use_context`/`create_context` from Flet are not used directly (app defines custom provider hooks: `ServiceCtx`, `ControllerMethodsCtx`, `AppStateCtx`).
- `use_dialog` hook is not used.
- `SharedPreferences`, `StoragePaths`, `PubSubClient`/`page.pubsub`, `SessionStore`/`page.session.store` are not used.
- `page.login/logout/auth`, `page.get_upload_url`, `page.get_device_info/get_package_info`, `page.set_allowed_device_orientations`, `page.wait_until_visible` are not used.
- `page.take_screenshot`/`page.take_animation` page methods are not used (app has no screenshot flow).
- `page.services` registry is used implicitly by `ft.Service` auto-registration/custom services (`AdService`, `NotificationService`) but not directly managed.
- `context.enable_auto_update/disable_auto_update` not called; app relies on default/component-mode behavior.
- `DataChannel` APIs, `OpenUrl`/`CopyToClipboard` client actions are not used.

Also not used: app does not leverage `page.query` / `UrlLauncher.open_window` OAuth helpers, and no FastAPI/web embedding (`flet.fastapi`) in app code.

### 3.4 Tests

- `tests/test_media_io.py` imports `flet as ft` and validates `ft.FilePickerFile` behavior (`tests/test_media_io.py:5,38,40,42...`) for file name normalization/uniqueness.
- No integration tests use `flet.testing.FletTestApp`/`Tester`/`Finder` in `tests/`.
## 4. Gaps / opportunities for this app (modern, beautiful, reactive Flet 1.1.2)

These are concrete runtime features available in installed Flet 1.1.2 but currently unused or underused by FFmpeg Studio.

### 4.1 Architecture / state

1. **Use `ft.Observable` + `@ft.observable` for AppState (or selected sub-state) instead of manual listener+copy pattern.**
   - Current: `src/core/state.py` manually manages `_listeners`, `subscribe_state()`, `notify_state()`, and copies state into local hook fields.
   - Opportunity: make state objects observable and pass them into components/hooks so Flet's component subscription mechanism schedules updates automatically (`observable.py` + `use_state` observable subscription support). This would reduce manual "remember to notify" bugs and simplify controller->UI propagation.
   - Where: `src/core/state.py`, `src/main.py` (notify sites), screen components consuming `use_app_state()`.

2. **Consider `ft.memo` / `use_memo` / `use_callback` for expensive pure subtrees.**
   - Current: large component trees rerender on state changes; no memoization helpers used.
   - Opportunity: memoize stable screen sections (job cards, encoder option rows, static lists) and callback identities passed deep into controls.
   - Where: `src/components/job_card.py`, `src/components/encoder_options/*`, screen lists in `history_screen.py`/jobs rendering.

3. **Use `use_context`/`create_context` for service/controller dependency injection where appropriate.**
   - Current: custom provider hooks (`ServiceCtx`, `ControllerMethodsCtx`, `AppStateCtx`) implement a similar pattern manually.
   - Opportunity: standardize on Flet context primitives for clearer lifecycle and less bespoke infra; or keep current but align semantics with `use_context` expectations.

4. **Use `use_dialog()` hook for declarative dialog lifecycle.**
   - Current: imperative `page.show_dialog()`/`page.pop_dialog()` in `main.py`, `settings_screen.py`, `components/studio.py`.
   - Opportunity: dialog visibility can be component-state driven (especially onboarding/update/confirm dialogs), reducing manual stack bookkeeping and ensuring unmount cleanup.

### 4.2 Navigation / app structure

5. **Adopt `ft.Router` / route hooks (`Route`, `use_route_*`, `is_route_active`) for deep-linkable tool screens, while preserving the "single-view shell" safety model carefully.**
   - Current: manual `ACTIVE_VIEWS` + `use_state` branching (`src/app_shell.py`) and manual back handling (`main.py` pop_intercept/swap logic). No URL/deep-link routing.
   - Opportunity: Router provides path matching, params, loaders, and modal routes. Could map `/convert`, `/jobs`, `/settings`, `/result/:id` etc. for desktop/web deep links.
   - Caveat: app explicitly avoids Navigator view-stack underflow on Android; any Router adoption must keep `manage_views=False`/single-view rendering pattern or be validated against Android back behavior.

6. **Use `page.query` / route params for startup deep links and share intents.**
   - Current: no query parsing; imports handled through Android share intent/native bridge.
   - Opportunity: on web/desktop, support `?view=convert&input=...` or restore targets.

### 4.3 Persistence / platform services

7. **Use `ft.SharedPreferences` for small settings/flags (onboarding done, consent, last tab/view, UI prefs) instead of custom JSON file for all prefs.**
   - Current: settings persisted via custom `StorageService` (`services/storage_service.py`) and `state.settings`.
   - Opportunity: SharedPreferences gives lightweight cross-platform key-value storage with async API; useful for quick flags and migration-safe prefs. `StoragePaths` can expose platform-specific dirs.
   - Caveat: keep sensitive/complex config in file if needed; SharedPreferences has type/key constraints.

8. **Use `ft.StoragePaths` for cache/temp/log paths instead of hand-rolled path logic.**
   - Current: custom storage path handling in `core/storage_paths.py`.
   - Opportunity: standardize on Flet-provided app cache/support/temp/console locations (`get_application_cache_directory`, `get_application_support_directory`, `get_temporary_directory`, `get_console_log_filename`), with known env vars (`FLET_APP_STORAGE_*`).

9. **Use `page.get_upload_url()` if web upload flows are added.**
   - Current: local file picker/copy workflows only; no upload URL generation.
   - Opportunity: relevant if introducing browser/web mode uploads.

### 4.4 UX / runtime capabilities

10. **Use `page.wait_until_visible()` for background-sensitive work loops.**
    - Current: custom lifecycle flag handling exists (`main.py` app lifecycle state, recorder/video polling, queue drain). Not all periodic producers gate on visibility.
    - Opportunity: for image/frame/preview producers (if added) and expensive polling loops, await `wait_until_visible()` to avoid backlog while hidden.

11. **Use `page.get_device_info()` / `page.get_package_info()` for diagnostics and about screen.**
    - Current: engine/build info is custom-probed; no Flet device/package metadata surfaced.
    - Opportunity: enrich Engine Info / bug report / settings with platform/device/app package metadata.

12. **Use `OpenUrl` / `CopyToClipboard` client actions for gesture-safe web actions.**
    - Current: uses service calls via `services.url_launcher.launch_url` and `services.clipboard.set` through `page.run_task` (`settings_screen.py:175,182`).
    - Opportunity: for buttons triggered by user gesture, declarative client actions reduce popup/clipboard restrictions on web.

13. **Use `UrlLauncher.open_window(...)` for OAuth/web popup flows (future).**
    - Not currently needed; relevant if login/cloud sync is added.

14. **Use `page.run_task` return `TaskFuture` for cancellable background tasks where appropriate.**
    - Current: tasks are fired and mostly forgotten.
    - Opportunity: keep futures for cancellable startup checks/polls (update check, connectivity refresh) to avoid stale work on shutdown/view change.

15. **Expose runtime error surface via `page.on_error` / `page.error()` consistently.**
    - Current: custom logging/snackbars; `page.error()` not used.
    - Opportunity: centralize unexpected async failures to session error reporting for easier diagnostics.

16. **Theme/locale/media reactivity hooks.**
    - Current: theme mode handled manually (`page.theme_mode`, custom state). No `on_platform_brightness_change`, `on_media_change`, or `locale_configuration`.
    - Opportunity: react to system brightness/locale/window resize for a more polished adaptive UI (compact/expanded layouts, localization-ready routing).

17. **Multi-view/window controls.**
    - Current: single-window mobile/desktop app. No `Window` event usage, no multi-view.
    - Opportunity: desktop enhancements (prevent close confirmation with `window.prevent_close` + `on_event`, progress bar on taskbar via `window.progress_bar` during long exports, focus/bring-to-front on completion).

18. **PubSub for decoupled cross-session/page messaging (future/web multi-session).**
    - Not needed now (single-user local app), but available via `page.pubsub` for collaborative/web scenarios.

### 4.5 Testing gaps

19. **No Flet integration/UI tests using `flet.testing.FletTestApp` / `Tester`.**
    - Current tests cover engine/storage/media logic; only one test imports flet (`tests/test_media_io.py`).
    - Opportunity: add smoke UI tests for navigation, onboarding gate, job card actions, settings toggles, and dialog flows using `FletTestApp` and `Tester` (CI may need Flutter/Flet test host setup as per plugin).

## 5. Practical "use next" shortlist (high value, low risk)

1. `ft.Observable`/`@observable` or slimmer state-notify bridge for `AppState` (reduce manual notify/copy bugs).
2. `ft.StoragePaths` for cache/temp/log directories (align with Flet app storage conventions).
3. `ft.SharedPreferences` for tiny flags (terms/onboarding/view restore) where schema is simple.
4. `OpenUrl` / `CopyToClipboard` client actions for web-safe gestures.
5. `page.get_device_info()` / `page.get_package_info()` in Engine Info / diagnostics.
6. `window.on_event` + `window.progress_bar` for desktop polish.
7. Add at least one `FletTestApp` smoke test for shell navigation.

## 6. Evidence notes

- `ft.run` signature/defaults verified from source and `inspect.signature`.
- App usage evidence collected via `grep` in `src/` and `tests/` (file:line cited above).
- `Page`/`BasePage` runtime methods verified from installed source (`controls/page.py`, `controls/base_page.py`).
- Component/hooks behavior verified from installed source (`components/component.py`, `components/hooks/*.py`, `components/observable.py`, `components/router.py`).
