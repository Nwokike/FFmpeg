# httpx 0.28.1 API map (installed)

## Header / source-of-truth

- **Package:** `httpx` `0.28.1` (`__version__.__version__` / dist metadata).
- **Install path (source read):** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/httpx/`
- **Dist metadata:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/httpx-0.28.1.dist-info/METADATA` (Metadata-Version 2.3).
- **Upstream (metadata):** Homepage/Source `https://github.com/encode/httpx`, Docs `https://www.python-httpx.org`, Changelog `https://github.com/encode/httpx/blob/master/CHANGELOG.md`. PyPI release metadata reports 0.28.1 fix "Reintroduced supposedly-private `URLTypes` shortcut" (`METADATA` "Release Information").
- **License:** BSD-3-Clause (`METADATA` License / Classifier `License :: OSI Approved :: BSD License`; README also states BSD licensed).
- **Profile:** synchronous + asynchronous HTTP client API; network I/O is delegated to `httpcore` (`httpx._transports.default` builds `httpcore.ConnectionPool`/`HTTPProxy`/`SOCKSProxy` and async equivalents; maps `httpcore` exceptions to `httpx` exceptions). HTTP/1.1 via `httpcore`/`h11`; HTTP/2 optional (`h2` extra).
- **Supported Python (metadata):** `Requires-Python: >=3.8`; classifiers list 3.8-3.12. (Installed in this project's Python 3.14 venv; runtime compatibility is an environment fact, not a metadata claim.)

### Dependencies (METADATA / README)

- **Required:** `anyio`, `certifi`, `httpcore==1.*`, `idna`.
- **Optional extras:** `brotli` (`brotli` on CPython, `brotlicffi` otherwise), `cli` (`click==8.*`, `pygments==2.*`, `rich<14,>=10`), `http2` (`h2<5,>=3`), `socks` (`socksio==1.*`), `zstd` (`zstandard>=0.18.0`).
- **README dependency notes:** `httpcore` is the underlying transport; `h11` provides HTTP/1.1 (transitive via httpcore); `sniffio` is used for async library autodetection (ASGI transport uses sniffio to detect trio).
- **Typing:** uses `typing_extensions` patterns only where needed in source (no runtime dep declared; code is type-annotated).

### Files read (every `.py`, 23 files)

`httpx/__init__.py`, `httpx/__version__.py`, `httpx/_api.py`, `httpx/_auth.py`, `httpx/_client.py`, `httpx/_config.py`, `httpx/_content.py`, `httpx/_decoders.py`, `httpx/_exceptions.py`, `httpx/_main.py`, `httpx/_models.py`, `httpx/_multipart.py`, `httpx/_status_codes.py`, `httpx/_types.py`, `httpx/_urlparse.py`, `httpx/_urls.py`, `httpx/_utils.py`, `httpx/_transports/__init__.py`, `httpx/_transports/asgi.py`, `httpx/_transports/base.py`, `httpx/_transports/default.py`, `httpx/_transports/mock.py`, `httpx/_transports/wsgi.py`.

Also inspected: `httpx/py.typed`, `httpx-0.28.1.dist-info/METADATA` (+ dist-info listing).

## 1. Public API surface (from `httpx/__init__.py`)

Exports/re-exports: `__description__`, `__title__`, `__version__`, `ASGITransport`, `AsyncBaseTransport`, `AsyncByteStream`, `AsyncClient`, `AsyncHTTPTransport`, `Auth`, `BaseTransport`, `BasicAuth`, `ByteStream`, `Client`, `CloseError`, `codes`, `ConnectError`, `ConnectTimeout`, `CookieConflict`, `Cookies`, `create_ssl_context`, `DecodingError`, `delete`, `DigestAuth`, `get`, `head`, `Headers`, `HTTPError`, `HTTPStatusError`, `HTTPTransport`, `InvalidURL`, `Limits`, `LocalProtocolError`, `main`, `MockTransport`, `NetRCAuth`, `NetworkError`, `options`, `patch`, `PoolTimeout`, `post`, `ProtocolError`, `Proxy`, `ProxyError`, `put`, `QueryParams`, `ReadError`, `ReadTimeout`, `RemoteProtocolError`, `request`, `Request`, `RequestError`, `RequestNotRead`, `Response`, `ResponseNotRead`, `stream`, `StreamClosed`, `StreamConsumed`, `StreamError`, `SyncByteStream`, `Timeout`, `TimeoutException`, `TooManyRedirects`, `TransportError`, `UnsupportedProtocol`, `URL`, `USE_CLIENT_DEFAULT`, `WriteError`, `WriteTimeout`, `WSGITransport`. `__init__` sets `__module__ = "httpx"` for exported names and lazily exposes `main()` with a friendly error if CLI deps are missing.

## 2. Client construction / config

### `Client` (`_client.py`, `BaseClient` + `Client`)

Constructor (`Client.__init__`, signature confirmed from installed package):
- `auth: AuthTypes | None = None`
- `params: QueryParamTypes | None = None`
- `headers: HeaderTypes | None = None`
- `cookies: CookieTypes | None = None`
- `verify: ssl.SSLContext | str | bool = True` (default SSL context with certifi; `False` disables verification; `str` path is deprecated; `ssl.SSLContext` custom)
- `cert: CertTypes | None = None` (deprecated; prefer configuring SSLContext)
- `trust_env: bool = True` (env proxies/SSL cert env vars; env proxies disabled when `transport` is supplied)
- `http1: bool = True`
- `http2: bool = False` (requires `h2` / `httpx[http2]`; raises ImportError with install hint)
- `proxy: ProxyTypes | None = None` (single proxy URL/Proxy; mapped to `all://`)
- `mounts: Mapping[str, BaseTransport | None] | None = None` (URLPattern-keyed transports/proxies; merged over env/default proxy map)
- `timeout: TimeoutTypes = DEFAULT_TIMEOUT_CONFIG` (`Timeout(timeout=5.0)`)
- `follow_redirects: bool = False`
- `limits: Limits = DEFAULT_LIMITS` (`max_connections=100, max_keepalive_connections=20, keepalive_expiry=5.0`)
- `max_redirects: int = DEFAULT_MAX_REDIRECTS` (`20`)
- `event_hooks: Mapping[str, list[EventHook]] | None = None` (keys: `"request"`, `"response"`)
- `base_url: URL | str = ""` (normalized to trailing slash)
- `transport: BaseTransport | None = None`
- `default_encoding: str | Callable[[bytes], str] = "utf-8"`

Behavior: builds default `HTTPTransport` unless custom `transport` given; builds proxy/mount transports via `HTTPTransport` per proxy; mounts sorted by `URLPattern` specificity. Client state: `UNOPENED -> OPENED -> CLOSED`; cannot reopen after close; context manager enters/exits transport and mounts.

### `AsyncClient` (`_client.py`)

Same conceptual options; typed for async: `mounts: Mapping[str, AsyncBaseTransport | None]`, `transport: AsyncBaseTransport | None`; default transport is `AsyncHTTPTransport`. Uses `async with`, `aclose()`, `await send()`/`await request()`.

### Shared `BaseClient` behavior

- Properties/setters: `timeout`, `event_hooks`, `auth`, `base_url`, `headers`, `cookies`, `params`, `trust_env`, `is_closed`.
- Default headers set on client: `Accept: */*`, `Accept-Encoding: <supported decoders except identity>`, `Connection: keep-alive`, `User-Agent: python-httpx/<version>` (`USER_AGENT`).
- `build_request(...)` merges client params/headers/cookies with request args; merges relative URL with `base_url` (base forced trailing slash, leading slash stripped from merge path); per-request `extensions["timeout"]` populated from resolved timeout when absent.
- `auth` resolution: `None`; tuple -> `BasicAuth`; `Auth` instance; callable -> `FunctionAuth`; else `TypeError`. Per-request `USE_CLIENT_DEFAULT` falls back to client auth; otherwise URL userinfo becomes `BasicAuth`.
- Redirect handling (`_redirect_*`): rewrites method on 301/302/303 per rules (303/302 non-HEAD -> GET; 301 POST -> GET); strips `Authorization` on cross-origin non-HTTPS-upgrade redirects; updates `Host`; drops body headers/content when switching to GET; removes `Cookie` header and relies on cookie jar; reattaches fragment if missing; resolves relative/ malformed absolute Location; rejects invalid Location as `RemoteProtocolError`.
- `event_hooks`: request hooks run before send; response hooks run after response (async hooks awaited in async client). No hook error swallowing.

## 3. Request/response lifecycle and methods

### Client methods

- `request(method, url, *, content=None, data=None, files=None, json=None, params=None, headers=None, cookies=None, auth=USE_CLIENT_DEFAULT, follow_redirects=USE_CLIENT_DEFAULT, timeout=USE_CLIENT_DEFAULT, extensions=None) -> Response`.
- Convenience: `get/options/head/post/put/patch/delete` (body-less methods omit content/data/files/json).
- `stream(...)` context manager returns response with body not eagerly read; closes response on exit.
- `send(request, *, stream=False, auth=USE_CLIENT_DEFAULT, follow_redirects=USE_CLIENT_DEFAULT) -> Response`: sends prebuilt `Request`; enforces opened state; handles auth flow, redirects, event hooks; reads body unless `stream=True`; on exception closes response and re-raises.
- `build_request(...)` returns `Request` without sending.

`AsyncClient` mirrors with `await`/`async with` and `aclose()`.

### Top-level API (`_api.py`)

`request/get/options/head/post/put/patch/delete/stream` convenience functions create a one-shot `Client` per call (`with Client(...) as client:`). They accept `verify`, `cert` is not exposed top-level (only `verify`), `trust_env`, `follow_redirects`, `timeout`, `proxy`, `cookies`, `auth`, `params`, `headers`, and body args where applicable. Good for simple scripts; poor for repeated calls (no pooling/reuse).

### `Request` (`_models.py`)

- Constructor: `method, url, *, params=None, headers=None, cookies=None, content=None, data=None, files=None, json=None, stream=None, extensions=None`.
- Method uppercased; URL merged with params; cookies from `Cookies(...).set_cookie_header(self)`.
- If `stream` is None: encodes content/data/files/json via `_content.encode_request` (multipart boundary may come from content-type); sets default headers (`Host`, `Content-Length`/`Transfer-Encoding` as needed; `Content-Length: 0` for bodyless POST/PUT/PATCH cases handled by prepare); reads body into memory unless stream is not a `ByteStream`? (code: if `isinstance(stream, ByteStream): self.read()`; iter/async iter streams remain unread).
- If `stream` is provided: no auto content headers (used for redirects/server-side/low-level transport cases).
- `content` property requires prior read (`RequestNotRead`); `read()`/`aread()` consume and cache; streaming consumed into bytes may be replaced by `ByteStream`.
- Pickling drops `extensions` and `stream` (replaced by `UnattachedStream`).

### `Response` (`_models.py`)

- Constructor: `status_code, *, headers=None, content=None, text=None, html=None, json=None, stream=None, request=None, extensions=None, history=None, default_encoding='utf-8'`.
- Key properties/state: `status_code`, `headers`, `request`, `next_request`, `extensions`, `history`, `is_closed`, `is_stream_consumed`, `default_encoding`, `elapsed` (set when bound stream closes), `http_version`/`reason_phrase` (from extensions or defaults), `url`, `encoding`/`charset_encoding`, `content`/`text`, `cookies`, `links`, `num_bytes_downloaded`.
- `raise_for_status()` returns `self` for success; raises `HTTPStatusError` for 4xx/5xx (and includes redirect-location message for redirect statuses with location) with request/response attached.
- `json(**kwargs)` uses `jsonlib.loads(self.content, **kwargs)`.
- Decoding: content-encoding handled by `SUPPORTED_DECODERS` (`identity`, `gzip`, `deflate`, `br` if brotli installed, `zstd` if zstandard installed); unknown encodings ignored.
- Text decoding: charset from `Content-Type` when known, else `default_encoding` (string or callable taking bytes).
- Sync iteration/read: `read()`, `iter_bytes(chunk_size=None)`, `iter_text(chunk_size=None)`, `iter_lines()`, `iter_raw(chunk_size=None)`, `close()`.
- Async iteration/read: `aread()`, `aiter_bytes()`, `aiter_text()`, `aiter_lines()`, `aiter_raw()`, `aclose()`.
- Streaming constraints: cannot call sync iterator/close on async stream and vice versa (`RuntimeError`); consumed/closed stream raises `StreamConsumed`/`StreamClosed`; `num_bytes_downloaded` counts raw bytes.

## 4. Auth, cookies, headers, params, URL

### Auth (`_auth.py`)

- `Auth`: base class. `auth_flow(request)` generator yields requests/receives responses. `requires_request_body`/`requires_response_body` flags control pre-read in sync/async wrappers. `sync_auth_flow` / `async_auth_flow` default implementations drive `auth_flow`.
- `FunctionAuth`: wraps callable `(Request) -> Request` (one-shot).
- `BasicAuth(username, password)`: sets `Authorization: Basic ...`.
- `DigestAuth(username, password)`: challenge-response; supports MD5/MD5-SESS/SHA/SHA-SESS/SHA-256/256-SESS/SHA-512/512-SESS; parses `WWW-Authenticate: Digest ...`; resends request with `Authorization`; carries cookies on challenge retry; raises `ProtocolError` for malformed challenge.
- `NetRCAuth(file=None)`: lazy-imports `netrc`; looks up by `request.url.host`; falls back to no auth when absent.

### Cookies / Headers (`_models.py`)

- `Headers`: case-insensitive multi-dict, preserves raw bytes; ASCII/UTF-8/ISO-8859-1 encoding fallback; `get_list(split_commas=False)`; multi-item storage; sensitive headers obfuscated in repr (`authorization`, `proxy-authorization`).
- `Cookies`: mutable mapping backed by `CookieJar`; accepts dict/list/Cookies/CookieJar; `set(name, value, domain='', path='/')`; `get`/`delete` can disambiguate by domain/path (`CookieConflict` on ambiguous multi-match get); `extract_cookies(response)` / `set_cookie_header(request)` use urllib cookie compat adapters; `clear`, `update`, iteration/len/bool/repr.

### URL / QueryParams (`_urls.py`, `_urlparse.py`)

- `URL`: RFC3986/WHATWG-inspired parser/normalizer (`_urlparse` + `idna`). Components: scheme, userinfo/username/password, host/raw_host (IDNA), port (default ports normalized to `None` for http/https/ws/wss/ftp), netloc, path, query/raw_path, params/fragment. Supports `copy_with`, `copy_set_param/add_param/remove_param/merge_params`, `join`, equality/hash/string/repr (password masked). `raw` namedtuple is deprecated.
- `QueryParams`: immutable multi-dict; supports str/bytes/dict/list/tuple/QueryParams init; `get`, `get_list`, `set/add/remove/merge` return new instances; mutation methods (`update`, `__setitem__`) raise RuntimeError (immutability since 0.18.0); bool/empty semantics explicit.

## 5. Timeouts, limits, proxy, SSL config (`_config.py`)

- `Timeout`: fields `connect/read/write/pool`. Accepts single default, 4-tuple, `Timeout` instance, or explicit named components; `UNSET` sentinel enforces "default or all four" rule. `DEFAULT_TIMEOUT_CONFIG = Timeout(timeout=5.0)`.
- `Limits`: `max_connections=None` default in class but module default is `Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=5.0)`.
- `Proxy`: `url`, optional `ssl_context`, `auth` (tuple; also extracted from URL userinfo), `headers`; schemes allowed: `http`, `https`, `socks5`, `socks5h`; `raw_auth` bytes helper.
- `create_ssl_context(verify=True, cert=None, trust_env=True)`: uses certifi by default; honors `SSL_CERT_FILE`/`SSL_CERT_DIR` when `trust_env`; `verify=False` disables verification (`CERT_NONE`); `str` verify and `cert=` are deprecated.

## 6. Transports

### Base (`_transports/base.py`)

- `BaseTransport.handle_request(Request) -> Response` / context manager / `close()`.
- `AsyncBaseTransport.handle_async_request(Request) -> Response` / async context manager / `aclose()`.

### Default network transports (`_transports/default.py`)

- `HTTPTransport` / `AsyncHTTPTransport` wrap `httpcore` pools/proxies.
- Args: `verify`, `cert`, `trust_env`, `http1`, `http2`, `limits`, `proxy`, `uds`, `local_address`, `retries=0`, `socket_options=None`.
- Proxy mapping: HTTP(S) -> `httpcore.HTTPProxy` / `AsyncHTTPProxy`; SOCKS5(S) -> `httpcore.SOCKSProxy` / `AsyncSOCKSProxy` (requires `socksio`); enforces known scheme.
- Maps httpcore exceptions to httpx exceptions (`TimeoutException/ConnectTimeout/ReadTimeout/WriteTimeout/PoolTimeout/NetworkError/ConnectError/ReadError/WriteError/ProxyError/UnsupportedProtocol/ProtocolError/LocalProtocolError/RemoteProtocolError`) via `map_httpcore_exceptions()`.
- Response stream wrappers (`ResponseStream` / `AsyncResponseStream`) iterate httpcore stream and map exceptions.

### Mock / app transports

- `MockTransport` (`_transports/mock.py`): sync+async handler adapter; reads request body before dispatch; async handler may return coroutine.
- `WSGITransport` (`_transports/wsgi.py`): routes request into WSGI app; supports `script_name`, `remote_addr`, `wsgi_errors`, `raise_app_exceptions`.
- `ASGITransport` (`_transports/asgi.py`): async ASGI3 transport; supports `root_path`, `client`, `raise_app_exceptions`; uses sniffio/trio or asyncio event.

## 7. Content/decoding/multipart

- `_content.py`: encodes `content` (bytes/str/iter/async iter/file-like), `data` (form-urlencoded; dict/list values), `files` (multipart), `json`, `text`, `html`. `data=<raw bytes/iter>` is deprecated compatibility path (warns, treated as content). Unattached streams raise `StreamClosed`; consumed generator streams raise `StreamConsumed`.
- `_multipart.py`: multipart form-data fields/files; computes content-length when knowable, else chunked; guesses content type; rejects text-mode file uploads.
- `_decoders.py`: `Identity`, `Deflate`, `GZip`, `Brotli` (optional), `ZStandard` (optional), `MultiDecoder`; `ByteChunker`/`TextChunker`/`TextDecoder`/`LineDecoder`; `SUPPORTED_DECODERS` registry.

## 8. Exceptions (`_exceptions.py`)

Hierarchy (as documented in module): `HTTPError` -> `RequestError` -> `TransportError` (timeout/network/protocol/proxy/unsupported) and `DecodingError`, `TooManyRedirects`; `HTTPStatusError` is an `HTTPError` sibling (not `RequestError`). Also `InvalidURL`, `CookieConflict`, `StreamError` (`StreamConsumed`, `StreamClosed`, `ResponseNotRead`, `RequestNotRead`).

Notable semantics: `request_context` attaches request to raised `RequestError`. `HTTPStatusError` carries `request` and `response`. Top-level convenience catches in app code should distinguish timeout/network/protocol/status/redirect/decoding as needed.

## 9. Status codes (`_status_codes.py`)

`codes` is an `IntEnum` with reason phrases and helpers: `get_reason_phrase`, `is_informational/success/redirect/client_error/server_error/is_error`. Lowercase compatibility attributes are also set (`codes.ok`, etc.).

## 10. CLI (`_main.py`)

`httpx.main()` Click+Rich+Pygments command-line client (optional `[cli]` extra). Not relevant to app runtime.

## 11. Current app usage (exact)

### Production source

- `src/services/update_service.py:9` imports `httpx`.
- `src/services/update_service.py:18-29` defines module-level pooled async client config: `_TIMEOUT = httpx.Timeout(connect=3.0, read=4.0, write=4.0, pool=2.0)`, `_TRANSPORT = httpx.AsyncHTTPTransport(retries=2)`, lazy singleton `_client()` recreates when `None` or `is_closed`; `AsyncClient(timeout=_TIMEOUT, follow_redirects=True, transport=_TRANSPORT)`.
- `src/services/update_service.py:32-38` `close_client()` awaits `aclose()` on shutdown.
- `src/services/update_service.py:85-102` `check_for_updates()` does `await _client().get(UPDATE_CONFIG_URL)`, `resp.raise_for_status()`, catches `(httpx.TimeoutException, httpx.NetworkError)` as unreachable, catches `httpx.HTTPStatusError` (special-cases 403/404), then generic `Exception`; parses JSON via `resp.json()`.
- `src/services/engine_service/ops_network.py:14` imports `httpx`.
- `src/services/engine_service/ops_network.py:269-371` `_open_https_via_httpx(...)` uses sync `httpx.Client(follow_redirects=True)` as context manager for HTTPS/HLS fallback: `client.stream("GET", url, timeout=_HLS_TIMEOUT)` for a 512B sniff then inline plain-file download (`resp.iter_bytes(...)`) or HLS playlist fetch/download helpers (`client.get(...)`, `client.stream(...).iter_bytes(...)`), with manual cancel/deadline/cap checks.
- `src/services/engine_service/ops_network.py:94-100` treats `(httpx.TimeoutException, httpx.NetworkError)` as transient HLS segment retry conditions.
- `src/services/engine_service/ops_network.py:393-486` network open/record path: prefers native FFmpeg/PyAV TLS (`_tls_available()` / `av.open` + certifi `ca_file` via `core.net.network_options()`), falls back to httpx only when TLS unavailable or native TLS/cert/HLS-child issues occur; maps `httpx.TimeoutException/HTTPStatusError/NetworkError/TooManyRedirects/DecodingError/HTTPError` to user-facing `ValueError`s.
- `src/services/engine_service/__init__.py:94,208` and `src/services/engine_service/service.py:95,172` expose/wrap `_open_https_via_httpx` for patchable service API.
- `src/screens/streams_screen.py:26` imports `httpx` (screen module-level import; stream UI also uses network preflight paths around httpx-capable engine behavior).
- `src/core/net.py:8` comment documents certifi/httpx relationship for TLS trust.
- `src/screens/license_view.py:50` includes `httpx` in third-party license inventory.

### Tests (behavior locks)

- `tests/test_update_service.py` patches `services.update_service.httpx.AsyncClient` with `httpx.MockTransport`; asserts success/newer/404/timeout/invalid-json/build-number/version cases and that a closed client is recreated.
- `tests/test_https_stream.py` verifies HTTPS fallback is used only on TLS-less wheel path; HTTP is not routed through httpx; native TLS-capable path avoids httpx; cancellation closes stream and removes partial temp file.
- `tests/test_hls_record.py` fakes `httpx.Client`/streaming responses to test HLS master/media resolution, encrypted-key rejection, redirect resolution, non-media rejection, cap enforcement, retry on `ReadError`, no-retry on 403 `HTTPStatusError`, duration/cancel handling, and TLS-vs-httpx fallback decision.
- `tests/test_e2e_real_media.py:7,404` references httpx in the real HLS path and asserts no httpx/traceback/exception/connecterror noise in a real-stream scenario.

## 12. Gaps / opportunities / cautions (app-specific)

### Good fits (aligned with current use)

- **Keep the pooled `AsyncClient` for update checks** (`update_service.py`): correct for repeated probes; explicit per-phase `Timeout` is appropriate. `close_client()` lifecycle hook is good; consider wiring it into app shutdown if not already.
- **Typed exception mapping is already mostly right:** catching `TimeoutException`/`NetworkError` for reachability and `HTTPStatusError` for server responses matches httpx hierarchy. For HLS/download fallback, mapping `TooManyRedirects`/`DecodingError`/`HTTPError` is also defensible.
- **Streaming downloads with `iter_bytes()` + cancel checks** are the right primitive for large HTTPS/HLS segment/file fallback; `Client.stream()` context manager ensures response close.
- **`MockTransport`** is the right test seam (already used).
- **`follow_redirects=True`** is appropriate for update manifest and download fallback where mirrors/CDNs redirect.
- **Explicit transport (`AsyncHTTPTransport(retries=2)`)** gives bounded connection-level retries for update checks.

### Opportunities (use cautiously)

- **Shared client defaults/policy object:** centralize timeout/redirect/UA/header policy for network fallback and update checks (app already has `core.net` for FFmpeg TLS options; httpx policy could live beside it). Avoid global state beyond deliberate lifecycle-managed clients.
- **Proxy support from user settings:** httpx supports `proxy=` and `mounts=` (HTTP/HTTPS/SOCKS with extra). Only expose if product/settings model supports it; current app does not configure proxies.
- **`trust_env` control:** default reads env proxies/certs. For deterministic app behavior/privacy, consider explicit `trust_env` policy (but be mindful Android/desktop expectations).
- **HTTP/2 only when needed:** available via `http2=True` + extra; not justified by current app needs.
- **Event hooks** can centralize lightweight logging/metrics, but avoid noisy logs on mobile and avoid leaking URLs/headers.
- **`raise_for_status()` + `response.status_code`** is already used; keep error bodies out of UI.

### Not a fit / avoid

- **Do not replace PyAV/native FFmpeg networking broadly with httpx.** Native open is preferred when wheel TLS/protocol support works (`_open_network_input` already does this). httpx is fallback plumbing for TLS-less wheels or native TLS/HLS certificate propagation failures.
- **No automatic application-level retries/backoff in httpx for HTTP status codes.** `AsyncHTTPTransport(retries=2)` is connection-retry behavior at transport layer; it is not "retry 500/503 with backoff". The app's manual HLS segment retry (`_HLS_SEGMENT_RETRIES`) is appropriate and explicit.
- **Top-level `httpx.get()`/`request()` convenience creates a new client per call** (`_api.py` uses `with Client(...)`), so avoid in hot/repeated paths.
- **Per-request `cookies=` on client methods is deprecated** (warning emitted by Client/AsyncClient request methods); use client.cookies or request headers deliberately.
- **`verify` string path and `cert=` are deprecated**; prefer bool or `ssl.SSLContext`.
- **`Response.content`/`read()` loads whole body**; for large downloads keep using streaming (`iter_bytes`) as current code does.
- **Auth classes (`Digest`, `NetRCAuth`) are not needed** by current app flows; don't add complexity.
- **CLI/main** is irrelevant to app runtime.

### Platform / operational notes

- Android/private-network concerns are mostly at app permission / endpoint policy layer; httpx will follow normal DNS/TLS/socket rules of the runtime.
- For HTTPS trust, app already uses certifi for FFmpeg (`core.net`); httpx also uses certifi by default (`create_ssl_context`), which is consistent.
- Cancellation: httpx does not know app cancel events; current code cooperates by checking cancel between chunks and closing stream/context (good).
- Redirects: httpx default is `follow_redirects=False`; app explicitly enables where needed.

## 13. Evidence (source lines)

- Package/version/export: `httpx/__version__.py:1-3`, `httpx/__init__.py:1-106`.
- Top-level request API: `httpx/_api.py:39-171`, `173-438`.
- Client config/lifecycle/request/send/redirects/stream: `httpx/_client.py:105-205`, `249-520`, `600-1042`, `1287-1403`, `1405-2019`.
- Config/defaults/SSL/proxy: `httpx/_config.py:24-248` (defaults at 246-248).
- Exceptions: `httpx/_exceptions.py:1-379` (hierarchy docstring at top; `request_context` at end).
- Models (Headers/Request/Response/Cookies/streaming): `httpx/_models.py:55-1277` (key sections: Headers 107-351, Request 353-518, Response 520-1045, Cookies 1047-1277).
- Auth: `httpx/_auth.py:28-348`.
- URL/params: `httpx/_urls.py:1-641`; URL parser: `httpx/_urlparse.py:1-200+`.
- Transports: `httpx/_transports/base.py:1-82`, `httpx/_transports/default.py:1-406`, `httpx/_transports/mock.py:1-45`, `httpx/_transports/asgi.py:1-220`, `httpx/_transports/wsgi.py:1-160`.
- Decoders/content/multipart: `httpx/_decoders.py:1-393`, `httpx/_content.py:1-240`, `httpx/_multipart.py:1-260`.
- Types/status: `httpx/_types.py:1-115`, `httpx/_status_codes.py:1-166`.
- App usage: `src/services/update_service.py:9,18-38,85-102`; `src/services/engine_service/ops_network.py:14,94-100,269-486`; `src/services/engine_service/__init__.py:94,208`; `src/services/engine_service/service.py:95,172`; `src/core/net.py:8`; `src/screens/streams_screen.py:26`; `src/screens/license_view.py:50`.
- Tests: `tests/test_update_service.py:8,20-118`; `tests/test_https_stream.py:9,15-131`; `tests/test_hls_record.py:66-527`; `tests/test_e2e_real_media.py:7,404`.
