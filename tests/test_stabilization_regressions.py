"""Regression pins for the Phase 1 stabilization fixes."""

from __future__ import annotations

import queue
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

import main as main_mod
import services.engine_service as engine_service_pkg
import services.engine_service.ops_container as ops_container
from services.ad_service import AdService
from services.engine_service import extract_frames


def test_progress_sink_routes_to_main_session_queue():
    """main() installs a sink; _emit_progress must not drop into the global queue."""
    sink: queue.Queue = queue.Queue(maxsize=1)
    old = main_mod._PROGRESS_SINK
    main_mod._PROGRESS_SINK = sink
    try:
        job = SimpleNamespace()
        main_mod._emit_progress(job, 0.5, "halfway")
    finally:
        main_mod._PROGRESS_SINK = old
    got_job, pct, message = sink.get_nowait()
    assert got_job is job
    assert pct == 0.5
    assert message == "halfway"


def test_engine_package_exposes_extract_attachments():
    """Package-level re-export listed in __all__ must actually resolve."""
    callable(engine_service_pkg.extract_attachments)


def test_extract_frames_cancel_keeps_unrelated_files(synthetic_media):
    """Cancel must remove only frames written by this call, never the directory."""
    out_dir = Path(synthetic_media.dir) / "frames-cancel"
    out_dir.mkdir(parents=True)
    unrelated = out_dir / "keep-me.txt"
    unrelated.write_text("user file", encoding="utf-8")
    cancel = threading.Event()

    def _cancel_after_first(pct, _message):
        cancel.set()

    with pytest.raises(InterruptedError):
        extract_frames(
            synthetic_media.path,
            str(out_dir),
            count=3,
            on_progress=_cancel_after_first,
            cancel_event=cancel,
        )

    assert unrelated.read_text(encoding="utf-8") == "user file"
    assert sorted(p.name for p in out_dir.iterdir()) == ["keep-me.txt"]


def test_concat_reencode_skips_audio_for_silent_inputs(monkeypatch):
    """A video-only join must not request an audio encoder/stream."""
    captured: dict = {}

    def _fake_run(job, on_progress=None, cancel_event=None):
        captured["job"] = job
        return job.output_path

    monkeypatch.setattr(ops_container, "run_encode_job", _fake_run)
    infos = [
        SimpleNamespace(
            video_stream=SimpleNamespace(fps=30, width=96, height=64),
            audio_stream=None,
        ),
        SimpleNamespace(
            video_stream=SimpleNamespace(fps=30, width=96, height=64),
            audio_stream=None,
        ),
    ]
    ops_container._concat_reencode(
        ["a.mp4", "b.mp4"],
        infos,
        "out.mp4",
        None,
        video_codec="mpeg4",
    )
    job = captured["job"]
    assert [s.kind for s in job.streams] == ["video"]


def test_concat_reencode_uses_first_available_audio(monkeypatch):
    captured: dict = {}

    def _fake_run(job, on_progress=None, cancel_event=None):
        captured["job"] = job
        return job.output_path

    monkeypatch.setattr(ops_container, "run_encode_job", _fake_run)
    infos = [
        SimpleNamespace(
            video_stream=SimpleNamespace(fps=30, width=96, height=64),
            audio_stream=None,
        ),
        SimpleNamespace(
            video_stream=SimpleNamespace(fps=24, width=96, height=64),
            audio_stream=SimpleNamespace(sample_rate=48000, channels=2),
        ),
    ]
    ops_container._concat_reencode(
        ["a.mp4", "b.mp4"],
        infos,
        "out.mp4",
        None,
        video_codec="mpeg4",
    )
    job = captured["job"]
    assert [s.kind for s in job.streams] == ["video", "audio"]
    audio = job.streams[1]
    assert audio.sample_rate == 48000
    assert audio.layout == "stereo"


def test_banner_error_drops_cache_and_respects_retry_cooldown(monkeypatch):
    import services.ad_service as ad_module

    class FakeBanner:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    monkeypatch.setattr(ad_module.fta, "BannerAd", FakeBanner)
    monkeypatch.setattr(ad_module.fta, "AdRequest", lambda **kwargs: SimpleNamespace(**kwargs))
    page = SimpleNamespace(web=False, platform=SimpleNamespace(is_mobile=lambda: True), services=[])
    service = AdService(page)
    service._can_request_ads = True
    service._banners["slot-x"] = object()

    service._on_banner_error("slot-x", SimpleNamespace(data="boom"))

    assert "slot-x" not in service._banners
    assert "slot-x" in service._failed_banner_slots
    assert service.get_banner_control("slot-x").height == 0

    # Once the cooldown passes, the stale timestamp no longer suppresses creation.
    service._failed_banner_slots["slot-x"] = time.time() - (AdService.BANNER_RETRY_COOLDOWN_SEC + 1)
    rebuilt = service.get_banner_control("slot-x")
    assert rebuilt.height == 50
    assert "slot-x" not in service._failed_banner_slots


def test_stale_interstitial_callbacks_are_ignored(monkeypatch):
    """A timed-out/cancelled load must not resurrect readiness."""
    import services.ad_service as ad_module

    callbacks: dict = {}

    class Interstitial:
        def __init__(self, **kwargs):
            callbacks.update(kwargs)

    monkeypatch.setattr(ad_module, "_HAS_ADS", True)
    monkeypatch.setattr(ad_module.fta, "InterstitialAd", Interstitial)
    page = SimpleNamespace(
        web=False,
        platform=SimpleNamespace(is_mobile=lambda: True),
        services=[],
        update=lambda: None,
    )
    service = AdService(page)
    service._can_request_ads = True
    import asyncio

    asyncio.run(service.preload_interstitial())
    assert service.interstitial is not None

    # Simulate invalidation (timeout/clear) then a late on_load callback.
    service._interstitial_token += 1
    service.interstitial = None
    service._interstitial_ready = False
    callbacks["on_load"](None)
    assert service._interstitial_ready is False
