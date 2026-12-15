# Packaging parity: one FFmpeg/av engine for desktop and Android

Status: research (no code changed except this document).  
Scope: make desktop and Android run the exact same `av` (PyAV) / FFmpeg engine by construction, with one source of truth and no local patches/hand-picked component sets.

## 1. Hard rule (from task)

- Phone and laptop must run the exact same `av` (PyAV) / FFmpeg engine: no extra, no less, no hand-picked component sets, no local patches, no maintenance nightmare.
- Current failure: desktop runs PyPI `av 19.0.2` wheel (its own FFmpeg 9.0.2 build); Android ships a hand-curated "lean" FFmpeg build from ffmpeg-android-maker (`FAM_ARGS` in `scripts/wrap_pins.py`) with a different component set, plus build patches/scripts. When upstream `av`/FFmpeg updates, everything should bump together from one source of truth.

## 2. Current desktop engine truth (measured)

Measured from the installed wheel in this repo:

- Wheel: `/home/Nwokike/.zcode/workspace/default/FFmpeg/.venv/lib/python3.14/site-packages/av-19.0.2.dist-info/WHEEL`
  - `av` version: `19.0.2` (`METADATA`)
  - Tag: `cp312-abi3-manylinux_2_28_x86_64` (abi3, CPython >= 3.12 per METADATA `Requires-Python: >=3.12`; wheel built for cp312 abi3)
  - Wheel metadata project URLs point to `https://github.com/PyAV-Org/PyAV` (PyAV-Org).
- Runtime (`.venv/bin/python`):
  - `av.__version__ = 19.0.2`
  - `av.ffmpeg_version_info = 9.0.2`
  - `av.library_versions = {'libavutil': (61, 1, 102), 'libavcodec': (63, 1, 102), 'libavformat': (63, 1, 102), 'libavdevice': (63, 1, 102), 'libavfilter': (12, 1, 102), 'libswscale': (10, 1, 102), 'libswresample': (7, 1, 102)}`
- Embedded FFmpeg configure string (from `.venv/lib/python3.14/site-packages/av.libs/libavutil-8f0ab4ee.so.61.1.102`, `--prefix=` ... NUL):
  ```
  --prefix=/tmp/vendor --disable-programs --disable-doc --disable-libxml2 --disable-lzma --disable-libtheora --disable-libfreetype --disable-libfontconfig --disable-libbluray --disable-libopenjpeg --disable-mediafoundation --enable-version3 --enable-alsa --enable-gnutls --enable-libdav1d --enable-libmp3lame --enable-libopus --enable-libsvtav1 --enable-libvmaf --enable-libvpx --enable-libwebp --enable-libxcb --enable-zlib --enable-libx265 --enable-libx264 --enable-nvenc --enable-nvdec --enable-amf --enable-libvpl --disable-encoder='avui,dca,mlp,opus,s302m,sonic,sonic_ls,truehd' --disable-decoder=sonic --disable-libjack --disable-indev=jack --disable-filter=gfxcapture
  ```
- Capability counts from the installed wheel (`av.codec.codecs_available` / `Codec(name,'r'/'w')` / `av.format.formats_available` / `av.filter.filters_available` / `av.bitstream_filters_available`):
  - codecs total: 553
  - decoders: 535
  - encoders: 204
  - formats: 418
  - filters: 455
  - bitstream filters: 50
  - muxers (is_output): 187, demuxers (is_input): 372 (from format metadata)
  - video decoders/encoders: 302/120, audio decoders/encoders: 211/73, subtitle decoders/encoders: 22/11
  - hardware configs reported by codecs: 66 (includes nvenc/nvdec/qsv/amf entries present in codec list)

### Desktop bundled shared libs (`av.libs/`, 30 files, total 105,096,862 bytes)

| File | Bytes |
|---|---:|
| libSvtAv1Enc-cc8e453e.so.4.2.0 | 7,145,401 |
| libXau-154567c4.so.6.0.0 | 2,100,545 |
| libasound-c7818c60.so.2.0.0 | 1,164,081 |
| libavcodec-d61378e8.so.63.1.102 | 19,103,305 |
| libavdevice-c9c4901c.so.63.1.102 | 129,625 |
| libavfilter-6a4661f8.so.12.1.102 | 5,483,081 |
| libavformat-7f5186bf.so.63.1.102 | 3,042,217 |
| libavutil-8f0ab4ee.so.61.1.102 | 1,130,217 |
| libdav1d-0fe430b9.so.7.0.0 | 2,079,641 |
| libdrm-b0291a67.so.2.4.0 | 2,105,249 |
| libgmp-8c6c054f.so.10.5.0 | 513,313 |
| libgnutls-e2125fb5.so.30.42.0 | 2,356,633 |
| libhogweed-e2118ea2.so.7.0 | 329,841 |
| libnettle-6eb03162.so.9.0 | 378,345 |
| libopus-114e2b1a.so.0.11.1 | 434,929 |
| libsharpyuv-48a062bd.so.0.1.2 | 47,753 |
| libswresample-d0a74e06.so.7.1.102 | 154,513 |
| libswscale-cd7831fd.so.10.1.102 | 2,166,929 |
| libunistring-09f6121d.so.5.2.1 | 2,038,697 |
| libvmaf-258f7447.so.3.2.0 | 1,542,193 |
| libvpl-e4e9cae8.so.2.16 | 430,097 |
| libvpx-e67815b1.so.12.1.0 | 2,346,625 |
| libwebp-0c5118d0.so.7.2.0 | 749,289 |
| libwebpmux-e1880640.so.3.1.2 | 60,289 |
| libx264-d6533a8d.so.165 | 2,179,377 |
| libx265-eebb7db1.so.217 | 20,686,929 |
| libXau-154567c4.so.6.0.0 | 2,100,545 |
| libxcb-5ddf6756.so.1.1.0 | 6,311,241 |
| libxcb-shape-7716c890.so.0.0.0 | 6,294,609 |
| libxcb-shm-0be6dfbf.so.0.0.0 | 6,294,209 |
| libxcb-xfixes-6de855b8.so.0.0.0 | 6,297,689 |

Notes: this is the Linux x86_64 manylinux wheel payload (shared libs vendored in `av.libs`). It is large (~105 MB libs) and includes desktop-only capture/HW stacks (alsa, xcb/x11, vpl, nvenc/nvdec/amf enablement, gnutls stack).

### Desktop codec/feature signals (from configure + codec names)

- External codecs/libs enabled: gnutls, libdav1d, libmp3lame, libopus, libsvtav1, libvmaf, libvpx, libwebp, libxcb, zlib, libx264, libx265, libvpl. (Also `--enable-alsa`, `--enable-nvenc --enable-nvdec --enable-amf`.)
- Explicitly disabled: libxml2, lzma, libtheora, libfreetype, libfontconfig, libbluray, libopenjpeg, mediafoundation, libjack, indev jack, filter gfxcapture, some encoders/decoder.
- Notably present in desktop wheel names: `libsvtav1` encoder, `h264_nvenc/hevc_nvenc/av1_nvenc`, `h264_qsv/hevc_qsv/h264_amf/hevc_amf` codec entries (hardware-dependent runtime usability), `libx264`, `libx265`, `libvpx` (VP8/VP9), `libopus`, `libmp3lame`, `libdav1d`, `libwebp`.
- Notably absent by configure: libfreetype/libfontconfig (so no ffmpeg drawtext/fontconfig integration), libass is also not enabled; libaom not enabled; mbedtls not enabled (gnutls used instead).

## 3. Upstream desktop build definition (PyAV-Org/pyav-ffmpeg)

Evidence (cloned/read from upstream repo; also visible on GitHub PyAV-Org/pyav-ffmpeg):

- Repo: `https://github.com/PyAV-Org/pyav-ffmpeg` (README: "Binary builds of FFmpeg for the PyAV project", Linux/macOS/Windows; no Android target).
- Release tags show FFmpeg 9.0.2 build tags exist: `9.0.2-1..9.0.2-4` (and later `9.1-*`). Current `main` `scripts/pkg.py` points to:
  - `ffmpeg_package = Package(name="ffmpeg", source_url="https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz", sha256="1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433")`
  - so the *build script shape* is current main; exact FFmpeg version is selected by the package pin (9.0.2 tags exist in the same repo history).
- `scripts/build-ffmpeg.py` (the build definition) sets FFmpeg configure args (Linux/macOS/Windows):
  - disables: programs/doc/libxml2/lzma/libtheora/libfreetype/libfontconfig/libbluray/libopenjpeg/(mediafoundation on non-Windows)
  - enables: version3, alsa (Linux), gnutls (Linux), libass, libdav1d, libmp3lame, libopus, libsvtav1, libvmaf, libvpx, libwebp, libxcb (Linux), zlib
  - adds: libx265 always; libx264 except 32-bit ARM; nvenc/nvdec when CUDA path selected; amf when selected; libvpl when selected; videotoolbox/audiotoolbox on macOS
  - disables: `--disable-encoder=avui,dca,mlp,opus,s302m,truehd --disable-libjack --disable-indev=jack --disable-filter=gfxcapture`
- `scripts/pkg.py` (external library source-of-truth pins for the pyav-ffmpeg build) includes:
  - gnutls 3.8.14 (+ gmp/unistring/libtasn1/nettle), bwlame 4.1.0, opus 1.6.1, dav1d 1.5.5, SVT-AV1 v4.3.0, libvpx 1.17.0, libwebp 1.6.0, vmaf 3.2.1, x264 0480cb05..., x265 4.3
  - libass stack: freetype 2.15.0, fribidi 1.0.18, harfbuzz 15.2.0, libunibreak 8.0.1, libass 0.17.5 (built as deps; ffmpeg enables libass but disables libfreetype/libfontconfig at ffmpeg configure level)
  - alsa-lib 1.2.16.1, nv-codec-headers n13.0.19.1, AMF headers v1.5.3, libvpl 2.17.0, nasm 3.02
- `patches/ffmpeg.patch` (used by pyav-ffmpeg): moves x264/x265 to EXTERNAL_LIBRARY_VERSION3_LIST in configure and contains small riscv asm fixups (not relevant to Android arm64/x86_64/armv7). No Android-specific patches.
- CI/workflow (`.github/workflows/build-ffmpeg.yml`): builds desktop targets (macOS arm64/x86_64, Linux x86_64/aarch64, Windows x86_64/arm64, cross manylinux/musllinux armv7l/ppc64le/riscv64) via cibuildwheel; no Android job.

Implication: PyAV desktop wheels are built from PyAV-Org/pyav-ffmpeg's own script/pin system (not ffmpeg-android-maker). The configure string in the installed av wheel matches this family (gnutls, svtav1, vmaf, alsa, xcb, nvenc/nvdec/amf, vpl, disable libass's fontconfig/freetype integration but ffmpeg enables libass in script? note: configure string shows --disable-libfreetype --disable-libfontconfig and does NOT show --enable-libass; but build-ffmpeg.py appends --enable-libass — this means the actual desktop wheel's embedded config may differ from current main by version/build path; the authoritative local fact is the embedded configure string above).

## 4. Current Android pipeline (this repo)

### Source-of-truth pins (`scripts/wrap_pins.py`)
- FFmpeg: `9.0.2` (`FFMPEG_URL=https://www.ffmpeg.org/releases/ffmpeg-9.0.2.tar.xz`, SHA256 `8c3850...`)
- ffmpeg-android-maker: `https://github.com/Javernaut/ffmpeg-android-maker` commit `dd72b161ae5c759fd25a5cab971a3ff710f0bdba`
- NDK: `r27c`
- CMake: `cmake==3.31.6` (pinned because CMake 4 rejects x265 4.1 cmake policy/min version)
- mobile-forge: `https://github.com/flet-dev/mobile-forge` commit `d2cb18b58226d958a2efa25bcbe126ce7a8ab19c`
- Python: `3.14`, Android API level: `24`
- ABIs: `arm64-v8a, armeabi-v7a, x86_64`
- FAM_ARGS (the hand-curated component set):
  - `--source-tar=9.0.2 --android-api-level=24 --enable-all-gpl --enable-libaom --enable-libdav1d --enable-libmp3lame --enable-libopus --enable-libvpx --enable-libwebp --enable-libfreetype --enable-libfribidi --enable-mbedtls`
- REQUIRED_CONFIGURE_TOKENS gate: `libx264, libx265, libvpx, libaom, libmp3lame, libopus, libdav1d, libwebp, libfreetype, libfribidi, mbedtls`
- WHEEL_BUILD_TAG = `1`

### Build stages
- `scripts/build_ffmpeg_android.sh`: downloads pinned NDK (if needed), clones/checks out pinned FAM commit, applies `scripts/fam_fixes.py` (mbedtls cd layout fix), installs pinned CMake 3.31.6 in a venv, runs `./ffmpeg-android-maker.sh $FAM_ARGS --target-abis=...`, stamps build by pins hash.
- `scripts/fam_fixes.py`: only fix is mbedtls build.sh `cd mbedtls-${MBEDTLS_VERSION}` -> layout-agnostic `cd` (because FAM download clones tag into `${MBEDTLS_VERSION}` while build.sh cds into `mbedtls-${MBEDTLS_VERSION}`).
- `scripts/build_flet_libffmpeg_wheel.py`: packages one per-ABI `make install` prefix into `flet_libffmpeg-9.0.2-<tag>-py3-none-android_24_<abi>.whl`. Validates ELF (16 KiB align for 64-bit, 4 KiB for 32-bit), no textrel, SONAME==filename, DT_NEEDED only allowed libs, embedded configure contains `--enable-gpl` and every REQUIRED_CONFIGURE_TOKEN, and FFmpeg version bytes present. Writes relocatable pkg-config files.
- `scripts/build_av_android_wheels.sh`: clones pinned mobile-forge, copies local recipe fork `scripts/mobile-forge/recipes/av/` into forge, seeds built `flet_libffmpeg` wheels into forge dist, runs `forge android av` (Python 3.14), copies resulting `av-*.whl` out.
- `scripts/mobile-forge/recipes/av/meta.yaml`: av `19.0.2`, build number 1, patches `mobile.patch`, `requirements.host: flet-libffmpeg ==9.0.2`.
- `scripts/mobile-forge/recipes/av/patches/mobile.patch`: iOS-only preload shim for FFmpeg dylibs in `av/__init__.py` (no-op on Android/desktop); does not change codec behavior.
- `scripts/elf_tools.py`: minimal ELF DT_NEEDED/SONAME/align/textrel inspection.
- `scripts/generate_third_party_sources.py`: generates `THIRD-PARTY-SOURCES.md` from `wrap_pins.py` payload components and pinned URLs/SHAs.

### CI (`.github/workflows/build-all.yml`)
- Job `android-wheels`: installs nasm/ninja-build/meson/autoconf/automake/libtool/pkg-config; caches `.wrap-work/ffmpeg-android-maker/build/ffmpeg` keyed by `hashFiles('scripts/wrap_pins.py')`; runs `build_ffmpeg_android.sh`; packages `flet_libffmpeg` wheels; builds `av` wheels via mobile-forge; audits one ffmpeg wheel + one av wheel per ABI and required libav*.so members.
- APK/AAB jobs download `android-wheels` artifact, set `PIP_FIND_LINKS=${{ github.workspace }}/wheels`, and build with `uv run flet build apk/aab ... --split-per-abi`.

### Other docs
- `docs/full-ffmpeg-plan.md`: states "1:1 av wrap" goal but also describes Phase 1 as "full FFmpeg AV on the full mobile FFmpeg" while the actual pins are a lean hand-curated set; contains stale/conflicting text (e.g. mentions svt-av1/vorbis/TLS earlier but also says lean set later).
- `docs/ffmpeg-capability-gaps.md`: explicitly documents current Android lean component set and open gaps (libass/subtitles, rav1e, mediacodec/vulkan/opencl, etc.). It also contains stale entries (lists libspeex/libtwolame/libbluray/libxml2 in third-party table but `wrap_pins.FAM_ARGS`/`PAYLOAD_COMPONENTS` do not include them now).
- `THIRD-PARTY-SOURCES.md` generated form currently matches wrap_pins (13 payload components) — but committed/generated content can drift when pins change; generator is the source.

## 5. Exact delta: desktop (PyAV wheel) vs current Android (FAM/wrap)

| Dimension | Desktop PyPI av 19.0.2 wheel (measured) | Android current wrap (measured from pins/scripts) | Parity status |
|---|---|---|---|
| FFmpeg version | 9.0.2 (`av.ffmpeg_version_info`) | 9.0.2 (`wrap_pins.FFMPEG_VERSION`) | Same |
| libav* versions | avutil 61.1.102 avcodec 63.1.102 avformat 63.1.102 avdevice 63.1.102 avfilter 12.1.102 swscale 10.1.102 swresample 7.1.102 | Expected same FFmpeg 9.0.2 (not built locally here; build script packages FFmpeg 9.0.2) | Same by source version (must be gate-verified) |
| Build definition source | PyAV-Org/pyav-ffmpeg scripts (`build-ffmpeg.py` + `pkg.py`) | ffmpeg-android-maker scripts + local `FAM_ARGS` in `wrap_pins.py` | Different (root cause) |
| FFmpeg source packaging | pyav-ffmpeg uses ffmpeg 9.1 on main now; 9.0.2 tags exist; desktop wheel is 9.0.2 | FAM downloads ffmpeg 9.0.2 tarball (SHA256 pinned) | Same version, different builder |
| TLS | gnutls (`--enable-gnutls`) | mbedtls (`--enable-mbedtls`) | Different backend (both provide TLS; capability differs by backend/features) |
| x264 / x265 | enabled | enabled (`--enable-all-gpl`) | Same |
| VP8/VP9 (libvpx) | enabled | enabled | Same |
| AV1 decode (dav1d) | enabled | enabled | Same |
| AV1 encode (SVT-AV1) | enabled (`--enable-libsvtav1`) | not enabled (no svtav1 in FAM_ARGS) | **Missing on Android** |
| AV1 encode (libaom) | not enabled (no --enable-libaom) | enabled (`--enable-libaom`) | **Extra on Android vs desktop** |
| MP3 encode (lame) | enabled | enabled | Same |
| Opus | enabled | enabled | Same |
| Vorbis | not enabled as external lib; ffmpeg native vorbis decode still present | no libvorbis/libogg; native vorbis decode present (per docs) | Similar (no external vorbis encoder on either) |
| WebP | enabled | enabled | Same |
| VMAF | enabled (`--enable-libvmaf`) | not enabled | **Missing on Android** |
| libass/subtitles | ffmpeg configure in desktop wheel has no libass/freetype/fontconfig enabled (string shows disabled freetype/fontconfig; no libass token) | freetype/fribidi enabled; libass not enabled | Different (desktop lacks drawtext/libass; Android has drawtext primitives but not libass) |
| Fontconfig/freetype drawtext | freetype/fontconfig disabled in desktop configure | freetype+fribidi enabled | **Android extra / desktop missing** |
| ALSA | enabled | not enabled | Platform-appropriate delta |
| X11/xcb capture | enabled (`--enable-libxcb`) | not enabled | Platform-appropriate delta |
| NVENC/NVDEC | enabled | not enabled | Platform-appropriate delta |
| AMF | enabled | not enabled | Platform-appropriate delta |
| Intel VPL/QSV | enabled (`--enable-libvpl`) | not enabled | Platform-appropriate delta |
| MediaCodec/Android HW | n/a on Linux desktop | not enabled in current FAM args | Android missing possible platform HW accel (also PyAV runtime limits) |
| zlib | enabled (`--enable-zlib`) | not explicitly set in FAM args (FAM/FFmpeg may autodetect) | Unknown/likely different |
| version3 | enabled | not explicitly set | Different flag |
| disable-encoder list | disables avui,dca,mlp,opus,s302m,sonic,sonic_ls,truehd | none explicit in FAM args | **Desktop more restricted for some encoders** |
| disable-decoder | sonic disabled | none explicit | Different |
| disable-indev/filter jack/gfxcapture | disabled | not specified | Different |
| Programs/docs | disabled | FAM defaults (not explicitly same flags) | Different/unknown |
| Shared/static packaging | desktop wheel bundles shared libs in `av.libs` | FAM builds shared libav*.so; external codecs static-folded into libav*.so; packaged as `flet_libffmpeg` wheel | Same shape goal, different mechanism |
| Python wheel tag | `cp312-abi3-manylinux_2_28_x86_64` | `py3-none-android_24_<abi>` for flet-libffmpeg; av Android wheel tags come from mobile-forge/forge (ABI-specific Android tags) | Platform-specific (expected) |
| Patches | pyav-ffmpeg carries `patches/ffmpeg.patch` (x264/x265 version3 licensing classification + riscv asm fix) for its build; no local app patch | `scripts/fam_fixes.py` patches pinned FAM mbedtls build.sh (local patch/workaround). `mobile.patch` patches av iOS preload only. | **Local FAM patch exists (must eliminate)** |
| Size | av.libs total ~105.1 MB (Linux x86_64 desktop, includes many desktop deps) | not built in this environment; expected much smaller per ABI because few external shared deps and static-folded codecs, but unmeasured here | Unknown (needs CI artifact measurement) |

### What this means for "exact same engine"

The current Android build is **not** the same engine as desktop:
- Missing vs desktop: `libsvtav1`, `libvmaf`, `gnutls` (uses mbedtls instead), `alsa`, `libxcb`, `libvpl`, `nvenc/nvdec/amf` enablement, `zlib/version3` explicitness, desktop's explicit disable list.
- Extra/different vs desktop: `libaom` (desktop has no libaom but has svtav1), `libfreetype+libfribidi` (desktop disables freetype/fontconfig), mbedtls instead of gnutls.
- Component/option selection is hand-curated in `wrap_pins.py`, so drift is guaranteed.

## 6. Feasibility / best path to one source of truth

### Non-negotiable interpretation of the rule

"Exact same engine" cannot literally mean identical OS hardware backends. Android cannot have ALSA/XCB/NVENC/AMF/V4L2 desktop capture in the same way; Linux desktop cannot have MediaCodec JNI bridges. A defensible parity contract is:

- Same FFmpeg release/version and same PyAV version.
- Same codec/filter/format/bitstream-filter/encoder/decoder/muxer/demuxer capability set (the user-visible engine surface).
- Same external codec libraries except where a library is fundamentally unavailable on a target; any unavoidable delta is explicit, measured, and minimal (ideally only OS device/hwaccel backends).
- Same configure-level behavior for codecs/filters (disable/enable lists) derived from one machine-readable definition.
- No hand-picked second list, no local source patches.

### Option A (recommended): one cross-platform FFmpeg build definition, used for both Android and desktop

Create a single "engine manifest" in this repo (or a tiny forked builder repo pinned by commit) that defines:
- FFmpeg version + SHA256
- external library versions/URLs/SHAs
- one FFmpeg configure token set (codec/filter/bsf/encoder/decoder/protocol policy)
- one external-library set
- per-platform *backend adapters* only for unavoidable OS differences (TLS backend choice if needed, hwaccel/device backends)

Then:
- **Android**: build FFmpeg from that manifest with NDK cross-compilation (can reuse ffmpeg-android-maker *as harness code* only if driven entirely by generated args from manifest; better: a small NDK CMake/autotools builder that consumes the same manifest to avoid FAM's own opinions/patches).
- **Desktop**: stop using PyPI prebuilt `av` wheel for release parity; build `av` wheel(s) against FFmpeg built from the same manifest (or build FFmpeg via pyav-ffmpeg scripts but fed by the same manifest). Package into the app environment / wheel cache.
- **PyAV binding**: pin one `av` source version (19.0.2 now) and build it against that same FFmpeg on every platform.

Why this fits the rule:
- One manifest => one bump updates FFmpeg+libs+av together.
- No hand-maintained Android `FAM_ARGS` list separate from desktop.
- Can eliminate local patches by pinning upstream commits that include fixes / carrying patches only as upstream PRs (but local patch files violate rule; so only "no patch" or "change upstream pin/fork" are allowed).

Main work/risk:
- Need an Android-capable builder for the full dependency graph used by desktop (x264/x265/vpx/aom/dav1d/opus/mp3lame/webp/svtav1/vmaf/gnutls-or-mbedtls, plus gmp/nettle/unistring/etc for gnutls; or choose one TLS backend that works everywhere).
- Need to produce desktop `av` wheels too (CI matrix) instead of consuming PyPI binary.
- SVT-AV1/x265/vmaf builds are heavier on Android; but feasible.

### Option B: make FAM follow PyAV's desktop definition exactly (generate config, no hand list)

Use PyAV-Org/pyav-ffmpeg as the semantic source of truth for FFmpeg component policy, then generate ffmpeg-android-maker arguments/build scripts from it.

Problems:
- FAM does not support every lib in pyav-ffmpeg set (no svtav1 recipe in inspected scripts; no gnutls recipe, has mbedtls; no vmaf recipe; no libass/harfbuzz/fontconfig/libunibreak chain; no nv/vpl/alsa/xcb on Android and some not applicable). Would require extending FAM with new recipes and still risk FAM-specific behavior.
- ffmpeg-android-maker currently has the mbedtls dir-name bug at pinned commit; master inspected still has the same `cd mbedtls-${MBEDTLS_VERSION}` / clone `${MBEDTLS_VERSION}` mismatch. So "bump FAM" alone does not remove patch.
- Still two build systems (FAM for Android, pyav-ffmpeg for desktop) = drift risk unless generated from one manifest.

Verdict: only acceptable as an interim harness if FAM is treated as dumb executor and every argument/lib set is generated from the manifest; but it does not solve missing recipes or the no-patch rule cleanly.

### Option C: use current lean Android config for both desktop and Android (single local build definition)

Build desktop FFmpeg/av from the same lean config now used for Android.

Problems:
- Violates "same as av/PyAV engine" if interpreted as PyPI av parity; it would make desktop less capable than current PyPI av (drops svtav1/vmaf/gnutls/alsa/xcb/hwaccel enablement etc.). Also removes capabilities users already have on desktop.
- Easier mechanically, but wrong direction for parity with PyAV's full engine.

Verdict: reject for the stated rule.

### Recommendation (primary)

**Option A with a manifest-driven builder, using PyAV's build definition as the baseline and making Android match it.**

Concretely:
1. Add `packaging/engine_manifest.(json|py)` as the single source of truth: FFmpeg version/SHA, av version, Python ABI target, external lib pins, and canonical configure token groups.
2. Base the manifest on PyAV-Org/pyav-ffmpeg `scripts/pkg.py` + `scripts/build-ffmpeg.py` for FFmpeg 9.0.2 / av 19.0.2 (the version pair already used). Import or vendor-pin that definition by upstream commit hash (no local edits).
3. Build FFmpeg for Android with NDK using the same manifest. Prefer a small in-repo builder (bash/python) that runs autotools/CMake per dep with NDK toolchain, over FAM, because FAM currently needs a local patch and lacks recipes for SVT-AV1/VMAF/GnuTLS stack/libass stack. If FAM is retained, it must be forked/pinned to a commit that contains the mbedtls fix and missing recipes — but that becomes "our fork", which is also maintenance.
4. Build `av` wheels for Android via mobile-forge against that FFmpeg (same as now) and build desktop `av` wheels against same FFmpeg (new CI job) instead of using PyPI binary.
5. Delete `FAM_ARGS` hand-list; generate any builder args from manifest.
6. Add parity gates that compare desktop-built and Android-built engine inventories.

## 7. Android packaging / mobile-forge integration

- `flet-libffmpeg` wheel format is already correct for Flet/mobile-forge consumption: `py3-none-android_24_<abi>.whl` containing `opt/lib/libav*.so` + headers + pkg-config (`scripts/build_flet_libffmpeg_wheel.py`).
- `av` Android wheels are built by mobile-forge against the host `flet-libffmpeg` wheel (`scripts/build_av_android_wheels.sh` copies recipe into forge, seeds dist, runs `forge android av`).
- Local recipe fork (`scripts/mobile-forge/recipes/av/meta.yaml`) is currently needed for:
  - pinning `av==19.0.2` and `flet-libffmpeg ==9.0.2` (upstream recipe pins `==8.1.3`).
  - including iOS preload `mobile.patch`.
- Upstream mobile-forge av recipe (fetched from `flet-dev/mobile-forge` main) is the same structure but version-pinned to older FFmpeg (`flet-libffmpeg ==8.1.3`) and same mobile.patch concept; therefore local fork remains necessary until upstream is updated to 9.0.2.
- Python/ABI constraint: app requires Python 3.14 (`pyproject.toml requires-python >=3.14`, `.github/workflows/build-all.yml` uses `uv` + Python 3.14 and passes `--python-version 3.14` to `flet build apk`). mobile-forge build uses pinned Python version (`wrap_pins.PYTHON_VERSION = "3.14"`). Android `av` wheels must be built for the same Python minor/ABI family expected by Flet's Android Python runtime (3.14). `abi3` is not the Android packaging contract here; Flet/mobile-forge produces per-ABI Android wheels.
- `extract_packages = ["av"]` in `pyproject.toml` is required so flet extracts av package.

## 8. Patches: eliminate them

| Patch/workaround | Current state | How to eliminate |
|---|---|---|
| `scripts/fam_fixes.py` mbedtls cd mismatch (`cd mbedtls-${MBEDTLS_VERSION}` vs clone into `${MBEDTLS_VERSION}`) | Needed for pinned FAM commit `dd72b161...`; inspected FAM master still contains the same mismatch (`scripts/mbedtls/build.sh` still `cd mbedtls-${MBEDTLS_VERSION}`, download.sh still clones to `$MBEDTLS_VERSION`). | Do not patch FAM locally. Either (preferred) drop FAM and use manifest-driven NDK builder; or carry a forked FAM commit that fixes the issue and pin that fork commit in manifest (no local runtime patch script). If keeping FAM, fix upstream and bump pin. |
| `scripts/mobile-forge/recipes/av/patches/mobile.patch` (iOS dylib preload) | In local fork; no-op on Android/desktop. Not needed for Android parity. | Keep only in iOS build path if/when iOS is shipped; remove from Android-focused parity path or upstream into mobile-forge recipe if accepted. Not an FFmpeg/codec parity patch. |
| pyav-ffmpeg `patches/ffmpeg.patch` (x264/x265 version3 configure classification + riscv asm) | Upstream PyAV build uses it; not in our local repo. | Treat as part of pinned upstream pyav-ffmpeg commit when using that builder. No local copy. |

## 9. Verification / parity gate design

A parity gate must be automatic and fail on drift. It should compare an **inventory JSON** emitted by the same probe code for each artifact.

### Inventory (per platform artifact)

Collect and store as JSON:
- `av.__version__`
- `av.ffmpeg_version_info`
- `av.library_versions` (all libav* versions)
- FFmpeg configure string (embedded in libavutil or reported by builder metadata)
- configure tokens normalized into sets (enabled libs, disabled encoders/decoders/filters/indevs/outdevs/protocols, `--enable-*`/`--disable-*`)
- codec inventory: from `av.codecs_available` split into decoder/encoder by attempting `Codec(name,'r'/'w')`; record type/audio/video/subtitle/other
- formats: `av.formats_available` plus per-format muxer/demuxer flags and extensions
- filters: `av.filter.filters_available`
- bitstream filters: `av.bitstream_filters_available`
- `av.codec.hwaccel`/`hwdevices_available` (platform-expected delta allowlist)
- encoder option schemas for representative codecs (`libx264`,`libx265`,`libvpx_vp8`,`libvpx_vp9`,`libaom-av1`/`libsvtav1` depending on chosen baseline, `aac`,`libmp3lame`,`libopus`,`gif`)
- selected protocol presence (https/tls/file/pipe/hls/dash)

### Gate rules

1. **Must be identical** across desktop and all Android ABIs:
   - `av.__version__`, FFmpeg version, libav* version tuple set.
   - encoder/decoder codec name sets (by type), format set, filter set, bitstream filter set.
   - external codec library token set for codec libs (x264,x265,vpx,aom/dav1d/svtav1/mp3lame/opus/webp/vmaf/...) as decided by manifest.
   - disabled encoder/decoder/filter lists.

2. **Allowed platform deltas (explicit allowlist only)**:
   - hardware/OS backends: nvenc/nvdec/amf/vpl/qsv/videotoolbox/audiotoolbox/mediacodec/v4l2/alsa/xcb/jack/fbdev/android camera — only where platform cannot support.
   - TLS backend only if unavoidable; prefer same backend everywhere (mbedtls or gnutls) to avoid subtle HTTPS differences.
   - wheel tags / packaging names.

3. **Fail on unallowlisted delta** with a diff table in CI artifacts.

4. **APK/device check** (CI/emulator or manual):
   - install APK, run app's Engine Self-Test (`src/core/engine_probe.py` + Settings self-test path) and export report.
   - compare report JSON to desktop reference JSON using same allowlist.

### How to make source-of-truth automatic

- The manifest file is the only input. Builder scripts read it; they must not accept codec lists from CLI except ABI/output path.
- `wrap_pins.py` should be replaced or generated from the manifest so CI hash/cache keys still work (`pins_hash()` equivalent).
- A test (`tests/` + CI step) loads manifest and asserts builder args / wheel metadata / probe inventory match manifest.

## 10. Concrete file-level plan

### Phase 0 — decide parity baseline (one-time, explicit)
- Pick baseline = PyAV 19.0.2 + FFmpeg 9.0.2 + pyav-ffmpeg build policy (current desktop behavior) *except* normalize platform-only backends/TLS into an explicit allowlist.
- Record decision in `docs/research/code/packaging-parity.md` (this file) and a new manifest.

### Phase 1 — manifest + inventory
- Add `packaging/engine_manifest.json` (or `.py`) with: av version, ffmpeg version+sha256, external lib pins (sourced from pyav-ffmpeg pkg.py), configure token groups, allowlisted platform deltas.
- Add `scripts/engine_inventory.py` (or extend `scripts/ability_report.py` / `src/core/engine_probe.py`) to emit JSON inventory.
- Add `tests/test_engine_parity_manifest.py` to assert no hand-curated second list exists outside manifest.

### Phase 2 — replace Android hand list
- Delete `FAM_ARGS`/`REQUIRED_CONFIGURE_TOKENS` hand list from `scripts/wrap_pins.py`; keep only versions/hashes/URLs and load codec policy from manifest.
- Replace/reshape `scripts/build_ffmpeg_android.sh` to build from manifest. Preferred: new `scripts/build_ffmpeg_android.py|sh` that drives NDK builds for each dep using manifest pins (no FAM patch). If FAM retained temporarily, generate args from manifest and pin a forked FAM commit with mbedtls fix (no local `fam_fixes.py`).
- Delete `scripts/fam_fixes.py` once FAM patch is unnecessary.
- Update `scripts/build_flet_libffmpeg_wheel.py` validation to read required tokens from manifest (not hardcoded constant).
- Keep `scripts/build_av_android_wheels.sh` but make version pins come from manifest.

### Phase 3 — desktop parity build
- Add CI job to build FFmpeg+av desktop wheel(s) from the same manifest (Linux first; macOS/Windows optional). Do not consume PyPI `av` binary for release artifacts.
- Adjust `pyproject.toml` dependency strategy: keep `av>=19.0.2` for dev, but release CI installs local built wheels (`PIP_FIND_LINKS`/wheel artifact) for both desktop packaging and Android.

### Phase 4 — CI wiring
- `.github/workflows/build-all.yml`:
  - add `engine-inventory-desktop` job (build/reference inventory)
  - change `android-wheels` to build from manifest
  - add parity compare step (desktop inventory vs Android wheel inventory per ABI; fail on unallowlisted delta)
  - cache keys include manifest hash
- `scripts/generate_third_party_sources.py`: read component list/versions from manifest.
- Update `THIRD-PARTY-SOURCES.md`, `docs/ffmpeg-capability-gaps.md`, `docs/full-ffmpeg-plan.md` to reflect generated/manifest-driven reality.

### Phase 5 — cleanup
- Remove stale docs claiming "lean hand-curated FAM_ARGS" once manifest is authoritative.
- Remove local recipe fork only if upstream mobile-forge accepts bump to 19.0.2/9.0.2; otherwise keep fork but generate its version fields from manifest.

## 11. Risks / effort

- **High:** building the full desktop dependency graph for Android NDK (svtav1, vmaf model embedding, gnutls+gmp/nettle stack, libass+harfbuzz/fontconfig/font stack, x265 asm/CMake quirks). This is the main effort.
- **High:** libass/font stack on Android (harfbuzz/fontconfig/expat) and font discovery semantics differ from desktop.
- **Medium:** TLS backend parity (gnutls vs mbedtls). GnuTLS has many deps; mbedtls is simpler on Android but differs from desktop wheel.
- **Medium:** desktop hardware backends (nvenc/amf/vpl/alsa/xcb) are naturally absent on Android; gate must allowlist them explicitly without hiding codec drift.
- **Medium:** building desktop `av` wheels in CI (replacing PyPI binary) adds matrix/time.
- **Low:** av mobile-forge recipe bump is straightforward (already forked).
- **Policy risk:** enabling GPL components means GPL combined distribution obligations are already present; source-offer flow exists (`THIRD-PARTY-SOURCES.md`, LICENSES). Keep it.

## 12. What can be validated locally now

- Inventory/probe logic against current desktop `.venv` wheel (done).
- Manifest schema tests / "no second list" static tests.
- Wheel packaging validation code (`build_flet_libffmpeg_wheel.py` ELF/configure checks) by unit tests with synthetic blobs.
- CI workflow lint/review.

## 13. What requires CI / device

- Actual Android FFmpeg cross-build for all ABIs.
- `av` Android wheel build via mobile-forge.
- APK/AAB packaging and install.
- On-device Engine Self-Test and inventory export.
- Desktop wheel build matrix (if adopted).

## 14. Evidence index (files/URLs)

Local files:
- `scripts/wrap_pins.py` (pins, FAM_ARGS, required tokens, payload components)
- `scripts/build_ffmpeg_android.sh` (FAM clone/patch/build flow)
- `scripts/fam_fixes.py` (mbedtls cd patch)
- `scripts/build_flet_libffmpeg_wheel.py` (wheel packaging/validation)
- `scripts/build_av_android_wheels.sh` (mobile-forge av build)
- `scripts/mobile-forge/recipes/av/meta.yaml`
- `scripts/mobile-forge/recipes/av/patches/mobile.patch`
- `scripts/elf_tools.py`
- `scripts/generate_third_party_sources.py`
- `.github/workflows/build-all.yml`
- `pyproject.toml`
- `docs/full-ffmpeg-plan.md`
- `docs/ffmpeg-capability-gaps.md`
- `THIRD-PARTY-SOURCES.md`
- `src/core/engine_probe.py` (capability schema/probe design)
- `scripts/ability_report.py`, `docs/ability-matrix.md` (ability gate pattern)

Installed desktop wheel (measured):
- `.venv/lib/python3.14/site-packages/av-19.0.2.dist-info/WHEEL`
- `.venv/lib/python3.14/site-packages/av-19.0.2.dist-info/METADATA`
- `.venv/lib/python3.14/site-packages/av.libs/*` (sizes listed above)
- `.venv/lib/python3.14/site-packages/av.libs/libavutil-8f0ab4ee.so.61.1.102` (configure string)

Upstream references (inspected):
- PyAV-Org/pyav-ffmpeg repo: `https://github.com/PyAV-Org/pyav-ffmpeg` (cloned to /tmp for inspection)
  - `scripts/build-ffmpeg.py` (FFmpeg configure/build policy)
  - `scripts/pkg.py` (FFmpeg 9.1 on main; external library pins/versions/SHA256; ffmpeg package URL/SHA)
  - `scripts/cache.py`
  - `.github/workflows/build-ffmpeg.yml`
  - `patches/ffmpeg.patch`
  - release tags include `9.0.2-1..9.0.2-4` (matching FFmpeg 9.0.2 line)
- ffmpeg-android-maker: `https://github.com/Javernaut/ffmpeg-android-maker` pinned commit `dd72b161ae5c759fd25a5cab971a3ff710f0bdba`; master inspected for mbedtls scripts
  - `scripts/mbedtls/download.sh` clones into `${MBEDTLS_VERSION}`
  - `scripts/mbedtls/build.sh` cds into `mbedtls-${MBEDTLS_VERSION}` (mismatch; still present on master as inspected)
- mobile-forge upstream av recipe: `https://github.com/flet-dev/mobile-forge/blob/main/recipes/av/meta.yaml` (pins `flet-libffmpeg ==8.1.3`, av 19.0.2)
- PyAV: `https://github.com/PyAV-Org/PyAV` (metadata/project URL; release supports FFmpeg 9.x)

## 15. Bottom line

The repo already has the right packaging skeleton (pinned versions, wheel builder, mobile-forge integration, CI cache/audit, probe/ability report). The parity failure is caused by a second, hand-curated FFmpeg build definition (`wrap_pins.FAM_ARGS` + FAM behavior) that diverges from PyAV's desktop FFmpeg build. The fix is to make the FFmpeg build definition a single manifest derived from the PyAV/FFmpeg 9.0.2 baseline, generate both Android and desktop builds from it, remove the hand list/local FAM patch, and enforce parity with an inventory diff gate (with an explicit allowlist only for unavoidable OS/hardware backends).  
