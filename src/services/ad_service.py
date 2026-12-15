"""AdMob advertising service with UMP consent and test unit management.

Follows the canonical voicelm pattern adapted for Flet.
"""

from __future__ import annotations

import asyncio
import contextlib
import inspect
import logging
import time
from collections.abc import Callable
from typing import Any

import flet as ft

from core.constants import (
    ADMOB_BANNER_UNIT_PROD,
    ADMOB_BANNER_UNIT_TEST,
    ADMOB_INTERSTITIAL_UNIT_PROD,
    ADMOB_INTERSTITIAL_UNIT_TEST,
)
from core.state import state

logger = logging.getLogger("AdService")

try:
    import flet_ads as fta

    _HAS_ADS = True
except ImportError:
    _HAS_ADS = False


class AdService:
    """Coordinates Banner and Interstitial ads with Google UMP consent."""

    # test ↔ prod switch — a REAL branch: the flag decides which unit IDs are
    # served, and empty PROD IDs never win. Production is the shipped default.
    USE_TEST_IDS = False
    INTERSTITIAL_COOLDOWN_SEC = 90.0
    INTERSTITIAL_LOAD_TIMEOUT_SEC = 10.0
    BANNER_RETRY_COOLDOWN_SEC = 60.0

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.interstitial: Any | None = None
        self._consent_manager: Any | None = None
        # Fail closed: no ad request may go out before UMP has answered.
        self._can_request_ads: bool = False
        self._interstitial_ready: bool = False
        self._interstitial_loading_at: float = 0.0
        self._interstitial_token: int = 0
        self._banners: dict[str, ft.Control] = {}
        self._failed_banner_slots: dict[str, float] = {}
        self._last_interstitial_time: float = 0.0

    @property
    def banner_unit_id(self) -> str:
        if not self.USE_TEST_IDS and ADMOB_BANNER_UNIT_PROD:
            return ADMOB_BANNER_UNIT_PROD
        return ADMOB_BANNER_UNIT_TEST

    @property
    def interstitial_unit_id(self) -> str:
        if not self.USE_TEST_IDS and ADMOB_INTERSTITIAL_UNIT_PROD:
            return ADMOB_INTERSTITIAL_UNIT_PROD
        return ADMOB_INTERSTITIAL_UNIT_TEST

    def _is_mobile(self) -> bool:
        try:
            return not self.page.web and bool(self.page.platform and self.page.platform.is_mobile())
        except Exception as e:
            logger.debug("Platform detection fallback: %s", e)
            return False

    def _remove_service(self, service: Any) -> None:
        """Remove a service by identity; dataclass equality can match twins."""
        for registered in tuple(self.page.services):
            if registered is service:
                self.page.services.remove(registered)
                break

    def _on_banner_error(self, slot: str, event: Any) -> None:
        logger.warning("Banner %r error: %s", slot, getattr(event, "data", event))
        # Drop the cached wrapper so the next render retries, but respect a
        # short cooldown so a failing network/ad unit isn't hammered.
        self._banners.pop(slot, None)
        self._failed_banner_slots[slot] = time.time()

    def _publish_consent(self) -> None:
        # The observable AdService state is invisible to Flet's change
        # detection, so every consent settle — grant, revoke, or fail-closed —
        # publishes through it and mounted banner slots re-render at once.
        state.ads_ready = self._can_request_ads

    async def gather_consent(self) -> None:
        """Execute Google UMP consent request on mobile platforms."""
        if not _HAS_ADS or not self._is_mobile():
            # Ads never render off-mobile; keep the gate shut regardless.
            self._can_request_ads = False
            self._publish_consent()
            return

        try:
            if self._consent_manager is None:
                self._consent_manager = fta.ConsentManager()
            if not any(s is self._consent_manager for s in self.page.services):
                self.page.services.append(self._consent_manager)
                # A bare list append does not run Service.init(); sync the
                # page before invoking the native consent method.
                self.page.update()

            await self._consent_manager.request_consent_info_update()
            await self._consent_manager.load_and_show_consent_form_if_required()
            self._can_request_ads = await self._consent_manager.can_request_ads()
            logger.info("UMP consent completed, can_request_ads=%s", self._can_request_ads)
        except Exception as exc:
            # Fail closed: without a consent decision we must not request ads
            # (UMP/Play policy) — a failed check cannot grant permission.
            # Code 3 / "Publisher misconfiguration" means the AdMob dashboard
            # has no UMP consent form for this app ID — a dashboard task, not
            # an app bug. Log it at error with the fix so it stops looking
            # like a crash in the terminal.
            msg = str(exc)
            if "failed (3)" in msg or "misconfigur" in msg.lower() or "no form" in msg.lower():
                logger.exception(
                    "UMP consent misconfigured: no consent form for this app ID "
                    "(AdMob → Privacy & messaging → create a UMP form, then "
                    "republish). Ads stay off until then"
                )
            else:
                logger.warning("UMP consent check failed (fail closed, no ads): %s", exc)
            self._can_request_ads = False
        finally:
            self._publish_consent()

    async def show_privacy_options(self) -> None:
        """Show privacy settings form if required by EU/UK regulation."""
        if not _HAS_ADS or not self._is_mobile() or not self._consent_manager:
            return
        try:
            status = await self._consent_manager.get_privacy_options_requirement_status()
            if status == fta.PrivacyOptionsRequirementStatus.REQUIRED:
                await self._consent_manager.show_privacy_options_form()
                self._can_request_ads = await self._consent_manager.can_request_ads()
                # Revoke path: withdrawing consent must collapse banners now,
                # not on some unrelated later re-render (privacy risk).
                self._publish_consent()
        except Exception as exc:
            logger.warning("Privacy options display error: %s", exc)

    def get_banner_control(self, slot: str = "default") -> ft.Control:
        """Return a cached BannerAd for ``slot`` or a transparent placeholder.

        Each placement needs its own control — a single Flet control cannot be
        mounted in two parents at once, so reusing one instance across Home's
        grid rows either stole the banner from its first parent or never
        rendered. Slots are cached so repeated renders do not spam ad requests.
        """
        if not _HAS_ADS or not self._is_mobile() or not self._can_request_ads:
            return ft.Container(height=0, width=0)

        cached = self._banners.get(slot)
        if cached is not None:
            return cached
        failed_at = self._failed_banner_slots.get(slot)
        if failed_at is not None:
            if time.time() - failed_at < self.BANNER_RETRY_COOLDOWN_SEC:
                return ft.Container(height=0, width=0)
            self._failed_banner_slots.pop(slot, None)

        try:
            # Reaching construction means UMP consent granted (fail-closed
            # otherwise), so personalized ads with content keywords. If a
            # reduced-consent tier ever lands, flip non_personalized_ads here.
            request = fta.AdRequest(
                non_personalized_ads=False,
                keywords=["video", "editor", "converter"],
            )
            banner = fta.BannerAd(
                unit_id=self.banner_unit_id,
                width=320,
                height=50,
                request=request,
                on_load=lambda e: logger.info("Banner %r loaded", slot),
                on_error=lambda e, _slot=slot: self._on_banner_error(_slot, e),
                on_open=lambda e: logger.info("Banner %r opened", slot),
                on_impression=lambda e: logger.info("Banner %r impression", slot),
                on_click=lambda e: logger.info("Banner %r clicked", slot),
                on_paid=lambda e: logger.info("Banner %r paid: %s", slot, getattr(e, "data", e)),
                on_will_dismiss=lambda e: logger.info("Banner %r will dismiss", slot),
            )
            wrapper = ft.Container(
                content=banner,
                alignment=ft.Alignment.CENTER,
                height=50,
            )
            self._banners[slot] = wrapper
            return wrapper
        except Exception as exc:
            logger.warning("Failed creating banner ad for %r: %s", slot, exc)
            self._failed_banner_slots[slot] = time.time()
            return ft.Container(height=0, width=0)

    async def preload_interstitial(self) -> None:
        """Preload an interstitial ad into memory (ready flag set on on_load)."""
        if not _HAS_ADS or not self._is_mobile() or not self._can_request_ads:
            return
        if not state.is_online:
            logger.info("Interstitial preload skipped: offline")
            return
        if self.interstitial is not None:
            return  # one in flight — never stack duplicates

        self._interstitial_token += 1
        token = self._interstitial_token
        ad: Any = None

        def _is_current() -> bool:
            return token == self._interstitial_token

        def _on_load(_e) -> None:
            if not _is_current():
                return
            self._interstitial_ready = True
            logger.info("Interstitial ad loaded")

        def _on_error(e) -> None:
            if not _is_current():
                return
            logger.warning("Interstitial ad load error: %s", getattr(e, "data", e))
            self._remove_service(ad)
            self.interstitial = None
            self._interstitial_ready = False
            self._interstitial_loading_at = 0.0
            self._interstitial_token += 1

        def _on_open(_e) -> None:
            logger.info("Interstitial ad opened")

        def _on_impression(_e) -> None:
            logger.info("Interstitial impression")

        def _on_click(e) -> None:
            logger.info("Interstitial clicked: %s", getattr(e, "data", e))

        async def _expire(ad_ref, tok) -> None:
            await asyncio.sleep(self.INTERSTITIAL_LOAD_TIMEOUT_SEC)
            if (
                tok == self._interstitial_token
                and not self._interstitial_ready
                and self.interstitial is ad_ref
            ):
                logger.warning("Interstitial load timed out; will retry at next break")
                self._remove_service(ad_ref)
                self.interstitial = None
                self._interstitial_ready = False
                self._interstitial_loading_at = 0.0
                self._interstitial_token += 1

        try:
            self._interstitial_ready = False
            ad = fta.InterstitialAd(
                unit_id=self.interstitial_unit_id,
                request=fta.AdRequest(
                    non_personalized_ads=False,
                    keywords=["video", "editor", "converter"],
                ),
                on_load=_on_load,
                on_error=_on_error,
                on_open=_on_open,
                on_impression=_on_impression,
                on_click=_on_click,
            )
            self.interstitial = ad
            self._interstitial_loading_at = time.time()
            if not any(s is ad for s in self.page.services):
                self.page.services.append(ad)
                # Service registration happens during the page update cycle.
                self.page.update()
            with contextlib.suppress(Exception):
                self.page.run_task(_expire, ad, token)
        except Exception as exc:
            self.interstitial = None
            self._interstitial_ready = False
            self._interstitial_loading_at = 0.0
            logger.warning("Failed preloading interstitial: %s", exc)

    async def show_interstitial(self, on_close: Callable | None = None) -> bool:
        """Display preloaded interstitial if cooldown has elapsed. Returns True if shown."""

        async def _notify() -> None:
            """Run the optional close callback whether it is sync or async.

            asyncio.iscoroutinefunction is deprecated as of Python 3.14, so
            inspect.iscoroutinefunction is used instead (no warning in logs).
            """
            if on_close is None:
                return
            if inspect.iscoroutinefunction(on_close):
                await on_close()
            else:
                on_close()

        if not _HAS_ADS or not self._is_mobile() or not self._can_request_ads:
            await _notify()
            return False
        if not state.is_online:
            logger.info("Interstitial skipped: offline")
            await _notify()
            return False

        now = time.time()
        if now - self._last_interstitial_time < self.INTERSTITIAL_COOLDOWN_SEC:
            logger.info("Interstitial skipped: cooldown active")
            await _notify()
            return False

        ad = self.interstitial
        if ad is not None and not self._interstitial_ready:
            stale = (
                self._interstitial_loading_at > 0
                and now - self._interstitial_loading_at > self.INTERSTITIAL_LOAD_TIMEOUT_SEC
            )
            if not stale:
                # Still loading: show() would throw or silently no-op. Keep
                # the ad (it may finish) and retry on the next natural break.
                logger.info("Interstitial skipped: still loading")
                await _notify()
                return False
            logger.warning("Interstitial load timed out before show; dropping it")
            self._remove_service(ad)
            self.interstitial = None
            self._interstitial_ready = False
            self._interstitial_loading_at = 0.0
            self._interstitial_token += 1
            ad = None
        self.interstitial = None
        self._interstitial_ready = False
        self._interstitial_loading_at = 0.0
        self._interstitial_token += 1

        if ad is not None:
            self._last_interstitial_time = now

            async def _handle_close(e):
                self._remove_service(ad)
                await _notify()
                await self.preload_interstitial()

            ad.on_close = _handle_close
            # Push the handler to the native service before showing it; a
            # close event can arrive immediately on a cached ad.
            self.page.update()
            try:
                await ad.show()
                return True
            except Exception as exc:
                logger.warning("Failed displaying interstitial: %s", exc)
                self._remove_service(ad)

        await _notify()
        await self.preload_interstitial()
        return False
