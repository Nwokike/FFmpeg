# flet-ads API map (flet-ads 1.1.2)

## Header

- **Package**: `flet-ads` `1.1.2` (`Summary: Display Google Ads in Flet apps.`)
- **Install path (source of truth)**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_ads/`
- **Dist-info**: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_ads-1.1.2.dist-info/`
- **Upstream repo (METADATA Project-URL)**: `https://github.com/flet-dev/flet/tree/main/sdk/python/packages/flet-ads` (version 1.1.2; package is published from the Flet monorepo)
- **Homepage / docs**: `https://flet.dev` / `https://flet.dev/docs/controls/ads` (METADATA)
- **Issue tracker**: `https://github.com/flet-dev/flet/issues`
- **License**: Apache-2.0 (`License-Expression: Apache-2.0`; `flet_ads-1.1.2.dist-info/licenses/LICENSE`, Apache License 2.0, January 2004)
- **Requires**: Python `>=3.10`, `flet==1.1.2` (METADATA)
- **Platform support (METADATA / README in dist)**: supported on **iOS and Android only**; Windows/macOS/Linux/Web = not supported. Runtime enforcement also raises `FletUnsupportedPlatformException` on web/non-mobile (`base_ad.py:69-75`, `consent_manager.py:36-42`).
- **Flutter plugin backing**: `google_mobile_ads: ^9.0.0` (`.venv/lib/python3.14/site-packages/flutter/flet_ads/pubspec.yaml`, deps: `collection`, `material_ui`, `flet` SDK path). Flutter extension initializes `MobileAds.instance.initialize()` on mobile (`flutter/flet_ads/lib/src/extension.dart:12-17`).

### Files read (every source file in package + dist metadata)

Python source (`.venv/lib/python3.14/site-packages/flet_ads/`):
- `__init__.py` (30 lines)
- `base_ad.py` (76 lines)
- `banner_ad.py` (42 lines)
- `interstitial_ad.py` (38 lines)
- `native_ad.py` (34 lines)
- `consent_manager.py` (137 lines)
- `types.py` (266 lines)

Dist metadata (`.venv/lib/python3.14/site-packages/flet_ads-1.1.2.dist-info/`):
- `METADATA`
- `RECORD`
- `WHEEL`
- `INSTALLER`
- `REQUESTED`
- `top_level.txt`
- `licenses/LICENSE`

Bundled Flutter extension (also in package, listed in RECORD; read for runtime behavior cross-check):
- `flutter/flet_ads/pubspec.yaml`
- `flutter/flet_ads/lib/flet_ads.dart`
- `flutter/flet_ads/lib/src/extension.dart`
- `flutter/flet_ads/lib/src/banner.dart`
- `flutter/flet_ads/lib/src/interstitial.dart`
- `flutter/flet_ads/lib/src/native.dart`
- `flutter/flet_ads/lib/src/consent_manager.dart`
- `flutter/flet_ads/lib/utils/ads.dart`
- `flutter/flet_ads/lib/utils/consent.dart`
- `flutter/flet_ads/lib/utils/native.dart`

Inspection: venv Python introspection (`inspect.signature` / `dataclasses.fields` / enum members) for exported classes.

## Exhaustive API inventory

### Package exports (`__init__.py`)

`__all__` exports (lines 16-29): `AdRequest`, `BannerAd`, `BaseAd`, `ConsentDebugSettings`, `ConsentManager`, `ConsentRequestParameters`, `ConsentStatus`, `DebugGeography`, `InterstitialAd`, `PaidAdEvent`, `PrecisionType`, `PrivacyOptionsRequirementStatus`.

Not exported but present/importable: `native_ad.NativeAd` (`native_ad.py` defines `__all__ = ["NativeAd"]` but `__init__.py` does not re-export it). Native template types are exported from `types.__all__` but not re-exported by package `__init__`: `NativeAdTemplateStyle`, `NativeAdTemplateTextStyle`, `NativeAdTemplateType`, `NativeTemplateFontStyle` (`types.py:7-20`).

### `BaseAd` (`base_ad.py`, `@dataclass(kw_only=True)`, inherits `ft.BaseControl`)

Purpose: base class for ad controls; shared request/lifecycle event properties. Raises `FletUnsupportedPlatformException` on web/non-mobile (`before_update`, lines 69-75).

Constructor/dataclass fields (all keyword-only due to `kw_only=True`; plus inherited Flet control fields from `ft.BaseControl` / `ft.Control` such as `data`, `key`, `ref`):
- `unit_id: str` (line 21-24) — required. Ad unit ID.
- `request: AdRequest = field(default_factory=lambda: AdRequest())` (line 26-29) — targeting info used to fetch ad.
- `on_load: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 31-34) — called when ad loads successfully.
- `on_error: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 36-42) — called when ad request failed; event `data` contains error info.
- `on_open: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 44-51) — called when ad opens full-screen overlay; pause animations/time-sensitive interactions.
- `on_close: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 53-57) — called when full-screen view closed; restart what was paused in `on_open`.
- `on_impression: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 59-62) — called on impression.
- `on_click: Optional[ft.ControlEventHandler["BaseAd"]] = None` (line 64-67) — called when ad clicked.

Methods:
- `before_update(self)` (line 69-75): calls `super().before_update()`; if `self.page.web or not self.page.platform.is_mobile()` raises `ft.FletUnsupportedPlatformException(f"{self.__class__.__name__} is only supported on Mobile (Android and iOS)")`.

### `BannerAd` (`banner_ad.py`, `@ft.control("BannerAd")`, inherits `ft.LayoutControl, BaseAd`)

Purpose: displays a banner ad (control/widget). Platform restriction inherited from `BaseAd.before_update`.

Constructor/dataclass fields (inherits all `BaseAd` + `LayoutControl` fields): `unit_id` (required), `request` (default `AdRequest()`), `on_load/on_error/on_open/on_close/on_impression/on_click` (default `None`), plus Flet layout fields (`expand`, `expand_loose`, `col`, `opacity`, `tooltip`, `badge`, `visible`, `disabled`, `rtl`, `width`, `height`, `min_*`, `max_*`, `left/top/right/bottom`, `align`, `margin`, transforms/animation fields, `on_size_change`, `on_animation_end`, etc.). Banner-specific fields:
- `on_will_dismiss: Optional[ft.ControlEventHandler["BannerAd"]] = None` (line 28-34) — called before dismissing full screen view. Note: iOS only (docstring).
- `on_paid: Optional[ft.ControlEventHandler[PaidAdEvent["BannerAd"]]] = None` (line 36-41) — called when ad estimated to have earned money. "Available for allowlisted accounts only."

No methods beyond inherited.

Flutter behavior (`flutter/flet_ads/lib/src/banner.dart`): creates `BannerAd` with `adUnitId = control.getString("unit_id", testAdUnitId)!` (fallback test IDs: iOS `ca-app-pub-3940256099942544/4411468910`, Android `ca-app-pub-3940256099942544/1033173712` — note these are interstitial-style test IDs in code; Python docs example uses banner test IDs `9214589741` Android / `2435281174` iOS), `request = parseAdRequest(control.get("request"), const AdRequest())!`, fixed `size: AdSize.banner`. Loads on first build when not loaded (`bannerAd.load()`). Events wired: `onAdLoaded -> "load"` (sets loaded), `onAdFailedToLoad -> "error"` with `error.toString()` and disposes ad, `onAdOpened -> "open"`, `onAdClosed -> "close"`, `onAdClicked -> "click"`, `onAdWillDismissScreen -> "will_dismiss"`, `onPaidEvent -> "paid"` payload `{value: valueMicros, precision: precision.name, currency_code: currencyCode}`, `onAdImpression -> "impression"`. Renders `LayoutControl(control: widget.control, child: AdWidget(ad: bannerAd))`.

### `InterstitialAd` (`interstitial_ad.py`, `@ft.control("InterstitialAd")`, inherits `ft.Service, BaseAd`)

Purpose: full-screen interstitial ad service. Not a visual layout control (inherits `Service`). Each instance showable only once; reusing shown instance causes errors/unexpected behavior (docstring).

Constructor/dataclass fields (inherits `BaseAd`/`Service`/`Control` fields): `unit_id` (required), `request` default `AdRequest()`, lifecycle callbacks `on_load/on_error/on_open/on_close/on_impression/on_click` (default `None`). No interstitial-specific fields.

Methods:
- `async def show(self)` (line 30-37): "Present the loaded interstitial ad as a full-screen overlay. The ad must be loaded before this method is called." Implementation: `await self._invoke_method("show")`.

Flutter behavior (`flutter/flet_ads/lib/src/interstitial.dart`): registered as service by extension (`createService`). On `init()` logs, registers invoke-method listener, immediately calls `InterstitialAd.load(...)` with `adUnitId` from `unit_id` (fallback test IDs: iOS `ca-app-pub-3940256099942544/4411468910`, Android `ca-app-pub-3940256099942544/1033173712`), parsed request. `adLoadCallback.onAdLoaded`: attaches `fullScreenContentCallback` (`onAdShowedFullScreenContent -> "open"`, `onAdImpression -> "impression"`, `onAdFailedToShowFullScreenContent -> "error"` + dispose, `onAdDismissedFullScreenContent -> "close"` + dispose, `onAdClicked -> "click"`), stores `_interstitialAd = ad`, triggers `"load"`. `onAdFailedToLoad`: triggers `"error"` with error string and disposes prior reference. `_invokeMethod("show")` calls `_interstitialAd?.show()` and returns null; unknown method throws. `dispose()` disposes `_interstitialAd` and removes listener via super.

Important runtime semantics from Flutter: ad is loaded at service init (not by an explicit Python `load()` method); `show()` only presents the already-loaded ad; close/fail-to-show disposes the ad; service dispose disposes the ad.

### `NativeAd` (`native_ad.py`, `@ft.control("NativeAd")`, inherits `BannerAd`)

Purpose: renders a native ad. **Not exported by `flet_ads.__init__`** but present/importable as `flet_ads.native_ad.NativeAd`. Also **not wired in Flutter extension** (`extension.dart` has commented TODO: "Finalize NativeAdControl -> https://developers.google.com/admob/flutter/native/platforms"; `createWidget` returns null for `"NativeAd"`). Flutter implementation exists (`src/native.dart`) but is unreachable through current extension registration.

Constructor/dataclass fields (inherits BannerAd/BaseAd/LayoutControl): all banner/base fields plus:
- `factory_id: str = None` (line 14-20) — identifier for factory that creates Platform view. Raises `ValueError` when neither `factory_id` nor `template_style` is set.
- `template_style: NativeAdTemplateStyle = None` (line 22-28) — style for native ad template. Raises `ValueError` when neither `factory_id` nor `template_style` is set.

Methods:
- `init(self)` (line 30-33): calls `super().init()`; validates that at least one of `factory_id` or `template_style` is set, else `raise ValueError("factory_id or template_style must be set")`.

Flutter behavior (`src/native.dart`, if wired): requires `factory_id` or `template_style` else returns `ErrorControl`. Uses test IDs iOS `ca-app-pub-3940256099942544/3986624511`, Android `ca-app-pub-3940256099942544/2247696110`. Maps events `load/error/click/impression/close/open/will_dismiss/paid` (paid payload uses `precision` raw value, unlike banner which uses `precision.name`).

### `ConsentManager` (`consent_manager.py`, `@ft.control("ConsentManager")`, inherits `ft.Service`)

Purpose: gathers/manages user consent via Google UMP. Mobile-only; raises `FletUnsupportedPlatformException` on web/non-mobile in `before_update`.

Constructor: no custom dataclass fields (inherits `ft.Service`/`ft.Control` fields like `data/key/ref`).

Methods (all async, invoke native method by name):
- `before_update(self)` (line 36-42): platform guard same as `BaseAd`.
- `async request_consent_info_update(self, params: Optional[ConsentRequestParameters] = None)` (line 44-58): requests consent info update. Should be called/awaited at every app launch before loading/showing consent form or reading consent status. Args: `params` (`ConsentRequestParameters | None`, default params when `None`). Invokes `"request_consent_info_update"` with `{"params": params}`.
- `async is_consent_form_available(self) -> bool` (line 60-71): checks if consent form available; note says `request_consent_info_update` should be awaited before calling. Returns bool.
- `async get_consent_status(self) -> ConsentStatus` (line 73-83): returns cached consent status as `ConsentStatus(await self._invoke_method("get_consent_status"))`.
- `async can_request_ads(self) -> bool` (line 85-92): returns `bool(await self._invoke_method("can_request_ads"))`.
- `async get_privacy_options_requirement_status(self) -> PrivacyOptionsRequirementStatus` (line 94-106): returns wrapped enum.
- `async load_and_show_consent_form_if_required(self)` (line 108-116): loads and shows consent form only if consent required; completes without showing if not required. Simplest gather flow after `request_consent_info_update`.
- `async show_privacy_options_form(self)` (line 118-126): presents privacy options form for changing/withdrawing consent; only present when requirement status is `REQUIRED`.
- `async reset(self)` (line 128-136): resets consent state. Warning: testing only, not production.

Flutter behavior (`src/consent_manager.dart`): `request_consent_info_update` parses `args["params"]` via `parseConsentRequestParameters`, calls `ConsentInformation.instance.requestConsentInfoUpdate(...)` and completes/fails a `Completer` (error becomes `Exception("Consent info update failed (${error.errorCode}): ${error.message}")`). `is_consent_form_available` -> `ConsentInformation.instance.isConsentFormAvailable()`. `get_consent_status` returns enum `.name`. `can_request_ads` returns bool. `get_privacy_options_requirement_status` returns enum `.name`. `load_and_show_consent_form_if_required` uses `ConsentForm.loadAndShowConsentFormIfRequired` completing/failing completer. `show_privacy_options_form` uses `ConsentForm.showPrivacyOptionsForm`. `reset` uses `ConsentInformation.instance.reset()`. Unknown method throws.

Call-order requirements (from docstrings + docs): call `request_consent_info_update` at every app launch before reading consent status / loading/showing forms; then `load_and_show_consent_form_if_required`; then gate ad loading on `can_request_ads()`. Privacy options form should be shown only when `get_privacy_options_requirement_status()` returns `REQUIRED`. `is_consent_form_available()` should be awaited after consent info update.

### Types (`types.py`)

#### `PrecisionType(Enum)` (line 23-37)
- `UNKNOWN = "unknown"` — unknown precision.
- `ESTIMATED = "estimated"` — estimated from aggregated data.
- `PUBLISHER_PROVIDED = "publisherProvided"` — publisher-provided (e.g. manual CPMs in mediation group).
- `PRECISE = "precise"` — precise value paid for this ad.

#### `PaidAdEvent(ft.Event[ft.EventControlType])` (dataclass, line 39-58)
Event data for paid ad events.
- `value: float` — monetary value of ad.
- `precision: PrecisionType` — precision of ad value.
- `currency_code: str` — currency code.
Also inherits `ft.Event` fields: `name: str`, `control: EventControlType`, `data: Any | None = None` (observed by introspection).

#### `AdRequest` (`@ft.value`, line 61-105)
Targeting info mirroring native AdRequest.
- `keywords: Optional[list[str]] = None` — words/phrases describing current user activity.
- `content_url: Optional[str] = None` — URL string for webpage whose content matches app primary content; used for targeting/brand safety.
- `neighboring_content_urls: Optional[list[str]] = None` — URLs representing web content near an ad.
- `non_personalized_ads: Optional[bool] = None` — non-personalized ads not based on past behavior (Google support link in doc).
- `http_timeout: Optional[int] = None` — custom HTTPS call timeout in milliseconds. **Android only (ignored on iOS).**
- `extras: Optional[dict[str, str]] = None` — extras to pass to AdMob adapter.

Flutter mapping (`utils/ads.dart`): passes `keywords`, `contentUrl`, `nonPersonalizedAds`, `neighboringContentUrls`, `httpTimeoutMillis`, `extras` to native `AdRequest`.

#### `NativeAdTemplateType(Enum)` (line 108-110)
- `SMALL = "small"`
- `MEDIUM = "medium"`

#### `NativeTemplateFontStyle(Enum)` (line 113-117)
- `NORMAL = "normal"`
- `BOLD = "bold"`
- `ITALIC = "italic"`
- `MONOSPACE = "monospace"`

#### `NativeAdTemplateTextStyle` (`@ft.value`, line 120-126)
- `size: Optional[ft.Number] = None`
- `text_color: Optional[ft.ColorValue] = None`
- `bgcolor: Optional[ft.ColorValue] = None`
- `style: Optional[NativeTemplateFontStyle] = None`

Flutter mapping (`utils/native.dart`): maps `size`, `textColor <- color`, `backgroundColor <- bgcolor`, `style` via `parseNativeTemplateFontStyle`.

#### `NativeAdTemplateStyle` (`@ft.value`, line 129-137)
- `template_type: NativeAdTemplateType = NativeAdTemplateType.MEDIUM`
- `main_bgcolor: Optional[ft.ColorValue] = None`
- `corner_radius: Optional[ft.Number] = None`
- `call_to_action_text_style: Optional[NativeAdTemplateTextStyle] = None`
- `primary_text_style: Optional[NativeAdTemplateTextStyle] = None`
- `secondary_text_style: Optional[NativeAdTemplateTextStyle] = None`
- `tertiary_text_style: Optional[NativeAdTemplateTextStyle] = None`

Flutter mapping (`utils/native.dart`): maps to `NativeTemplateStyle` (`templateType`, `mainBackgroundColor`, `cornerRadius`, CTA/primary/secondary/tertiary text styles). Note: implementation passes args in inconsistent order for CTA (`parseNativeTemplateTextStyle(theme, value["call_to_action_text_style"])`) vs others (`parseNativeTemplateTextStyle(value["..."], theme)`) — potential Flutter-side bug/fragility in bundled code.

#### `ConsentStatus(Enum)` (line 140-168)
- `NOT_REQUIRED = "notRequired"` — consent not required (e.g. outside regulated region).
- `OBTAINED = "obtained"` — consent decision collected (user completed form; may have consented/declined/custom choices; does **not** imply granted).
- `REQUIRED = "required"` — consent required but not yet collected.
- `UNKNOWN = "unknown"` — unknown.

Important semantics (docstring): status describes collection, not grant/deny; actual choices in IAB TCF consent string read by ads SDK automatically. Use `ConsentManager.can_request_ads()` to decide whether to request ads.

#### `PrivacyOptionsRequirementStatus(Enum)` (line 171-193)
- `NOT_REQUIRED = "notRequired"` — privacy options entry point not required.
- `REQUIRED = "required"` — privacy options entry point must be shown.
- `UNKNOWN = "unknown"` — unknown (e.g. before `request_consent_info_update` completes).

#### `DebugGeography(Enum)` (line 196-216)
- `DISABLED = "disabled"` — debug geography disabled.
- `EEA = "eea"` — geography appears as in EEA for debug devices.
- `REGULATED_US_STATE = "regulatedUsState"` — geography appears as in regulated US state for debug devices.
- `OTHER = "other"` — geography appears as in region with no regulation in force.

Note: only takes effect on devices registered as test devices via `ConsentDebugSettings.test_identifiers`.

#### `ConsentDebugSettings` (`@ft.value`, line 219-242)
- `debug_geography: Optional[DebugGeography] = None` — geography to simulate when gathering consent on test devices.
- `test_identifiers: Optional[list[str]] = None` — device identifiers for which debug features are enabled. Emulators/simulators auto-registered as test devices; physical device hashed ID printed to native device log (Xcode console/Console.app on iOS, `adb logcat` on Android) on first consent request.

Flutter mapping (`utils/consent.dart`): parses `debug_geography` by enum name `debugGeography<value>` and `test_identifiers` list.

#### `ConsentRequestParameters` (`@ft.value`, line 245-265)
- `tag_for_under_age_of_consent: Optional[bool] = None` — whether user tagged as under age of consent. `False` means not under age. Warning: when `True`, consent form is not shown because under-age users cannot be asked to provide consent.
- `consent_debug_settings: Optional[ConsentDebugSettings] = None` — debug settings to hardcode in test requests.

Flutter mapping (`utils/consent.dart`): `ConsentRequestParameters(tagForUnderAgeOfConsent: ..., consentDebugSettings: parseConsentDebugSettings(...))`.

## Current app usage (this repo)

### Dependency / build wiring
- Declared in `/home/Nwokike/.zcode/workspace/default/FFmpeg/pyproject.toml:26` as `flet-ads==1.1.2`.

### Runtime usage

1. **`/home/Nwokike/.zcode/workspace/default/FFmpeg/src/services/ad_service.py`** (main integration)
   - `:24-32` imports `flet as ft`; tries `import flet_ads as fta` and sets `_HAS_ADS` fallback.
   - `:34-64` `AdService` owns `page`, `interstitial`, `_consent_manager`, fail-closed `_can_request_ads=False`, banner cache `_banners`, failed-slot set, cooldown timestamp; picks test/prod unit IDs from constants (`:54-63`).
   - `:65-77` mobile gating via `page.web` / `page.platform.is_mobile()`; service removal by identity.
   - `:85-125` `gather_consent()`: fail-closed off-mobile/no-ads (`:87-91`); creates `fta.ConsentManager()` (`:95`), appends to `page.services` and `page.update()` (`:96-100`); calls `request_consent_info_update()` (`:102`), `load_and_show_consent_form_if_required()` (`:103`), then `can_request_ads()` (`:104`); logs/publishes consent; on exception fails closed and special-cases misconfiguration code 3 / "no form" (`:106-124`).
   - `:126-139` `show_privacy_options()`: checks `get_privacy_options_requirement_status()` and compares to `fta.PrivacyOptionsRequirementStatus.REQUIRED` (`:131-133`), shows form (`:133`), refreshes `can_request_ads()` and publishes (`:134-137`).
   - `:141-191` `get_banner_control(slot)`: fail-closed gating (`:149-150`), per-slot cache (`:152-156`), builds `fta.AdRequest(non_personalized_ads=False, keywords=["video","editor","converter"])` (`:162-165`), creates `fta.BannerAd(...)` with `unit_id/width=320/height=50/request` and callbacks `on_load/on_error/on_open/on_impression/on_click/on_paid/on_will_dismiss` (`:166-180`), wraps in 50px container, caches; on exception marks slot failed.
   - `:193-244` `preload_interstitial()`: gating/offline/one-in-flight guards (`:195-201`); defines callbacks setting ready flag/removing service on error (`:203-221`); creates `fta.InterstitialAd` with unit/request and `on_load/on_error/on_open/on_impression/on_click` (`:224-235`), registers in `page.services`, calls `page.update()` (`:237-240`).
   - `:246-307` `show_interstitial(on_close)`: gating/cooldown/loading guards; rebinds `ad.on_close` to remove service, notify, and preload next (`:289-297`), `page.update()` then `await ad.show()` (`:297-300`); on failure removes service and falls back to notify+preload.

2. **`/home/Nwokike/.zcode/workspace/default/FFmpeg/src/components/banner_ad.py`**
   - `:11-51` `BannerAdView(slot)` renders a slot-specific banner via `services.ads.get_banner_control(slot)`, subscribes to app state, collapses to invisible zero-size container when not ready / missing / failed / consent revoked (`ads_ready` gate and zero-height wrapper contract).

3. **UI placements (banner slots)**
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/screens/home_screen.py:13` import, `:283` `BannerAdView(slot="home-recent")`.
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/screens/join_screen.py:17` import, `:406` `BannerAdView(slot="join-action")` above primary action.
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/screens/settings_screen.py:11` import, `:605` `BannerAdView(slot="settings-storage")`.

4. **Interstitial trigger point**
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/src/main.py:511-536` shows interstitial on natural break when leaving result screen (`ads.show_interstitial(on_close=_finish_result_exit)`), with comment about show() returning before dismiss and callback covering skip/no-ad cases.

5. **Tests**
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests/test_ad_service.py` monkeypatches `fta.ConsentManager`/`fta.InterstitialAd`/`fta.BannerAd` to verify: consent service attached before native call (`:25-45`), interstitial close handler synced before show (`:48-71`), misconfiguration code-3 logging/fail-closed (`:73-102`), privacy revoke publishes `ads_ready=False` (`:105-132`), off-mobile consent publishes closed gate (`:135-145`), banner carries request+callbacks including `on_paid`/`on_will_dismiss` (`:148-168`), interstitial carries request+callbacks and ready flag on load (`:171-194`).
   - `/home/Nwokike/.zcode/workspace/default/FFmpeg/tests/test_flet_type_contract.py:296` includes `"fta": "flet_ads"` in module contract mapping.

### APIs used vs unused

**Used (directly):** `fta.ConsentManager` (constructed, registered as service), `ConsentManager.request_consent_info_update()`, `ConsentManager.load_and_show_consent_form_if_required()`, `ConsentManager.can_request_ads()`, `ConsentManager.get_privacy_options_requirement_status()`, `ConsentManager.show_privacy_options_form()`, `fta.PrivacyOptionsRequirementStatus.REQUIRED` (comparison), `fta.AdRequest(non_personalized_ads, keywords)`, `fta.BannerAd(unit_id,width,height,request,on_load,on_error,on_open,on_impression,on_click,on_paid,on_will_dismiss)`, `fta.InterstitialAd(unit_id,request,on_load,on_error,on_open,on_impression,on_click)`, `InterstitialAd.show()`, event-handler wiring for `on_close` mutation before show.

**Unused / not exercised by app:** `BaseAd` direct construction (abstract/base only), `BannerAd.on_*`/`InterstitialAd.on_*` handler payload typing beyond logging (`getattr(e,"data",e)` only), `PaidAdEvent` object fields (`value/precision/currency_code`) not parsed, `PrecisionType` not used, `ConsentStatus` enum not read/branched (app only uses `can_request_ads()` bool), `ConsentRequestParameters` never passed (no debug settings, no under-age tag), `ConsentDebugSettings` never used, `DebugGeography` never used, `ConsentManager.is_consent_form_available()` never used, `ConsentManager.get_consent_status()` never used, `ConsentManager.reset()` never used (would be test-only per docs), `AdRequest.content_url` / `neighboring_content_urls` / `http_timeout` / `extras` never set, `InterstitialAd.on_close/on_paid/on_will_dismiss` not set at construction (only `on_close` assigned later before show), banner/interstitial `on_error` data not surfaced to UI/telemetry beyond logs, no native-ad support at all (`NativeAd`, `NativeAdTemplate*`, `NativeTemplateFontStyle` unused; NativeAd not exported / Flutter widget commented out), no explicit ad disposal API exposed in Python (lifecycle relies on service removal / Flutter callbacks).

## Gaps / opportunities (how to use full flet-ads surface correctly)

1. **Consent flow completeness (UMP):** The core flow is implemented (`request_consent_info_update` -> `load_and_show_consent_form_if_required` -> `can_request_ads`) and fail-closed, which matches docs. Gaps: `get_consent_status()` is never surfaced for diagnostics/settings UI; `is_consent_form_available()` is unused (could guard/diagnose form availability); `reset()` is test-only but could be wired behind a debug-only developer action (never production default). `ConsentRequestParameters` is never passed — debug builds could pass `ConsentDebugSettings(debug_geography=..., test_identifiers=[...])` to validate EEA/US-regulated/other flows on real devices (hashed ID comes from native logs on first request). `tag_for_under_age_of_consent` is never considered; if the product has an age gate, under-age users should be tagged (`True` suppresses consent form per API contract).

2. **Privacy options UX:** App correctly shows privacy form only when `PrivacyOptionsRequirementStatus.REQUIRED` and republishes consent. Opportunity: expose a settings entry point only when required (current method is callable but UI trigger is not mapped here); also handle `UNKNOWN` explicitly as "not yet determined" (after info update) and distinguish `NOT_REQUIRED`.

3. **AdRequest targeting / policy controls:** Both banner and interstitial hardcode `AdRequest(non_personalized_ads=False, keywords=["video","editor","converter"])` (`ad_service.py:162-165,226-229`). Unused surface: `content_url`/`neighboring_content_urls` could be set when showing ads beside content-specific screens (brand safety/contextual targeting), `extras` for adapter-specific parameters, `http_timeout` (Android-only) for constrained networks. `non_personalized_ads` is forced `False` with a comment acknowledging reduced-consent tier — but there is no actual branch tied to consent outcome/TCF state; if policy requires NPA in some consent states, this must be derived from consent/ad-serving eligibility rather than hardcoded.

4. **Paid-event monetization telemetry:** `BannerAd.on_paid` is wired but only logs `getattr(e,"data",e)`; `InterstitialAd` does not set `on_paid` at all even though it inherits `BaseAd` events and Flutter interstitial currently has no paid event wiring (banner/native do). The typed `PaidAdEvent` (`value: float`, `precision: PrecisionType`, `currency_code: str`) is never parsed; app could record eCPM/revenue signals with precision/currency when available (allowlisted accounts only).

5. **Error handling / observability:** `on_error` handlers log opaque `e.data` strings. Could classify load/show errors (network, no fill, misconfiguration) and expose retry/backoff; for interstitials, current preload-on-error removal is good, but no retry budget/jitter exists. Consent misconfiguration code 3 is specially handled (good), but other UMP errors are generic warnings.

6. **Interstitial lifecycle semantics:** Correctly respects "load once, show once, create new instance" by nulling after show/close/error and re-preloading. But `show()` is called without checking a "loaded" signal except local `_interstitial_ready`; this is reasonable given local callback. No handling for `on_close` on natural ad dismissal except by callback replacement before show (good), but no `on_will_dismiss`/`on_paid` equivalent (not supported by interstitial Python API / Flutter interstitial implementation). Also service is appended to `page.services` and removed by identity — good given dataclass equality risk.

7. **Banner lifecycle / sizing:** Banner uses fixed `width=320,height=50` and assumes standard banner; no adaptive/banner-size selection API exists in Python wrapper (Flutter hardcodes `AdSize.banner`), so no app-side size optimization possible without extension change. Failed slots are permanently marked failed (`_failed_banner_slots`) with no retry window.

8. **Native ads are effectively unavailable in this package version:** `NativeAd` class exists in Python and Flutter source exists, but `__init__` does not export it and Flutter `Extension.createWidget` leaves `"NativeAd"` commented out (TODO). Therefore app cannot use native ads through packaged extension as-is; using it would require extension work (and would be a Flet Flutter extension change / package fork/upstream fix, justified only if it materially improves wrapped upstream capability).

9. **Platform/support honesty:** App already gates by mobile/non-web and keeps fail-closed. This matches package constraints (Android/iOS only). No desktop/web ad path is possible with this dependency.

10. **Testing gaps:** Tests cover main consent/interstitial/banner wiring and revoke path, but do not cover `is_consent_form_available`, `get_consent_status`, `reset`, debug params (`ConsentRequestParameters`/`ConsentDebugSettings`/`DebugGeography`), `AdRequest` optional fields (`content_url`, `neighboring_content_urls`, `http_timeout`, `extras`), or parsing `PaidAdEvent` fields / `PrecisionType`. Also no test for NativeAd since it is not exported/wired.

## Source evidence notes

- Python API source of truth: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flet_ads/*.py`.
- Runtime Flutter behavior cross-check: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/flutter/flet_ads/lib/src/*.dart` and `utils/*.dart`.
- Online cross-check (Flet docs pages fetched): `https://flet.dev/docs/controls/ads/bannerad/`, `https://flet.dev/docs/controls/ads/interstitialad/`, `https://flet.dev/docs/controls/ads/consentmanager/` (consistent with installed 1.1.2 source). NativeAd docs page fetch failed via tool, but source was inspected directly.

## Runtime/event mapping details (Flutter cross-check)

- **Extension registration** (`flutter/flet_ads/lib/src/extension.dart`): `ensureInitialized()` initializes `MobileAds.instance.initialize()` only on mobile. `createService` supports `InterstitialAd` -> `InterstitialAdService`, `ConsentManager` -> `ConsentManagerService`. `createWidget` supports `BannerAd` -> `BannerAdControl`; `NativeAd` is commented TODO (`https://developers.google.com/admob/flutter/native/platforms`) so native ads are not renderable by this packaged extension.
- **Control type names** come from Python decorators: `@ft.control("BannerAd")` (`banner_ad.py:8`), `@ft.control("InterstitialAd")` (`interstitial_ad.py:5`), `@ft.control("NativeAd")` (`native_ad.py:8`), `@ft.control("ConsentManager")` (`consent_manager.py:13`).
- **Banner events** (`src/banner.dart`): `load`, `error` (`error.toString()`), `open`, `close`, `click`, `will_dismiss`, `paid` (`{value:valueMicros, precision:precision.name, currency_code:currencyCode}`), `impression`. Uses fixed `AdSize.banner`; loads once when not loaded.
- **Interstitial events/lifecycle** (`src/interstitial.dart`): loads on service `init()`; emits `load` on load, `error` on load/show failure; on show wires full-screen callbacks emitting `open`, `impression`, `error`+dispose, `close`+dispose, `click`. `show` invoke calls `_interstitialAd?.show()`. Dispose disposes ad.
- **Consent methods** (`src/consent_manager.dart`): maps Python invoke names directly to UMP APIs; returns consent/privacy status enum `.name` strings; errors surfaced as `Exception(...)` with UMP error code/message.
- **AdRequest parsing** (`utils/ads.dart`): supports `keywords`, `content_url`, `non_personalized_ads`, `neighboring_content_urls`, `http_timeout` -> `httpTimeoutMillis`, `extras`.
- **Consent parsing** (`utils/consent.dart`): parses debug geography and test identifiers, under-age tag.
- **Native template parsing** (`utils/native.dart`): exists for template type/font/text/style; native widget exists but is not registered by extension.
- **Packaging note**: Flutter sources are bundled under `site-packages/flutter/flet_ads/` (outside the `flet_ads` Python module directory) but are listed in `flet_ads-1.1.2.dist-info/RECORD`.
