# Sub-dependency identity/runtime API map: `idna`, `certifi`, `typing_extensions`

## Scope / source of truth

Installed packages inspected (authoritative for this environment):

| Package | Version (dist metadata) | Install path (site-packages) | Upstream / project URL | License | Python requirement (metadata) |
|---|---:|---|---|---|---|
| `idna` | 3.20 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/` (`idna-3.20.dist-info/`) | https://github.com/kjd/idna (issue tracker/changelog also in METADATA) | BSD-3-Clause (`idna-3.20.dist-info/licenses/LICENSE.md`) | `>=3.9` |
| `certifi` | 2026.10.23 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/` (`certifi-2026.10.23.dist-info/`) | https://github.com/certifi/python-certifi | MPL-2.0 (`certifi-2026.10.23.dist-info/licenses/LICENSE`) | `>=3.7` |
| `typing_extensions` | 4.16.0 | `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/typing_extensions.py` (single-module; `typing_extensions-4.16.0.dist-info/`) | https://github.com/python/typing_extensions | PSF-2.0 (`typing_extensions-4.16.0.dist-info/licenses/LICENSE`) | `>=3.9` |

Metadata/record files read:
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna-3.20.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna-3.20.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi-2026.10.23.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi-2026.10.23.dist-info/RECORD`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/typing_extensions-4.16.0.dist-info/METADATA`
- `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/typing_extensions-4.16.0.dist-info/RECORD`

Non-`.py` package files also inspected for semantics: `idna/py.typed`, `certifi/py.typed`, `certifi/cacert.pem` (header/tail; 3885 lines), `certifi-2026.10.23.dist-info/top_level.txt` (present in RECORD), license files listed above.

### Every `.py` source file read

`idna` (all 9 package `.py` files):
1. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/__init__.py`
2. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/__main__.py`
3. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/cli.py`
4. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/codec.py`
5. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/compat.py`
6. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/core.py`
7. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/idnadata.py`
8. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/intranges.py`
9. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/package_data.py`
10. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/idna/uts46data.py`

`certifi` (all 5 package `.py` files, including tests shipped in wheel):
1. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/__init__.py`
2. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/__main__.py`
3. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/core.py`
4. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/tests/__init__.py`
5. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/certifi/tests/test_certify.py`

`typing_extensions` (single module):
1. `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/typing_extensions.py`

(Also read `idna/__init__.py` exports and verified runtime signatures via the venv Python; no package source files were skipped.)

### Dependency relationship (runtime/transitive)

From `importlib.metadata` reverse-dependency scan in this venv:
- `idna 3.20` is required by: `anyio 4.16.0`, `httpx 0.28.1`, `requests 2.34.2`.
- `certifi 2026.10.23` is required by: `httpcore 1.0.9`, `httpx 0.28.1`, `requests 2.34.2`.
- `typing_extensions 4.16.0` is required by: `anyio 4.16.0`, `flet 1.1.2`.

Project dependency evidence:
- `pyproject.toml:9` declares `certifi>=2026.10.23` (direct app dependency).
- `uv.lock` records `idna 3.20` and `typing_extensions 4.16.0` as resolved packages (transitive) and `certifi 2026.10.23` as direct/resolved (`uv.lock` entries around certifi/idna/typing_extensions records).
- `httpx` uses both at runtime: `httpx/_urlparse.py` imports `idna` and normalizes hostnames via `idna.encode(...).decode("ascii")` (see `.venv/.../httpx/_urlparse.py:25,390-392`); `httpx/_config.py` imports `certifi` and defaults to `ssl.create_default_context(cafile=certifi.where())` (`.venv/.../httpx/_config.py:31,40`).

## 1) `idna` 3.20 — exhaustive API inventory

Purpose (METADATA/README): IDNA 2008 (`RFC 5891`) + Unicode IDNA Compatibility Processing / UTS #46 mapping. Supersedes stdlib `encodings.idna` (2003). Unicode data version exposed as `unicode_version = "18.0.0"` (`idna/idnadata.py`, also `idna/uts46data.py`).

### Public top-level exports (`idna/__init__.py`)

`__all__` exports:
`__version__` (`"3.20"`, from `package_data.py`), `unicode_version` (from `idnadata.__version__`), `IDNABidiError`, `IDNAError`, `InvalidCodepoint`, `InvalidCodepointContext`, `alabel`, `check_bidi`, `check_hyphen_ok`, `check_initial_combiner`, `check_label`, `check_nfc`, `decode`, `encode`, `intranges_contain`, `ulabel`, `uts46_remap`, `valid_contextj`, `valid_contexto`, `valid_label_length`, `valid_string_length`.

Also importable as modules/attrs: `core`, `idnadata`, `intranges`, `package_data` (normal Python package attributes).

### Core API (`idna/core.py`)

Constants / internal behavior-relevant values:
- `_alabel_prefix = b"xn--"`, `_max_input_length = 1024`, `_max_domain_length = 253` (RFC 1035 octets, excluding trailing dot).
- Unicode dot split regex: `_unicode_dots_re` matches `.` / U+3002 / U+FF0E / U+FF61 (label separators for non-strict mode).
- STD3 disallowed regex for UTS46 mapping checks (`_std3_disallowed_re`).

Exceptions (all subclass `UnicodeError` via `IDNAError`; machine-readable attributes):
- `class IDNAError(UnicodeError)` (`core.py:70+`): fields `code: str | None`, `text: str | None`, `codepoint: int | None`, `position: int | None`. Constructor accepts `*args` plus keyword `code`, `text`, `codepoint`, `position`. `code` is a stable rule identifier (message text is not guaranteed stable).
- `class IDNABidiError(IDNAError)` — bidi rule failures.
- `class InvalidCodepoint(IDNAError)` — disallowed/unallocated codepoint.
- `class InvalidCodepointContext(IDNAError)` — CONTEXTJ/CONTEXTO rule failure.

Documented/stable error code literals (`_ErrorCode`, `core.py`): `input_too_long`, `label_too_long`, `domain_too_long`, `empty_label`, `empty_domain`, `not_nfc`, `hyphen_3_4`, `hyphen_start_end`, `leading_combiner`, `disallowed_codepoint`, `contextj`, `contexto`, `unknown_codepoint`, `bidi_rule_1`..`bidi_rule_6`, `bidi_unknown_direction`, `invalid_alabel`, `non_canonical_alabel`, `invalid_ascii`, `invalid_utf8`, `uts46_disallowed`, `uts46_std3`, `unsupported_errors`.

Functions/signatures (from source):
- `encode(s: str | bytes | bytearray, strict: bool = False, uts46: bool = False, std3_rules: bool = False, transitional: bool = False) -> bytes` (`core.py:732`).
  - Converts full domain to A-label ASCII bytes. If `s` is bytes/bytearray, attempts ASCII decode first else raises `IDNAError(code="invalid_ascii")`.
  - `strict=True`: split labels only on `.`; else splits on Unicode dots (`U+002E/U+3002/U+FF0E/U+FF61`).
  - `uts46=True`: applies `uts46_remap(s, std3_rules)` before encoding.
  - `transitional` is deprecated/ignored (emits `DeprecationWarning` via `_warn_transitional()`; scheduled for future removal).
  - Enforces max input/domain length (`_max_input_length`, 253/254 with trailing dot), rejects empty domain/label.
  - Encodes each label with `alabel()`, rejoins with `b"."`, preserves trailing dot.
- `decode(s: str | bytes | bytearray, strict: bool = False, uts46: bool = False, std3_rules: bool = False, display: bool = False) -> str` (`core.py:799`).
  - Decodes A-label domain to Unicode string. Non-str input must be ASCII-decodable.
  - `uts46=True`: applies `uts46_remap(s, std3_rules, False)` before decoding.
  - `display=True`: if an `xn--` label fails IDNA validation, lowercases and passes it through unchanged (UTS #46 §4 / WHATWG "domain to Unicode" display recovery); otherwise raises.
  - Enforces input/domain length and empty-domain/label checks.
- `alabel(label: str) -> bytes` (`core.py:524`): converts one U-label to ACE A-label bytes; returns ASCII bytes unchanged after validation; otherwise validates, punycodes, prefixes `xn--`; enforces 63-octet label limit.
- `ulabel(label: str | bytes | bytearray) -> str` (`core.py:558`): converts one A-label/label to U-label; ASCII bytes accepted; lowercases ACE labels; rejects empty punycode payload / trailing hyphen ACE form; decodes punycode; enforces canonical punycode round-trip (`_punycode(decoded) == input` => rejects non-canonical like fake A-labels); validates result with `check_label`.
- `uts46_remap(domain: str, std3_rules: bool = True, transitional: bool = False) -> str` (`core.py:637`).
  - Applies UTS #46 mapping table (`uts46data`: statuses V/M/D/I/disallowed, replacements) and returns NFC-normalized result.
  - ASCII fast path lowercases and optionally applies STD3 check.
  - `std3_rules=True` rejects ASCII chars outside lowercase letters/digits/hyphen/dot after mapping (also rejects mapped-to-disallowed chars such as fullwidth punctuation mapping cases).
  - `transitional` deprecated/ignored (deviation chars kept; warning emitted).
- `check_label(label: str | bytes | bytearray) -> None` (`core.py:442`): full IDNA 2008 label validation: length/input checks, UTF-8 decode for bytes, NFC, hyphen rules, leading combining mark, per-codepoint PVALID/CONTEXTJ/CONTEXTO checks, bidi rule.
- `check_bidi(label: str, check_ltr: bool = False) -> bool` (`core.py:170`): RFC 5893 bidi rules 1-6; only applies when RTL chars present unless `check_ltr=True`; raises `IDNABidiError` with rule-specific `code`.
- `check_initial_combiner(label: str) -> bool` (`core.py:288`): rejects leading Unicode Mark category.
- `check_hyphen_ok(label: str) -> bool` (`core.py:309`): rejects `--` in positions 3-4 and leading/trailing hyphen.
- `check_nfc(label: str) -> None` (`core.py:327`): requires NFC normalization.
- `valid_contextj(label: str, pos: int) -> bool` (`core.py:339`): CONTEXTJ rules for ZWNJ U+200C and ZWJ U+200D (joining type / virama checks; uses `idnadata.joining_types`).
- `valid_contexto(label: str, pos: int, exception: bool = False) -> bool` (`core.py:393`): CONTEXTO rules for U+00B7, U+0375, U+05F3/U+05F4, U+30FB, Arabic-Indic/Extended Arabic-Indic digit mixing constraints.
- `valid_label_length(label: bytes | str) -> bool` (`core.py:141`): `<=63`.
- `valid_string_length(domain: bytes | str, trailing_dot: bool) -> bool` (`core.py:156`): `<=253 + trailing_dot`.

Internal helpers (not exported but behavior-relevant): `_joining_type`, `_combining_class` (uses `unicodedata.combining/name`), `_is_script`, `_punycode`, `_unot`, `_check_std3`, `_warn_transitional`.

### Data / tables

- `idna/idnadata.py` (1933 lines): generated (`tools/idna-data`), `__version__ = "18.0.0"` (Unicode version). Contains `scripts` table (Greek/Han/Hebrew/Hiragana/Katakana ranges), `joining_types` table, and `codepoint_classes` (`PVALID`, etc.) encoded as integer ranges.
- `idna/uts46data.py` (17117 lines): generated UTS #46 mapping table, `__version__ = "18.0.0"`, `uts46_starts: array('I')`, `uts46_statuses: bytes`, `uts46_replacements: tuple[str|None,...]`.
- `idna/intranges.py`: compact range representation/search for integer codepoint ranges.
  - `intranges_from_list(list_: list[int]) -> tuple[int, ...]`
  - `_encode_range(start: int, end: int) -> int` / `_decode_range(r: int) -> tuple[int,int]`
  - `intranges_contain(int_: int, ranges: tuple[int, ...]) -> bool` (binary search; ranges encoded as `(start<<32)|end`).

### Codec (`idna/codec.py`)

Implements stdlib `codecs` integration for codec name `"idna2008"` (not stdlib `"idna"`).
- `class Codec(codecs.Codec)`: `encode(self, data: str, errors: str = "strict") -> tuple[bytes,int]`; `decode(self, data: bytes, errors: str = "strict") -> tuple[str,int]`. Only `errors=="strict"` supported; otherwise raises `IDNAError(code="unsupported_errors")`. Empty input returns `("",0)/(b"",0)`.
- `class IncrementalEncoder(codecs.BufferedIncrementalEncoder)`: buffers partial trailing label until separator or `final=True`; splits on Unicode dot regex; emits `.` separator; tracks emitted octets and trailing dot; enforces 253/254 domain length during streaming; supports `getstate`/`setstate`.
- `class IncrementalDecoder(codecs.BufferedIncrementalDecoder)`: buffers partial labels; ASCII-decodes bytes chunks; enforces 254-char total input limit; `getstate`/`setstate` preserve `(buffer, _consumed)`.
- `class StreamWriter(Codec, codecs.StreamWriter)`, `class StreamReader(Codec, codecs.StreamReader)`.
- `search_function(name: str) -> codecs.CodecInfo | None`: registers only `idna2008`; returns `CodecInfo` with encode/decode/incremental/stream classes.
- Module registers on import: `codecs.register(search_function)`.

### Compatibility shim (`idna/compat.py`)

Legacy stdlib-`encodings.idna`-style helpers, explicitly shims over IDNA 2008 core:
- `ToASCII(label: str) -> bytes` -> `encode(label)`.
- `ToUnicode(label: bytes | bytearray) -> str` -> `decode(label)`.
- `nameprep(s: Any) -> None` -> always raises `NotImplementedError("IDNA 2008 does not utilise nameprep protocol")`.

### CLI (`idna/cli.py`, `idna/__main__.py`)

- `main(argv: list[str] | None = None) -> int` entry point (`python -m idna` / console script `idna`).
- Args: positional `domain...`; mode flags `-e/--encode` or `-d/--decode` (mutually exclusive); `--strict` disables default UTS #46 mapping; `--version`.
- Auto-detect mode when not specified: decode if any label looks like ACE (`xn--` prefix), else encode. Reads stdin lines when no domains and stdin not a TTY.
- Per-domain conversion catches `IDNAError`, prints failure to stderr, continues, returns exit code 1 if any failed.
- `__main__.py` calls `sys.exit(main())`.

### Version/metadata notes

- Package version: `idna.package_data.__version__ == "3.20"`.
- Unicode tables version: `idna.idnadata.__version__ == "18.0.0"` and `idna.uts46data.__version__ == "18.0.0"`.
- Pure Python, typed (`py.typed`), no runtime deps.

## 2) `certifi` 2026.10.23 — exhaustive API inventory

Purpose (METADATA/README): provides Mozilla's curated CA root bundle (`cacert.pem`) for TLS certificate verification; extracted from Requests ecosystem usage pattern.

### Public API (`certifi/__init__.py`, `certifi/core.py`)

`__all__ = ["contents", "where"]`, `__version__ = "2026.10.23"`.

- `where() -> str` (`core.py`):
  - Returns filesystem path to `cacert.pem`.
  - Python >=3.11 branch (applies here; venv is 3.14): uses `importlib.resources.as_file(files("certifi").joinpath("cacert.pem"))`, enters context once, caches global path/context (`_CACERT_CTX`, `_CACERT_PATH`), registers `atexit.register(exit_cacert_ctx)` for cleanup. Reuses cached path on subsequent calls.
  - `<3.11` branch uses `importlib.resources.path/read_text` (present in source but not active on 3.14).
  - Designed for zipimport/resource extraction cases while avoiding repeated extraction.
- `contents() -> str` (`core.py`):
  - Returns CA bundle text via `files("certifi").joinpath("cacert.pem").read_text(encoding="ascii")` (3.11+ branch).
- `exit_cacert_ctx() -> None`: atexit cleanup helper; calls `_CACERT_CTX.__exit__(None, None, None)`.

### CLI / module entry (`certifi/__main__.py`)

`python -m certifi` prints `where()` by default; `-c/--contents` prints PEM contents.

### Bundle/data semantics

- `cacert.pem` (3885 lines, ~236 KB per RECORD) contains Mozilla-derived CA certificates in PEM format, with metadata comments per cert (issuer/subject/label/serial/fingerprints).
- README/license state: bundle is derived from Mozilla `certdata.txt` (MPL-2.0 source data terms included in LICENSE text).
- Package is intentionally minimal: no API for adding/removing/modifying trust store contents; consumers point TLS stacks to `where()` or read `contents()`.

### Tests shipped in wheel (`certifi/tests/test_certify.py`)

- `test_cabundle_exists`: `os.path.exists(certifi.where())`.
- `test_read_contents`: `certifi.contents()` contains `-----BEGIN CERTIFICATE-----`.
- `test_py_typed_exists`: `py.typed` exists beside package.

## 3) `typing_extensions` 4.16.0 — exhaustive API inventory

Purpose (METADATA/README): backport newer typing features to older Python versions and host experimental typing PEP features before stdlib `typing`; special-cased by type checkers. Versioned semantically. This is a single-module distribution (`typing_extensions.py`, 4422 lines). No `__version__` attribute in module; dist metadata version is 4.16.0.

### Public names (`__all__`, 121 names)

Complete `typing_extensions.__all__` (as installed):

`AbstractSet, Annotated, Any, AnyStr, AsyncContextManager, AsyncGenerator, AsyncIterable, AsyncIterator, Awaitable, BinaryIO, Buffer, Callable, CapsuleType, ChainMap, ClassVar, Collection, Concatenate, Container, ContextManager, Coroutine, Counter, DefaultDict, Deque, Dict, Doc, Final, Format, ForwardRef, FrozenSet, Generator, Generic, Hashable, IO, IntVar, ItemsView, Iterable, Iterator, KeysView, List, Literal, LiteralString, Mapping, MappingView, Match, MutableMapping, MutableSequence, MutableSet, NamedTuple, Never, NewType, NoDefault, NoExtraItems, NoReturn, NotRequired, Optional, OrderedDict, ParamSpec, ParamSpecArgs, ParamSpecKwargs, Pattern, Protocol, ReadOnly, Reader, Required, Reversible, Self, Sentinel, Sequence, Set, Sized, SupportsAbs, SupportsBytes, SupportsComplex, SupportsFloat, SupportsIndex, SupportsInt, SupportsRound, TYPE_CHECKING, Text, TextIO, Tuple, Type, TypeAlias, TypeAliasType, TypeForm, TypeGuard, TypeIs, TypeVar, TypeVarTuple, TypedDict, Union, Unpack, ValuesView, Writer, assert_never, assert_type, cast, clear_overloads, dataclass_transform, deprecated, disjoint_base, evaluate_forward_ref, final, get_annotations, get_args, get_origin, get_original_bases, get_overloads, get_protocol_members, get_type_hints, is_protocol, is_typeddict, no_type_check, no_type_check_decorator, overload, override, reveal_type, runtime, runtime_checkable, sentinel, type_repr`.

(Also imports/defines internal helpers and many compatibility branches; only public/behaviorally relevant items summarized below.)

### Grouped API surface (by purpose)

#### A. Special forms / type constructors / sentinels
- Core typing special forms/aliases: `Any`, `ClassVar`, `Final`, `Literal`, `LiteralString`, `Never`, `NoReturn`, `Self`, `TypeAlias`, `Union`, `Optional`, `Concatenate`, `TypeGuard`, `TypeIs`, `Unpack`, `TypeVar`, `TypeVarTuple`, `ParamSpec`, `ParamSpecArgs`, `ParamSpecKwargs`, `NewType`.
- Annotated/metadata/documentation/forms: `Annotated`, `Doc` (documentation metadata class, `documentation` attribute; equality by documentation; runtime repr support), `Format` (annotation format enum: `VALUE`, `VALUE_WITH_FAKE_GLOBALS`, `FORWARDREF`, `STRING`; Python <3.14 backport path, else imported from `annotationlib`), `TypeForm`.
- Type alias/type constructors: `TypeAliasType(name, value, *, type_params=())` (backport), `NamedTuple`, `TypedDict`.
- Sentinel APIs: `Sentinel`, `sentinel` factory (PEP 661-style sentinel support; module defines sentinel machinery near top; `Sentinel`/`sentinel` exported).
- Defaults/markers: `NoDefault` (typing default sentinel backport/alias), `NoExtraItems` (TypedDict closed/extra-items sentinel; singleton-like behavior on backport path).
- Misc: `TYPE_CHECKING`, `IntVar` (old typing helper), `CapsuleType` (capsule type alias obtained from `_types.CapsuleType` or `_socket.CAPI` fallback when available).

#### B. TypedDict-related
- `TypedDict` (backported constructor/class support with `Required`/`NotRequired`/`ReadOnly`/`closed`/`extra_items` handling depending on version; source shows `NoExtraItems` integration and closed/extra_items validation paths).
- `Required`, `NotRequired`, `ReadOnly`, `NoExtraItems`.

#### C. Protocols / runtime protocol support / ABC-ish protocols
- `Protocol`, `runtime_checkable`, `is_protocol`, `get_protocol_members`.
- Protocol-supporting ABC/protocol types: `SupportsAbs`, `SupportsBytes`, `SupportsComplex`, `SupportsFloat`, `SupportsIndex`, `SupportsInt`, `SupportsRound`, `Reader`, `Writer`.
- `runtime` exported (runtime protocol/runtime-check related helper; present in `__all__`).

#### D. Collections / ABC / IO aliases (typing/collections.abc backports)
- `AbstractSet`, `AnyStr`, `AsyncContextManager`, `AsyncGenerator`, `AsyncIterable`, `AsyncIterator`, `Awaitable`, `BinaryIO`, `Buffer`, `Callable`, `ChainMap`, `Collection`, `Container`, `ContextManager`, `Coroutine`, `Counter`, `DefaultDict`, `Deque`, `Dict`, `ForwardRef`, `FrozenSet`, `Generator`, `Generic`, `Hashable`, `IO`, `ItemsView`, `Iterable`, `Iterator`, `KeysView`, `List`, `Mapping`, `MappingView`, `Match`, `MutableMapping`, `MutableSequence`, `MutableSet`, `Optional`, `OrderedDict`, `Pattern`, `Reversible`, `Sequence`, `Set`, `Sized`, `Text`, `TextIO`, `Tuple`, `Type`, `Union`, `ValuesView`.

#### E. Decorators
- `@final`, `@overload`, `@override`, `@deprecated(message, /, *, category=DeprecationWarning, stacklevel=1)`, `@dataclass_transform(...)`, `@disjoint_base` (disjoint-base decorator support), `runtime_checkable` (also decorator).
- `clear_overloads()` pairs with overload registry.

#### F. Introspection / runtime typing helpers
- `get_type_hints(obj, globalns=None, localns=None, include_extras=False, *, format=None)`
- `get_annotations(obj, *, globals=None, locals=None, eval_str=False, format=Format.VALUE)` (3.14 uses `annotationlib.get_annotations`; older Python gets backport implementation shown in source)
- `get_args(tp)`, `get_origin(tp)`, `get_original_bases(cls, /)`
- `get_overloads(func)`, `clear_overloads()`
- `evaluate_forward_ref(...)` (forward-ref evaluation helper; backport/compat path)
- `get_protocol_members(tp)`, `is_protocol(tp)`, `is_typeddict(tp)`
- `assert_type(val, typ, /)`, `assert_never(arg: Never, /) -> Never`, `reveal_type(obj: T, /) -> T`
- `cast(typ, val)`, `type_repr(...)`.

#### G. Legacy/no-op typing helpers
- `no_type_check`, `no_type_check_decorator` (present in module exports/typing compatibility behavior).

### Version-gate / Python 3.14 relevance (this project is `>=3.14`)

Runtime check in this venv (`Python 3.14`): names present in `typing_extensions.__all__` but **not** present as attributes on stdlib `typing` in 3.14 are: `Buffer`, `CapsuleType`, `Doc`, `Format`, `IntVar`, `NoExtraItems`, `Reader`, `Sentinel`, `TypeForm`, `Writer`, `deprecated`, `disjoint_base`, `get_annotations`, `get_original_bases`, `sentinel`, `type_repr` (17 names). Most other names are backports/aliases of stdlib typing/collections.abc behavior.

Identity check (same object as `typing` on 3.14 for representative names): `Annotated`, `NotRequired`, `Required`, `Self`, `Unpack`, `TypeIs`, `TypeGuard`, `get_type_hints`, `override`, `NoDefault` are the same object as `typing.*`; `TypedDict`, `TypeAliasType`, `TypeForm`, `deprecated`, `Doc`, `Sentinel`, `CapsuleType`, `disjoint_base` differ / are extension-provided objects.

Practical implication for this repo (requires Python >=3.14): most typing features used by modern code can come from stdlib `typing`. `typing_extensions` remains installed because `flet 1.1.2` and `anyio 4.16.0` require it; direct app usage is optional and currently absent.

## 4) Current app usage (FFmpeg codebase)

Search scope: `/home/Nwokike/.zcode/workspace/default/FFmpeg/src` and `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests`.

### Direct usage found

`certifi` (direct, runtime):
- `src/core/net.py:14` — `import certifi`
- `src/core/net.py:17-20` — `ca_file()` returns `certifi.where()` (docstring explains FFmpeg/PyAV TLS backend does not use OS trust store and needs CA bundle path).
- `src/core/net.py:22-24` — `network_options()` returns `{"ca_file": ca_file()}` for `av.open` options.
- `src/core/net.py:6-9` — module docstring documents rationale (PyAV/FFmpeg TLS verification + certifi bundle as portable fix).

`certifi` (indirectly referenced by comments/behavior in network code path):
- `src/services/engine_service/ops_network.py:282` — comment notes HTTPS fallback behavior when cert failure occurs.
- `src/services/engine_service/ops_network.py:372-379` — `_is_tls_failure()` detects TLS/certificate errors (`"certificate" in text or "tls" in text`).
- `src/services/engine_service/ops_network.py:392` — comment: native TLS path passes certifi's CA bundle as `ca_file`.
- `src/services/engine_service/ops_network.py:417` — comment: "FFmpeg's TLS backend has no OS trust store: hand it certifi's bundle."

`idna` (no direct app usage):
- No matches for `import idna`, `from idna`, or `idna.` under `src/` or `tests/`.

`typing_extensions` (no direct app usage):
- No matches for `import typing_extensions` or `from typing_extensions` under `src/` or `tests/`.

### Indirect/runtime usage (dependencies / project wiring)

- `pyproject.toml:9` declares `certifi>=2026.10.23` direct dependency.
- `uv.lock` includes resolved `certifi 2026.10.23`, `idna 3.20`, `typing_extensions 4.16.0`.
- `httpx 0.28.1` (installed) uses `idna` for URL hostname normalization (`.venv/.../httpx/_urlparse.py:25,390-392`) and `certifi` for default SSL context (`.venv/.../httpx/_config.py:31,40`) — relevant because app uses httpx and also uses certifi directly for FFmpeg.
- `requests 2.34.2` and `httpcore 1.0.9` declare certifi/idna dependencies in metadata; `flet`/`anyio` declare typing_extensions.

## 5) Gaps / opportunities (realistic, no-new-deps)

### `certifi` — already used where it matters; keep focused

- **Current real value (high):** `src/core/net.py` correctly uses `certifi.where()` to supply FFmpeg/PyAV (`av.open`) TLS CA trust via `ca_file` (`net.py:14-24`). This is the right use for this codebase because PyAV's FFmpeg TLS backend may ignore OS trust store / `SSL_CERT_FILE` (documented in code and aligned with comments in `ops_network.py`).
- **Potential genuine uses (limited):** if future code creates explicit SSL contexts for non-httpx stdlib/third-party TLS paths (or diagnostics), `certifi.where()`/`contents()` is the standard bundle source already in deps. For `httpx`, do **not** duplicate default wiring unless customizing verification; httpx already defaults to certifi (`httpx/_config.py`).
- **Not useful / avoid:** do not build custom "trust store management" on top of certifi (certifi intentionally does not support add/remove CA mutation). Do not read/parse `cacert.pem` manually for app logic.

### `idna` — mostly internal plumbing via httpx; direct app use is narrow

- **Current state:** no direct imports in `src/` or `tests/`; idna is present because httpx/requests/anyio stack needs it.
- **Realistic direct opportunities (only if a real feature needs it):**
  - If the app later accepts/normalizes user-entered internationalized domain URLs outside httpx's URL parsing path (e.g., manual validation/display normalization), `idna.encode/decode(..., uts46=True)` or `decode(..., display=True)` can provide safer IDN handling.
  - If the app needs to surface precise IDN validation errors for a URL/domain input field, `IDNAError`'s structured fields (`code`, `text`, `codepoint`, `position`) are useful for diagnostics.
- **Not recommended now:** adding direct `idna` calls in existing network flows would duplicate what `httpx` already does (`httpx/_urlparse.py` uses `idna.encode`) and adds maintenance surface. FFmpeg URL handling is delegated to FFmpeg/av/httpx fallback paths already; no clear current bug/gap requires app-level IDNA processing.

### `typing_extensions` — transitive typing backport; little/no runtime value for this Python-3.14 app

- **Current state:** no direct imports in `src/` or `tests/`; required by `flet` and `anyio`.
- **Honest assessment:** project requires Python `>=3.14` (`pyproject.toml:6`), so most backports are redundant for first-party code. On this interpreter, many exported names are identical to `typing` objects (e.g., `Annotated`, `Self`, `TypeGuard`, `TypeIs`, `Unpack`, `Required/NotRequired`, `get_type_hints`, `override`).
- **Only potentially genuine direct uses (situational):** if the app wants specific extension-only typing/runtime helpers not on stdlib `typing` in 3.14 (`deprecated`, `Doc`, `TypeForm`, `Sentinel/sentinel`, `disjoint_base`, `Reader`/`Writer` protocols, `Format/get_annotations` backport API style consistency) *and* they provide real clarity/tooling value. None are currently used.
- **Not recommended:** do not churn codebase imports from `typing` to `typing_extensions` just because it's installed; that would add noise with no runtime benefit. Treat as dependency plumbing unless a concrete typing feature is needed.

## Notes / verification commands used (local)

- Inspected dist metadata/RECORDs and all `.py` files listed above.
- Verified public exports/signatures in venv Python (`idna` signatures, codec class list, certifi attrs, typing_extensions `__all__`, representative typing_extensions identities vs `typing` on Python 3.14).
- Verified dependency relationships via `importlib.metadata` reverse scan and by inspecting `httpx/_urlparse.py` and `httpx/_config.py` for real idna/certifi integration.
- Searched app usage with `grep -R -n` in `src/`, `tests/`, `pyproject.toml`, `uv.lock`.
