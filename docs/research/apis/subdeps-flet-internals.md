# Sub-dependency API map: msgpack, repath, six

Scope: three installed runtime sub-dependencies (transitive) present in the FFmpeg app's venv. Source of truth is the installed package contents under the venv; online upstreams were cross-checked only for identity (msgpack-python, nickcoutsos/python-repath, benjaminp/six) — installed versions are authoritative.

## 1. Package headers

| Package | Version | Install path (site-packages) | Upstream (METADATA) | License | Dependency relationship (why in this app's tree) |
|---|---:|---|---|---|---|
| `msgpack` (msgpack-python) | 1.2.4 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/` (+ `msgpack-1.2.4.dist-info/`) | https://github.com/msgpack/msgpack-python/ (docs https://msgpack-python.readthedocs.io/) | Apache-2.0 (`COPYING`, copyright INADA Naoki) | Direct runtime dependency of `flet==1.1.2` (`Requires-Dist: msgpack>=1.1.0`). Flet uses it as its control-protocol wire format (MessagePack) for Python↔Dart messaging over socket/dart-bridge/Pyodide. |
| `repath` | 0.9.0 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath.py` (single module) (+ `repath-0.9.0.dist-info/`) | https://github.com/nickcoutsos/python-repath | MIT (`LICENSE`, copyright 2015 Synacor, Inc.; METADATA: "A port of the pathToRegexp node module to Python…") | Direct runtime dependency of `flet==1.1.2` (`Requires-Dist: repath>=0.9.0`). Flet uses it to compile Express-style route templates for component routing / template routes. `repath` itself depends on `six>=1.9.0` (METADATA Requires-Dist). |
| `six` | 1.17.0 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/six.py` (single module) (+ `six-1.17.0.dist-info/`) | https://github.com/benjaminp/six (docs https://six.readthedocs.io/) | MIT (`LICENSE`, copyright 2010-2024 Benjamin Peterson) | Transitive runtime dependency via `repath>=0.9.0` (`Requires-Dist: six>=1.9.0`). A Python 2/3 compatibility shim; no direct dependency from `flet` or this app. |

### Files read (every source/metadata file read for this investigation)

`msgpack` (all package `.py` files + dist-info metadata/record/license; C extension present but binary — docstrings inspected via venv Python):
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/__init__.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/ext.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/exceptions.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/fallback.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack-1.2.4.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack-1.2.4.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack-1.2.4.dist-info/licenses/COPYING`
- (binary, not text-read): `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/msgpack/_cmsgpack.cpython-314-x86_64-linux-gnu.so` (presence confirmed via RECORD; API/docstrings inspected with `inspect`/`__doc__`)

`repath` (single module + dist-info):
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath-0.9.0.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath-0.9.0.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath-0.9.0.dist-info/LICENSE`

`six` (single module + dist-info):
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/six.py`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/six-1.17.0.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/six-1.17.0.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/six-1.17.0.dist-info/LICENSE`

Also read for dependency/usage context (not part of these packages): `flet-1.1.2.dist-info/METADATA` (Requires-Dist), and Flet source usages `flet/messaging/protocol.py`, `flet/messaging/flet_socket_server.py`, `flet/messaging/pyodide_connection.py`, `flet/messaging/flet_dart_bridge_server.py`, `flet/controls/template_route.py`, `flet/components/router.py`.

## 2. Exhaustive API inventory

### 2.1 `msgpack` 1.2.4

Top-level module: `msgpack/__init__.py` (exports + C/pure-Python selection). `__version__ = "1.2.4"`, `version = (1, 2, 4)`. Public names surfaced by `dir(msgpack)` / `__init__`: `pack`, `packb`, `unpack`, `unpackb`, `dump`/`dumps` (aliases), `load`/`loads` (aliases), `Packer`, `Unpacker`, `ExtType`, `Timestamp`, exception classes, submodules `exceptions`, `ext`, `fallback`, `os`. `__all__` is not defined (ruff noqa F401 header); the effective public API is the names above.

#### C vs pure-Python fallback (`__init__.py`)
- If env `MSGPACK_PUREPYTHON` is set: imports `Packer, Unpacker, unpackb` from `.fallback`.
- Else tries `from ._cmsgpack import Packer, Unpacker, unpackb`; on `ImportError` falls back to `.fallback`.
- `pack`/`packb` always construct `Packer(**kwargs)` from whichever implementation was selected; `unpack` reads the whole stream then calls `unpackb` (note: `unpack`/`unpackb` are the module-level ones — C-backed by default here). `load=unpack`, `loads=unpackb`, `dump=pack`, `dumps=packb`.
- On this venv (Python 3.14, x86_64 linux) the C extension is present and used: `_cmsgpack.cpython-314-x86_64-linux-gnu.so` (RECORD). `hasattr(msgpack, '_cmsgpack') == True`.

#### Top-level functions
- `packb(o, **kwargs) -> bytes` — packs object and returns packed bytes; kwargs forwarded to `Packer` (`__init__.py`).
- `pack(o, stream, **kwargs) -> None` — `Packer(**kwargs).pack(o)` then `stream.write(...)`.
- `unpackb(packed, *, object_hook=None, list_hook=None, use_list=True, raw=False, timestamp=0, strict_map_key=True, unicode_errors=None, object_pairs_hook=None, ext_hook=ExtType, max_str_len=-1, max_bin_len=-1, max_array_len=-1, max_map_len=-1, max_ext_len=-1)` (C extension signature; fallback `unpackb(packed, **kwargs)` builds an `Unpacker(None, max_buffer_size=len(packed), **kwargs)`, feeds, unpacks one object, raises `ValueError("Unpack failed: incomplete input")` on `OutOfData`, raises `StackError` on `RecursionError`, raises `ExtraData` if trailing bytes).
- `unpack(stream, **kwargs)` — reads `stream.read()` fully, then `unpackb(data, **kwargs)`. Raises `ExtraData` when stream contains extra bytes (docstring). Not a streaming iterator.
- Aliases: `dump=pack`, `dumps=packb`, `load=unpack`, `loads=unpackb`.

#### `Packer` (C extension primary; pure-Python `fallback.Packer` parity)
Constructor (C docstring, authoritative): `Packer(default=None, *, bool use_single_float=False, bool autoreset=True, bool use_bin_type=True, bool strict_types=False, bool datetime=False, unicode_errors=None, buf_size=0x40000)`
Fallback signature matches except `buf_size=None` (and no C-only `buf_size` behavior): `Packer(*, default=None, use_single_float=False, autoreset=True, use_bin_type=True, strict_types=False, datetime=False, unicode_errors=None, buf_size=None)`.

Options/semantics (from `fallback.Packer` + C docstring + source):
- `default`: callable to convert unsupported user types to packable builtin/ExtType/Timestamp; must be callable if provided. On unsupported type, if default not used yet it is called and packing retried; else `TypeError("Cannot serialize ...")`.
- `use_single_float` (default False): pack floats as msgpack float32 (`0xCA`) when True, else float64 (`0xCB`).
- `autoreset` (default True): after `pack()` return packed `bytes` and reset buffer; if False, `pack()` returns `None` and you read with `bytes()`/`getbuffer()` and clear with `reset()`.
- `use_bin_type` (default True): bytes/bytearray/memoryview use bin family (`0xC4/0xC5/0xC6`); `str` encoded UTF-8 uses str family (`0xA0..0xBF/0xD9/0xDA/0xDB`) with str8 (`0xD9`) only when `use_bin_type` True. If `use_bin_type` is False, bin header falls back to raw/str header (`_pack_bin_header` delegates to `_pack_raw_header`). (This is the "old spec" knob.)
- `strict_types` (default False): when True, type checks are exact (`type(obj) is t`), `list` only (tuples NOT treated as list), subclasses of serializable types are not accepted and go to `default`.
- `datetime` (default False): when True, `datetime.datetime` with `tzinfo` is converted via `Timestamp.from_datetime()` and packed as timestamp ext (-1). A naive datetime (`tzinfo is None`) raises `ValueError("Cannot serialize ... where tzinfo=None")`.
- `unicode_errors` (default `"strict"`): passed to `str.encode("utf-8", unicode_errors)`; doc warns "DO NOT USE THIS!!".
- `buf_size` (default 0x40000 / 256 KiB in C; fallback accepts but ignores for sizing logic): internal buffer size, C implementation detail.

Methods (fallback; C provides same core API): `pack(obj) -> bytes|None`; `pack_map_pairs(pairs) -> bytes|None` (packs exact-length map from iterable of pairs, no dict conversion); `pack_array_header(n)` / `pack_map_header(n)` (manual container framing; validate n>=0 and <2**32); `pack_ext_type(typecode, data)` (validates int code 0..127, bytes data, length <= 0xFFFFFFFF; writes fixext/ext8/16/32); `bytes()` (buffer contents); `reset()`; `getbuffer()` (memoryview of buffer; PyPy path returns `memoryview(self.bytes())`). Internal: `_pack` implements recursive encoding with `nest_limit=DEFAULT_RECURSE_LIMIT (1024)` (`ValueError("recursion limit exceeded")` on deep nesting).

Types supported by packer (fallback): `None`->nil, `bool` (checked before int), `int` (fixint/uint8/16/32/64/int8/16/32/64; `OverflowError("Integer value out of range")` outside signed/unsigned 64-bit and no default), `bytes`/`bytearray`, `str` (UTF-8), `memoryview`, `float` (float32/float64 per `use_single_float`), `ExtType`/`Timestamp` (timestamp as ext code -1, fixext 4/8/16 chosen by encoded length), `list`/`tuple` (unless `strict_types`), `dict`/`frozendict` (frozendict detected as a type, supported on Python >=3.15 real frozendict and as a placeholder class on older Python — note: a real `frozendict` instance packs as map), `datetime` with tzinfo when `datetime=True`. Otherwise `default` or `TypeError`.

#### `Unpacker` (C extension primary; pure-Python `fallback.Unpacker` parity)
Constructor (C docstring): `Unpacker(file_like=None, Py_ssize_t read_size=0, *, bool use_list=True, bool raw=False, int timestamp=0, bool strict_map_key=True, object_hook=None, object_pairs_hook=None, list_hook=None, unicode_errors=None, Py_ssize_t max_buffer_size=0x6400000, ext_hook=ExtType, Py_ssize_t max_str_len=-1, max_bin_len=-1, max_array_len=-1, max_map_len=-1, max_ext_len=-1)`
Fallback default `max_buffer_size=100*1024*1024` (same numeric value 0x6400000). Fallback validates: `file_like.read` callable; `read_size <= max_buffer_size`; `timestamp` in 0..3; `list_hook/object_hook/object_pairs_hook` callable if given; `object_hook` and `object_pairs_hook` mutually exclusive; `ext_hook` callable.

Options/semantics:
- `file_like`: streaming source with `.read(n)`; if None, feed mode (`feed()` usable). If set, `read_size` (default min(max_buffer_size, 16*1024)) used.
- `use_list` (default True): arrays -> `list`; else `tuple` (applied after `list_hook`).
- `raw` (default False): raw/str msgpack objects -> `bytes` when True, else decode UTF-8 (`unicode_errors`, default `"strict"`).
- `timestamp` (default 0): ext code -1 decoding: `0` -> `Timestamp`, `1` -> `float` seconds (`to_unix()`), `2` -> `int` nanoseconds (`to_unix_nano()`), `3` -> `datetime.datetime` UTC (`to_datetime()`).
- `strict_map_key` (default True): map keys must be `str` or `bytes`; otherwise `ValueError("<type> is not allowed for map key")`. (Security / hash-DoS mitigation.)
- `object_hook`: callable receiving a decoded `dict` (mutually exclusive with `object_pairs_hook`).
- `object_pairs_hook`: callable receiving a `list` of `(key, value)` pairs (C-compatible: full map consumed even if hook doesn't iterate).
- `list_hook`: callable applied to decoded list before `use_list` tuple conversion.
- `unicode_errors`: decode error handler for UTF-8 str objects.
- `max_buffer_size` (default 100MiB): limits internal buffer / preallocation ceiling; `0` means `2**31-1`. `BufferFull` on overflow. Fallback also uses it as default for deprecated per-type max lengths.
- `max_str_len` / `max_bin_len` / `max_array_len` / `max_map_len` / `max_ext_len`: per-type limits; `-1` means derive from `max_buffer_size` (`max_map_len` defaults to `max_buffer_size//2`). Exceeding raises `ValueError("... exceeds max_*")`.
- `ext_hook` (default `ExtType`): callable `(code, data: bytes)` for ext types other than timestamp (-1).

Methods/behavior:
- `feed(next_bytes)`: append bytes/memoryview-like buffer (asserts feeding mode). Raises `BufferFull` if would exceed `max_buffer_size`. Strips consumed checkpoint bytes first.
- `__iter__`/`__next__`/`next`: yields unpacked objects; on `OutOfData` consumes checkpoint and raises `StopIteration`; on `RecursionError` raises `StackError`.
- `unpack()`: unpack one object (construct mode), consume, return it; `RecursionError` -> `StackError`.
- `skip()`: skip one object without constructing.
- `read_array_header()` / `read_map_header()`: read and consume container header, return element count; raises `ValueError("Expected array/map")` if wrong type (and rolls back read position in fallback to leave object unread, matching C behavior note).
- `read_bytes(n)`: read exactly `n` raw bytes from stream buffer (returns `bytes`).
- `tell()`: current logical stream offset (`_stream_offset`).
- Internal: `_unpack` handles msgpack format families (fixint/negfixint/fixstr/fixarray/fixmap/nil/bool/bin8/16/32/ext8/16/32/float32/64/uint/int/str8/16/32/array16/32/map16/32/fixext 1/2/4/8/16). Unknown header -> `FormatError("Unknown header: 0x%x")`. Map key strictness enforced; string keys interned via `sys.intern`. Timestamp ext code `-1` handled specially per `timestamp` mode.

C-extension-specific note (from C docstring): "If an operation needs more data, resume it with the same method after feeding more bytes. `unpack()` and iteration may be used interchangeably. Switching between unpacking, skipping, header readers, or `read_bytes()` while an object is incomplete raises `ValueError` in the C extension." Pure-python raises `OutOfData`/manages buffer differently but API is intended compatible.

#### `msgpack.ext` (`ext.py`)
- `ExtType` (namedtuple `ExtType(code, data)`): represents msgpack ext type. `__new__` validates: `code` is `int`, `data` is `bytes`, `0 <= code <= 127`; raises `TypeError`/`ValueError` accordingly. Fields: `code`, `data`.
- `Timestamp(seconds, nanoseconds=0)`: immutable (`__slots__ = ["seconds", "nanoseconds"]`). Represents msgpack Timestamp extension (-1).
  - Validates `seconds` int, `nanoseconds` int, `0 <= nanoseconds < 10**9`.
  - `__repr__`, `__eq__`/`__ne__` (same class + both fields), `__hash__`.
  - `from_bytes(b)` static: decodes 32/64/96-bit timestamp payloads (`!L`, `!Q` with 34-bit seconds + 30-bit nanos, `!Iq`); raises `ValueError` for other lengths.
  - `to_bytes()`: encodes to 32/64/96-bit timestamp payload per msgpack timestamp spec.
  - `from_unix(unix_sec)` static: from POSIX seconds (int/float) -> seconds + nanoseconds.
  - `to_unix() -> float`.
  - `from_unix_nano(unix_ns)` static: `divmod(unix_ns, 10**9)`.
  - `to_unix_nano() -> int`.
  - `to_datetime() -> datetime.datetime` (UTC, `EPOCH + timedelta(seconds, microseconds=nanoseconds//1000)`).
  - `from_datetime(dt)` static: requires aware/naive handling like `datetime.timestamp()` (naive treated as local time via `astimezone()`); uses integer timedelta arithmetic (`delta.days*86400 + delta.seconds`, microseconds*1000) to avoid float precision/overflow issues near boundaries.

#### `msgpack.exceptions` (`exceptions.py`)
- `UnpackException(Exception)`: base for some unpack exceptions (note: unpack may raise non-UnpackException errors too).
- `BufferFull(UnpackException)`.
- `OutOfData(UnpackException)`.
- `FormatError(ValueError, UnpackException)`: invalid msgpack format.
- `StackError(ValueError, UnpackException)`: too nested.
- `UnpackValueError = ValueError` (deprecated alias).
- `ExtraData(UnpackValueError)`: trailing data for one-shot unpack; stores `self.unpacked`, `self.extra`; `__str__` -> `"unpack(b) received extra data."`.
- `PackException = Exception` (deprecated alias).
- `PackValueError = ValueError`.
- `PackOverflowError = OverflowError`.

#### Security / perf notes (from source + METADATA)
- Security: `max_buffer_size` (default 100MiB) limits internal buffer and preallocated sizes; `strict_map_key` (default True) restricts map keys to `str`/`bytes` to reduce hash-DoS risk. Deprecated per-type max len options exist but `max_buffer_size` is preferred.
- Streaming: `Unpacker` supports file-like/read/`feed()` incremental unpacking; after a non-`OutOfData` unpack exception the unpacker must not be reused (METADATA note). `read_bytes`/`tell`/`skip`/`read_*_header` support advanced streaming.
- Format compatibility: `use_bin_type=False` + `raw=True` enables old "raw" (no bin/str distinction) behavior. `unicode_errors` exists but is discouraged.
- Ext/timestamp: ext code -1 is timestamp; `datetime=True` packs tz-aware datetimes as timestamp (tzinfo stripped; UTC). `timestamp` option controls decode form.
- Performance: C extension (`_cmsgpack`) is used when available (CPython); pure-Python `fallback` used for PyPy or when `MSGPACK_PUREPYTHON` is set / C import fails. Fallback uses `BytesIO`/`bytearray`, `struct`, optional PyPy `BytesBuilder`/`newlist_hint`. C extension is materially faster; fallback is functional parity.
- Python support (installed metadata): `Requires-Python >=3.10`; classifiers include CPython and PyPy.

### 2.2 `repath` 0.9.0

Single-module distribution: `repath.py` (296 lines). A port of the Node/Express `path-to-regexp`-style path matching/templating to Python, producing PCRE-style regex patterns using Python named groups.

#### Module-level constants/data
- `REGEXP_TYPE = type(re.compile(''))` — the compiled-regex type used for isinstance checks.
- `PATH_REGEXP` (`re.Pattern`, verbose) — tokenization regex. Named groups: `escaped`, `prefix`, `name`, `capture`, `group`, `suffix`, `asterisk`. Matches escaped chars (`\.`), named params (`:name(capture)?`), unnamed groups (`(group)`), optional/repeat suffixes (`+ * ?`), and bare asterisk (`*`).
- `PATTERNS` dict: `REPEAT='(?:{prefix}{capture})*'`, `OPTIONAL='(?:{prefix}({name}{capture}))?'`, `REQUIRED='{prefix}({name}{capture})'`.

#### Public functions (all top-level defs)
- `escape_string(string)` — escapes URL/regex special chars `.+*?=^!:${}()[]|` with backslash (for literal path segments).
- `escape_group(group)` — escapes `=!: $()` inside a group/capture.
- `parse(string) -> list` — parses an Express-style path string into a token list. Tokens are either literal `str` segments or dicts with keys: `name` (str, auto-numbered when unnamed), `prefix` ('' or delimiter like '/'), `delimiter` (prefix or default '/'), `optional` (suffix in `?*`), `repeat` (suffix in `+*`), `pattern` (escaped capture/group or default `[^<delimiter>]+?`, or `.*` for asterisk). Preserves escaped chars; appends trailing literal.
- `tokens_to_template(tokens) -> callable(obj) -> str` — returns a `template_function(obj)` that interpolates values into the tokenized path. Behavior:
  - literal string tokens appended as-is.
  - for each param token, looks up `obj[token['name']]`; `None` + optional => skip; `None` + required => `KeyError`.
  - list value: must be repeatable (`TypeError` if not); empty list allowed only if optional else `ValueError`; each element validated against `^pattern$` and URL-quoted (`urllib.quote(val, '')`), joined by prefix/delimiter.
  - scalar value: coerced with `six.text_type`, validated against pattern, appended as `prefix + urllib.quote(value.encode('utf8'), "-_.!~*'()")`. Returns path string.
- `tokens_to_pattern(tokens, end=True, strict=False) -> str` — generates a regex pattern string (anchored with `^`). Builds named capture groups (`?P<name>`) when name contains a letter; uses REPEAT/OPTIONAL/REQUIRED templates. Handles trailing slash / `strict` / `end` to add `(?:/(?=$))?` / `$` / `(?=/|$)` as appropriate. Returns `'^...'`.
- `pattern(path, **options) -> str` — normalizes input to a pattern string: if `path` is a compiled `REGEXP_TYPE`, returns `path.pattern`; if `list`, compiles each and joins as `'(?:%s)' % '|'.join(...)`; else `tokens_to_pattern(parse(path), **options)`. Accepts `end`/`strict` via options.
- `compile(path, flags=0, **options) -> re.Pattern` — `re.compile(pattern(path, **options), flags)`. (Note: source passes `flags` param but also has `flags=0` default; it forwards `flags` to `re.compile` as second arg — actual signature is `compile(path, flags=0, **options)`.)
- `match(path, string, flags=0, **options) -> re.Match|None` — convenience: `compile(path, flags=0, **options).match(string)`. (Implementation note: source calls `compile(path, flags=0, **options)` literally inside, so the `flags` argument passed to `match` is shadowed by the literal `flags=0` in the call — a small source quirk; behavior is "match with flags=0".)
- `template(path) -> callable` — `tokens_to_template(parse(path))`.

#### Dependencies / semantics notes
- Imports `six` (`six.string_types`, `six.text_type`) and `six.moves.urllib.parse as urllib` for quoting. This is why `six` is in the tree.
- No classes; purely functional API. No `__all__` declared.
- Pattern uses Python named groups (`?P<name>`), so matched params are accessible via `match.groupdict()` (this is how Flet uses it).
- `template()` quotes scalar values with `value.encode('utf8')` before `urllib.quote(..., safe="-_.!~*'()")` (bytes path) while list values are quoted as text (`urllib.quote(val, '')`).

### 2.3 `six` 1.17.0

Single-module distribution: `six.py` (1003 lines). Python 2/3 compatibility layer. `__version__ = "1.17.0"`. Supports Python >=2.7, !=3.0-3.2 (metadata) but at runtime detects `PY2/PY3/PY34`. **This app runs on Python 3.14 (`PY2=False, PY3=True, PY34=True`)**, so the Py3 branches are active; Py2-only behaviors are noted where relevant.

#### Constants / type aliases
- `PY2` / `PY3` / `PY34` (bools; on this runtime: False/True/True).
- `string_types = (str,)` on Py3 (`(basestring,)` on Py2).
- `integer_types = (int,)` on Py3 (`(int, long)` on Py2).
- `class_types = (type,)` on Py3.
- `text_type = str` on Py3 (`unicode` on Py2).
- `binary_type = bytes` on Py3 (`str` on Py2).
- `MAXSIZE = sys.maxsize` on Py3.
- `Iterator` = `object` on Py3 (Py2 provides a shim with `.next()`).
- `StringIO = io.StringIO`, `BytesIO = io.BytesIO` on Py3 (Py2 uses `StringIO.StringIO`).
- `unichr = chr`, `int2byte = struct.Struct(">B").pack`, `byte2int = operator.itemgetter(0)`, `indexbytes = operator.getitem`, `iterbytes = iter` on Py3.
- `print_` is bound to builtins.print on Py3 (custom implementation on Py2); `exec_` is builtins.exec on Py3.
- `advance_iterator = next` (Py2 fallback to `it.next()`).
- `callable = callable` (Py2 fallback checks `__call__` in MRO).
- `spec_from_loader` imported from `importlib.util` when PY34 else None.
- `__path__ = []`, `__package__ = __name__` set at end (module behaves as package for `six.moves`).

#### Core helper functions (public)
- `add_doc(func, doc)` is internal (`_add_doc`) but notable; public API below is the non-underscore set.
- `add_move(move)` / `remove_move(name)`: register/unregister a `MovedAttribute`/`MovedModule` on `six.moves`.
- `get_unbound_function(unbound)`: returns function (identity on Py3; `im_func` on Py2).
- `create_bound_method(func, obj)`: `types.MethodType` on Py3.
- `create_unbound_method(func, cls)`: returns `func` on Py3.
- `get_method_function`, `get_method_self`, `get_function_closure`, `get_function_code`, `get_function_defaults`, `get_function_globals`: `operator.attrgetter` over Py3/Py2 attribute names (`__func__`/`__self__`/`__closure__`/`__code__`/`__defaults__`/`__globals__`).
- `iterkeys(d, **kw)` / `itervalues(d, **kw)` / `iteritems(d, **kw)` / `iterlists(d, **kw)`: return iterators over dict keys/values/items/lists (on Py3: `iter(d.keys(**kw))` etc., `iterlists` calls `d.lists(**kw)`).
- `viewkeys` / `viewvalues` / `viewitems` = `operator.methodcaller("keys"/"values"/"items")` on Py3.
- `b(s)`: on Py3 `s.encode("latin-1")` (expects `str` of latin-1 chars) -> bytes. (Py2 identity.)
- `u(s)`: on Py3 identity. (Py2 unicode-escape decode.)
- `byte2int(bs)`: on Py3 `bs[0]` (int). `indexbytes(buf, i)`: on Py3 `buf[i]` (int). `iterbytes`: `iter` on Py3.
- `assertCountEqual(self, *args, **kwargs)`, `assertRaisesRegex(self, *args, **kwargs)`, `assertRegex(self, *args, **kwargs)`, `assertNotRegex(self, *args, **kwargs)`: unittest assertion aliases that dispatch to the Py3 name.
- `reraise(tp, value, tb=None)`: on Py3 raises `value` with adjusted traceback (sets `__traceback__`), ensures `value` not None; clears refs in finally.
- `exec_(_code_, _globs_=None, _locs_=None)` on Py3 is actually `builtins.exec` (signature `(source, /, globals=None, locals=None, *, closure=None)`).
- `raise_from(value, from_value)`: `raise value from from_value` (Py3 > 3.0 branch active).
- `print_(*args, sep=' ', end='\n', file=None, flush=False)`: real print on Py3 (builtins.print). Py2 provides an emulation.
- `with_metaclass(meta, *bases)`: creates a temporary class whose metaclass delegates to `meta`; handles PEP 560 `__orig_bases__`/`types.resolve_bases` on Py3.7+.
- `add_metaclass(metaclass)`: class decorator that rebuilds class with given metaclass preserving `__slots__`/`__qualname__`/orig vars.
- `ensure_binary(s, encoding='utf-8', errors='strict')`: returns bytes/str-as-bytes; encodes `text_type`; raises `TypeError` for other types.
- `ensure_str(s, encoding='utf-8', errors='strict')`: on Py3 returns `str` as-is, decodes `bytes`, else TypeError/returns text types as appropriate.
- `ensure_text(s, encoding='utf-8', errors='strict')`: decodes `binary_type`, returns `text_type`, else TypeError.
- `python_2_unicode_compatible(klass)`: on Py3 no-op decorator; on Py2 wires `__unicode__`/`__str__`.
- `wraps` is `functools.wraps` on Py3.4+.

#### `six.moves` infrastructure
- `_LazyDescr`, `MovedModule`, `MovedAttribute`, `_LazyModule`, `_SixMetaPathImporter`, `_MovedItems` implement lazy module/attribute relocation and a meta_path importer (`_importer`, registered at end of module) so `six.moves.*` resolves to stdlib locations on Py3 (or old names on Py2).
- `moves = _MovedItems(__name__ + ".moves")`.
- Top-level moved attributes/modules registered (66 entries): moved attributes include `cStringIO`, `filter`, `filterfalse`, `input`, `intern`, `map`, `getcwd`, `getcwdb`, `getoutput` (->`subprocess.getoutput`), `range`, `reload_module` (`importlib.reload` on Py34), `reduce` (`functools.reduce`), `shlex_quote` (`shlex.quote`), `StringIO` (`io.StringIO`), `UserDict/UserList/UserString` (`collections.*`), `xrange`, `zip`, `zip_longest`; moved modules include `builtins`, `configparser`, `collections_abc`, `copyreg`, `dbm_gnu/dbm_ndbm`, `_dummy_thread` (maps to `_thread` on Py3.9+), `http_cookiejar/http_cookies/html_entities/html_parser/http_client`, `email_mime_*`, `BaseHTTPServer/CGIHTTPServer/SimpleHTTPServer` (->`http.server`), `cPickle`(->pickle), `queue`, `reprlib`, `socketserver`, `_thread`, `tkinter*` family, `urllib_parse/urllib_error/urllib/urllib_robotparser`, `xmlrpc_client/xmlrpc_server`, and on win32 `winreg`.
- `six.moves.urllib` namespace (`Module_six_moves_urllib`) exposes `parse`, `error`, `request`, `response`, `robotparser` submodules. `urllib.parse` provides moved names like `urlparse/urljoin/quote/quote_plus/unquote/urlencode/parse_qs/...` (full list in source). `urllib.request` includes `urlopen/Request/...` and conditionally `URLopener/FancyURLopener` only for Python < 3.14 (so on this Python 3.14 runtime those two are NOT exposed).
- The module removes stale `_SixMetaPathImporter` instances for itself from `sys.meta_path` on reload, then appends its importer.

#### Python 3.14 relevance notes
- Six is a Py2/Py3 shim; on Python 3.14 it is functionally inert compatibility glue (all `PY3`/`PY34` branches active). Most APIs map directly to builtins/stdlib (`ensure_str` just returns/decodes, `string_types` is `(str,)`, etc.).
- A few behaviors are version-aware in ways that matter on 3.14: `reload_module` uses `importlib` (>=3.4); `_dummy_thread` maps to `_thread` when `sys.version_info < (3,9)` is false (so on 3.14 maps to `_thread` name as configured — source uses `"_dummy_thread" if sys.version_info < (3, 9) else "_thread"`); `urllib.request` omits `URLopener`/`FancyURLopener` on >=3.14; `collections_abc` maps to `collections.abc` (>=3.3). `spec_from_loader` is imported.
- `six` does not provide Python 3.14-specific features; it is legacy compatibility code. Keeping it is harmless but adds no capability on a Python-3.10+ codebase.

## 3. Current app usage (FFmpeg codebase)

Search scope: `/home/Nwokike/.zcode/workspace/default/FFmpeg/src` and `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests`.

- `msgpack`: **no direct usage** found in `src/` or `tests/` (grep for `import msgpack|from msgpack` returned no matches).
- `repath`: **no direct usage** found in `src/` or `tests/`.
- `six`: **no direct usage** found in `src/` or `tests/`.

Indirect/runtime usage (why they are installed; evidence from venv packages):
- `msgpack` is a direct dependency of `flet==1.1.2` and is imported by Flet's messaging transport layer:
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/messaging/protocol.py:6` (`import msgpack`) — defines `configure_encode_object_for_msgpack(...)` which returns an encoder passed to `msgpack.packb(..., default=...)`; also imports `decode_ext_from_msgpack` hook wiring (module-level protocol encode/decode).
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/messaging/flet_socket_server.py:13` (`import msgpack`) — TCP/UDS socket server transport; packs/unpacks protocol messages.
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/messaging/pyodide_connection.py:9` (`import msgpack`) — Pyodide/browser postMessage transport.
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/messaging/flet_dart_bridge_server.py:33` (`import msgpack`) — embedded dart_bridge transport.
- `repath` is a direct dependency of `flet==1.1.2` and is imported by Flet routing:
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/controls/template_route.py:3` (`import repath`) — `TemplateRoute.match()` compiles `repath.pattern(route_template)` and `re.match`es the route path (query/fragment stripped).
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet/components/router.py:16` (`import repath`) — route matching uses `repath.pattern(...)` for exact/prefix/leaf matching (lines around 191/228/265/287/302 in installed file).
- `six` is a transitive dependency of `repath==0.9.0` (only) and is imported by repath:
  - `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/repath.py:3-4` (`import six`, `from six.moves.urllib import parse as urllib`) — used for `six.string_types`/`six.text_type` checks and URL quoting.
  - No `six` import found in installed `flet` / `flet_cli` / `cookiecutter` package code in this venv (grep over those packages returned no matches).

## 4. Gaps / opportunities (honest assessment)

### `msgpack` — internal Flet transport plumbing (do NOT use directly)
- **What it is here:** the binary serialization layer for Flet's Python↔Dart control protocol. Flet owns the framing/encoding contract (`configure_encode_object_for_msgpack`, ext hooks, action/message schema in `flet.messaging.protocol`).
- **Direct-use opportunity for this app:** none that genuinely improves the product. The app is an FFmpeg GUI; it has no custom binary IPC, no on-disk msgpack format, no network protocol of its own. Introducing msgpack for app state/cache/config would add an opaque binary format with no user-facing benefit over existing/standard choices, and would risk confusion with Flet's internal wire format.
- **Risk/correctness note if ever touched:** any direct use must respect security defaults (`strict_map_key=True`, bounded `max_buffer_size`) because msgpack decoding can be memory/CPU hostile on untrusted input. Not applicable here since no direct use is warranted.
- **Verdict:** keep as Flet-managed transitive runtime dep; no app code change.

### `repath` — internal Flet routing utility (do NOT use directly)
- **What it is here:** Flet's route-template compiler (Express/path-to-regexp style) backing `TemplateRoute` and the component router.
- **Direct-use opportunity:** effectively none. This app does not implement its own URL/route matching layer; Flet already exposes the routing behavior the app needs. Re-implementing routing with raw `repath` in app code would bypass/duplicate Flet abstractions without product benefit. (The app would only touch it indirectly by using Flet routing APIs, which it already can.)
- **Minor source quirks observed (upstream, not our bug):** `match()` passes `flags=0` literal into `compile()` ignoring its own `flags` arg; `template()` encodes scalars via `value.encode('utf8')` before quoting but quotes list items as text. These are upstream behaviors to be aware of, not actionable here.
- **Verdict:** keep as Flet-managed transitive runtime dep; no app code change.

### `six` — obsolete Py2/Py3 shim (do NOT add direct usage)
- **What it is here:** a legacy compatibility shim required only because `repath==0.9.0` imports it. On Python 3.14 it provides no capability beyond trivial aliases to stdlib/builtins.
- **Direct-use opportunity:** none legitimate. The project targets Python >=3.10 (per `pyproject`/venv) and runs on 3.14; writing `six.ensure_str`/`six.string_types`/`six.moves.*` in app code would be a regression in clarity and would contradict modern Python. There is no Py2 support goal.
- **Verdict:** keep only as an inert transitive dep of `repath`; no app code should import it. Do not "utilize" it — the genuine best use is zero direct usage. If `repath` were ever replaced/updated to a version without `six`, `six` would drop naturally.

### Overall conclusion
All three are framework plumbing, not app-domain libraries: `msgpack` = Flet wire protocol, `repath` = Flet route matching, `six` = repath's legacy compat shim. The app (`src/`, `tests/`) has zero direct imports of any of them, and there is no honest, user-benefiting direct utilization to add. The "utilize every dependency to the fullest where it genuinely benefits the app" rule is satisfied here by **not** inventing contrived usage: forcing these into FFmpeg GUI code would add dead/opaque complexity with no product value. No source files were modified; this document is the only output.
