# Services + Platform audit (FFmpeg AV)

## Scope (line-by-line read)
Files read completely in this audit scope:

| File | Lines |
|---|---:|
| `src/services/ad_service.py` | 307 |
| `src/services/media_io.py` | 364 |
| `src/services/notification_service.py` | 256 |
| `src/services/storage_service.py` | 147 |
| `src/services/update_service.py` | 123 |
| `src/core/permissions.py` | 64 |
| `src/core/net.py` | 24 |
| `pyproject.toml` | 163 |
| `.github/workflows/build-all.yml` | 565 |
| `docs/release-runbook.md` | 102 |
| **Total (scope files)** | **2115** |

Also read (integration / contract): `src/core/constants.py` (ad IDs, `OP_LABELS`, storage env names, build/version), `src/core/storage_paths.py` (cache/temp/prune/Symlink-safe delete), `src/core/state.py` (`ads_ready`), `src/components/banner_ad.py`, `src/components/update_dialog.py`, `src/main.py` (ad/notification/storage/update wiring), and tests: `tests/test_ad_service.py`, `tests/test_update_service.py`, `tests/test_notifications.py`, `tests/test_media_io.py`, `tests/test_storage.py`, `tests/test_storage_prune.py`, `tests/test_update_dialog.py`, `tests/test_flet_config_contract.py`, `tests/test_kind_gates.py`, `tests/test_honesty.py`.

No source files were modified.

## 1) Per-file findings

### `src/services/ad_service.py` (307)

**Critical/Bug**
- *No direct crash/data-loss bug found in the service itself.* The fail-closed consent gate is present (`_can_request_ads=False` default, line 49; off-mobile returns closed, 88-92; exception path forces closed, 110-125). Tests pin consent-before-preload ordering and fail-closed misconfiguration (`tests/test_ad_service.py:35-107`).

**High**
- `AD-1` Interstitial is one-shot but no load/error timeout or stale-retry state. On `on_error` it clears state (201-206) and on show-failure it removes service (303-306), but if the native SDK never calls `on_load`/`on_error` (network stall / SDK hang), `self.interstitial` remains non-None and `_interstitial_ready` stays False forever; subsequent `preload_interstitial()` returns early (`if self.interstitial is not None: return`, 199-200) and `show_interstitial()` keeps skipping as "still loading" (277-283) until process restart. No timeout/age is tracked.
- `AD-2` `get_banner_control()` caches a banner per slot forever in `_banners` and never refreshes/recreates after load error or consent change (`src/services/ad_service.py:141-191`). `_failed_banner_slots` also permanently blackholes a slot for process lifetime (157-158, 189-191). Consent revoke hides rendering via `state.ads_ready`/UI branch, but the cached `BannerAd` control objects remain registered/allocated; there is no explicit dispose/destroy API call.
- `AD-3` Banner `on_error` only logs (`171-174`) and does not mark the slot failed/remove the cached control. A failed banner remains the cached wrapper (possibly empty/broken native view) and will be returned on later renders; only construction exceptions set `_failed_banner_slots`.

**Medium**
- `AD-4` "Personalized ads" are hardcoded on both banner and interstitial (`non_personalized_ads=False`, 165-168, 223-226) with a comment "reaching construction means UMP consent granted". This matches the current fail-closed gate, but it bakes in the assumption that `can_request_ads()==True` == personalized-consent-granted. It does not model "consent required but NPA-only / limited ads" cases; if product/legal policy changes, this is a code change hotspot.
- `AD-5` Ad unit IDs are hardcoded in code constants (`core/constants.py:55-69`) and test/prod selection is a code boolean (`USE_TEST_IDS = False`, line 42) rather than build/env config. CI guards against test IDs (`.github/workflows/build-all.yml:145-179`) and `pyproject.toml` pins prod App ID (67-71), which mitigates release risk, but runtime cannot switch without code change.
- `AD-6` `gather_consent()` reuses `_consent_manager` once created and only appends it if not present (95-101). It does not handle the case where the manager is in `page.services` but not initialized/functional after a previous platform failure; retry semantics are "keep same object".
- `AD-7` `show_privacy_options()` returns silently when no consent manager exists (128-129). After an off-mobile/failed gather (or before gather), the settings action becomes a no-op at service layer; UI catches exceptions but not this silent return (see settings wiring). The user gets no explicit "not available/no form" feedback from this path.
- `AD-8` Cooldown is process-memory only (`_last_interstitial_time`, 52, 270-275). It resets on app restart/cold start, so restart can show an interstitial sooner than 90s across sessions.

**Low/Nit**
- `AD-9` `INTERSTITIAL_COOLDOWN_SEC = 90.0` and banner size `320x50` / keywords are hardcoded (45, 162-168, 223-226). Acceptable defaults, but not configurable.
- `AD-10` `get_banner_control()` type hint returns `ft.Control` but actually returns `ft.Container` in all paths (155, 158, 178-191). Minor.
- `AD-11` Logging is good (load/error/open/impression/click/paid/close paths). `on_will_dismiss` exists for banner but no equivalent interstitial close logging except callback path.

**Integration evidence**
- `main.py` sequences consent before preload (`_ads_boot`, 1052-1058) — correct UMP ordering.
- `main.py` uses interstitial as result->dashboard natural break and as high-value action gate (`HIGH_VALUE_JOB_OPS` includes convert/compress/cut/concat/record, 780-815) with fail-open-to-action behavior (`_notify()`/`_enqueue()` on skip/fail).
- `components/banner_ad.py` subscribes to `AppState` and collapses on `ads_ready` false/zero-height banner (18-45), matching service's consent-publish contract.

### `src/services/media_io.py` (364)

**Critical/Bug**
- *No direct data-corruption bug found.* Copy path is temp+fsync+atomic replace (`_copy_with_progress`, 73-109). User-cancel does not fall through to Downloads (305-308). Tests cover cancel, progress, mobile-URI retry, share dismissed (`tests/test_media_io.py`).

**High**
- `IO-1` `picker_files()` returns `list(getattr(result, "files", None) or [])` for non-list results (45-50). If Flet ever returns a tuple of file objects (not event-shaped), this is fine; but if it returns a single object unexpectedly, behavior becomes opaque. Defensive but slightly loose.
- `IO-2` `save_media_file()` reads the whole file into RAM for the dialog path when `size <= MAX_SAF_BYTES` (`data = await asyncio.to_thread(src.read_bytes)`, 290-298). 100 MB threshold is explicit and avoids huge OOMs, but 100 MB full read is still a meaningful memory spike on low-end devices; also duplicates memory before SAF write.
- `IO-3` Large-file fallback (`dialog_failed` or >100MB) copies to `~/Downloads` (318-355). On mobile there may be no meaningful `~/Downloads`; code logs and returns None (331-337) — safe/no silent write, but the user gets no in-app actionable message from service (caller must interpret None). Also "dialog_failed" includes *any* exception from `save_file()` path, so a transient picker API error becomes a desktop-style local copy attempt.
- `IO-4` `_local_or_cached()` writes picker bytes to cache via `cache_bytes()` (119-133). For `pick_media_files()` retry-with-data path, all retried files may be buffered by picker and then written to cache; this can duplicate large media in cache. This is bounded by "only missing_data triggers retry" (215-231) but still a storage/RAM pressure path.

**Medium**
- `IO-5` No explicit permission pre-check for save/share; relies on picker/share plugins/SAF. This is mostly correct (SAF/media picker needs no broad storage permission per project rule), but means failures are surfaced as generic exceptions/logs.
- `IO-6` Share treats "status missing" as success (`status is not None and status != SUCCESS => False` else True, 380-387). Conservative for unknown-result APIs, but can produce false-positive "shared" on platforms that return no status object.
- `IO-7` `share_files()` always passes a single file and text `"Processed with FFmpeg: {name}"` (375-378). No MIME type, no multi-file share, no subject/title. Adequate but minimal.
- `IO-8` `save_media_file()` zips directories via `shutil.make_archive` into the source dir's parent context (`str(src)` base becomes `.../dir.zip` next to dir, 277-283). That creates an archive beside the temp export dir; cleanup relies on temp pruning policy, not explicit lifecycle. For repeated saves it can leave old zip siblings until prune.

**Low/Nit**
- `IO-9` `MAX_SAF_BYTES = 100 * 1024 * 1024` / chunk `1 MiB` are hardcoded (19-21). Reasonable.
- `IO-10` `MediaIOService.__init__` keeps strong refs to `FilePicker`/`Share` and relies on Service self-registration; comment is clear (146-158). No manual `page.services.append` — matches Flet 1.x service pattern.
- `IO-11` `pick_media_files()` position-based retry merge is good (`len(retried) == len(files)` then replace, 227-231) and avoids same-name collision bug (commented).

### `src/services/notification_service.py` (256)

**Critical/Bug**
- `NT-1` **Foreground service type/permission mismatch risk (Android 14+/Play policy):** code starts FGS with `service_types=[AndroidForegroundServiceType.SPECIAL_USE]` (`start_foreground_service`, 145-155). Manifest declares `FOREGROUND_SERVICE_SPECIAL_USE` and service subtype property (`pyproject.toml:85-101`), which matches. However there is no matching `FOREGROUND_SERVICE_DATA_SYNC` / `mediaProcessing`-style declaration; specialUse is acceptable only if Play policy allows the declared subtype use-case. The subtype text is present ("Media conversion jobs keep running..." 100-101) — good evidence — but this is a policy-sensitive area to validate against current Play FGS policy for the target SDK.
- `NT-2` No `POST_NOTIFICATIONS` runtime-request result handling. `request_permission()` catches and debug-logs failures (96-102) and is called on mount (`main.py:363`) and before first FGS start (144). If permission is denied on Android 13+, `start_foreground_service()/show()` may fail; code catches and warns (`update()`, 161-162) — job continues (soft-fail) but user gets no persistent progress notification. This is safe-for-job but weak for the "keeps running when minimized" promise.

**High**
- `NT-3` `finished()` swallows all exceptions at debug and only acts for Android (`finished`, 178-201). It also returns early when `queued > 0` (182-183) which is right for handoff, but if `stop_foreground_service()` fails the internal `_fg` flag may stay True (set False only after successful stop, 192-194). Subsequent updates will take `show()` branch while service may be in bad state.
- `NT-4` `update()` sets `_fg=True` only after successful `start_foreground_service()` (160). Good. But on later `show()` update failure it keeps `_fg=True` and throttling state (`_last_at/_last_body` already updated at 132-134) — meaning a transient failure can suppress retries for `_MIN_INTERVAL` and leaves stale body state.
- `NT-5` Action handlers (`_on_action`) schedule async cancel/exit via `page.run_task` (217-223). No guard for missing page/run_task during teardown; exceptions inside tasks are only partially logged downstream.

**Medium**
- `NT-6` `stop()` cancels only `DONE_ID` (213) but never cancels `FGS_ID` notification directly except through `stop_foreground_service()`. If FGS wasn't active but a running notification was shown via `show()` path (unlikely given state machine), FGS_ID could linger. Minor edge.
- `NT-7` `are_notifications_enabled()` returns False on any exception (238-243) and `open_settings()` debug-logs failures (245-251). Soft-fail is good; UI (settings screen) reports "enabled/unavailable" based on these.
- `NT-8` Notification body includes raw job name and on failure includes raw `error_message` (`finished`, 185-189). Error messages can be long/internal; notification text may be noisy but not a security leak beyond local device.
- `NT-9` No channel migration/versioning. Channel is created as LOW/`silent=True` in options (104-115); importance cannot be raised after creation by app. This is intentional (non-intrusive) but limits future UX.

**Low/Nit**
- `NT-10` `_is_android()` duplicates platform checks locally (imports `flet` inside function, 40-50). Harmless.
- `NT-11` Progress is clamped to 0-100 int (136-140). Good.
- `NT-12` `ICON = "ic_stat_ffmpegav"` matches packaged drawable resources (`tests/test_notifications.py:240-251` confirms assets exist and manifest config). Good.

### `src/services/storage_service.py` (147)

**Critical/Bug**
- *No corruption bug found in normal path.* Atomic write uses tmp + fsync + backup rotation + replace (122-147). Read falls back to `.bak` (108-121). Tests cover corrupt primary/backup fallback/non-dict JSON/non-serializable rejection.

**High**
- `ST-1` Debounced timer thread calls `flush()` which writes to disk from a daemon thread (`_schedule_flush`, 93-101). Concurrent `set()`/`remove()` are locked around cache/timer, and flush snapshots under lock then writes outside lock (77-84). This is mostly safe (last snapshot wins), but a flush can write an older snapshot after a newer in-flight change if timing interleaves badly: `flush()` takes snapshot then releases lock before `_write`; another `set()` can happen and schedule another timer; ordering is eventually consistent but last-write is "whichever flush wrote last", not strictly "latest mutation". Since each mutation schedules a new timer and manual flush is used on shutdown, practical risk is low but real under rapid writes.
- `ST-2` `flush()` writes even when no changes were scheduled? It always writes snapshot (77-84). Not harmful, but unnecessary I/O; also means callers can trigger disk writes spuriously.

**Medium**
- `ST-3` `get()` deep-copies on every read (49-57); `set()` deep-copies on write and JSON-serializability preflight (`json.dumps`) (59-75). This is defensive (prevents cache mutation/leak) but doubles cost for large history payloads. `main._persist_history()` stores up to 50 jobs (main.py 455-476) — acceptable.
- `ST-4` JSON validation checks key type and serializability but does not validate value schema/size. Arbitrary large values can be persisted.
- `ST-5` `_write()` on failure leaves `.bak` rotation possibly partial? It attempts backup rotation then replace (129-141). If replace fails after backup rename/unlink, primary may be missing but `.bak` may exist (or be removed) depending on failure point. There is a narrow window: backup unlinked then rename fails (`129-136`) would lose backup before primary replaced. Read still tries primary then bak.
- `ST-6` `atexit` flush is registered per instance (`__init__`, 44). Multiple `StorageService` instances (tests create many) register many atexit handlers; harmless but noisy.

**Low/Nit**
- `ST-7` Errors are logged and swallowed appropriately for shutdown/read/write (`_atexit_flush`, `_read`, `_write`). Good.
- `ST-8` No file locking across processes. Single-app assumption is fine for this app.

### `src/services/update_service.py` (123)

**Critical/Bug**
- *No crash-on-bad-manifest bug found; malformed JSON/non-dict is handled* (98-106).

**High**
- `UP-1` No cryptographic/signature verification of update manifest or release artifacts. Manifest is fetched over HTTPS from raw.githubusercontent.com (`core/constants.py:48`) and accepted if `build_number`/`version` indicates newer (110-119). HTTPS + domain pinning in UI link allowlist helps link safety, but update metadata itself is trust-on-TLS only.
- `UP-2` `is_newer()` returns True if remote build is greater OR version is greater (70-79). A manifest with a very high version string but same/lower build can trigger update prompt (`test_version_only_bump_offers_update` confirms intentional). Also malformed/non-comparable versions return False (safe) but build-number comparison is attempted first and can raise only for bad int types that are caught.

**Medium**
- `UP-3` Pooled global async client (`_CLIENT`, 22-41) is never bound to an event loop explicitly; `close_client()` is called on shutdown (`main.py:1038`) which is good. If loop changes across tests/runtime contexts, stale client behavior could appear; tests reset `_CLIENT` (fixture). 
- `UP-4` `follow_redirects=True` (35) with no host allowlist. Since URL is constant HTTPS GitHub raw URL this is low risk, but redirect target is not constrained.
- `UP-5` No cache-busting / ETag / If-None-Match. GitHub raw caching can delay update visibility; not a correctness bug.
- `UP-6` `UpdateService.check_for_updates()` is static and swallows all unexpected exceptions into warning+None (93-96). Safe, but can hide programmer errors.

**Low/Nit**
- `UP-7` Timeout split is sensible (`connect=3/read=4/write=4/pool=2`, 20). Transport retries=2 (21).
- `UP-8` 403/404 treated as info (expected pre-release/private) (86-92) — matches runbook/manifest-hold workflow.
- `UP-9` `_release_tuple` hand-rolled dotted numeric comparator is deliberately limited (no PEP 440 pre/dev/post) and documented (44-58). Good given no `packaging` runtime dep.

### `src/core/permissions.py` (64)

**Critical/Bug**
- None.

**High**
- `PM-1` `check_permission()` catches all exceptions and returns False after logging (`61-63`). This is fail-closed (safe) but gives callers no reason code; caller must show generic rationale.
- `PM-2` `next_permission_action()` maps unknown statuses to `explain/ask` (`43`). That is conservative but may mis-handle unexpected platform statuses.

**Medium**
- `PM-3` Import-light duplication with capture_screen is acknowledged in comment (20-22) and claimed to be parity-tested (`test_honesty.py`/other? not directly seen in read tests). Risk: drift if one copy changes.

**Low/Nit**
- `PM-4` API is clean and minimal: `ok/ask/explain/settings/unavailable` contract (16-43). No Flet permission API hallucination visible; it uses handler `get_status/request`.

### `src/core/net.py` (24)

**Critical/Bug**
- None.

**High/Medium**
- `NET-1` `ca_file()` calls `certifi.where()` at call time with no error handling. If certifi bundle missing/corrupt, network opens that require TLS verification will fail (surfacing as PyAV/FFmpeg open error) — acceptable but error message may be indirect.
- `NET-2` Only provides `ca_file`; no proxy, no timeout, no cert pinning, no revocation policy. Reasonable for scope.

**Low/Nit**
- `NET-3` Correctly documents PyAV/FFmpeg TLS backend limitation and certifi rationale (1-10). Good.

### `pyproject.toml` (163)

**Critical/Bug / Config risk**
- `CFG-1` **Runbook claims AAB inspection gates (minSdk>=24, versionCode==build number, prod AdMob App ID in merged manifest, cleartext state recorded) but no such step exists in `.github/workflows/build-all.yml`.** Runbook section 3 states this as automatic (`docs/release-runbook.md:35-39`). Workflow has version/AdMob ID guards and builds AAB but no bundletool/apkanalyzer/manifest inspection step. This is a release-process honesty gap.

**High**
- `CFG-2` AdMob App ID is hardcoded in `pyproject.toml` meta-data (`70-71`) and must match constants (`core/constants.py:56/66` comment says so). CI guard checks for test IDs and missing PROD IDs in constants and `USE_TEST_IDS=True` (`.github/workflows/build-all.yml:145-179`), and checks pyproject for test ID only (153-157) — it does **not** verify pyproject App ID equals `ADMOB_APP_ID_PROD` constant. Mismatch is possible.
- `CFG-3` Android permissions include `WAKE_LOCK`, `POST_NOTIFICATIONS`, `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_SPECIAL_USE` (82-89). This matches notification FGS design; but runtime notification permission flow is soft and may deny. Also CAMERA/RECORD_AUDIO are declared — expected for capture.
- `CFG-4` `deep_linking` is correctly Android-scoped (`[tool.flet.android.deep_linking]`, 45-48) and test pins this (`tests/test_flet_config_contract.py:20-23`).

**Medium**
- `CFG-5` `permissions = ["camera", "microphone"]` plus explicit Android permission table duplicates/overlaps by design for cross-platform groups (22-25, 73-89). Not wrong, but config surface is split.
- `CFG-6` `split_per_abi = true` and `target_arch = ["arm64-v8a","x86_64","armeabi-v7a"]` (58-63). Matches tests and build jobs. x86_64 included (QA/emulator) increases build surface.
- `CFG-7` `cleanup.app_files` excludes tests/docs/screenshots/ui-spike from packaged app (122-131) — good for size, but means source-of-truth docs/tests not shipped (fine).

**Low/Nit**
- `CFG-8` Dependencies include both `flet-audio` and `flet-audio-recorder` and `flet-video` (11-18); usage/utilization is outside this scope except as declared.
- `CFG-9` `product = "FFmpeg AV"` / build number 2 / version 2.0.0 aligned with constants tests.

### `.github/workflows/build-all.yml` (565)

**Critical/Bug / Release safety**
- `CI-1` **No AAB manifest inspection step despite runbook claim.** (`docs/release-runbook.md:35-39` requires minSdkVersion>=24, versionCode==BUILD_NUMBER, prod AdMob App ID in merged manifest, records cleartext). Workflow never does it. This can let a bad packaging/regression ship.
- `CI-2` AdMob guard checks constants/USE_TEST_IDS/pyproject test ID presence, but does not assert pyproject `APPLICATION_ID` equals `ADMOB_APP_ID_PROD` or that manifest meta-data ends up prod after build. It also only fails hard on tags (`exit $fail` only for tag refs, line 176-180) — PR/main non-tag runs warn.

**High**
- `CI-3` Keystore decode writes `kiri_keystore.jks` into workspace (`echo "$KEYSTORE_BASE64" | base64 --decode > kiri_keystore.jks`, 283-286, 350-353). No cleanup step; runner is ephemeral so risk is limited, but file permissions are default.
- `CI-4` Signing secrets passed via env to build commands; good practice not committed. But `uv run flet build ... -v` may increase log verbosity; secrets themselves not echoed.
- `CI-5` Release placeholder is deleted/recreated for same tag (`gh release delete ... || true`, 210-218) before placeholder create. This can drop previously attached assets/notes if rerun unexpectedly after assets uploaded (race/manual rerun). Needs operator care.
- `CI-6` Quality job version identity allows absent `version.json` as "held back" (98-140) — matches runbook. Good.

**Medium**
- `CI-7` Third-party sources generated only in AAB job (`python3 scripts/generate_third_party_sources.py`, 347-348) and uploaded with AAB. APK/Windows/Linux jobs do not attach the same source offer artifact. Runbook mentions AAB as Play artifact, so probably acceptable.
- `CI-8` Windows installer script uses fixed AppId and installs to `{autopf}\FFmpeg AV` with `PrivilegesRequired=lowest` (440-475). Sensible. No signing of Windows binary/installer.
- `CI-9` Linux packages use `fpm` and hardcode metadata/version from env/build number (533-560). Fine.
- `CI-10` `actions/checkout@v4`, `setup-python@v5`, `setup-java@v4`, `setup-uv@v6` are pinned by major only (supply-chain floating minor).

**Low/Nit**
- `CI-11` Retry loops for flet build apk/aab (clean + retry 3x) are pragmatic (289-303, 361-375).
- `CI-12` Build commands hardcode `--python-version 3.14` and product/org/company strings; these duplicate pyproject values (drift risk, low).

## 2) Cross-cutting integration findings

- **UMP/ads ordering is correctly wired.** `main._ads_boot()` awaits `ads.gather_consent()` then `ads.preload_interstitial()` sequentially (main.py 1052-1058), preventing pre-consent ad requests. `AdService` also fail-closes by default and publishes `state.ads_ready` (ad_service.py 49, 79-92, 124-125).
- **Ad privacy revoke path is wired but UI feedback is thin.** Settings calls `services.ads.show_privacy_options()` (settings_screen.py 191-197). Service updates consent and republishes `ads_ready` (ad_service.py 126-139). But if consent manager is missing / not required / off-mobile, service returns silently (128-129) and settings shows no "not applicable" message.
- **Banner collapse depends on observable state + wrapper contract.** `BannerAdView` reads `app_state.ads_ready` and checks zero-height wrapper (components/banner_ad.py 18-45). Service returns zero-height container when ineligible/failed (155-191). This is coherent.
- **Interstitial break policy matches product note.** Result->dashboard exit shows interstitial (`main.py 503-530`), and high-value job submit gates on `HIGH_VALUE_JOB_OPS` including `concat/convert/compress/cut/record` (`main.py 780-815`). `concat` naming is correctly handled (comment notes "join" view name is not an op).
- **Notification permission/request is best-effort.** `main` mounts service and requests permission once at startup (`main.py 359-363) and again before FGS start in service (`notification_service.py 144`). Denial/failure is soft; jobs still run (`update()` catches exceptions).
- **Lifecycle/wakelock integration exists.** Main pauses wakelock on hide/pause and reasserts on resume when active job exists, also updates notification (`main.py 365-377). Job runner sets wakelock true/false around execution and posts progress (`main.py 700-736).
- **Storage shutdown flush exists.** Main shutdown posts drain stop, queue shutdown, storage flush, closes update client (`main.py 1032-1044) and hooks disconnect/close.
- **Update dialog link safety is good.** `components/update_dialog.py` allowlists https project domains only and blocks `market://`, `intent://`, `javascript:`, `file://`, lookalike hosts (12-35); tests pin this (`tests/test_update_dialog.py`).
- **Release/update feed integrity is metadata-only.** `update_service` fetches JSON manifest and compares versions/build; no signature/checksum for APK/AAB/download artifact (by design not present). UI opens GitHub release / Play Store URLs.

## 3) Dependency / Flet API utilization (scope services)

- **`flet-ads` (`fta`) used:** `ConsentManager` (`request_consent_info_update`, `load_and_show_consent_form_if_required`, `can_request_ads`, `get_privacy_options_requirement_status`, `show_privacy_options_form`), `PrivacyOptionsRequirementStatus.REQUIRED`, `AdRequest`, `BannerAd`, `InterstitialAd`. Lifecycle callbacks used: load/error/open/impression/click/paid/will_dismiss (banner), load/error/open/impression/click/close (interstitial). 
- **`flet-ads` unused/notable gaps:** no `rewarded`/`app_open`/`native` APIs used (native ad not wired, matching product note). No explicit banner disposal/reload API. No ad inspector/debug settings. No consent debug geography configuration (would be test-only). No adaptive banner sizing.
- **`flet-notifications` (`ftn`) used:** `Notifications` service, `android_default_icon`, `on_action/on_tap`, `request_permissions`, `are_notifications_enabled`, `open_settings`, `start_foreground_service`, `show`, `stop_foreground_service`, `cancel`, `AndroidOptions/NotificationChannel/AndroidProgress/NotificationAction`, `AndroidImportance.LOW`, `AndroidServiceStartType.STICKY`, `AndroidForegroundServiceType.SPECIAL_USE`.
- **`flet-notifications` unused/gaps:** no iOS/macOS-specific category/action config beyond default behavior, no grouping/sorting, no large icon/bitmap, no custom sound (intentionally silent), no progress indeterminate mode usage (could be used for "Cancelling…"), no explicit cancel of FGS_ID on all stop paths.
- **`flet-permission-handler`:** not used directly in these services; `core/permissions.py` provides generic handler abstraction used elsewhere. Good separation.
- **`httpx` used:** `AsyncClient`, `Timeout` (per-phase), `AsyncHTTPTransport(retries=2)`, `follow_redirects`, `raise_for_status`, JSON parsing, exception classes. Sensible.
- **`certifi` used:** `certifi.where()` for PyAV/FFmpeg `ca_file` option (net.py). Correct for bundled FFmpeg TLS backend.
- **PyAV/FFmpeg TLS integration:** `network_options()` exists but no service in this scope consumes it directly; it is an integration utility (used by engine/stream code elsewhere).
- **Flet services pattern:** MediaIO relies on service self-registration (good comment); Ad/Notification manually append to `page.services` and call `page.update()` where needed. Mixed patterns but both intentional.

## 4) Done well

- UMP consent is fail-closed by default and ordered before preload (`ad_service.py:49-92,124-125`; `main.py:1052-1058`).
- Consent settle publishes `state.ads_ready` so banners collapse/re-render coherently (`ad_service.py:79-84`; `components/banner_ad.py:18-45`).
- Ad service avoids duplicate interstitial registration and handles both sync/async close callback (`ad_service.py:199-201, 246-268`).
- Interstitial skip paths still invoke continuation callback (fail-open for user action, not ad-gated) (`ad_service.py:255-285, 298-307`).
- Update checker uses pooled client, per-phase timeout, retries, and treats offline/404/403/bad JSON as non-fatal (`update_service.py:20-106`).
- Version comparison is numeric-tuple based (avoids "1.10" lexicographic trap) with tests (`update_service.py:44-79`; `tests/test_update_service.py`).
- Storage uses atomic temp+fsync+replace with `.bak` fallback and rejects non-dict/non-serializable payloads (`storage_service.py:59-147`).
- Storage returns deep-copied values to prevent cache mutation races (`storage_service.py:49-75`, tests).
- Storage paths/tier handling (outside this file but used) is symlink-safe and separates cache vs temp (`core/storage_paths.py`).
- Media IO save path respects user cancel (no silent fallback write) and uses streaming chunk copy with temp+fsync+atomic rename (`media_io.py:73-109, 305-317`).
- Media IO avoids RAM-buffering for large files (`MAX_SAF_BYTES` guard) and handles mobile virtual-URI retry by position (`media_io.py:200-238, 285-317`).
- Notification service is soft-fail and keeps job execution independent from notification failures (`notification_service.py:96-102, 161-162, 178-215`).
- FGS/notification action wiring includes Cancel/Exit and foreground actions (`notification_service.py:117-125, 217-235`).
- Update dialog blocks non-project/unsafe URL schemes and hosts (`components/update_dialog.py:12-35`, tests).

## 5) Prioritized concrete recommendations

1. **High — add interstitial load timeout/stale reset (`src/services/ad_service.py:_on_load/_on_error/preload_interstitial/show_interstitial`).** Track load start time; if pending >N seconds or on app resume, clear stale `interstitial`/_ready so future preloads can recover.
2. **High — handle banner load errors by invalidating slot (`get_banner_control` on_error).** Mark `_failed_banner_slots.add(slot)` and/or drop `_banners[slot]` on runtime load error; optionally allow retry after cooldown. Prevents permanently broken cached banner.
3. **High — make release runbook true (`.github/workflows/build-all.yml`, `docs/release-runbook.md`).** Either implement the claimed AAB inspection (minSdk/versionCode/AdMob App ID/cleartext record) with bundletool/apkanalyzer/aapt, or downgrade runbook wording to "manual/desired". Current mismatch is a process bug.
4. **High — tighten CI AdMob ID parity check (`.github/workflows/build-all.yml` AdMob guard).** Assert `pyproject.toml` `APPLICATION_ID` == `ADMOB_APP_ID_PROD` in `src/core/constants.py`; assert `*_PROD` IDs match expected ca-app-pub prefix format and are non-test.
5. **Medium — model NPA/limited-consent explicitly (`src/services/ad_service.py`).** Derive `non_personalized_ads` from consent status/policy needs rather than hardcoding False; at minimum document/guard invariant with TODO tied to UMP configuration.
6. **Medium — improve privacy-options UX (`show_privacy_options`, `settings_screen.py`).** Return a status/boolean from service and show "Not available in this region / consent not initialized" instead of silent no-op.
7. **Medium — avoid 100MB in-memory read for mobile save dialog (`media_io.save_media_file`).** Investigate Flet `save_file` streaming/path-based options; if unavailable, lower threshold or chunked platform-specific path to reduce memory spike.
8. **Medium — notification denied-path UX (`notification_service.request_permission`/main/settings).** Surface actionable "enable notifications in settings" when permission denied; keep job flow soft-fail.
9. **Medium — FGS policy confirmation for Play target SDK (`pyproject.toml`, `notification_service.py`).** Validate `SPECIAL_USE` + subtype is accepted for media-processing/export jobs on target API level/Play policy; consider `dataSync`/`mediaProcessing` category only if actually supported by Flet plugin and policy.
10. **Low — cleanup/retry hardening.** Consider clearing `_last_interstitial_time` on explicit consent reset/debug, and in `StorageService._write()` preserve old `.bak` until new primary is safely replaced.

## Evidence index (key line refs)
- Ad consent fail-closed / publish: `src/services/ad_service.py:49-52,79-93,110-140`.
- Ad banner cache/failed slots: `src/services/ad_service.py:141-191`.
- Interstitial preload/show lifecycle: `src/services/ad_service.py:193-307`.
- Ad wiring in app: `src/main.py:28,289,503-530,780-815,1052-1058`.
- Banner collapse on `ads_ready`: `src/components/banner_ad.py:18-45`; state field: `src/core/state.py:193`.
- Media picker/save/share behavior: `src/services/media_io.py:45-364`.
- Notification FGS/actions: `src/services/notification_service.py:40-256`; wiring: `src/main.py:348-377,416,700,744,764`.
- Storage atomic/debounced behavior: `src/services/storage_service.py:33-147`.
- Update client/check/compare: `src/services/update_service.py:20-123`; constants URL: `src/core/constants.py:48-53`.
- Permissions helper: `src/core/permissions.py:16-63`.
- TLS CA bridge: `src/core/net.py:15-24`.
- Ad/FGS manifest config: `pyproject.toml:67-101`.
- CI guards / missing AAB inspection: `.github/workflows/build-all.yml:145-180,328-390`; runbook claim: `docs/release-runbook.md:35-39`.
- Update link allowlist: `src/components/update_dialog.py:12-75`.
