# Sub-dependency API map: httpcore / h11 / anyio

## Scope / source of truth

Installed packages inspected (authoritative for this workspace):

| Package | Version | Install path | Upstream (METADATA) | License | Dependency relationship |
|---|---:|---|---|---|---|
| `httpcore` | 1.0.9 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/httpcore` | https://github.com/encode/httpcore (`Documentation/Homepage/Source`: encode.io / encode/httpcore) | BSD-3-Clause (`LICENSE.md`) | Direct dependency of `httpx==0.28.1` (`Requires-Dist: httpcore==1.*`). Also optional extra dep: `httpcore[asyncio]` requires `anyio<5.0,>=4.0`; `httpcore[http2]` requires `h2`; `httpcore[socks]` requires `socksio`; `httpcore[trio]` requires `trio`. Core requires `certifi` and `h11>=0.16`. |
| `h11` | 0.16.0 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/h11` | https://github.com/python-hyper/h11 (Home-page) | MIT (`LICENSE.txt`) | Direct dependency of `httpcore` (`h11>=0.16`). Used internally by `httpcore` HTTP/1.1 connection implementation (`httpcore/_sync/http11.py`, `_async/http11.py` import `h11`). |
| `anyio` | 4.16.0 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/anyio` | https://github.com/agronholm/anyio (Source code / Issue tracker / Docs) | MIT (`LICENSE`) | Required by `httpx` (`Requires-Dist: anyio`) and by `httpcore[asyncio]` extra (`anyio<5.0,>=4.0`). In this venv it is installed as a normal package (not only an extra). `httpcore` exposes optional `AnyIOBackend` (`httpcore/_backends/anyio.py`, lazy import in `httpcore/__init__.py`). |

Dist-info inspected:
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/httpcore-1.0.9.dist-info/{METADATA,RECORD,WHEEL,INSTALLER,REQUESTED,licenses/LICENSE.md}`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/h11-0.16.0.dist-info/{METADATA,RECORD,WHEEL,INSTALLER,REQUESTED,top_level.txt,licenses/LICENSE.txt}`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/anyio-4.16.0.dist-info/{METADATA,RECORD,WHEEL,INSTALLER,REQUESTED,top_level.txt,entry_points.txt,licenses/LICENSE}`

All `.py` source files read (per `ast`/file scan):

### httpcore (31 .py files)
- `httpcore/__init__.py` (141)
- `httpcore/_api.py` (94)
- `httpcore/_exceptions.py` (81)
- `httpcore/_models.py` (516)
- `httpcore/_ssl.py` (9)
- `httpcore/_synchronization.py` (318)
- `httpcore/_trace.py` (107)
- `httpcore/_utils.py` (37)
- `httpcore/_async/__init__.py` (39)
- `httpcore/_async/connection.py` (222)
- `httpcore/_async/connection_pool.py` (420)
- `httpcore/_async/http11.py` (379)
- `httpcore/_async/http2.py` (592)
- `httpcore/_async/http_proxy.py` (367)
- `httpcore/_async/interfaces.py` (137)
- `httpcore/_async/socks_proxy.py` (341)
- `httpcore/_sync/__init__.py` (39)
- `httpcore/_sync/connection.py` (222)
- `httpcore/_sync/connection_pool.py` (420)
- `httpcore/_sync/http11.py` (379)
- `httpcore/_sync/http2.py` (592)
- `httpcore/_sync/http_proxy.py` (367)
- `httpcore/_sync/interfaces.py` (137)
- `httpcore/_sync/socks_proxy.py` (341)
- `httpcore/_backends/__init__.py` (0)
- `httpcore/_backends/auto.py` (52)
- `httpcore/_backends/base.py` (101)
- `httpcore/_backends/sync.py` (241)
- `httpcore/_backends/anyio.py` (146)
- `httpcore/_backends/trio.py` (159)
- `httpcore/_backends/mock.py` (143)

### h11 (11 .py files)
- `h11/__init__.py` (62)
- `h11/_abnf.py` (132)
- `h11/_connection.py` (659)
- `h11/_events.py` (369)
- `h11/_headers.py` (282)
- `h11/_readers.py` (250)
- `h11/_receivebuffer.py` (153)
- `h11/_state.py` (365)
- `h11/_util.py` (135)
- `h11/_version.py` (16)
- `h11/_writers.py` (145)

### anyio (46 .py files)
- `anyio/__init__.py` (154)
- `anyio/_lazyimport.py` (176)
- `anyio/lowlevel.py` (228)
- `anyio/from_thread.py` (689)
- `anyio/to_thread.py` (80)
- `anyio/to_process.py` (269)
- `anyio/to_interpreter.py` (246)
- `anyio/functools.py` (400)
- `anyio/itertools.py` (632)
- `anyio/pytest_plugin.py` (408)
- `anyio/abc/__init__.py` (63)
- `anyio/abc/_eventloop.py` (443)
- `anyio/abc/_resources.py` (39)
- `anyio/abc/_sockets.py` (401)
- `anyio/abc/_streams.py` (237)
- `anyio/abc/_subprocesses.py` (82)
- `anyio/abc/_tasks.py` (223)
- `anyio/abc/_testing.py` (79)
- `anyio/streams/__init__.py` (0)
- `anyio/streams/buffered.py` (212)
- `anyio/streams/file.py` (162)
- `anyio/streams/memory.py` (365)
- `anyio/streams/stapled.py` (160)
- `anyio/streams/text.py` (189)
- `anyio/streams/tls.py` (450)
- `anyio/_core/__init__.py` (0)
- `anyio/_core/_asyncio_selector_thread.py` (167)
- `anyio/_core/_concurrency_utils.py` (156)
- `anyio/_core/_contextmanagers.py` (200)
- `anyio/_core/_eventloop.py` (244)
- `anyio/_core/_exceptions.py` (205)
- `anyio/_core/_fileio.py` (1047)
- `anyio/_core/_futures.py` (191)
- `anyio/_core/_resources.py` (18)
- `anyio/_core/_signals.py` (29)
- `anyio/_core/_sockets.py` (1032)
- `anyio/_core/_streams.py` (52)
- `anyio/_core/_subprocesses.py` (196)
- `anyio/_core/_synchronization.py` (780)
- `anyio/_core/_tasks.py` (464)
- `anyio/_core/_tempfile.py` (623)
- `anyio/_core/_testing.py` (82)
- `anyio/_core/_typedattr.py` (90)
- `anyio/_backends/__init__.py` (0)
- `anyio/_backends/_asyncio.py` (3300)
- `anyio/_backends/_trio.py` (1489)

Notes on verification:
- `httpcore.__version__ == "1.0.9"`, `h11.__version__ == "0.16.0"` confirmed via venv Python.
- `anyio` 4.16.0 uses lazy export (`anyio/__init__.py` -> `install_lazy_importer()`); `anyio.__version__` is not exported as a normal attribute in this build (attribute access raises via lazy importer), but METADATA/RECORD confirm 4.16.0.
- Online cross-check was not required for core API shape because installed source + dist-info were fully available; upstream URLs above are from package metadata for reference.

## 1. `httpcore` 1.0.9 (installed API inventory)

Public exports (`httpcore.__all__`, from `httpcore/__init__.py`): `request`, `stream`, `Origin`, `URL`, `Request`, `Response`, `Proxy`, `AsyncHTTPConnection`, `AsyncConnectionPool`, `AsyncHTTPProxy`, `AsyncHTTP11Connection`, `AsyncHTTP2Connection`, `AsyncConnectionInterface`, `AsyncSOCKSProxy`, `HTTPConnection`, `ConnectionPool`, `HTTPProxy`, `HTTP11Connection`, `HTTP2Connection`, `ConnectionInterface`, `SOCKSProxy`, `SyncBackend`, `AnyIOBackend`, `TrioBackend`, `AsyncMockBackend`, `AsyncMockStream`, `MockBackend`, `MockStream`, `AsyncNetworkStream`, `AsyncNetworkBackend`, `NetworkStream`, `NetworkBackend`, `default_ssl_context`, `SOCKET_OPTION`, exceptions listed below. `__version__ = "1.0.9"`.

### 1.1 Top-level request/stream APIs (`_api.py`)
- `request(method: bytes|str, url: URL|bytes|str, *, headers: HeaderTypes=None, content: bytes|Iterator[bytes]|None=None, extensions: Extensions|None=None) -> Response`
  - Convenience one-shot request. Creates `ConnectionPool()` context, delegates to `pool.request(...)`.
- `stream(method, url, *, headers=None, content=None, extensions=None) -> Iterator[Response]` (context manager)
  - Convenience streaming request. Yields `Response` inside `ConnectionPool` + `pool.stream(...)` context. Docs note body is not auto-read; use `response.read()` or iterate `response.iter_stream()`.

### 1.2 Models / typing helpers (`_models.py`)
- Type aliases: `ByteOrStr = bytes|str`; `HeadersAsSequence = Sequence[Tuple[ByteOrStr, ByteOrStr]]`; `HeadersAsMapping = Mapping[ByteOrStr, ByteOrStr]`; `HeaderTypes = HeadersAsSequence|HeadersAsMapping|None`; `Extensions = MutableMapping[str, Any]`.
- Validation/enforcement helpers (module-level): `enforce_bytes(value, *, name) -> bytes` (ASCII-only strings allowed; Unicode raises `TypeError`); `enforce_url(value, *, name) -> URL`; `enforce_headers(value=None, *, name) -> list[tuple[bytes, bytes]]` (accepts mapping/sequence/None); `enforce_stream(value, *, name) -> Iterable[bytes]|AsyncIterable[bytes]` (`None` -> `ByteStream(b"")`, `bytes` -> `ByteStream`).
- `DEFAULT_PORTS = {b"ftp":21, b"http":80, b"https":443, b"ws":80, b"wss":443}`.
- `include_request_headers(headers, *, url, content) -> list[tuple[bytes, bytes]]`: adds `Host` when missing; adds `Content-Length` for bytes content or `Transfer-Encoding: chunked` for iterable/unknown-length content when neither content-length nor transfer-encoding is present.
- `ByteStream(content: bytes)`: sync+async iterable wrapper; `__iter__`/`__aiter__` yield content once; `__repr__` shows byte length.
- `Origin(scheme: bytes, host: bytes, port: int)`: value object; `__eq__`, `__str__` as `scheme://host:port`.
- `URL(url: bytes|str = "", *, scheme=b"", host=b"", port: int|None=None, target=b"")`
  - Parses string/bytes URL via `urllib.parse.urlparse` when `url` given; otherwise uses explicit components. Stores `scheme/host/port/target` as bytes/int.
  - `origin` property returns `Origin` using default ports for http/https/ws/wss/socks5/socks5h (default map includes socks ports 1080).
  - `__eq__`, `__bytes__` (`scheme://host[:port]target`), `__repr__`.
- `Request(method, url, *, headers=None, content=None, extensions=None)`
  - Normalizes method/URL/headers/stream. `extensions` defaults to `{}`.
  - Supports `extensions["target"]` override (rebuilds URL with same scheme/host/port but replaced target) — used for proxy forwarding / special forms.
  - `__repr__` shows method.
- `Response(status: int, *, headers=None, content=None, extensions=None)`
  - Stores `status`, normalized `headers`, `stream`, `extensions`, `_stream_consumed=False`.
  - `content` property: raises `RuntimeError` if accessed before read on streaming response (separate messages for sync vs async misuse).
  - Sync interface: `read() -> bytes` (errors if async stream; caches joined bytes via `iter_stream()`), `iter_stream() -> Iterator[bytes]` (errors if async stream or consumed twice), `close()` (errors if async stream; closes underlying stream if it has `close`).
  - Async interface: `aread() -> bytes`, `aiter_stream() -> AsyncIterator[bytes]`, `aclose()` with mirror misuse/consumed-twice checks.
  - Extension keys documented in code: `"http_version"`, `"reason_phrase"`, `"network_stream"` (response); request commonly uses `"timeout"`, `"trace"`, `"sni_hostname"`, `"target"`.
- `Proxy(url, auth: tuple[bytes|str, bytes|str]|None=None, headers=None, ssl_context: ssl.SSLContext|None=None)`
  - Normalizes URL/headers/ssl_context. If `auth` provided, builds Basic `Proxy-Authorization` header and prepends it; stores `self.auth` as `(username_bytes, password_bytes)`.

### 1.3 Exceptions (`_exceptions.py`)
- `map_exceptions(map: Mapping[type[Exception], type[Exception]])` context manager: remaps matching exception types (`raise to_exc(exc) from exc`).
- Pool/protocol: `ConnectionNotAvailable`, `ProxyError`, `UnsupportedProtocol`, `ProtocolError`, `RemoteProtocolError(ProtocolError)`, `LocalProtocolError(ProtocolError)`.
- Timeouts: `TimeoutException`, `PoolTimeout`, `ConnectTimeout`, `ReadTimeout`, `WriteTimeout`.
- Network: `NetworkError`, `ConnectError(NetworkError)`, `ReadError(NetworkError)`, `WriteError(NetworkError)`.

### 1.4 SSL/utils/trace (`_ssl.py`, `_utils.py`, `_trace.py`)
- `default_ssl_context() -> ssl.SSLContext` (`_ssl.py`): `ssl.create_default_context()` + `load_verify_locations(certifi.where())`.
- `is_socket_readable(sock: socket.socket|None) -> bool` (`_utils.py`): non-blocking readability check using `select.poll` when available/non-Windows, else `select.select`; returns `True` for missing/invalid fd (treat as readable so next read can observe EOF/error).
- `Trace` (`_trace.py`): debug/extension tracing helper.
  - Constructor `(name, logger, request=None, kwargs=None)`.
  - Uses `request.extensions.get("trace")` callback when present; logger debug when enabled.
  - `trace(name, info)` calls extension callback as `prefix.name` (prefix = last logger name segment); rejects coroutine callback in sync mode.
  - `atrace(...)` awaits coroutine callback; rejects non-coroutine in async mode.
  - Context managers `__enter__/__exit__` and async `__aenter__/__aexit__` emit `*.started` and `*.complete`/`*.failed` events with `return_value`/`exception` info.

### 1.5 Synchronization primitives (`_synchronization.py`)
Async/sync bridging primitives used by pool/HTTP2 connection code.
- `current_async_library() -> str`: detects via `sniffio` if installed (`thread_local`, `async_library`), else falls back to `trio`/`asyncio` detection; raises `RuntimeError("unknown async library, or not in async context")` if unknown.
- `AsyncLock`: wraps `trio.Lock` or `anyio.Lock` depending on detected backend; `__aenter__`/`__aexit__`/`acquire`/`release`.
- `AsyncThreadLock`: no-op in asyncio mode (thread safety handled by event loop context); real `trio.Lock` in trio mode.
- `AsyncEvent`: wraps `trio.Event` or `anyio.Event`; `set()`, `wait(timeout=None)` (timeout via backend timeout scope; maps timeout/cancel to `PoolTimeout`).
- `AsyncSemaphore`: wraps trio/anyio semaphore; `acquire`, `release`.
- `AsyncShieldCancellation`: wraps `trio.CancelScope(shield=True)` or `anyio.CancelScope(shield=True)`.
- Sync counterparts: `Lock` (`threading.Lock`), `ThreadLock` (`threading.Lock`), `Event` (`threading.Event`, `wait` maps timeout to `PoolTimeout`), `Semaphore` (`threading.Semaphore`), `ShieldCancellation` (no-op context manager).

### 1.6 Backend interfaces (`_backends/base.py`)
- `SOCKET_OPTION = tuple[int,int,int] | tuple[int,int,bytes|bytearray] | tuple[int,int,None,int]`.
- `NetworkStream`: `read(max_bytes, timeout=None) -> bytes`, `write(buffer, timeout=None) -> None`, `close() -> None`, `start_tls(ssl_context, server_hostname=None, timeout=None) -> NetworkStream`, `get_extra_info(info: str) -> Any` (default `None`).
- `NetworkBackend`: `connect_tcp(host, port, timeout=None, local_address=None, socket_options=None) -> NetworkStream`, `connect_unix_socket(path, timeout=None, socket_options=None) -> NetworkStream`, `sleep(seconds) -> None` (default `time.sleep`).
- Async equivalents: `AsyncNetworkStream` (`read/write/aclose/start_tls/get_extra_info`) and `AsyncNetworkBackend` (`connect_tcp/connect_unix_socket/sleep`).

### 1.7 Backend implementations
- `SyncBackend` (`_backends/sync.py`): stdlib socket backend.
  - `connect_tcp(...)`: applies `socket_options`, sets `TCP_NODELAY`; maps `socket.timeout->ConnectTimeout`, `OSError->ConnectError`.
  - `connect_unix_socket(...)`: AF_UNIX only (errors on Windows), applies options/timeout/connect.
  - `SyncStream`: read/write/close/start_tls/get_extra_info.
    - `start_tls` wraps socket with SSLContext; supports TLS-in-TLS when underlying socket is already `ssl.SSLSocket` via `TLSinTLSStream`.
    - `get_extra_info` supports `ssl_object`, `client_addr`, `server_addr`, `socket`, `is_readable`.
  - `TLSinTLSStream`: manual TLS-in-TLS using `SSLObject` + `MemoryBIO`; performs handshake/IO loop; supports read/write/close/get_extra_info; `start_tls` raises `NotImplementedError`.
- `AnyIOBackend` (`_backends/anyio.py`, async): uses `anyio` streams/sockets/timeouts.
  - `connect_tcp` via `anyio.connect_tcp`; applies raw socket options (`stream._raw_socket.setsockopt`); maps timeout/OSError/BrokenResourceError to ConnectError/Timeout.
  - `connect_unix_socket` via `anyio.connect_unix`.
  - `sleep` via `anyio.sleep`.
  - `AnyIOStream`: wraps `anyio.abc.ByteStream`.
    - `read` uses `anyio.fail_after(timeout)` + `receive(max_bytes)`; maps EndOfStream to `b""`; maps timeout/broken/closed/end-of-stream to ReadTimeout/ReadError.
    - `write` uses `send`; maps timeout/broken/closed to WriteTimeout/WriteError.
    - `start_tls` wraps with `anyio.streams.tls.TLSStream.wrap(..., standard_compatible=False, server_side=False)`; maps timeout/broken/end-of-stream/SSLError; closes on failure.
    - `get_extra_info` supports `ssl_object`, `client_addr`, `server_addr`, `socket` (`raw_socket`), `is_readable`.
- `TrioBackend` (`_backends/trio.py`, async): trio-native backend.
  - TCP/UNIX connect via `trio.open_tcp_stream`/`trio.open_unix_socket`; timeout via `trio.fail_after`.
  - `TrioStream` read/write/start_tls/aclose/get_extra_info; start_tls uses `trio.SSLStream` + `do_handshake`; maps `trio.TooSlowError` to timeouts and broken/closed/OSError to network/connect errors.
  - `get_extra_info` exposes ssl object/client/server/socket/is_readable; traverses SSLStream transport.
- `AutoBackend` (`_backends/auto.py`, async): lazy-selects backend from `current_async_library()` (`trio` -> `TrioBackend`, else `AnyIOBackend`) and delegates connect/sleep.
- Mock backends (`_backends/mock.py`): `MockStream/MockBackend` (sync) and `AsyncMockStream/AsyncMockBackend` (async) for tests; buffer-driven read/write, optional HTTP/2 flag, `start_tls` returns self and records `"start_tls"` marker, `get_extra_info` supports `ssl_object` (`MockSSLObject` with ALPN), `client_addr`, `server_addr`, `is_readable`.

### 1.8 Connection interfaces (`_sync/interfaces.py`, `_async/interfaces.py`)
- `RequestInterface` / `AsyncRequestInterface`: `request(...)`, `stream(...)` context manager, abstract `handle_request`/`handle_async_request`.
- `ConnectionInterface(RequestInterface)` / `AsyncConnectionInterface(AsyncRequestInterface)`: lifecycle/state inspection API: `close/aclose()`, `info() -> str`, `can_handle_request(origin) -> bool`, `is_available() -> bool`, `has_expired() -> bool`, `is_idle() -> bool`, `is_closed() -> bool`.
  - Docstring semantics: available = can accept outgoing request now (or will be able to as new connection depending on impl); expired = should be closed (idle too long / readable EOF / failed); idle = no active request and can be reused; closed = closed/failed.

### 1.9 Sync/async connection implementations

#### `HTTPConnection` / `AsyncHTTPConnection` (`_sync/connection.py`, `_async/connection.py`)
- Represents single-origin HTTP/1.1 or HTTP/2 connection (HTTP/2 only when negotiated/allowed).
- Constructor args: `origin, ssl_context=None, keepalive_expiry=None, http1=True, http2=False, retries=0, local_address=None, uds=None, network_backend=None, socket_options=None`.
- Uses `Lock`/`AsyncLock` around request setup; lazy-connect on first `handle_request`.
- `_connect` behavior:
  - pulls `timeout` from `request.extensions["timeout"]["connect"]`; passes `sni_hostname` extension to TLS.
  - retries connect loop with exponential backoff (`RETRIES_BACKOFF_FACTOR=0.5`, sequence 0,0.5,1,2,...); retries only on `ConnectError`/`ConnectTimeout` while retries remain.
  - chooses TCP (`connect_tcp`) or UDS (`connect_unix_socket`) depending on `uds`.
  - for `https`/`wss`, wraps with TLS (`default_ssl_context()` if none supplied), sets ALPN `["http/1.1","h2"]` when HTTP/2 enabled else `["http/1.1"]`.
  - emits trace events: `connect_tcp`/`connect_unix_socket`, `start_tls`, `retry`.
- After connect, chooses `HTTP11Connection` by default; switches to `HTTP2Connection` when ALPN negotiated `h2` or (`http2` enabled and `http1` disabled).
- Delegates request handling to internal connection; marks connect failed on exception and exposes state via `is_available/has_expired/is_idle/is_closed/info`.
- `is_available()` special case before connect: available if HTTP/2 possible (`self._http2 and (origin.scheme == b"https" or not self._http1) and not connect_failed`).
- Context manager support (`__enter__/__exit__`, async equivalent).

#### `HTTP11Connection` / `AsyncHTTP11Connection` (`_sync/http11.py`, `_async/http11.py`)
- HTTP/1.1 implementation over a single `NetworkStream`/`AsyncNetworkStream` using `h11`.
- Constants: `READ_NUM_BYTES = 64 * 1024`, `MAX_INCOMPLETE_EVENT_SIZE = 100 * 1024`.
- State enum: `HTTPConnectionState` (`NEW`, `ACTIVE`, `IDLE`, `CLOSED`).
- Constructor: `(origin, stream, keepalive_expiry=None)`.
- `handle_request`:
  - rejects wrong origin; requires state NEW/IDLE else raises `ConnectionNotAvailable`.
  - sends request headers/body (`h11.Request`, `h11.Data`, `h11.EndOfMessage`) with `write` timeout from `request.extensions["timeout"]`.
  - write errors during send are suppressed to allow reading error response (server may close early).
  - reads response headers (also handles informational 101 break path), returns `Response` with content stream wrapper and extensions: `http_version`, `reason_phrase`, `network_stream`.
  - treats 101 or CONNECT-with-2xx as upgrade/tunnel case and wraps network stream as `HTTP11UpgradeStream` (exposes trailing buffered data + underlying stream).
  - on exception, shields cancellation and traces/closes response state.
- Body/stream behavior:
  - request body must be iterable/async iterable as appropriate.
  - response body is streamed via `HTTP11ConnectionByteStream` / async variant; supports `close()`/`aclose()` to drain/close cleanly.
  - `_receive_response_body` yields `h11.Data` until `EndOfMessage` or `h11.PAUSED`.
  - handles server disconnect edge case: if NEED_DATA and remote state is `h11.SEND_RESPONSE` and read returns `b""`, raises `RemoteProtocolError("Server disconnected without sending a response.")`.
- Keep-alive/expiry: after complete response cycle, if both sides DONE transitions to IDLE and starts next h11 cycle; sets `_expire_at` when keepalive expiry configured. Expired when keepalive timeout elapsed or socket readable while idle (server initiated disconnect). `is_available()` only when IDLE (NEW is intentionally not available to pool reuse).
- Info/repr includes origin, state name, request count.

#### `HTTP2Connection` / `AsyncHTTP2Connection` (`_sync/http2.py`, `_async/http2.py`)
- HTTP/2 implementation using `h2` (optional dependency; module import guarded in package `__init__` wrappers).
- `READ_NUM_BYTES = 64*1024`; `CONFIG = h2.config.H2Configuration(validate_inbound_headers=False)`.
- State enum: `ACTIVE`, `IDLE`, `CLOSED`.
- Manages per-stream event buffers (`self._events[stream_id]`), connection-terminated event, read/write exceptions, locks (`init/state/read/write` + semaphore for max streams).
- Sends connection init (`remote_settings`, settings ack flow) once. Handles request/response events (`ResponseReceived`, `DataReceived`, `StreamEnded`, `StreamReset`, trailers, flow control window updates).
- Supports streaming request body and response body; cleans up stream state on close/reset/errors; marks connection unavailable/closed on fatal conditions.
- Can be unavailable when closed, connection error, stream IDs exhausted, or max streams/semaphore exhausted (per implementation logic).

#### Connection pool (`ConnectionPool` / `AsyncConnectionPool`, `_sync/connection_pool.py`, `_async/connection_pool.py`)
- Core request dispatcher with keep-alive pooling and optional proxy routing.
- Constructor args: `ssl_context=None, proxy: Proxy|None=None, max_connections=10, max_keepalive_connections=None, keepalive_expiry=None, http1=True, http2=False, retries=0, local_address=None, uds=None, network_backend=None, socket_options=None`.
  - `max_connections`/`max_keepalive_connections=None` become `sys.maxsize`; keepalive cap clamped to max_connections.
- Internal state: `_connections`, `_requests` (queued `PoolRequest`s), protected by `ThreadLock`/`AsyncThreadLock`.
- Request flow (`handle_request`):
  - validates scheme (`http/https/ws/wss`; empty/other -> `UnsupportedProtocol`).
  - enqueues `PoolRequest`, assigns requests to connections, waits for connection assignment (timeout from `request.extensions["timeout"]["pool"]`).
  - on `ConnectionNotAvailable` from assigned connection, clears assignment and retries.
  - on base exception/cancellation removes request and reassigns/closes as needed.
  - wraps response stream in `PoolByteStream` so closing response returns connection capacity / reassigns queue.
- Assignment policy (`_assign_requests_to_connections`):
  1. remove closed connections; close expired connections; close surplus idle connections above keepalive limit.
  2. for queued requests prefer existing available connection for same origin; else create new if under `max_connections`; else close one idle connection then create new.
- `create_connection`:
  - no proxy: `HTTPConnection`/`AsyncHTTPConnection`.
  - proxy with `socks5/socks5h`: SOCKS connection.
  - proxy + `http` origin: forward-proxy connection.
  - proxy + `https`/other tunneled origin: tunnel connection.
- `close()` closes all pooled connections; context manager supported.
- `__repr__` shows active/queued requests and active/idle connections.
- `PoolByteStream` closes underlying stream once and triggers request removal/reassignment on close or iteration error.

### 1.10 Proxy support

#### HTTP proxy (`_sync/http_proxy.py`, `_async/http_proxy.py`)
- `HTTPProxy` extends `ConnectionPool`/`AsyncConnectionPool` (public class; code notes `# pragma: nocover` in places).
- Constructor adds: `proxy_url`, `proxy_auth`, `proxy_headers`, `proxy_ssl_context`; validates `proxy_url`, forbids `proxy_ssl_context` for plain `http` proxy URL.
- Stores merged/defaulted proxy headers and optional Basic `Proxy-Authorization`.
- `create_connection` chooses:
  - `ForwardHTTPConnection` for `http://` origins through proxy.
  - `TunnelHTTPConnection` for `https://` (CONNECT tunnel) origins.
- `ForwardHTTPConnection`: rewrites request to absolute-form URL targeting proxy origin; merges proxy headers with request headers; forwards via plain `HTTPConnection` to proxy.
- `TunnelHTTPConnection`: establishes CONNECT tunnel through proxy connection, validates 2xx response, then upgrades tunneled stream to TLS for remote origin and runs inner `HTTP11Connection`/`HTTP2Connection` over tunnel (supports `http1/http2`, keepalive expiry, ssl contexts).
- `merge_headers(default_headers, override_headers)` helper: appends but de-duplicates default keys overridden case-insensitively.

#### SOCKS5 proxy (`_sync/socks_proxy.py`, `_async/socks_proxy.py`)
- Optional dependency: `socksio` (imported at module level). Package `__init__` exposes placeholder class raising install hint if socks extra missing.
- `SOCKSProxy` extends connection pool for SOCKS5 proxy URL/auth/SSL settings.
- `_init_socks5_connection(...)` performs SOCKS5 handshake: auth-method negotiation (no-auth or username/password), optional username/password sub-negotiation, CONNECT command, reply-code validation; maps failures to `ProxyError`.
- `Socks5Connection` connects TCP to proxy, performs SOCKS5 connect to remote host/port, optionally starts TLS to remote origin, then establishes HTTP/1.1 or HTTP/2 connection over tunneled stream.

### 1.11 HTTP/2 notes
- HTTP/2 support is present in source (`_sync/http2.py`, `_async/http2.py`) but requires optional `h2` package at runtime. In this venv `h2` is **not installed** (`httpcore[http2]` extra not installed), so constructing/using HTTP/2 connection classes via lazy imports would fail with the package's install hint.
- HTTP/1.1 is always available (depends on `h11`).
- SOCKS support source present but `socksio` is **not installed** in this venv.
- `trio` backend source present but `trio` is **not installed** in this venv; `anyio` is installed.

## 2. `h11` 0.16.0 (installed API inventory)

Public API (`h11/__init__.py`, `__all__`): `Connection`, `NEED_DATA`, `PAUSED`, `ConnectionClosed`, `Data`, `EndOfMessage`, `Event`, `InformationalResponse`, `Request`, `Response`, `CLIENT`, `CLOSED`, `DONE`, `ERROR`, `IDLE`, `MUST_CLOSE`, `SEND_BODY`, `SEND_RESPONSE`, `SERVER`, `SWITCHED_PROTOCOL`, `ProtocolError`, `LocalProtocolError`, `RemoteProtocolError`.
Also defined: `PRODUCT_ID = "python-h11/" + __version__`; `__version__` from `_version.py` is `0.16.0`.
Note: `MIGHT_SWITCH_PROTOCOL` exists in `_state.py` and is used by state machine but is not exported in `h11.__all__`/`__init__`.

### 2.1 Connection/state machine core (`_connection.py`, `_state.py`)

#### Roles / sentinel states
- Roles: `CLIENT`, `SERVER`.
- Connection states: `IDLE`, `SEND_RESPONSE`, `SEND_BODY`, `DONE`, `MUST_CLOSE`, `CLOSED`, `ERROR`, `MIGHT_SWITCH_PROTOCOL`, `SWITCHED_PROTOCOL`.
- Internal switch sentinels: `_SWITCH_UPGRADE`, `_SWITCH_CONNECT`.
- Event/control sentinels: `NEED_DATA`, `PAUSED` (from `_connection.py`).

#### `Connection` (`h11.Connection`)
Constructor: `Connection(our_role: Type[Sentinel], max_incomplete_event_size: int = DEFAULT_MAX_INCOMPLETE_EVENT_SIZE=16384)`.
- Validates role is CLIENT or SERVER; initializes paired client/server state machine (`ConnectionState`), reader/writer, receive buffer.
- Properties:
  - `states -> Dict[Type[Sentinel], Type[Sentinel]]` (`{CLIENT: ..., SERVER: ...}`)
  - `our_state`, `their_state`
  - `they_are_waiting_for_100_continue -> bool` (server-side view of client Expect: 100-continue)
  - `client_is_waiting_for_100_continue` attribute (client-side flow control)
  - `their_http_version: Optional[bytes]`, `our_role`, `their_role`
  - `trailing_data -> tuple[bytes, bool]` (unparsed data after message-complete and whether connection is closed after it)
- Core methods:
  - `receive_data(data: bytes) -> None`: appends bytes to receive buffer unless in ERROR/CLOSED; errors if buffer grows beyond max incomplete event size.
  - `next_event() -> Event | type[NEED_DATA] | type[PAUSED]`: parses next event from buffered data according to current state/role.
    - Handles IDLE->CLOSED on clean EOF for initial request/response reads.
    - Handles 100-continue pause semantics (`PAUSED` when client is waiting for 100-continue and no data arrives).
    - Parses headers/body framing via readers; auto-generates `ConnectionClosed()` when remote closes framed body as EOF for HTTP/1.0 response-body style.
    - Tracks `their_http_version`, request method, keep-alive policy, switch proposals.
  - `send(event: Event) -> bytes|None`: validates event is allowed for current role/state; serializes via writer; updates state machine and framing.
    - Special cases: `100 Continue` informational response when client waiting; auto-adds `Content-Length: 0` for `HEAD` responses that need framing headers (if rules permit).
    - On local protocol errors, transitions to ERROR and may require `send_failed()`.
  - `send_with_data_passthrough(event: Event) -> list[bytes]|None`: like `send()` but for `Data` returns list chunks avoiding one copy (`[data]` instead of joined bytes).
  - `send_failed() -> None`: after send raises `LocalProtocolError`, call this to move state machine to ERROR/CLOSED/maybe MUST_CLOSE as needed.
  - `start_next_cycle() -> None`: resets to a new request/response cycle (requires both sides DONE or one side in keep-alive closed transition conditions); resets reader/writer/buffer/state flags; preserves connection-level state where appropriate.
- Internal framing/policy helpers:
  - `_keep_alive(event)` (module function): False if `Connection: close` present or HTTP version < 1.1.
  - `_body_framing(request_method, event)` returns framing tuple: `("content-length", (count,))`, `("chunked", ())`, or `("http/1.0", ())`.
    - Empty body for 204/304, HEAD responses, CONNECT 2xx responses.
    - Transfer-Encoding chunked takes precedence (and is only supported chunked form).
    - Else Content-Length.
    - Else request default 0, response default http/1.0 EOF framing.

#### `ConnectionState` (`_state.py`)
- Tracks current client/server state, keep-alive flag, and pending switch proposals.
- Event-triggered transition tables: `EVENT_TRIGGERED_TRANSITIONS` for CLIENT and SERVER roles.
- State-triggered transitions: `STATE_TRIGGERED_TRANSITIONS` for joint state changes (e.g. keep-alive disabled + DONE => MUST_CLOSE, switch negotiation, close propagation).
- Methods: `process_event(role, event_type, server_switch_event=None)`, `process_keep_alive_disabled()`, `process_client_switch_proposal(switch_event)`, `start_next_cycle()`, and internal transition firing.
- Enforces illegal transitions as `LocalProtocolError`.

### 2.2 Events (`_events.py`)
All events are dataclass-style event objects (slots/frozen patterns as implemented).
- `Event` (ABC base).
- `Request(method, headers, target, http_version=b"1.1", _parsed=False)`
  - Validates/normalizes method/target/http_version/headers.
  - Enforces Host header rules for HTTP/1.1 (exactly one required; >1 forbidden).
  - Validates method and target via ABNF regexes.
- `InformationalResponse(status_code, headers, http_version=b"1.1", reason=b"", _parsed=False)` (via `_ResponseBase`)
  - Status must be in `[100, 200)`.
- `Response(status_code, headers, http_version=b"1.1", reason=b"", _parsed=False)` (via `_ResponseBase`)
  - Status must be in `[200, 1000)`.
- `Data(data: bytes, chunk_start: bool=False, chunk_end: bool=False)`
  - Represents body bytes chunk. `chunk_start/chunk_end` are meaningful for chunked transfer framing.
- `EndOfMessage(headers=..., _parsed=False)` (trailing headers support)
  - Must not contain forbidden trailer headers (`transfer-encoding`, `content-length`, `host`, etc. as validated by headers logic); header normalization applies.
- `ConnectionClosed()`

### 2.3 Headers / parsing / writing / util

#### Headers (`_headers.py`)
- `Headers` immutable sequence of normalized `(name_lower, value)` pairs but retains raw names in `_full_items`.
  - `raw_items()` returns original-cased `(raw_name, value)` pairs.
- `normalize_and_validate(headers, _parsed=False)`:
  - validates field-name/field-value syntax (unless `_parsed=True` path used by parser internals).
  - lowercases names for matching, preserves raw name.
  - enforces Content-Length rules: single value across repeated headers, numeric, max digits guard (`CONTENT_LENGTH_MAX_DIGITS=20`), conflict detection.
  - enforces Transfer-Encoding: only `chunked` supported, no multiple TE headers, case-insensitive match; unsupported TE -> `LocalProtocolError` with `error_status_hint=501`.
- Helpers: `get_comma_header(headers, name)`, `set_comma_header(headers, name, new_values)`, `has_expect_100_continue(request)`.
- `CONTENT_LENGTH_MAX_DIGITS = 20`.

#### Readers (`_readers.py`, `_receivebuffer.py`)
- Request/response line + header parsing for IDLE/SEND_RESPONSE server states.
- Body readers selected by body framing: `ContentLengthReader`, `ChunkedReader`, `Http10Reader` (EOF-delimited), `expect_nothing`.
- `ReceiveBuffer` provides efficient buffer management (`maybe_extract_*` helpers).

#### Writers (`_writers.py`)
- Serializers for request/response/start lines and headers.
- Body writers: `ContentLengthWriter`, `ChunkedWriter`, `Http10Writer`.

#### Util / ABNF (`_util.py`, `_abnf.py`)
- Exceptions: `ProtocolError` base (abstract in practice), `LocalProtocolError`, `RemoteProtocolError`.
  - `LocalProtocolError._reraise_as_remote_protocol_error()` mutates class to `RemoteProtocolError` and re-raises.
- `validate(regex, data, msg, *format_args)` returns regex match groups or raises `LocalProtocolError`.
- Sentinel metaclass `Sentinel` (type-is-instance identity style).
- `bytesify(...)` accepts bytes/str/bytearray/memoryview and returns bytes (ASCII encode for str; rejects int).
- `_abnf.py` contains RFC-derived regex fragments used for request line/method/target/header parsing.

### 2.4 h11 API behavior relevant to httpcore
- httpcore uses `h11.Connection(our_role=h11.CLIENT, max_incomplete_event_size=...)`, then `send(Request/Data/EndOfMessage)`, `receive_data(...)`, `next_event()` loop, and `start_next_cycle()`.
- httpcore maps `h11.LocalProtocolError -> LocalProtocolError` and `h11.RemoteProtocolError -> RemoteProtocolError` (and catches write-side local protocol errors during request-body send).
- httpcore handles `h11.NEED_DATA`, `h11.PAUSED`, `h11.InformationalResponse` (101), `h11.Response`, `h11.Data`, `h11.EndOfMessage`, `ConnectionClosed` semantics through state machine outcomes.

## 3. `anyio` 4.16.0 (installed API inventory)

Public top-level exports are lazy-loaded from `anyio/__init__.py` (imports from `_core/*` and subpackages; also exposes `abc`, `from_thread`, `functools`, `itertools`, `lowlevel`, `to_interpreter`, `to_process`, `to_thread`). Version is 4.16.0 per dist metadata.

### 3.1 Backend/run loop / time / cancellation (`_core/_eventloop.py`, `_core/_tasks.py`)
- `BACKENDS = ("asyncio", "trio")` (`_eventloop.py:29`).
- `run(func, *args, backend='asyncio', backend_options=None) -> T_Retval` (`:38`): runs coroutine function on selected backend; rejects re-entrant AnyIO loop in same thread; maps missing backend to `LookupError` with install hint for built-ins.
- `sleep(delay)` (`:88`), `sleep_forever()` (`:102`, sleeps `math.inf`), `sleep_until(deadline)` (`:114`), `current_time()` (`:128`).
- `get_all_backends()` (`:140`), `get_available_backends()` (`:145`, probes importability), `get_cancelled_exc_class()` (`:166`).
- Async backend resolution / context: `get_async_backend(asynclib_name=None)` (`:195`), `current_async_library()` (`:215`, sniffio first, asyncio fallback when sniffio missing), `set_current_async_library`/`reset_current_async_library`.
- Worker-thread token bridge: `claim_worker_thread(...)`.
- Task groups / cancel scopes (`_core/_tasks.py`): `create_task_group() -> TaskGroup` (`:238`), `CancelScope` (`:43`, deadline/shield/cancel/cancel_called/cancelled_caught), `fail_after` (`:159`), `move_on_after` (`:201`), `fail_at` (`:128`), `move_on_at` (`:182`), `current_effective_deadline()` (`:222`), `TASK_STATUS_IGNORED`.
- `TaskGroup` ABC (`abc/_tasks.py`): `start_soon(func, *args, name=None)`, `start(func, *args, name=None)`, `create_task(coro, *, name=None, context=None)`, `cancel(reason=None)`; async context manager semantics (structured concurrency).
- `TaskStatus` protocol (`abc/_tasks.py`): `started(value=None)` for `task_group.start()` handshake.

### 3.2 Concurrency utilities (`_core/_concurrency_utils.py`, top-level `functools.py`/`itertools.py`)
- `gather(*coros_or_futures, return_exceptions=False)` style utilities, `as_completed(...)`, `amap(...)` (lazy import names in `__init__`).
- `anyio.functools`: async-aware `cache`, `lru_cache`, `reduce` variants (see `functools.py` signatures around decorators/reduce overloads).
- `anyio.itertools`: async `accumulate`, `batched`, `chain`/`Chain`, `combinations`, `cycle`, `dropwhile`, `groupby`, `islice`, `pairwise`, `product`, `repeat`, `starmap`, `tee`, `zip_longest`, etc. (implemented for async iterables).

### 3.3 Synchronization primitives (`_core/_synchronization.py`)
- `Event` (`:88`): `set()`, `is_set()`, `wait()`, `statistics()`; adapter for lazy backend binding.
- `Lock` (`:161`): `acquire()`, `acquire_nowait()`, `release()`, `locked()`, `statistics()`; async context manager; optional `fast_acquire`.
- `Semaphore` (`:388`): `acquire()`, `acquire_nowait()`, `release()`, `statistics()`; optional `max_value`, `fast_acquire`.
- `Condition` (`:279`): wraps lock; `wait()`, `wait_for(predicate)`, `notify()`, `notify_all()`, `acquire/release/locked/statistics()`.
- `CapacityLimiter` (`:536`): token-based limiter; `acquire()/acquire_nowait()/acquire_on_behalf_of.../release...`, `total_tokens` property, `statistics()`; used by thread/file/process worker limiting.
- `ResourceGuard` (`:748`): context-manager guard preventing concurrent resource use.
- Statistics dataclasses: `EventStatistics`, `LockStatistics`, `ConditionStatistics`, `SemaphoreStatistics`, `CapacityLimiterStatistics`.

### 3.4 Timeouts/cancellation scope helpers
- `move_on_after(delay, shield=False)` / `move_on_at(deadline, shield=False)` return cancel scopes (non-raising timeout boundary).
- `fail_after(delay, shield=False, reason=None)` / `fail_at(...)` raise `TimeoutError` when scope deadline is exceeded and scope itself cancelled.
- `CancelScope.cancel(reason=None)` cancels scope; `shield` can protect from external cancellation; `cancelled_caught` indicates scope caught its own cancellation.

### 3.5 Streams / memory/object/byte abstractions
- Core factory: `create_memory_object_stream(max_buffer_size=0, item_type=None)` (`_core/_streams.py:16`) returns `(MemoryObjectSendStream[T], MemoryObjectReceiveStream[T])`; validates buffer size; `item_type` deprecated (typing via generic subscript preferred).
- ABCs (`abc/_streams.py`): `UnreliableObjectReceiveStream/SendStream/Stream`, `ObjectReceiveStream/SendStream/Stream` (`send_eof()` on reliable object stream), `ByteReceiveStream/ByteSendStream/ByteStream`, `Listener`, `ObjectStreamConnectable`, `ByteStreamConnectable`.
- Memory streams (`streams/memory.py`): `MemoryObjectReceiveStream.receive()/receive_nowait()/clone()/close()/aclose()/statistics()`; `MemoryObjectSendStream.send()/send_nowait()/clone()/close()/aclose()/statistics()`; `MemoryObjectStreamStatistics` (buffer used/max, open send/receive clones, waiting tasks).
- Buffered byte streams (`streams/buffered.py`): `BufferedByteReceiveStream` (delimiter/exact reads over byte receive stream), `BufferedByteStream`.
- Stapled streams (`streams/stapled.py`): `StapledByteStream`, `StapledObjectStream`, `MultiListener`.
- Text streams (`streams/text.py`): `TextReceiveStream`, `TextSendStream`, `TextStream`, `TextConnectable` (encoding/newline handling over byte streams).
- File streams (`streams/file.py`): `FileReadStream`, `FileWriteStream`, `FileStreamAttribute` (async wrappers around file objects).
- TLS streams (`streams/tls.py`): `TLSAttribute`, `TLSStream(ByteStream)` wrapping byte stream with TLS, `TLSListener`, `TLSConnectable`; supports `wrap()` for client/server-side handshake, SNI/standard_compatible options, extra attributes (`ssl_object`, peer cert/cipher/shared ciphers, etc. via typed attributes).

### 3.6 Sockets/listeners/network helpers (`_core/_sockets.py`, `abc/_sockets.py`)
- TCP: `connect_tcp(remote_host, remote_port, *, local_host=None, local_port=None, tls=False, ssl_context=None, tls_standard_compatible=True, tls_hostname=None, happy_eyeballs_delay=0.25)` -> `SocketStream|TLSStream`.
- UNIX: `connect_unix(path, kind=SOCK_STREAM)`.
- Listeners: `create_tcp_listener(*, local_host=None, local_port=0, family=AF_UNSPEC, backlog=65536, reuse_port=False) -> MultiListener[SocketStream]`; `create_unix_listener(path, *, mode=None, backlog=65536, kind=SOCK_STREAM)`.
- UDP: `create_udp_socket(...) -> UDPSocket`; `create_connected_udp_socket(...) -> ConnectedUDPSocket`.
- UNIX datagram: `create_unix_datagram_socket(...)`, `create_connected_unix_datagram_socket(...)`.
- DNS/address: `getaddrinfo(...)`, `getnameinfo(sockaddr, flags=0)`.
- Readiness/close notification: `wait_socket_readable/writable` (deprecated in favor of generic), `wait_readable/writable(obj)`, `notify_closing(obj)`.
- Connectables: `as_connectable`, `TCPConnectable`, `UNIXConnectable` (used for lazy connection targets).
- ABC/socket attributes (`abc/_sockets.py`): `SocketAttribute`, `SocketStream`/`UNIXSocketStream`, `SocketListener`, `UDPSocket`/`ConnectedUDPSocket`, `UNIXDatagramSocket`/`ConnectedUNIXDatagramSocket`.

### 3.7 Threads / from_thread / process / interpreter
- `anyio.to_thread.run_sync(func, *args, abandon_on_cancel=False, cancellable=None, limiter=None)` (`to_thread.py:27`): run sync callable in worker thread; deprecated `cancellable=` alias; uses backend default thread limiter when omitted.
- `anyio.to_thread.current_default_thread_limiter()` (`:70`).
- `anyio.from_thread.run(func, *args, token=None)` (`from_thread.py:68`) and `run_sync(...)` (`:96`): call async/sync function in event-loop thread from worker thread using `EventLoopToken`.
- `anyio.from_thread.start_blocking_portal(backend='asyncio', backend_options=None, *, name=None)` (`:607`): context manager yielding `BlockingPortal` for cross-thread scheduling (`call/start_task_soon/start_task` etc.); `BlockingPortalProvider` for sharing.
- `anyio.from_thread.check_cancelled()` (`:670`).
- `anyio.to_process.run_sync(func, *args, cancellable=False, limiter=None)` (`to_process.py:45`): run sync callable in worker process (separate process pool semantics; `cancellable` supported; platform/backend constraints in implementation).
- `anyio.to_process.current_default_process_limiter()`.
- `anyio.to_interpreter.run_sync(func, *args, limiter=None)` (`to_interpreter.py:174`): run in subinterpreter (Python 3.13+ oriented feature per package description; implementation uses interpreter pool/worker semantics).
- `anyio.to_interpreter.current_default_interpreter_limiter()`.

### 3.8 File/path/tempfile/signal/resource/testing
- Async file API (`_core/_fileio.py`): `open_file(...)` async open returning `AsyncFile`; `wrap_file(file, *, limiter=None)` wraps sync file object; `AsyncFile` supports async context/iteration and methods (`read/read1/readinto/readinto1/readline/readlines/write/writelines/seek/tell/truncate/flush/aclose`).
- `Path` (`_core/_fileio.py:282`): async pathlib-like wrapper for filesystem operations (`stat/lstat/exists/is_*`, `open/read_* /write_*`, `iterdir/glob/rglob/walk`, `mkdir/unlink/rmdir/rename/replace/symlink_to/hardlink_to/chmod/touch`, etc.), constructed with optional `limiter`.
- Tempfiles (`_core/_tempfile.py`): `TemporaryFile`, `NamedTemporaryFile`, `SpooledTemporaryFile`, `TemporaryDirectory` async context managers; `mkstemp`, `mkdtemp`, `gettempdir`, `gettempdirb`.
- Resources/signals: `aclose_forcefully(resource)` (`_core/_resources.py:7`), `open_signal_receiver(*signals)` (`_core/_signals.py:10`).
- Testing/introspection (`_core/_testing.py`): `TaskInfo`, `get_current_task()`, `get_running_tasks()`, `wait_all_tasks_blocked()`. `pytest_plugin.py` provides `anyio_backend` fixtures/options and free-port fixtures/factory.

### 3.9 Exceptions / lowlevel / typed attrs
- Exceptions (`_core/_exceptions.py`): `BrokenResourceError`, `BrokenWorkerProcess`, `BrokenWorkerInterpreter`, `BusyResourceError`, `ClosedResourceError`, `ConnectionFailed`, `DelimiterNotFound`, `EndOfStream`, `IncompleteRead`, `TypedAttributeLookupError`, `WouldBlock`, `NoEventLoopError`, `RunFinishedError`, `TaskFailed/TaskCancelled/TaskNotFinished`, `FutureFailed/FutureCancelled/FutureNotFinished/FutureAlreadyFinished`, etc.
- Lowlevel (`lowlevel.py`): `checkpoint()`, `cancel_shielded_checkpoint()`, `checkpoint_if_cancelled()`, `current_token()`, `RunVar`/`RunvarToken`, event-loop token helpers.
- Typed attributes (`_core/_typedattr.py`): `typed_attribute()`, `TypedAttributeSet`, `TypedAttributeProvider` (used by streams/sockets/TLS attributes).

### 3.10 Backend implementation notes (installed)
- `anyio/_backends/_asyncio.py` (3300 lines): full asyncio backend implementation (task groups/cancel scopes/sockets/streams/subprocess/signals/test runner/etc.).
- `anyio/_backends/_trio.py` (1489 lines): trio backend implementation.
- Backend selection is runtime (`asyncio` or `trio`); this project currently has asyncio/anyio available in venv but `trio` is not installed. `sniffio` is also not installed; anyio falls back to asyncio detection in that case (`_eventloop.current_async_library`).

## 4. Current app usage (this repo)

Searched in `/home/Nwokike/.zcode/workspace/default/FFmpeg/src` and `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests` for direct imports/usages of `httpcore`, `h11`, and `anyio`.

### Direct usage findings
- **`httpcore`**: no direct imports/usages found in `src/` or `tests/`.
- **`h11`**: no direct imports/usages found in `src/` or `tests/`.
- **`anyio`**: no direct Python imports/usages found in `src/` or `tests/`.
  - Only string/reference occurrence: `src/screens/license_view.py:56` includes `"anyio"` in the third-party license list (`THIRD_PARTY_PACKAGES`), which is metadata/display only, not runtime API usage.

### Indirect/runtime dependency usage (discoverable)
- `pyproject.toml` declares `httpx>=0.28.1` (`pyproject.toml:18`); lock pins `httpx==0.28.1`, `httpcore==1.0.9`, `h11==0.16.0`, `anyio==4.16.0` (`uv.lock` entries around names `httpx`/`httpcore`/`h11`/`anyio`).
- `httpx 0.28.1` metadata requires `anyio`, `certifi`, `httpcore==1.*`, `idna` (and optional extras). So `httpcore`/`h11`/`anyio` are transitive/runtime support packages in the installed stack.
- `httpcore 1.0.9` uses `h11` for HTTP/1.1 framing (`httpcore/_sync/http11.py`, `httpcore/_async/http11.py`) and can use `anyio` via `AnyIOBackend` (`httpcore/_backends/anyio.py`; exported conditionally in `httpcore/__init__.py`).
- `flet 0.83.1` metadata requires `httpx>=0.28.1` (non-Emscripten), so these sub-deps are also in Flet's runtime transport stack.
- The app itself currently uses `asyncio.to_thread(...)` for blocking FFmpeg/probe/filesystem work in UI paths (examples: `src/main.py:547,689,1078,1098`, `src/screens/capture_screen.py:620`, `src/screens/engine_info_screen.py:48`, `src/screens/settings_screen.py:71,96,240`, `src/screens/cut_screen.py:208,209,243,244`, `src/screens/join_screen.py:78,153`, `src/screens/streams_screen.py:134,160`, `src/screens/filters_screen.py:75`). No `anyio.to_thread` / `anyio.from_thread` / `anyio.create_task_group` usage.

## 5. Gaps / opportunities (realistic, no new deps)

### What is already exercised indirectly
- By using `httpx` (and Flet's `httpx` dependency), the project already relies on `httpcore` + `h11` for HTTP transport correctness (connection pooling/HTTP/1.1 framing) and on `anyio` as an installed compatibility/concurrency dependency in the HTTP stack.
- `httpcore`'s HTTP/2 and SOCKS modules exist in source, but the corresponding optional packages (`h2`, `socksio`) are not installed in this venv; Trio backend is also not installed. This means only the core sync/anyio-compatible paths are realistically available.

### `httpcore` / `h11` direct-use opportunities
- **No strong direct-use opportunity inside this app right now.** This codebase is an FFmpeg GUI/CLI wrapper, not an HTTP client feature surface; there are no direct HTTP calls in `src/`.
- `httpcore` is intentionally low-level (per its own README/METADATA) and is best consumed via `httpx` unless building custom transport/pool instrumentation. Replacing or bypassing `httpx` with direct `httpcore` would add complexity without user-visible benefit.
- `h11` is even lower-level (sans-I/O HTTP/1.1 state machine). Direct use would only make sense for a bespoke HTTP server/client protocol implementation, which this app does not need. Treat as internal transport dependency.

### `anyio` direct-use opportunities (only where it genuinely fits)
- **Current best fit is limited.** The app is already asyncio-native in practice (`asyncio.to_thread` in Flet async handlers) and does not run under Trio. Introducing `anyio` APIs directly would add a second concurrency style unless done deliberately.
- A *possible* local improvement (not required): use `anyio.to_thread.run_sync(...)` in place of `asyncio.to_thread(...)` only if the project wants backend-agnostic AnyIO-style concurrency across the codebase. This is minor and not clearly beneficial while the app is asyncio-only.
- A *possible* structured-concurrency opportunity: `anyio.create_task_group()`/cancel scopes could be useful for coordinating multiple concurrent probe/thumbnail/background UI tasks with clearer cancellation semantics. But the app currently has no such complex concurrent workflow; existing sequential/isolated `await` + `asyncio.to_thread` calls are straightforward.
- `anyio.Path/open_file/tempfile/run_process` overlap with existing stdlib/subprocess/FFmpeg workflows but are not compelling here because the app's heavy lifting is FFmpeg process execution via `subprocess` (sync API already wrapped with `asyncio.to_thread`) and local filesystem operations.
- Android relevance (per package design): anyio supports asyncio/trio backends and structured concurrency primitives; for this app's current Android/Flet packaging, the practical constraint is the existing asyncio+Flet model. No evidence in code that switching to direct anyio primitives would improve Android behavior today.

### Honest conclusion
- `httpcore` and `h11` should be considered **fully leveraged indirectly** through `httpx` (and Flet's httpx use) unless the app grows HTTP transport features needing custom pooling/proxy/TLS instrumentation.
- `anyio` is **indirectly present and useful to dependencies**; direct app adoption would be reasonable only for a future refactor that standardizes on AnyIO structured concurrency/cancellation across async flows. For current scope, forcing direct anyio usage would be contortion, not a real product improvement.
