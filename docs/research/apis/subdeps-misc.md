# Sub-dependency API map: `oauthlib` 4.0.1 + `tzdata` 2026.6

## Scope / source of truth

- Workspace: `/home/Nwokike/.zcode/workspace/default/FFmpeg`
- Python (venv): `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/bin/python` → Python 3.14.10
- Inspection method: enumerated every file in both installed packages; extracted public API/signatures/docstrings from every `oauthlib` module via `import` + `inspect` in the venv; read key source files directly (listed below); read both dist-info `METADATA`/`RECORD`/`WHEEL`/`top_level.txt`/`licenses`; cross-checked dependency chain with `importlib.metadata`. Installed package source is authoritative.
- No source files outside this report were modified.

## Why these are in the tree

Dependency chain (from installed dist metadata, confirmed in venv):

- `flet 1.1.2` (installed) requires `oauthlib>=3.2.2; platform_system != "Emscripten"` (venv metadata query; `flet` dist metadata). This is a direct dependency of the app (`pyproject.toml` declares `flet>=1.1.2`).
- `flet-notifications 1.1.2` (installed) requires `tzdata` (venv metadata query; `flet_notifications` dist metadata). This is a direct dependency of the app (`pyproject.toml` declares `flet-notifications>=1.1.2`).
- Also present in venv (transitive consumers of `tzdata`): `python-dateutil 4.0.0 -> tzdata`, `arrow 1.4.0 -> tzdata; python_version>='3.9'`. (Both are installed in the venv; they are not declared by this app's `pyproject.toml`.)

Practical role:
- `oauthlib` is used by `flet`'s auth module (`flet.auth.authorization_service.AuthorizationService`) to build/parse OAuth2 web-application-client requests. It is **not** imported by this app's `src/`.
- `tzdata` is the PEP 615 IANA tzdata fallback package consumed by stdlib `zoneinfo` when system tzdata is unavailable; `flet_notifications` scheduling code imports `zoneinfo.ZoneInfo` and uses `ZoneInfo` keys for calendar scheduling. The app itself does not import `tzdata`/`zoneinfo` directly.

---

## 1) `oauthlib` 4.0.1

- **Version:** 4.0.1 (`oauthlib/__init__.py` / dist-info)
- **Install path:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/oauthlib/`
- **Dist-info:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/oauthlib-4.0.1.dist-info/` (`METADATA`, `RECORD`, `WHEEL`, `INSTALLER`, `REQUESTED`, `top_level.txt`, `licenses/LICENSE`)
- **Upstream:** https://github.com/oauthlib/oauthlib (PyPI/home page), docs https://oauthlib.readthedocs.io/
- **License:** BSD-3-Clause (`METADATA`: `License: BSD-3-Clause`, classifier `License :: OSI Approved :: BSD License`-equivalent BSD-3-Clause; license file `licenses/LICENSE`)
- **Summary:** "A generic, spec-compliant, thorough implementation of the OAuth request-signing logic" (framework; not tied to a specific HTTP client/web framework).
- **Requires-Python:** >=3.8 (metadata says >=3.8; classifiers list 3.8-3.13/PyPy)
- **Extras (declared, NOT installed in this venv):**
  - `rsa`: `cryptography>=3.0.0`
  - `signedtoken`: `cryptography>=3.0.0`, `pyjwt<3,>=2.0.0`
  - `signals`: `blinker>=1.4.0`
  - venv check: `cryptography`/`jwt`/`PyJWT`/`blinker` not installed; `oauthlib.signals` falls back to a no-op shim when blinker is absent.

### Files read / inventoried (every `.py`)

All 75 Python source files (enumerated via `find ... -name '*.py' | sort`):

- `oauthlib/__init__.py`
- `oauthlib/common.py`
- `oauthlib/signals.py`
- `oauthlib/uri_validate.py`
- `oauthlib/oauth1/__init__.py`
- `oauthlib/oauth1/rfc5849/__init__.py`
- `oauthlib/oauth1/rfc5849/errors.py`
- `oauthlib/oauth1/rfc5849/parameters.py`
- `oauthlib/oauth1/rfc5849/request_validator.py`
- `oauthlib/oauth1/rfc5849/signature.py`
- `oauthlib/oauth1/rfc5849/utils.py`
- `oauthlib/oauth1/rfc5849/endpoints/__init__.py`
- `oauthlib/oauth1/rfc5849/endpoints/access_token.py`
- `oauthlib/oauth1/rfc5849/endpoints/authorization.py`
- `oauthlib/oauth1/rfc5849/endpoints/base.py`
- `oauthlib/oauth1/rfc5849/endpoints/pre_configured.py`
- `oauthlib/oauth1/rfc5849/endpoints/request_token.py`
- `oauthlib/oauth1/rfc5849/endpoints/resource.py`
- `oauthlib/oauth1/rfc5849/endpoints/signature_only.py`
- `oauthlib/oauth2/__init__.py`
- `oauthlib/oauth2/rfc6749/__init__.py`
- `oauthlib/oauth2/rfc6749/errors.py`
- `oauthlib/oauth2/rfc6749/parameters.py`
- `oauthlib/oauth2/rfc6749/request_validator.py`
- `oauthlib/oauth2/rfc6749/tokens.py`
- `oauthlib/oauth2/rfc6749/utils.py`
- `oauthlib/oauth2/rfc6749/clients/__init__.py`
- `oauthlib/oauth2/rfc6749/clients/backend_application.py`
- `oauthlib/oauth2/rfc6749/clients/base.py`
- `oauthlib/oauth2/rfc6749/clients/legacy_application.py`
- `oauthlib/oauth2/rfc6749/clients/mobile_application.py`
- `oauthlib/oauth2/rfc6749/clients/service_application.py`
- `oauthlib/oauth2/rfc6749/clients/web_application.py`
- `oauthlib/oauth2/rfc6749/endpoints/__init__.py`
- `oauthlib/oauth2/rfc6749/endpoints/authorization.py`
- `oauthlib/oauth2/rfc6749/endpoints/base.py`
- `oauthlib/oauth2/rfc6749/endpoints/introspect.py`
- `oauthlib/oauth2/rfc6749/endpoints/metadata.py`
- `oauthlib/oauth2/rfc6749/endpoints/pre_configured.py`
- `oauthlib/oauth2/rfc6749/endpoints/resource.py`
- `oauthlib/oauth2/rfc6749/endpoints/revocation.py`
- `oauthlib/oauth2/rfc6749/endpoints/token.py`
- `oauthlib/oauth2/rfc6749/grant_types/__init__.py`
- `oauthlib/oauth2/rfc6749/grant_types/authorization_code.py`
- `oauthlib/oauth2/rfc6749/grant_types/base.py`
- `oauthlib/oauth2/rfc6749/grant_types/client_credentials.py`
- `oauthlib/oauth2/rfc6749/grant_types/implicit.py`
- `oauthlib/oauth2/rfc6749/grant_types/refresh_token.py`
- `oauthlib/oauth2/rfc6749/grant_types/resource_owner_password_credentials.py`
- `oauthlib/oauth2/rfc8628/__init__.py`
- `oauthlib/oauth2/rfc8628/errors.py`
- `oauthlib/oauth2/rfc8628/request_validator.py`
- `oauthlib/oauth2/rfc8628/clients/__init__.py`
- `oauthlib/oauth2/rfc8628/clients/device.py`
- `oauthlib/oauth2/rfc8628/endpoints/__init__.py`
- `oauthlib/oauth2/rfc8628/endpoints/device_authorization.py`
- `oauthlib/oauth2/rfc8628/endpoints/pre_configured.py`
- `oauthlib/oauth2/rfc8628/grant_types/__init__.py`
- `oauthlib/oauth2/rfc8628/grant_types/device_code.py`
- `oauthlib/openid/__init__.py`
- `oauthlib/openid/connect/__init__.py`
- `oauthlib/openid/connect/core/__init__.py`
- `oauthlib/openid/connect/core/exceptions.py`
- `oauthlib/openid/connect/core/request_validator.py`
- `oauthlib/openid/connect/core/tokens.py`
- `oauthlib/openid/connect/core/endpoints/__init__.py`
- `oauthlib/openid/connect/core/endpoints/pre_configured.py`
- `oauthlib/openid/connect/core/endpoints/userinfo.py`
- `oauthlib/openid/connect/core/grant_types/__init__.py`
- `oauthlib/openid/connect/core/grant_types/authorization_code.py`
- `oauthlib/openid/connect/core/grant_types/base.py`
- `oauthlib/openid/connect/core/grant_types/dispatchers.py`
- `oauthlib/openid/connect/core/grant_types/hybrid.py`
- `oauthlib/openid/connect/core/grant_types/implicit.py`
- `oauthlib/openid/connect/core/grant_types/refresh_token.py`

Key source files read directly for behavior/contract details: `oauthlib/__init__.py`, `common.py`, `signals.py`, `uri_validate.py`, `oauth2/__init__.py`, `oauth2/rfc6749/__init__.py`, `oauth2/rfc6749/errors.py`, `oauth2/rfc6749/request_validator.py`, `oauth2/rfc6749/tokens.py`, `oauth2/rfc6749/clients/__init__.py`, `oauth2/rfc6749/endpoints/pre_configured.py`, `oauth2/rfc8628/clients/device.py`, `oauth2/rfc8628/grant_types/device_code.py`, `oauth1/rfc5849/request_validator.py`, `oauth1/rfc5849/signature.py`, `oauth1/rfc5849/utils.py`, `oauth1/rfc5849/parameters.py`, plus `flet/auth/authorization_service.py` (consumer) and `src/screens/license_view.py` (app reference).

### Public API inventory (exhaustive by module; grouped where repetitive)

#### Top-level / common

- `oauthlib` (`oauthlib/__init__.py`): `get_debug()`, `set_debug(debug_val)`. (`__version__` not exposed at package root in this version; version is in dist metadata.)
- `oauthlib.common`:
  - Constants: `CLIENT_ID_CHARACTER_SET`, `UNICODE_ASCII_CHARACTER_SET`, `SANITIZE_PATTERN`, `INVALID_HEX_PATTERN`, `always_safe`, `urlencoded`.
  - Encoding/param helpers: `quote(s, safe=b'/')`, `unquote(s)`, `urlencode(params)`, `encode_params_utf8(params)`, `decode_params_utf8(params)`, `urldecode(query)`, `extract_params(raw)`.
  - Generators/utils: `generate_nonce()`, `generate_timestamp()`, `generate_token(length=30, chars=UNICODE_ASCII_CHARACTER_SET)`, `generate_client_id(length=30, chars=CLIENT_ID_CHARACTER_SET)`, `generate_signed_token(private_pem, request)` (uses PyJWT `jwt.encode`, RS256; requires `signedtoken` extra deps), `verify_signed_token(public_pem, token)` (uses `jwt.decode` RS256), `add_params_to_qs(query, params)`, `add_params_to_uri(uri, params, fragment=False)`, `safe_string_equals(a, b)` (near-constant-time compare), `to_unicode(data, encoding='UTF-8')`.
  - `CaseInsensitiveDict(dict)`: case-insensitive key dict (string keys).
  - `Request` (`class Request`, `common.py:~331`): malleable representation of a signable HTTP request.
    - `__init__(uri, http_method='GET', body=None, headers=None, encoding='utf-8')`; decodes body/query into params; stores `uri`, `http_method`, `headers` (`CaseInsensitiveDict`), `body`, `decoded_body`, `oauth_params`, `validator_log`.
    - Dynamic OAuth/OIDC attributes via `_params`/`__getattr__`: `access_token`, `client`, `client_id`, `client_secret`, `code`, `code_challenge`, `code_challenge_method`, `code_verifier`, `extra_credentials`, `grant_type`, `redirect_uri`, `refresh_token`, `request_token`, `response_type`, `scope`, `scopes`, `state`, `token`, `user`, `token_type_hint`, OIDC `response_mode`, `nonce`, `display`, `prompt`, `claims`, `max_age`, `ui_locales`, `id_token_hint`, `login_hint`, `acr_values`.
    - Properties: `uri_query`, `uri_query_params`, `duplicate_params`. Sanitized `__repr__` when debug is off.
- `oauthlib.signals`: blinker-backed signal namespace with safe no-op fallback when `blinker` is not installed. Exports `signals_available`, `Namespace`, `_FakeSignal` fallback, `_signals`, and signal `scope_changed`.
- `oauthlib.uri_validate`: RFC3986-based regex validators — `is_uri(uri)`, `is_uri_reference(uri)`, `is_absolute_uri(uri)`; plus exported regex components (`scheme`, `host`, `authority`, `URI`, etc.).

#### OAuth 1.0 / RFC 5849 (`oauthlib.oauth1`)

- `oauthlib.oauth1` / `oauthlib.oauth1.rfc5849` export surface: `Client`, `SIGNATURE_HMAC`, `SIGNATURE_HMAC_SHA1`, `SIGNATURE_HMAC_SHA256`, `SIGNATURE_HMAC_SHA512`, `SIGNATURE_PLAINTEXT`, `SIGNATURE_RSA`, `SIGNATURE_RSA_SHA1`, `SIGNATURE_RSA_SHA256`, `SIGNATURE_RSA_SHA512`, `SIGNATURE_TYPE_AUTH_HEADER`, `SIGNATURE_TYPE_BODY`, `SIGNATURE_TYPE_QUERY`.
- `oauthlib.oauth1.rfc5849.Client` (high-level OAuth1 client): constructs/signs OAuth1 requests; supports HMAC-SHA1/SHA256/SHA512, RSA-SHA1/SHA256/SHA512, PLAINTEXT; signature placement in header/body/query; realm; resource-owner key/secret; RSA key; verifier/decoding. Key methods: `__init__`, `get_oauth_signature`, `get_oauth_params`, `_render`, `sign`, properties for `client_key/secret/resource_owner_key/secret`, etc. (see module API; large but standard RFC5849 client).
- `oauthlib.oauth1.rfc5849.request_validator.RequestValidator`: provider-side validation hooks (whitelisting + storage integration). Notable properties/methods: `allowed_signature_methods`, `safe_characters`, `client_key_length`, `request_token_length`, `access_token_length`, `timestamp_lifetime`, `nonce_length`, `verifier_length`, `realms`, `enforce_ssl`, `check_*` (format checks), `validate_client_key/request_token/access_token/timestamp_and_nonce/redirect_uri/requested_realms/realms/verifier`, `invalidate_request_token`, `get_client_secret/request_token_secret/access_token_secret/rsa_key/realms/default_realms/redirect_uri`, `save_request_token/verifier/access_token`, `verify_request_token/realms`, dummy credentials for timing-attack resistance.
- `oauthlib.oauth1.rfc5849.signature`: signature primitives — `signature_base_string`, `base_string_uri`, `collect_parameters`, `normalize_parameters`, `normalize_base_string_uri`, `sign_hmac_sha1`/`_sha256`/`_sha512`/`sign_rsa_sha1`/`_sha256`/`_sha512`/`sign_plaintext` and `verify_*` counterparts, `sign_*_with_client`/`verify_*_with_client` helpers; deprecated legacy `sign_*` forms retained.
- `oauthlib.oauth1.rfc5849.parameters`: `prepare_headers`, `prepare_form_encoded_body`, `prepare_request_uri_query`, `_append_params`.
- `oauthlib.oauth1.rfc5849.utils`: `escape`, `unescape`, `filter_params`, `filter_oauth_params`, `parse_keqv_list`, `parse_http_list`, `parse_authorization_header`.
- `oauthlib.oauth1.rfc5849.errors`: OAuth1 errors (`OAuth1Error` subclasses: `InsecureTransportError`, `InvalidSignatureMethodError`, `InvalidRequestError`, `InvalidClientError`, `InvalidTokenError` etc.; RFC 5849 problem-reporting semantics).
- Endpoints (`oauthlib.oauth1.rfc5849.endpoints.*`): `BaseEndpoint`, `RequestTokenEndpoint`, `AuthorizationEndpoint`, `AccessTokenEndpoint`, `ResourceEndpoint`, `SignatureOnlyEndpoint`, and `pre_configured.WebApplicationServer` (convenience full OAuth1 web-app server wiring). Each endpoint exposes `create_*_response`/`validate_*_request` methods over a `RequestValidator`.

#### OAuth 2.0 / RFC 6749 (`oauthlib.oauth2`)

- `oauthlib.oauth2` exports (convenience): clients `Client`, `WebApplicationClient`, `MobileApplicationClient`, `LegacyApplicationClient`, `BackendApplicationClient`, `ServiceApplicationClient`; endpoints `AuthorizationEndpoint`, `TokenEndpoint`, `ResourceEndpoint`, `RevocationEndpoint`, `IntrospectEndpoint`, `MetadataEndpoint`, `Server`/preconfigured servers (`WebApplicationServer`, `MobileApplicationServer`, `LegacyApplicationServer`, `BackendApplicationServer`); errors (all RFC6749 errors); grant types `AuthorizationCodeGrant`, `ImplicitGrant`, `ResourceOwnerPasswordCredentialsGrant`, `ClientCredentialsGrant`, `RefreshTokenGrant`; `RequestValidator`; tokens `BearerToken`, `OAuth2Token`, `is_secure_transport`; RFC8628 `DeviceClient`, `DeviceAuthorizationEndpoint`/`DeviceApplicationServer`, device errors, `DeviceCodeGrant`.
- `oauthlib.oauth2.rfc6749.errors`: `OAuth2Error` base (`status_code`, `description`, `error`, `uri`, `state`, `twotuples`, `urlencoded`, `json`, `headers`, `in_uri`) plus specific errors: `TokenExpiredError`, `InsecureTransportError`, `MismatchingStateError`, `MissingCodeError`, `MissingTokenError`, `MissingTokenTypeError`, `FatalClientError`, `InvalidRequestFatalError`, `InvalidRedirectURIError`, `MissingRedirectURIError`, `MismatchingRedirectURIError`, `InvalidClientIdError`, `MissingClientIdError`, `InvalidRequestError`, `MissingResponseTypeError`, `MissingCodeChallengeError`, `MissingCodeVerifierError`, `AccessDeniedError`, `UnsupportedResponseTypeError`, `InvalidScopeError`, `ServerError`, `TemporarilyUnavailableError`, `InvalidClientError`, `InvalidGrantError`, `UnauthorizedClientError`, `UnsupportedGrantTypeError`, `UnsupportedTokenTypeError`, `InvalidTokenError`, `InsufficientScopeError`, `ConsentRequiredError`, `LoginRequiredError`, `CustomOAuth2Error`, etc. (full set exported by module).
- `oauthlib.oauth2.rfc6749.request_validator.RequestValidator`: provider hooks for all grants/endpoints. Key methods (all intended to be overridden): `client_authentication_required`, `authenticate_client`, `authenticate_client_id`, `confirm_redirect_uri`, `get_default_redirect_uri`, `get_default_scopes`, `get_original_scopes`, `is_within_original_scope`, `introspect_token`, `invalidate_authorization_code`, `is_pkce_required`, `is_origin_allowed`, `revoke_token`, `rotate_refresh_token`, `save_authorization_code`, `save_bearer_token`/`save_token`, `get_jwt_bearer_token`, `validate_bearer_token`, `validate_client_id`, `validate_code`, `validate_grant_type`, `validate_redirect_uri`, `validate_refresh_token`, `validate_response_type`, `validate_scopes`, `validate_silent_authorization`, `validate_silent_login`, `validate_user`, `validate_user_match`, plus introspection/revocation/PKCE helpers (`get_code_challenge`, `get_code_challenge_method`, `is_pkce_required`).
- Tokens (`oauthlib.oauth2.rfc6749.tokens`): `OAuth2Token(dict)` (scope change tracking: `scope_changed/old_scope/old_scopes/scope/scopes/missing_scopes/additional_scopes`), `prepare_mac_header(...)` (draft MAC token signing; HMAC-SHA-1/256), `prepare_bearer_uri/token/headers/body`, `random_token_generator(request, refresh_token=False)`, `signed_token_generator(private_pem, **kwargs)` (JWT RS256, needs PyJWT/crypto), `get_token_from_header(request)`, `TokenBase` (`__call__`, `validate_request`, `estimate_type`), `BearerToken` (`create_token`, `validate_request`, `estimate_type`) with configurable `token_generator`/`refresh_token_generator`/`expires_in`.
- Clients (`oauthlib.oauth2.rfc6749.clients.*`):
  - `Client` (base, `base.py`): common OAuth2 client; code/implicit/token preparation and parsing, PKCE helpers (`create_code_verifier`, `create_code_challenge`), `prepare_authorization_request`, `prepare_token_request`, `prepare_refresh_token_request`, `prepare_token_revocation_request`, `parse_request_uri_response`, `parse_request_body_response`, `add_token`, token placement constants `AUTH_HEADER/BODY/URI_QUERY`.
  - `WebApplicationClient(Client)`: authorization-code grant (confidential/public web app). Methods: `prepare_request_uri`, `prepare_request_body` (code exchange, includes `code_verifier`), `parse_request_uri_response`, `parse_request_body_response`.
  - `MobileApplicationClient(Client)`: implicit grant (`response_type='token'`), URI/fragment parsing.
  - `LegacyApplicationClient(Client)`: resource-owner password credentials grant (`prepare_request_body` with username/password).
  - `BackendApplicationClient(Client)`: client-credentials grant.
  - `ServiceApplicationClient(Client)`: JWT bearer assertion grant (`grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer`); `__init__(client_id, private_key=None, subject=None, issuer=None, audience=None, **kwargs)`; `prepare_request_body` creates signed JWT assertion.
- Grant types (`oauthlib.oauth2.rfc6749.grant_types.*`): `GrantTypeBase` plus `AuthorizationCodeGrant` (incl. PKCE support), `ImplicitGrant`, `ResourceOwnerPasswordCredentialsGrant`, `ClientCredentialsGrant`, `RefreshTokenGrant`. Common pattern: `create_authorization_response`, `create_token_response`, `validate_*_request`, `add_token`, hook registration (`register_response_type`, `register_code_modifier`, `register_token_modifier`), proxy validator attributes.
- Endpoints (`oauthlib.oauth2.rfc6749.endpoints.*`): `AuthorizationEndpoint`, `TokenEndpoint`, `ResourceEndpoint`, `RevocationEndpoint`, `IntrospectEndpoint`, `MetadataEndpoint`, `BaseEndpoint`/`catch_errors_and_unavailability`. Preconfigured servers (`endpoints/pre_configured.py`): `Server` (all grants incl. device code), `WebApplicationServer`, `MobileApplicationServer`, `LegacyApplicationServer`, `BackendApplicationServer` — wire grant types + `BearerToken` into endpoint classes.
- `oauthlib.oauth2.rfc6749.parameters`: `prepare_grant_uri`, `prepare_token_request`, `prepare_token_revocation_request`, `parse_authorization_code_response`, `parse_implicit_response`, `parse_token_response`, `validate_token_parameters`.
- `oauthlib.oauth2.rfc6749.utils`: scope/list helpers (`scope_to_list`, `list_to_scope`), `is_secure_transport`, `host_from_uri`, `params_from_uri`, etc.

#### OAuth 2.0 Device Authorization Grant / RFC 8628 (`oauthlib.oauth2.rfc8628`)

- `oauthlib.oauth2.rfc8628.clients.device.DeviceClient(Client)`: public client for device flow (`grant_type='urn:ietf:params:oauth:grant-type:device_code'`).
  - `prepare_request_uri(uri, scope=None, **kwargs)` (adds client_id/grant_type/scope; enforces HTTPS).
  - `prepare_request_body(device_code, body='', scope=None, include_client_id=False, **kwargs)`.
- `oauthlib.oauth2.rfc8628.grant_types.device_code.DeviceCodeGrant(GrantTypeBase)`: device-code grant.
  - Status constants: `DEVICE_CODE_AUTHORIZED`, `DEVICE_CODE_PENDING`, `DEVICE_CODE_SLOW_DOWN`, `DEVICE_CODE_EXPIRED`, `DEVICE_CODE_DENIED`; maps validator status to RFC8628 polling errors.
  - `validate_device_authorization_request(request)`, `validate_token_request(request)`, `validate_device_code(request)`, `create_authorization_response(...)`, `create_token_response(...)`.
- `oauthlib.oauth2.rfc8628.endpoints.device_authorization.DeviceAuthorizationEndpoint`: device authorization endpoint; `create_device_authorization_response`.
- `oauthlib.oauth2.rfc8628.endpoints.pre_configured.DeviceApplicationServer`: preconfigured device-authorization + token server (`__init__(request_validator, verification_uri, interval=5, verification_uri_complete=None, user_code_generator=None, **kwargs)`).
- `oauthlib.oauth2.rfc8628.request_validator.RequestValidator`: extends RFC6749 validator with device-flow hooks (`validate_device_code`, `save_device_authorization_code`/related methods as per module).
- `oauthlib.oauth2.rfc8628.errors`: `AuthorizationPendingError`, `SlowDownError`, `ExpiredTokenError`, `AccessDenied` (RFC 8628 Section 3.5 semantics).

#### OpenID Connect Core (`oauthlib.openid.connect.core`)

- Exports: `AuthorizationCodeGrant`, `ImplicitGrant`, `HybridGrant`, `RefreshTokenGrant`, OIDC `RequestValidator`, OIDC `Server`/preconfigured endpoint, `UserInfoEndpoint`, `JWTToken`, dispatchers, exceptions.
- `request_validator.RequestValidator` (extends OAuth2 validator): adds OIDC hooks (`get_jwt_bearer_token`, `get_id_token`, `validate_silent_authorization`, `validate_silent_login`, `validate_user_match`, `finalize_id_token`, `get_authorization_code_scopes`/nonce/userinfo claims behavior as implemented).
- Grant types: OIDC `AuthorizationCodeGrant`, `ImplicitGrant`, `HybridGrant`, `RefreshTokenGrant` (ID token issuance/validation layered on OAuth2 grants); `GrantTypeBase` adds OIDC claim/ID-token handling.
- `grant_types.dispatchers`: `Dispatcher`, `AuthorizationCodeGrantDispatcher`, `ImplicitTokenGrantDispatcher`, `AuthorizationTokenGrantDispatcher` (route OAuth2/OIDC requests based on `openid` scope/request shape).
- `tokens.JWTToken`: ID-token/JWT token generator/validator integration.
- `endpoints.userinfo.UserInfoEndpoint` + `endpoints.pre_configured.Server`: OIDC server wiring.
- `exceptions`: OIDC-specific errors (e.g. interaction/login/consent-related).

#### Integration note (important boundary)

`oauthlib` is a spec/logic framework only. It does not perform HTTP by itself and has no direct `requests`/`httpx` integration; integrations live in other packages (e.g. `requests-oauthlib`). In this codebase, `flet` uses it directly with `httpx` (`flet/auth/authorization_service.py`).

---

## 2) `tzdata` 2026.6

- **Version:** 2026.6 (`tzdata.__version__`), IANA data version `2026f` (`tzdata.IANA_VERSION`)
- **Install path:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/tzdata/`
- **Dist-info:** `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/tzdata-2026.6.dist-info/` (`METADATA`, `RECORD`, `WHEEL`, `INSTALLER`, `REQUESTED`, `top_level.txt`, `licenses/LICENSE`, `licenses/licenses/LICENSE_APACHE`)
- **Upstream:** https://github.com/python/tzdata (docs https://tzdata.python.org, PyPI https://pypi.org/project/tzdata)
- **License:** Apache-2.0 (`METADATA`: `License: Apache-2.0`; includes Apache license files)
- **Summary:** "Provider of IANA time zone data" — pip-installable fallback for systems lacking system tzdata (PEP 615).

### Files read / inventoried

All 22 Python files (enumerated):
- `tzdata/__init__.py`
- `tzdata/zoneinfo/__init__.py`
- `tzdata/zoneinfo/Africa/__init__.py`
- `tzdata/zoneinfo/America/__init__.py`
- `tzdata/zoneinfo/America/Argentina/__init__.py`
- `tzdata/zoneinfo/America/Indiana/__init__.py`
- `tzdata/zoneinfo/America/Kentucky/__init__.py`
- `tzdata/zoneinfo/America/North_Dakota/__init__.py`
- `tzdata/zoneinfo/Antarctica/__init__.py`
- `tzdata/zoneinfo/Arctic/__init__.py`
- `tzdata/zoneinfo/Asia/__init__.py`
- `tzdata/zoneinfo/Atlantic/__init__.py`
- `tzdata/zoneinfo/Australia/__init__.py`
- `tzdata/zoneinfo/Brazil/__init__.py`
- `tzdata/zoneinfo/Canada/__init__.py`
- `tzdata/zoneinfo/Chile/__init__.py`
- `tzdata/zoneinfo/Etc/__init__.py`
- `tzdata/zoneinfo/Europe/__init__.py`
- `tzdata/zoneinfo/Indian/__init__.py`
- `tzdata/zoneinfo/Mexico/__init__.py`
- `tzdata/zoneinfo/Pacific/__init__.py`
- `tzdata/zoneinfo/US/__init__.py`

Top-level data/resource files (non-.py) read/inspected:
- `tzdata/zones` (9102 bytes; 598 canonical zone keys, one per line) — used by `zoneinfo` to enumerate available timezones from the tzdata package.
- `tzdata/zoneinfo/iso3166.tab` (4841 bytes), `tzdata/zoneinfo/leapseconds` (3612 bytes), `tzdata/zoneinfo/tzdata.zi` (105015 bytes), `tzdata/zoneinfo/zone.tab` (18809 bytes), `tzdata/zoneinfo/zone1970.tab` (17592 bytes), `tzdata/zoneinfo/zonenow.tab` (8425 bytes).

Zoneinfo binary data files (IANA compiled TZif / resource payload): **605 data files** under `tzdata/zoneinfo/` (excluding `__init__.py`/`__pycache__`), of which 598 are canonical zone keys listed in `tzdata/zones` and 7 are metadata/tab/zi files listed above; 51 are root-zone aliases/names (e.g. `UTC`, `GMT`, `CET`, `EST5EDT`, `Factory`, ...). Region counts (data files excluding `__init__.py`): Africa 54, America 169, Antarctica 12, Arctic 1, Asia 99, Atlantic 12, Australia 23, Brazil 4, Canada 8, Chile 2, Etc 35, Europe 64, Indian 11, Mexico 3, Pacific 44, US 12, root 51 (total 604 by region walk including roots; 605 including metadata-tab files in root as counted by filesystem walk — see counts above).

### Public API / behavior

`tzdata` has a deliberately tiny Python API (it is primarily a data package):

- `tzdata.__version__` = `"2026.6"` (PEP 440-compatible).
- `tzdata.IANA_VERSION` = `"2026f"` (original IANA version).
- No public functions/classes beyond package metadata constants.
- Data layout (PEP 615 compatible): `tzdata.zoneinfo` is a package containing IANA zone files as package resources, organized by region subpackages (`Africa`, `America/...`, etc.) so they can be located via `importlib.resources`. `tzdata/zones` lists canonical zone names.

How stdlib `zoneinfo` consumes it (verified in this environment, Python 3.14 stdlib):
- `zoneinfo.ZoneInfo(key)` loads data from system `TZPATH` first (`/usr/share/zoneinfo`, etc. on this system); if not found there, it falls back to `tzdata.zoneinfo` package resources via `zoneinfo._common.load_tzdata(key)` (`importlib.resources.files('tzdata.zoneinfo.<region>').joinpath(<name>).open('rb')`).
- `zoneinfo.available_timezones()` unions system tzdata names with names from `tzdata/zones` (when `tzdata` is installed).
- `zoneinfo.reset_tzpath(...)` can force tzdata-only resolution.

Runtime verification (venv Python 3.14.10, this system):

```py
from zoneinfo import ZoneInfo, available_timezones, TZPATH, reset_tzpath
import datetime
ZoneInfo('Africa/Lagos').utcoffset(datetime.datetime(2026,1,1))  # datetime.timedelta(seconds=3600), key='Africa/Lagos'
# system tzdata present here: TZPATH includes /usr/share/zoneinfo and find_tzfile resolves there.
# when TZPATH reset to nonexistent paths, ZoneInfo('Africa/Lagos') still resolves and find_tzfile returns None -> fallback came from tzdata package; available_timezones() still contains 598 zones.
```

Observed: with normal TZPATH, `ZoneInfo('Africa/Lagos')` resolves (system path `/usr/share/zoneinfo/Africa/Lagos` exists). With `reset_tzpath(('/nonexistent',))`, `ZoneInfo('Africa/Lagos')` still resolves (`find_tzfile` returns `None`) and `available_timezones()` reports 598 zones — confirming the `tzdata` package is a working PEP 615 fallback.

Update model: versioned data package tracking IANA tzdb releases (`IANA_VERSION` mirrors IANA release like `2026f`; PyPI/PEP 440 version is `2026.6`). Updating the package updates zone rules; consumers get new rules by upgrading `tzdata` (no code change).

---

## 3) Current app usage (this project)

### Direct app usage

- `oauthlib`: **no runtime import/use in app code**. Only mention is a license-list entry:
  - `src/screens/license_view.py:58` — `"oauthlib"` included in the displayed/acknowledged dependency name list.
- `tzdata`: **no import/use in app code** (`src/` and `tests/` grep for `tzdata|zoneinfo|ZoneInfo` found no app imports; only `flet_notifications` venv code and this research context).
- `zoneinfo`: **no direct use in app code**.

### Indirect/runtime usage through dependencies

- `flet.auth.authorization_service.AuthorizationService` (`.venv/lib/python3.14/site-packages/flet/auth/authorization_service.py`):
  - imports `oauthlib.oauth2.WebApplicationClient` lazily inside `get_authorization_data()` (line ~93), `request_token()` (~120), and `__refresh_token()` (~208).
  - uses it to build authorization URI (`prepare_request_uri`), exchange code for token (`prepare_request_body` / `parse_request_body_response`), and refresh tokens (`prepare_refresh_body` / `parse_request_body_response`).
  - converts token dict to `flet.auth.oauth_token.OAuthToken`.
  - This is the real consumer of `oauthlib` in the installed dependency stack.
- `flet_notifications.scheduling` (`.venv/lib/python3.14/site-packages/flet_notifications/scheduling.py:2,22,27`): imports `zoneinfo.ZoneInfo`; if `when` is a `datetime` with `ZoneInfo` tzinfo, it passes the IANA key (`when.tzinfo.key`) into the schedule payload so calendar recurrence uses the named timezone.
- `flet_notifications.notifications` (`.venv/lib/python3.14/site-packages/flet_notifications/notifications.py:470-517`): documents/examples accept `datetime(..., tzinfo=ZoneInfo("Europe/Paris"))` for scheduled notifications.
- App's notification wrapper: `src/services/notification_service.py` uses `flet_notifications.Notifications` for immediate/progress/foreground-service notifications only (`show`, `start_foreground_service`, `stop_foreground_service`); it does **not** call `schedule()`/`periodically_show()` and does not pass timezone-aware datetimes.

### Tests

- `tests/test_notifications.py:31-89` fakes `flet_notifications.Notifications` (no tzdata/zoneinfo/oauthlib behavior exercised).

## 4) Gaps / opportunities (grounded; no contrived use)

### oauthlib

- **No valid direct app use right now.** This app has no OAuth login flow, no remote account integration, no token exchange, and no OAuth provider/server role. `flet` already owns the only oauthlib usage (`flet.auth`); calling oauthlib directly would duplicate/bypass Flet's auth abstraction without benefit.
- **Potential only if product scope changes:** if the app ever adds a real "sign in to cloud/storage service" feature via Flet's auth APIs, oauthlib remains an indirect dependency used by Flet — still not a reason for app code to import oauthlib directly. Direct use would only make sense for a custom non-Flet OAuth protocol flow, which is not present and would be speculative.
- **Risk/constraint notes:** `generate_signed_token`/`verify_signed_token` and signed JWT bearer flows require extras (`cryptography`, `pyjwt`) that are not installed; signals integrate only if `blinker` is installed. The base package works for the plain OAuth2 client flows Flet uses.

### tzdata / zoneinfo

- **No valid direct app use right now.** The app does not schedule calendar notifications; it posts immediate progress/foreground notifications. It also does not display or compute user-facing timezone-specific timestamps (history/logs are not timezone-localized features in the inspected code).
- **Real but indirect value:** tzdata is a correctness dependency for `flet_notifications` (and any stdlib `zoneinfo.ZoneInfo` named-timezone lookup) on platforms/environments lacking system IANA data (common on minimal Android/embedded images). Keeping it is justified by the flet-notifications dependency.
- **Possible genuine future uses (only if a feature needs it):** timezone-aware scheduled reminders ("notify when conversion finishes at local time" is not the same as a recurring calendar schedule), or displaying timestamps in a user-selected/local IANA timezone. These would use stdlib `zoneinfo.ZoneInfo` (which may fall back to `tzdata`) rather than importing `tzdata` directly. Current app behavior does not need this.

### Bottom line

Both packages are justified as installed sub-dependencies of declared dependencies (`flet` -> `oauthlib`, `flet-notifications` -> `tzdata`). Neither is a good candidate for new direct app imports in the current FFmpeg-app feature set; the right current "use" is to keep them healthy/transitive and avoid fake integration.
