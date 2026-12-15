# Build / CI / packaging audit

## Scope

Line-by-line review of the requested build/CI/packaging surface (read in full):

| File | Lines |
|---|---:|
| `scripts/ability_report.py` | 169 |
| `scripts/build_av_android_wheels.sh` | 74 |
| `scripts/build_corpus.py` | 619 |
| `scripts/build_ffmpeg_android.sh` | 99 |
| `scripts/build_flet_libffmpeg_wheel.py` | 292 |
| `scripts/elf_tools.py` | 125 |
| `scripts/fam_fixes.py` | 45 |
| `scripts/fetch_testmedia.py` | 145 |
| `scripts/generate_third_party_sources.py` | 96 |
| `scripts/gen_notification_icon.py` | 45 |
| `scripts/wrap_pins.py` | 135 |
| `scripts/mobile-forge/recipes/av/meta.yaml` | 40 |
| `scripts/mobile-forge/recipes/av/patches/mobile.patch` | 78 |
| `.github/workflows/build-all.yml` | 565 |
| `pyproject.toml` | 163 |
| `THIRD-PARTY-SOURCES.md` | 66 |
| `.gitignore` | 33 |
| `docs/release-runbook.md` | 102 |
| `docs/release-test-matrix.md` | 63 |
| `docs/full-ffmpeg-plan.md` | 321 |
| `docs/engine-architecture.md` | 209 |
| `LICENSES/*` (10 files) | 2494 |
| **Total (scope files)** | **5978** |

Related tests reviewed for coverage/gaps (280 lines total): `tests/test_elf_tools.py` (117), `tests/test_flet_config_contract.py` (49), `tests/test_version_sync.py` (102), `tests/test_assets.py` (12). Missing script tests noted below: `test_fam_fixes.py`, `test_generate_third_party_sources.py`, `test_ability_report.py` (none exist).

Product rule under audit: 1:1 UI over installed `av` (PyAV), identical `av`/FFmpeg build on phone and laptop by construction, no patches/hardcoded capability sets, minimal dependencies, modern UI. Packaging is the stalled area: Android was previously a hand-picked lean FFmpeg build different from desktop PyAV wheel.

## Findings (by severity)

### Critical / Bug

1. **`THIRD-PARTY-SOURCES.md` is stale and contradicts the pinned build (license/compliance drift).** The committed file lists components not present in `wrap_pins.PAYLOAD_COMPONENTS`: `libspeex`, `libtwolame`, `libbluray`, `libxml2` (`THIRD-PARTY-SOURCES.md:39-40,45-46`), while `scripts/wrap_pins.py:87-112` defines only FFmpeg + x264/x265/vpx/aom/dav1d/mp3lame/opus/webp/freetype/fribidi/mbedtls. The generator (`scripts/generate_third_party_sources.py:46-69`) renders from `PAYLOAD_COMPONENTS`, so it would produce a different file than the one committed. CI only regenerates/uploads `THIRD-PARTY-SOURCES.md` in the AAB job (`.github/workflows/build-all.yml:363-365,406-412`), not the APK job, and the repo copy remains wrong. Risk: source-offer/license manifest is inaccurate (over-claims some components, can also under-claim if pins change without regen).

2. **FFmpeg source tarball SHA-256 is pinned but never enforced.** `wrap_pins.py:12-15` pins `FFMPEG_SHA256` and `FFMPEG_URL`, and `generate_third_party_sources.py:58-60` publishes the hash, but neither `scripts/build_ffmpeg_android.sh` nor `wrap_pins.py` consumers verify it. `build_ffmpeg_android.sh:80-87` passes only `--source-tar=$FFMPEG_VERSION` to ffmpeg-android-maker; the actual download/verification is delegated to FAM's internal scripts. This is a supply-chain integrity gap: the repo claims a pinned hash it does not enforce itself.

3. **NDK download has no integrity verification.** `build_ffmpeg_android.sh:25-35` downloads `NDK_URL` (`curl -sL --retry 3 -o "$WORK/ndk.zip" ...`) and unzips it with no checksum/signature verification. `wrap_pins.py:23-25` pins only the URL (r27c). A compromised/mirrored download would be built into the shipped native payload.

4. **`build_corpus.py` "data_stream" asset never adds a data stream (false-positive test asset).** `_encode()` only adds a data stream when `data` is truthy (`scripts/build_corpus.py:153-154`: `if data: container.add_data_stream(data)`), but the asset is built with `data=None` (`scripts/build_corpus.py:506-515`). The manifest entry is named/noted as a data stream, so the corpus can report "ok" for an asset that does not exercise the claimed capability.

5. **`build_ffmpeg_android.sh` ABI-skip stamp ignores requested ABI set.** The stamp is a single pins hash stored at `$FAM_DIR/build/ffmpeg/.build-stamp` (`scripts/build_ffmpeg_android.sh:82-95`). If the stamp matches, the script skips the build entirely regardless of the `ABIS` argument (`ABIS` defaults to all pinned ABIs at line 16, but can be passed). A run that built a subset (or a partially-cached build dir missing one ABI) will skip and then only fail later at the per-ABI existence check (`97-103`) — or worse, a stale complete prefix set passes while the requested ABI subset differs. The stamp is not keyed by ABI set.

6. **`build_flet_libffmpeg_wheel.py` does not verify ELF architecture matches ABI.** `verify_prefix()` validates ELF magic/class-derived alignment floor, DT_SONAME, textrel, DT_NEEDED, configure tokens, and FFmpeg version bytes (`scripts/build_flet_libffmpeg_wheel.py:111-177`), but never checks `e_machine` / ABI-to-arch mapping (arm64-v8a should be AArch64 ELF64, armeabi-v7a ARM ELF32, x86_64 x86-64 ELF64). A wrong-arch payload placed in an ABI directory could pass packaging.

7. **`build_flet_libffmpeg_wheel.py` internal FFmpeg dependency validation is effectively disabled.** In the DT_NEEDED check, any needed name starting with `libav`/`libsw` is exempted (`scripts/build_flet_libffmpeg_wheel.py:152-173`), and `blobs` is accumulated incrementally in `EXPECTED_LIBS` order (`EXPECTED_LIBS` is avcodec,avdevice,avfilter,avformat,avutil,swresample,swscale at 45-53). This means missing internal FFmpeg libs are not detected by this check; it only catches non-FFmpeg/non-platform loose deps. The comment says "external codec libraries must be statically folded in" (line 172) but the logic also masks broken intra-FFmpeg linkage.

### High

8. **Release/test docs are stale for the "FFmpeg AV full build" product.** `docs/release-test-matrix.md:35` requires "Engine Info shows LGPL set, no H.264/MP3 encode offered anywhere" (B4), which contradicts the full-build goal and Appendix B's own statement that "Mobile FFmpeg is a full build..." (`docs/release-test-matrix.md:62`). The matrix also still frames the old Lite capability floor. This can cause a correct full build to be rejected or an incorrect lite build to be accepted by checklist confusion.

9. **Release runbook claims an AAB inspection step that does not exist in CI.** `docs/release-runbook.md:35-38` says "AAB inspection step: asserts `minSdkVersion` >= 24 ... `versionCode` == build number, prod AdMob App ID..." but `.github/workflows/build-all.yml` has no such inspection step (AAB job builds, size-reports, uploads; no manifest/aab dump/assertion). The gate is documentation-only.

10. **Workflow uses stale "FFmpeg 8" product copy in release/app metadata.** `.github/workflows/build-all.yml:210,503,522,541,551` all say "FFmpeg 8" (release placeholder body, Linux desktop Comment, AppStream summary, .deb description, .rpm description) while the build is pinned to FFmpeg 9.0.2 (`wrap_pins.py:12`) and the app/versioned docs describe FFmpeg 9.x / FFmpeg AV.

11. **Android-vs-desktop FFmpeg build divergence is structural and hand-maintained (the core stalled-packaging problem).** Android FFmpeg is built by `scripts/build_ffmpeg_android.sh` + ffmpeg-android-maker using a hand-written `FAM_ARGS` list in `wrap_pins.py:51-68` (GPL + libx264/x265 via `--enable-all-gpl`, libaom, libdav1d, libmp3lame, libopus, libvpx, libwebp, libfreetype, libfribidi, mbedtls; `--android-api-level=24`; `--source-tar=9.0.2`). Desktop PyAV wheel config is not sourced from PyAV-Org/pyav-ffmpeg; `docs/full-ffmpeg-plan.md:20-36` explicitly notes desktop wheel includes extra components (e.g. `libSvtAv1Enc`, `libvmaf`, `libvpl`, `libgnutls`) and different TLS/build choices. The repo contains no machine-readable parity manifest comparing Android configure against the upstream desktop PyAV FFmpeg configure. Result: "identical by construction" is not currently true; equivalence is aspirational.

12. **`build_av_android_wheels.sh` can silently select an empty NDK and has weak failure mode.** When `NDK_HOME` is unset it probes `$SDK/ndk/*` and takes `tail -1` (`scripts/build_av_android_wheels.sh:35-45`); with `set -euo pipefail` the pipeline does not fail on an empty glob result because of the command-substitution behavior (`ls ... 2>/dev/null | sort -V | tail -1` yields empty). It then exports empty `NDK_HOME`/`ANDROID_NDK_HOME` and continues until forge fails later with a less actionable error. No explicit "NDK not found" guard.

13. **`build_av_android_wheels.sh` may package stale `av` wheels.** It copies all `dist/av-*.whl` to `$WHEELS` (`scripts/build_av_android_wheels.sh:70-74`) without cleaning previous `av-*.whl` in `$WHEELS` or constraining to the just-built version/ABI set. A reused `WHEELS` dir containing old `av` wheels can accumulate mixed versions/builds; CI then uploads all `wheels/*.whl` (`.github/workflows/build-all.yml:279-284`).

14. **`build_ffmpeg_android.sh` cache-repair path can lose cached build on clone failure.** In the "directory exists without .git" case it removes `$TMP_BAK`, moves `$FAM_DIR` to `$TMP_BAK`, then clones (`scripts/build_ffmpeg_android.sh:48-66`). If `git clone` fails, `set -e` exits after the move but before restore, leaving the cache lost (and no working FAM dir). Low-frequency but real correctness/availability bug in CI cache recovery.

15. **`fetch_testmedia.py` records hashes but does not verify integrity/authenticity.** It downloads public URLs over HTTPS and stores `sha256` in `manifest.json` (`scripts/fetch_testmedia.py:41-99`) but there is no expected-hash allowlist and no verification step. A changed upstream asset (or MITM on a compromised endpoint) silently changes the "deterministic" corpus. The script name/docs imply determinism.

16. **Workflow supply-chain hardening is weak (unpinned actions/tools, ad-hoc downloads).** Actions are version-tag pinned, not SHA-pinned (`actions/checkout@v4`, `astral-sh/setup-uv@v6`, `actions/setup-python@v5`, `actions/setup-java@v4`, `actions/cache@v4`, `actions/upload-artifact@v4`, `actions/download-artifact@v4`, `softprops/action-gh-release@v2` throughout `.github/workflows/build-all.yml`). `sudo gem install fpm` (line 474) and `uv pip install pillow` (line 421) are unpinned. NDK is downloaded at runtime without checksum (script). This weakens reproducibility and supply-chain auditability.


### Medium

17. **`build_av_android_wheels.sh` depends on `git clone`/network for pinned forge but has no offline/cache fallback and no integrity check beyond commit checkout.** It clones `FORGE_REPO` and checks out `FORGE_COMMIT` (`scripts/build_av_android_wheels.sh:26-33`) — good for pinning, but there is no hash/signature verification of repo content and no mirror/cache strategy. Also it clones into `.wrap-work/mobile-forge` only when `.git` missing; a dirty/stale existing repo is reused and only `checkout --quiet` is attempted (which can fail on local modifications).

18. **`build_av_android_wheels.sh` unconditionally `source ./setup.sh "$PYVER" android` (network + environment mutation) with no guard.** `setup.sh` is executed from a third-party pinned repo (`scripts/build_av_android_wheels.sh:61-65`) after checkout; this is expected but high-trust execution. No checksum of the script, no review gate, no sandbox. Same trust boundary applies to `ffmpeg-android-maker` scripts.

19. **`fam_fixes.py` is a source-mutation patch with narrow matching; silent no-op can hide upstream drift.** The fix replaces one exact string in `scripts/mbedtls/build.sh` (`scripts/fam_fixes.py:20-31`). If upstream changes formatting/content, the function returns False and main prints "none (already applied)" (`39-42`) — indistinguishable from "fix no longer needed" vs "fix failed to apply but issue still present". This is a fragile workaround mechanism.

20. **`fam_fixes.py` has no file-existence/error handling.** It reads `build.sh` directly (`scripts/fam_fixes.py:27-28`) and will throw if the path/layout changes; but more importantly it cannot report partial applicability across expected fixes because only one fix exists. Also no check that the target file is inside expected repo.

21. **Mobile-forge `av` recipe is a forked patch with hardcoded version + preload shim (maintenance/supply-chain surface).** `scripts/mobile-forge/recipes/av/meta.yaml:1-40` hardcodes `version: "19.0.2"`, `build: 1`, `LDFLAGS: -Wl,-headerpad_max_install_names`, and `host: flet-libffmpeg ==9.0.2`. The version is not read from `wrap_pins.py`/pyproject. The patch (`patches/mobile.patch`) injects a broad `ctypes.CDLL` preload `try/except Exception: pass` shim (`mobile.patch:24-77`) that silently suppresses all preload failures. That can hide broken packaging (missing libs/rpath issues) and make runtime failures appear later/non-locally.

22. **`mobile.patch` preload catches and suppresses all errors.** `mobile.patch:58-78` swallows `OSError` per-library and then swallows any outer exception (`except Exception: pass`). This conflicts with the "no workarounds/hacks" and diagnosability goal: a mispackaged wheel can degrade into confusing import-time behavior instead of a clear failure.

23. **`wrap_pins.py` is "single source of truth" but not actually consumed by key artifacts.** It is consumed by the shell build scripts and `build_flet_libffmpeg_wheel.py`/`generate_third_party_sources.py` (`scripts/wrap_pins.py` itself; `build_flet_libffmpeg_wheel.py:23-35`; `generate_third_party_sources.py:11-20`), but not by: `scripts/mobile-forge/recipes/av/meta.yaml` (hardcodes av 19.0.2 and flet-libffmpeg ==9.0.2), `THIRD-PARTY-SOURCES.md` (stale committed copy), CI workflow version strings/copy, or docs. Drift is already visible.

24. **`generate_third_party_sources.py` omits Python deps present in pyproject.** It hardcodes Python deps (`scripts/generate_third_party_sources.py:76-86`) but omits `certifi>=2026.10.23` and `flet-notifications>=1.1.2` which are declared in `pyproject.toml:9,15` and used by the app/packaging contract (notifications also drives Android permissions/services in `pyproject.toml:84-106`). The generated source-offer is therefore incomplete.

25. **`generate_third_party_sources.py` path setup is odd/dead.** It inserts `REPO_ROOT/src` and `REPO_ROOT/scripts` into `sys.path` (`generate_third_party_sources.py:9-13`) but only imports `wrap_pins`. The `src` insertion is unused.

26. **CI quality job "AdMob production ID guard" is string-fragile and can be bypassed by formatting changes.** It greps for exact `USE_TEST_IDS *= *True` and exact `^${unit} *= *"` patterns (`.github/workflows/build-all.yml:151-187`). This catches the current form but misses equivalent Python/TOML refactors (multiline, different quoting, computed constants, renamed vars). Also it validates manifest meta-data only by grepping `pyproject.toml` for the test ID string, not by parsing the actual build config.

27. **CI version identity gate does not validate the generated/committed `THIRD-PARTY-SOURCES.md` or wrap pin consistency.** The gate checks version/build-number coherence and version.json (`.github/workflows/build-all.yml:82-149`) but not: `THIRD-PARTY-SOURCES.md` matches `generate_third_party_sources.py` output, recipe `av` version == pinned av/FFmpeg expectation, workflow copy version == FFmpeg pin, or `wrap_pins` vs docs.

28. **`build-all.yml` release placeholder body hardcodes stale marketing/version claims.** The placeholder says "On-device media studio powered by FFmpeg 8 via PyAV." (`.github/workflows/build-all.yml:210`) regardless of actual FFmpeg pin. This is user-visible release metadata drift.

29. **AAB job generates `THIRD-PARTY-SOURCES.md` but APK job does not.** AAB path runs `python3 scripts/generate_third_party_sources.py` (`.github/workflows/build-all.yml:363-365`) and uploads it (`411`); APK path never does (`.github/workflows/build-all.yml:286-362`). This creates inconsistent artifact provenance and means the repo's stale committed copy may be what developers see locally while releases get a generated one.

30. **No CI job verifies the built Android wheel set matches the desktop/PyAV FFmpeg capability contract.** The wheel audit only checks wheel presence and payload member names (`.github/workflows/build-all.yml:258-279`) and `build_flet_libffmpeg_wheel.py` checks configure tokens / GPL / version bytes / ELF properties. There is no check that the resulting `av`+FFmpeg exposes the same codec/filter/format/options surface as the reference desktop PyAV build (the actual 1:1 requirement).

31. **`ability_report.py` depends on `uv`, cwd repo root, and package import side effects.** It runs `uv run pytest ...` from `cwd=ROOT` (`scripts/ability_report.py:40-61`), then imports `av` and `core.engine_probe` by mutating `sys.path` (`66-74`). This is fine for local dev but brittle in CI/minimal environments (requires uv + synced env + src layout). Also report output includes local absolute-ish identity/time context but no build provenance (commit, wheel hash).

32. **`ability_report.py` renders "wheel identity" from the current Python environment, not from a specified wheel artifact.** `wheel_identity()` imports local `av` (`scripts/ability_report.py:66-74`). In a multi-wheel workspace this may not correspond to the Android wheels under audit. The report header can be misleading when used as a packaging gate artifact.

33. **`build_corpus.py` has hidden global-state dependency / side effect.** It imports `av` at module import time (`scripts/build_corpus.py:24`) and sets `av.logging.set_level(av.logging.PANIC)` in `main()` (`601-604`). Importing the module in tests/tools will require av installed and can alter expectations. Also it mutates global logging.

34. **`build_corpus.py` uses a fixed "moving" frame generator that is not fully representative and may mask format issues.** `_video_frames()` writes only luma-like plane 0 and ignores chroma planes for planar formats (`scripts/build_corpus.py:42-53`), so generated assets may not exercise chroma paths. For the stated purpose (ability matrix fixtures) this is pragmatic, but the "deterministic corpus" is synthetic/minimal and not coverage-complete.

35. **`build_corpus.py` `_jpeg_bytes()` writes cache outside selected `--out` and ignores `--out`.** It uses `Path(DEFAULT_OUT).parent / "corpus_cover_src.jpg"` even when building into a custom `--out` (`scripts/build_corpus.py:251-260`), creating a surprising side effect in `~/.cache/ffmpeg-av/`.

36. **`fetch_testmedia.py` has no timeout/retry/checksum policy beyond one URL open timeout.** `_fetch()` uses `urlopen(..., timeout=60)` once (`scripts/fetch_testmedia.py:41-45`); no retries, no size cap, no content-type check, no expected digest. For test-data downloads this is a robustness and determinism gap.

37. **`fetch_testmedia.py` composites depend on `ffmpeg` CLI silently.** Derived/composite assets are skipped when ffmpeg missing (`scripts/fetch_testmedia.py:99-139`), but script still exits 0 after printing "corpus..." summary. That can be mistaken for a complete corpus.

38. **`gen_notification_icon.py` silently depends on Pillow being available (dev-only) and has no validation of source asset.** It imports PIL at module load and exits with message on ImportError (`scripts/gen_notification_icon.py:18-26`), but does not verify source exists, has alpha, or expected dimensions; it just rescales. Also no test.

39. **`.gitignore` duplicates `ui-spike/` and ignores `version.json` but CI/release logic still reasons about it.** `ui-spike/` appears twice (`.gitignore:23,31`). `version.json` is ignored (`25-29`), which matches the "held back locally" policy, but it increases risk of local/release confusion because the file is both operationally meaningful and untracked.

40. **`docs/full-ffmpeg-plan.md` is partially historical but still presented as plan/status truth.** It contains useful evidence but also stale/aspirational claims (e.g., "FFmpeg Lite → FFmpeg AV" rename status context, "TLS... delete the httpx download path" as future direction while code behavior may differ now, and it predates current pin details in some places). It's easy to mistake for current contract.

41. **`docs/engine-architecture.md` over-claims packaging parity.** It says "0 workarounds, identical engine on desktop and Android" (`docs/engine-architecture.md:175-177`) while the Android FFmpeg build is a custom FAM/wrap pipeline with patches/fixes and is not provably identical to the desktop PyAV-FFmpeg build config. This is an accuracy/documentation-risk issue.

42. **`pyproject.toml` cleanup config contains both `cleanup.app_files` and redundant path forms.** `[tool.flet.cleanup].app_files` includes `tests`, `docs`, `screenshots`, `README.md`, `ui-spike`, `src/ui-spike` (`pyproject.toml:148-161`). The `src/ui-spike` entry is harmless but suggests uncertainty about actual packaged layout; also may drift.

43. **Linux packaging in CI embeds hardcoded desktop metadata/version assumptions.** The `.desktop` and AppStream XML are heredoc-templated in workflow (`.github/workflows/build-all.yml:490-539`) with hardcoded categories/keywords/description and no validation. Not a functional bug by itself, but it duplicates product metadata outside the app/package source of truth.

44. **CI does not run build-script unit tests or smoke-check script entrypoints.** Quality job runs only ruff and `pytest -m "not live"` (`.github/workflows/build-all.yml:69-81`) but there are no tests for `wrap_pins.py`, `elf_tools.py` packaging invariants beyond ELF parser fixtures, no tests for `generate_third_party_sources.py`, `ability_report.py`, `fam_fixes.py`, or shell script behavior. Existing `tests/test_elf_tools.py` covers the parser but not wheel verification logic.

45. **No test covers `generate_third_party_sources.py` output against `wrap_pins`/`THIRD-PARTY-SOURCES.md`.** This allowed the stale speex/twolame/bluray/libxml2 drift to persist.


### Low / Nit

46. **Dead/duplicated ELF helper.** `scripts/elf_tools.py:104-125` defines `unmet_needed()` but `scripts/build_flet_libffmpeg_wheel.py` implements its own DT_NEEDED filter inline (`build_flet_libffmpeg_wheel.py:152-173`) and never imports `unmet_needed`. Two DT_NEEDED policies now exist (risk of divergence).

47. **`build_flet_libffmpeg_wheel.py` platform-allowlist is duplicated inline.** The allowed Android platform libs are hardcoded in `verify_prefix()` (`build_flet_libffmpeg_wheel.py:158-170`) separately from `elf_tools.SYSTEM_SONAMES` (`elf_tools.py:19-27`). Overlap/drift risk (e.g. `libc++_shared.so`, `libmediandk.so`, `libcamera2ndk.so`, `libnativewindow.so` only in packager list).

48. **`ability_report.py` mutates `sys.path` on every call.** `wheel_identity()` inserts `ROOT/src` at index 0 each invocation (`scripts/ability_report.py:67-70`); minor but sloppy. Also no handling for missing av/core imports beyond exception propagation.

49. **`ability_report.py` `--no-run` + missing XML gives raw traceback.** `parse()` calls `ET.parse(xml_path)` without existence/error messaging (`scripts/ability_report.py:77-102`).

50. **`build_corpus.py` is not import-safe for lightweight tooling.** `import av` at top level (`scripts/build_corpus.py:24`) means importing the module fails without av installed; also `main()` globally sets `av.logging.set_level(av.logging.PANIC)` (`603`).

51. **`build_corpus.py` cover-image cache path ignores `--out`.** `_jpeg_bytes()` uses `Path(DEFAULT_OUT).parent / "corpus_cover_src.jpg"` (`scripts/build_corpus.py:251-260`) regardless of selected output dir.

52. **Hardcoded IDs/URLs/paths/names are spread across scripts and CI (expected for pins, risky where not centralized).** Examples: NDK URL (`wrap_pins.py:25`), FAM repo/commit (`23-24`), forge repo/commit (`37-38`), Android SDK fallback path `/usr/local/lib/android/sdk` (`build_ffmpeg_android.sh:37`, `build_av_android_wheels.sh:42`), test media URLs (`fetch_testmedia.py:23-35`), HLS URL string (`141`), keystore filename `kiri_keystore.jks` (`.github/workflows/build-all.yml:317,367`), bundle/org/product strings repeated in workflow (`332,389,436,467`), AdMob app ID literal (`135, pyproject.toml:75`), support URLs (`442-445`), desktop metadata (`503-539`). Pinned build inputs are appropriately centralized in `wrap_pins.py`; product/release metadata is not.

53. **`gen_notification_icon.py` hardcodes asset paths/names/sizes.** `SRC/OUT/NAME/SIZES` fixed (`scripts/gen_notification_icon.py:28-32`); no CLI args, no existence check beyond PIL open.

54. **Workflow `resolve-version` falls back to pyproject values but uses shell/python inline parsing duplicated with other logic.** Minor duplication (`.github/workflows/build-all.yml:39-57`); acceptable but easy to drift.

55. **`flet clean || true` masks cleanup failures.** APK/AAB retry loops (`.github/workflows/build-all.yml:340-350,395-405`) intentionally ignore clean failures; can leave dirty build state between retries.

56. **`quality` job has no explicit permissions minimization / timeout.** Workflow-level permissions are `contents: write` (`.github/workflows/build-all.yml:16-17`) even for quality/resolve jobs that only need read.

57. **Windows installer script is generated inline with hardcoded metadata.** `installer.iss` content is embedded in workflow (`.github/workflows/build-all.yml:428-461`), duplicating product name/version/publisher/URLs and package filename. No checksum/signature for Inno Setup output beyond GitHub release artifact trust.

58. **Linux package metadata hardcodes "FFmpeg 8" / categories / description in workflow.** (`.github/workflows/build-all.yml:490-555`) duplicates metadata and stale version claim.

59. **`.gitignore` contains duplicate `ui-spike/` entry.** Lines 23 and 31.

60. **No macOS packaging job exists.** Workflow builds Android/Windows/Linux only (`.github/workflows/build-all.yml` has no `macos` job). `docs/` make no macOS packaging claim, but the product is cross-platform and the audit request includes macOS packaging issues: absence is a release/packaging gap.

## Per-file notes (evidence index)

- `scripts/ability_report.py`: report generator only; no dead code beyond mild path mutation; depends on uv/pytest/local av import (`40-75`); no provenance pinning in report.
- `scripts/build_av_android_wheels.sh`: good absolute-wheel-path handling (`14-21`); NDK selection weak (`35-45`); copies all av wheels (`72-73`); no stale-wheel cleanup; no SHA verification of forge.
- `scripts/build_corpus.py`: deterministic synthetic corpus builder; data_stream asset broken (`153-154`, `506-515`); cache side effect (`251-260`); ffmpeg-dependent subtitle/cover assets handled but overall missing assets still return exit 1 (`621-626`) while ffmpeg-missing path only prints note.
- `scripts/build_ffmpeg_android.sh`: pinned FAM/NDK/CMake via wrap_pins; NDK download unverifiable (`25-35`); cache-restore clone can lose cached build (`52-67`); ABI stamp not ABI-aware (`82-95`); build args hand-maintained from wrap_pins.
- `scripts/build_flet_libffmpeg_wheel.py`: strong checks for ELF alignment/SONAME/textrel/configure tokens/GPL/version bytes (`111-177`); missing arch-vs-ABI check; internal libav DT_NEEDED masked (`152-156`); allowlist duplicated (`158-170`).
- `scripts/elf_tools.py`: good minimal ELF32/64 parser and PT_LOAD congruence check (`41-117`); dead `unmet_needed()` (`120-125`); system-soname set narrower than packager allowlist.
- `scripts/fam_fixes.py`: narrow idempotent patch for mbedtls cd (`20-42`); workaround/hack by definition; silent ambiguous no-op.
- `scripts/fetch_testmedia.py`: useful real-media corpus fetcher; hardcoded URLs (`23-35`); no digest allowlist/verify/retry; ffmpeg-missing still exits 0 after partial skips.
- `scripts/generate_third_party_sources.py`: source-offer generator exists but output is stale in repo; omits certifi/flet-notifications (`76-86`); unused src sys.path insertion (`10-13`).
- `scripts/gen_notification_icon.py`: simple deterministic asset generator; Pillow-only; hardcoded paths/sizes (`28-45`); no test.
- `scripts/wrap_pins.py`: centralized pin set (good) for FFmpeg/FAM/NDK/CMake/forge/ABI/API/components (`11-112`); hash function stable (`115-124`); not consumed by recipe/CI/docs/THIRD-PARTY-SOURCES.
- `scripts/mobile-forge/recipes/av/meta.yaml`: hardcodes av version and flet-libffmpeg ==9.0.2 (`3,40`); iOS headerpad workaround (`11-22`); depends on prebuilt flet-libffmpeg host wheel.
- `scripts/mobile-forge/recipes/av/patches/mobile.patch`: ctypes preload shim suppresses all failures (`58-78`); workaround for iOS framework relocation; no-op intended on Android/desktop but still imported.
- `.github/workflows/build-all.yml`: strong structure (resolve-version, quality gate, artifact audit, retries, split APK+AAB); stale FFmpeg 8 copy (`210,503,522,541,551`); no AAB manifest inspection despite runbook claim; unpinned actions/tools; no macOS job; release deletion on retag (`189-197`) is pragmatic but destructive.
- `pyproject.toml`: broad/explicit Android permission and metadata declarations (`68-120`); good cleanup config and tool pinning; contains AdMob prod ID and package identity that CI guards.
- `THIRD-PARTY-SOURCES.md`: stale vs wrap_pins (extra speex/twolame/bluray/libxml2) and incomplete Python deps relative to generator/pyproject.
- `LICENSES/*`: GPL-2.0/3.0/LGPL-2.1/Apache/BSD/MIT/ISC/IJG/MPL/PSF texts present. MPL-2.0 and PSF-2.0 are not referenced by current wrap payload components or generator output; may be unused or app-level leftovers (needs confirmation).
- `.gitignore`: sensible ignores for build/wheels/keystores/version.json; duplicate `ui-spike/`.
- `docs/release-runbook.md`: clear operational checklist but claims AAB inspection gate not implemented in CI (`35-38`).
- `docs/release-test-matrix.md`: stale Lite/LGPL expectation (`35`, B4) conflicts with full-build direction (`62`).
- `docs/full-ffmpeg-plan.md`: good historical evidence/intent; contains stale transitional assumptions and should not be treated as current release contract.
- `docs/engine-architecture.md`: useful architecture status; overstates "identical engine on desktop and Android / 0 workarounds" (`175-177`).

## Done well

- **Pin centralization for the wrap is real (partially).** `scripts/wrap_pins.py` centralizes FFmpeg version/hash/URL, FAM repo+commit, NDK URL, CMake spec, mobile-forge repo+commit, Python version, Android API level, ABI list, FAM args, required configure tokens, wheel build tag, and payload component license map (`wrap_pins.py:11-112`).
- **FFmpeg cross-build is parameterized and cache-keyed.** `build_ffmpeg_android.sh` reads pins via `wrap_pins.py`, downloads/caches NDK when missing, pins/reuses FAM by commit, applies idempotent fixes, pins CMake 3.31.x via uv venv, and caches prefixes by pin hash (`build_ffmpeg_android.sh:16-95`). CI cache key is `hashFiles('scripts/wrap_pins.py')` (`.github/workflows/build-all.yml:245-251`).
- **Wheel packaging has meaningful binary validation.** `build_flet_libffmpeg_wheel.py` verifies required libav libs exist, parses ELF headers, enforces PT_LOAD alignment floor (16K for 64-bit / 4K for 32-bit), rejects text relocations, checks DT_SONAME, rejects loose non-platform DT_NEEDED, confirms embedded FFmpeg version bytes, requires `--enable-gpl`, and requires all pinned configure tokens (`build_flet_libffmpeg_wheel.py:111-177, 180-235`).
- **ELF parser has focused regression tests.** `tests/test_elf_tools.py` covers ELF32/ELF64 parsing, misaligned PT_LOAD rejection, and non-ELF rejection (`test_elf_tools.py:93-117`).
- **CI artifact audit is better than "exit code only".** The android-wheels job validates one libffmpeg + one av wheel per ABI, confirms expected libav payload members, and confirms av package presence (`.github/workflows/build-all.yml:258-279`).
- **CI has version/AdMob guardrails and retry discipline.** Resolve-version is centralized (`.github/workflows/build-all.yml:25-58`), quality blocks builds (`60-81`), version drift/admob checks are explicit (`82-187`), and APK/AAB builds use clean retries (`340-351,395-406`).
- **Flet/Android config contract is tested.** `tests/test_flet_config_contract.py` pins deep-link scoping, ABI/target arch/split-per-abi/extract-packages, permissions, and desktop flavor (`test_flet_config_contract.py:15-48`).
- **Version/changelog/ad units have local tests.** `tests/test_version_sync.py` validates pyproject/constants/changelog coherence and AdMob prod-ID consistency (`test_version_sync.py:45-102`).
- **Source-offer/license artifacts exist in-repo.** `LICENSES/` includes GPL/LGPL/Apache/BSD/MIT/ISC/IJG texts; generator and THIRD-PARTY-SOURCES provide a source-offer path (though currently stale).


## Identical-engine packaging assessment (Android == desktop PyAV 19.0.2)

### Current reality (evidence)

The code does **not** currently guarantee an identical FFmpeg engine to the upstream desktop PyAV 19.0.2 wheel by construction.

- **Android FFmpeg is hand-configured.** `scripts/wrap_pins.py:51-85` defines `FAM_ARGS` as a curated FAM flag list (`--source-tar=9.0.2`, `--android-api-level=24`, `--enable-all-gpl`, 9 selected external libs) and `REQUIRED_CONFIGURE_TOKENS` for only 11 libs. `scripts/build_ffmpeg_android.sh:80-87` passes these args to ffmpeg-android-maker.
- **Android av is built separately via mobile-forge against that FFmpeg.** `scripts/build_av_android_wheels.sh:54-74` copies a forked recipe (`scripts/mobile-forge/recipes/av/*`) into mobile-forge and builds `av` wheels per ABI. The recipe hardcodes `av 19.0.2` and `flet-libffmpeg ==9.0.2` (`meta.yaml:3,39-40`) instead of deriving from pins.
- **Desktop parity source is named but not mechanically used.** `docs/full-ffmpeg-plan.md:20-37` states the canonical desktop config is `PyAV-Org/pyav-ffmpeg` and notes desktop wheel includes additional components (SVT-AV1/VMAF/VPL/GnuTLS etc.), while Android uses mbedtls and a leaner set. No script fetches/compares the upstream PyAV-FFmpeg config.
- **Validation proves "our selected tokens exist", not "same engine".** `build_flet_libffmpeg_wheel.py:140-177` checks version bytes, GPL, and required tokens only; it does not compare full configure strings/component inventory/codec-filter-format surfaces to a reference manifest.
- **CI audit proves wheel shape, not capability parity.** `.github/workflows/build-all.yml:258-279` checks wheel count/names and presence of libav*.so + `av/__init__.py` only.

### What "identical by construction" should mean

For this product rule, "identical" should be defined as: **same FFmpeg version + same PyAV version + same enabled codec/filter/protocol/component set + same FFmpeg configure options (except unavoidable platform toolchain flags) + same av binding version/API surface**, verified by machine-readable manifests and runtime probes. If Android cannot support a component (e.g. platform-specific HW accel), the difference must be explicit, tested, and treated as an allowed platform delta — not an undocumented hand-picked omission.

### Exact path to derive Android FFmpeg from upstream PyAV 19.0.2 wheel config

1. **Add a pinned upstream reference in `wrap_pins.py`.** Introduce pins for `PYAV_VERSION = "19.0.2"`, `PYAV_REPO`, `PYAV_FFMPEG_REPO` (`PyAV-Org/pyav-ffmpeg`), and an exact commit/tag/SHA for the pyav-ffmpeg build definition used for 19.0.2 wheels (plus source tar/sha for that repo snapshot). Do not leave this as prose in docs.

2. **Vendor/import the upstream configure definition as data, not hand-copied flags.** Add a script (e.g. `scripts/sync_pyav_ffmpeg_config.py`) that fetches the pinned `pyav-ffmpeg` build config (the same source used for PyAV wheels) and emits a normalized manifest: FFmpeg version, external libs, configure flags, enabled/disabled components, and any platform splits. Store generated output as `scripts/reference/pyav-ffmpeg-<version>.json` (or similar) committed for audit.

3. **Generate Android FAM args from that manifest.** Replace the hand-written `FAM_ARGS` / `REQUIRED_CONFIGURE_TOKENS` in `wrap_pins.py:51-85` with either:
   - a generated `android_ffmpeg_config.json` derived from upstream + an explicit `android_allowlist_deltas` (only Android-toolchain/cross-compile flags), or
   - code that computes FAM args from upstream config and fails on unknown/unmapped options.
   Any delta (e.g. `mbedtls` vs `gnutls`, missing SVT-AV1/VMAF/VPL on Android) must be a named, reviewed delta with rationale and a test; not an implicit omission.

4. **Make FFmpeg source hash enforcement real.** In `build_ffmpeg_android.sh`, when using `--source-tar`, verify the downloaded FFmpeg tarball against `FFMPEG_SHA256` before build (or require FAM to use a pre-downloaded verified tarball path). Today the hash is only published (`wrap_pins.py:12-15`, `generate_third_party_sources.py:58-60`).

5. **Derive the mobile `av` recipe from pins.** Generate or template `scripts/mobile-forge/recipes/av/meta.yaml` from `wrap_pins.py` (av version, flet-libffmpeg version, build tag). Remove hardcoded `version: "19.0.2"` / `flet-libffmpeg ==9.0.2` (`meta.yaml:3,40`). CI should fail if recipe != pins.

6. **Build/wheel verification should compare against the reference manifest.** Extend `build_flet_libffmpeg_wheel.py` to:
   - confirm FFmpeg version string and configure tokens/components required by the reference manifest;
   - emit a JSON build report (configure string, tokens found, libs present, SONAMEs, arch, alignment, sha256 of each .so and wheel);
   - compare against the desktop reference manifest for the same FFmpeg/av pair.
   Also add arch-to-ABI validation (`e_machine`/class) to close the current gap.

7. **Use the same av version on desktop CI/tests as Android wheels.** Pin the development/test environment to the same `av==19.0.2` + FFmpeg 9.0.2 family used for packaging (or run tests against the built wheel in an environment that mirrors Android's engine). `pyproject.toml` currently allows `av>=19.0.2`; for parity gate runs, use an exact pinned test matrix artifact.

### Parity tests to add (concrete)

- **Config parity (build artifact):** compare Android FFmpeg configure/component manifest to PyAV-FFmpeg reference. Allowed delta list must be explicit (platform cross-compile flags, Android API level, toolchain paths). Fail on unexpected missing `--enable-*` component.
- **Runtime codec parity:** `av.codecs_available` / encoder+decoder mode for every codec exposed by desktop reference wheel; assert Android ⊇ required set, and report deltas. Current `REQUIRED_CONFIGURE_TOKENS` is too small.
- **Runtime muxer/demuxer parity:** `av.formats_available` (+ mux/demux mode) compared to reference.
- **Filter parity:** `av.filters_available` compared to reference; include key filters used by app flows.
- **Option schema parity:** for selected codecs/filters (all defaults/presets used by app), compare `Codec.supported_options` names/types/default ranges where stable.
- **Pixel/sample format parity:** `Codec(...).video_formats/audio_formats` for critical encoders (h264/hevc/aac/mp3/opus/vp9/av1/png/mjpeg/gif).
- **Behavioral parity (golden jobs):** run the same small job matrix on desktop reference wheel and Android-built wheel (via emulator/device): transcode mp4/h264+aac, remux, cut copy, cut reencode, audio extract, GIF, image frame extract. Compare output properties (streams, codec, duration within tolerance, pix_fmt/sample_rate/layout).
- **Wheel integrity parity:** per-ABI ELF arch/alignment/DT_NEEDED/SONAME checks (already partly done) + wheel hash/report.

### Patches/workarounds to remove or isolate

- **Remove/replace `scripts/fam_fixes.py` by pinning a fixed FAM commit or upstreaming.** Current fix (`fam_fixes.py:20-42`) mutates a third-party build script to work around an mbedtls dir-name mismatch. Prefer a FAM commit that includes the fix; if not possible, keep a single auditable patch file with hash-checked context and a failing test that proves the patch is still needed.
- **Eliminate the iOS preload shim workaround if possible (`mobile.patch`).** `scripts/mobile-forge/recipes/av/patches/mobile.patch:24-78` is an iOS-specific ctypes preload hack that suppresses errors. It is unrelated to Android but is still a forked runtime workaround in the av recipe. If iOS is not shipping, remove the recipe fork entirely; if iOS ships, move to a narrowly-scoped fix with explicit logging (no blanket `except Exception: pass`) and an upstream/mobile-forge fix.
- **Remove hand-maintained `FAM_ARGS` / component token list as source of truth.** `wrap_pins.py:51-85` is the central workaround for "we don't know how to derive upstream config". Replace with generated reference config.
- **Remove stale committed `THIRD-PARTY-SOURCES.md` drift.** Generate it from pins in CI for all release artifacts and/or assert repo file matches generator output.
- **Delete/avoid stale "FFmpeg 8" / "Lite/LGPL-only" copy in CI/docs.** `.github/workflows/build-all.yml:210,503,522,541,551`, `docs/release-test-matrix.md:35`.

### CI build/cache/verify flow (recommended)

1. `resolve-version` (read-only): resolve versions/build number from tag/input/pyproject.
2. `quality` (read-only): ruff, pytest non-live, version/admob guards, plus **new** guard that `generate_third_party_sources.py` output == committed file and mobile-forge recipe meta == wrap pins.
3. `reference-manifest`: fetch pinned PyAV-FFmpeg config (pinned commit/tag) and emit/reference-check the normalized parity manifest artifact.
4. `android-ffmpeg-libs` (per ABI or matrix): build FFmpeg libs from verified source + reference-derived config; cache by `(pins_hash, abi, reference_manifest_hash, ndk_version, fam_commit)`.
5. `android-wheels`: package `flet-libffmpeg` wheels, build `av` wheels, run wheel audit + ELF/arch checks + configure/component parity report.
6. `parity-probe` (Linux): run runtime parity tests against desktop reference av/FFmpeg wheel and against extracted Android wheel payload where possible (or at minimum compare manifests + run Android emulator smoke for critical jobs).
7. `build-apk/aab`: consume wheel artifacts only; upload generated `THIRD-PARTY-SOURCES.md` and parity report.
8. `release`: attach artifacts + checksums + source-offer + parity report.

Cache keys must include ABI set / per-ABI identity (`build_ffmpeg_android.sh` stamp currently does not). Also pin action SHAs and tool versions.

### How bumping upstream av/FFmpeg should flow

1. Bump pins in one place: `PYAV_VERSION`, FFmpeg version/sha, PyAV-FFmpeg reference commit, FAM/forge commits/NDK/CMake as needed.
2. Run `scripts/sync_pyav_ffmpeg_config.py` to refresh the reference manifest from the pinned upstream pyav-ffmpeg commit.
3. Regenerate derived files: mobile-forge av recipe metadata, `THIRD-PARTY-SOURCES.md`, any parity baseline snapshots.
4. Run local gates: `uv lock` (if app dependency changes), unit tests, wheel build, parity manifest check, ability matrix against the new wheel.
5. CI rebuilds wheels from scratch on pin change (cache miss by hash), publishes parity report, and only then builds APK/AAB.
6. Merge/release only when parity report shows no unapproved deltas and on-device smoke (Engine Info + one encode/extract) passes.

## Prioritized concrete recommendations

### P0 (correctness/compliance/parity blockers)

1. **Fix `THIRD-PARTY-SOURCES.md` drift and make generation a gate.** Regenerate from `wrap_pins.py` and remove stale speex/twolame/bluray/libxml2 entries (`THIRD-PARTY-SOURCES.md:39-46`); update `scripts/generate_third_party_sources.py:76-86` to include `certifi` and `flet-notifications` (from `pyproject.toml:9,15`). Add CI check: generated output == committed output.
2. **Enforce FFmpeg source hash.** Add verification in `scripts/build_ffmpeg_android.sh` (or pre-download verified tarball passed to FAM) using `FFMPEG_SHA256` from `wrap_pins.py:12-15`; fail closed.
3. **Enforce NDK integrity.** Add SHA-256 pin for NDK in `wrap_pins.py` and verify in `build_ffmpeg_android.sh:25-35` before unzip.
4. **Fix broken data-stream corpus asset.** In `scripts/build_corpus.py:506-515`, pass a real `data` stream spec (and/or create a non-empty data packet path) so the "data stream" asset actually contains one. Add a corpus/ability assertion that detects the stream.
5. **Make ABI stamp ABI-aware.** In `scripts/build_ffmpeg_android.sh:82-95`, key stamp on pins hash + ABI list (and maybe API level) or store per-ABI stamps. Prevent skipping when requested ABIs differ.
6. **Add ELF arch-to-ABI verification.** In `scripts/build_flet_libffmpeg_wheel.py:111-177` / `scripts/elf_tools.py`, validate `e_machine`/class against expected ABI (arm64-v8a=AArch64/ELF64, armeabi-v7a=ARM/ELF32, x86_64=X86_64/ELF64). Fail on mismatch.
7. **Create upstream parity manifest from PyAV-FFmpeg.** New script + pinned ref in `wrap_pins.py`; generate manifest used by both build and tests. Replace hand-picked `FAM_ARGS`/`REQUIRED_CONFIGURE_TOKENS` as authority (`wrap_pins.py:51-85`).
8. **Add runtime parity tests.** New tests (or scripts invoked by CI) comparing codec/muxer/filter/option surfaces of Android-built wheel vs desktop reference PyAV 19.0.2 wheel; store approved delta policy.

### P1 (packaging robustness / release safety)

9. **Harden `build_av_android_wheels.sh` NDK discovery.** Fail explicitly when no NDK found (`build_av_android_wheels.sh:35-46`); print searched SDK path.
10. **Clean/validate av wheel outputs before copy.** In `build_av_android_wheels.sh:70-74`, remove stale `av-*.whl` from target or copy only wheels produced for current version/ABI/build.
11. **Make FAM cache-repair atomic.** In `build_ffmpeg_android.sh:52-67`, use a safer restore-on-failure trap or clone to temp then swap; do not leave cache moved away on clone failure.
12. **Unify DT_NEEDED policy.** Use `elf_tools.unmet_needed()` (or one shared function) in `build_flet_libffmpeg_wheel.py:152-173`; define explicit allowed internal FFmpeg libs vs external libs. Remove dead/duplicate logic.
13. **Add CI AAB manifest inspection step promised by runbook.** Implement the check documented in `docs/release-runbook.md:35-38` (minSdkVersion>=24, versionCode==BUILD_NUMBER, prod AdMob App ID, record usesCleartextTraffic).
14. **Update stale docs/copy to match full-build reality.** Fix `.github/workflows/build-all.yml:210,503,522,541,551` ("FFmpeg 8" -> pinned FFmpeg version/neutral copy), `docs/release-test-matrix.md:35` (remove LGPL/no-H264 expectation), and clarify `docs/engine-architecture.md:175-177` to separate "generic engine" from "FFmpeg payload parity".
15. **Add script/unit tests.** Add tests for `wrap_pins.py` (pins hash stability/keys), `generate_third_party_sources.py` (matches pins, includes pyproject deps), `fam_fixes.py` (applies/idempotent/fails clearly), `build_flet_libffmpeg_wheel.py` verification helpers, and `ability_report.py` parsing/rendering.

### P2 (supply chain / maintainability)

16. **Pin CI actions and external tools by SHA/version.** Replace floating `@v4/@v5/@v6/@v2` action tags in `.github/workflows/build-all.yml` with commit SHAs; pin `fpm`/`pillow` versions used in workflow.
17. **Make `mobile-forge` recipe derived from pins.** Template/generate `scripts/mobile-forge/recipes/av/meta.yaml` (av version, flet-libffmpeg pin) from `wrap_pins.py`; add a guard test.
18. **Reduce patch/workaround surface.** Revisit `scripts/mobile-forge/recipes/av/patches/mobile.patch` (especially blanket exception swallowing at lines 58-78); keep only platform-necessary behavior and log failures. Remove fork if not needed for supported targets.
19. **Make corpus/download scripts deterministic by checksum.** `scripts/fetch_testmedia.py` should carry expected sha256s for fixed URLs and verify after download; fail on mismatch. Consider retry/backoff and max-size guard.
20. **Tighten `ability_report.py` provenance.** Record wheel filename/hash, git commit, FFmpeg/av versions, and source manifest id in the report (`scripts/ability_report.py:96-109`), not just runtime import identity.
21. **Clean minor hygiene issues.** Remove unused `sys.path.insert` for `src` in `generate_third_party_sources.py:10-13`; dedupe `.gitignore` `ui-spike/` (`.gitignore:23,31`); consider making build_corpus import-safe/lazy-import av.

## Gaps / test follow-ups

- No tests for: `scripts/wrap_pins.py`, `scripts/generate_third_party_sources.py`, `scripts/fam_fixes.py`, `scripts/build_flet_libffmpeg_wheel.py` verification logic, `scripts/ability_report.py`, `scripts/build_corpus.py`, `scripts/fetch_testmedia.py`, `scripts/gen_notification_icon.py`, `scripts/build_ffmpeg_android.sh`, `scripts/build_av_android_wheels.sh` (shell behavior).
- No CI parity check against upstream PyAV-FFmpeg/desktop av wheel capability surface.
- No CI check that committed `THIRD-PARTY-SOURCES.md` matches generator output.
- No macOS packaging workflow or packaging tests.
- Existing ELF tests are good but do not cover ABI/arch mismatch, unmet-needed policy, or wheel verifier integration.
