"""DPD parcel carrier — browser-push only.

The server never talks to DPD's Keycloak SSO directly. The DWMP Chrome
extension logs in on the user's own browser using the credentials stored
on the account, scrapes the parcels page, and POSTs the HTML back via
``/browser-push``. This module parses that HTML.

Public tracking (``track()``) still runs server-side via a Playwright
"guest flow" — DPD lets anonymous users view a parcel after verifying the
delivery postal code, which is what we do when a package's last-known
state came from an account sync that's no longer active.
"""

import logging
import re
from datetime import UTC, datetime
from typing import Literal

import httpx
from bs4 import BeautifulSoup

from dwmp.carriers.base import (
    AuthTokens,
    AuthType,
    CarrierAuthError,
    CarrierBase,
    CarrierSyncError,
    CarrierTransientError,
    TrackingEvent,
    TrackingResult,
    TrackingStatus,
    no_date_fallback,
)

logger = logging.getLogger(__name__)

# DPD Group (NL) endpoints
DPD_BASE = "https://www.dpdgroup.com"
DPD_PARCELS_URL = f"{DPD_BASE}/nl/mydpd/my-parcels/incoming"

STATUS_MAP: list[tuple[str, TrackingStatus]] = [
    ("delivered", TrackingStatus.DELIVERED),
    ("afgeleverd", TrackingStatus.DELIVERED),
    ("bezorgd", TrackingStatus.DELIVERED),
    ("out for delivery", TrackingStatus.OUT_FOR_DELIVERY),
    ("onderweg naar ontvanger", TrackingStatus.OUT_FOR_DELIVERY),
    ("in transit", TrackingStatus.IN_TRANSIT),
    ("onderweg", TrackingStatus.IN_TRANSIT),
    ("depot", TrackingStatus.IN_TRANSIT),
    ("transported", TrackingStatus.IN_TRANSIT),
    ("arrived", TrackingStatus.IN_TRANSIT),
    ("exchanging data", TrackingStatus.PRE_TRANSIT),
    ("zending aangekondigd", TrackingStatus.PRE_TRANSIT),
    ("aangemeld", TrackingStatus.PRE_TRANSIT),
    ("niet afgeleverd", TrackingStatus.FAILED_ATTEMPT),
    ("retour", TrackingStatus.RETURNED),
    # CSS class on the status-icon element (e.g. "status-icon transit").
    # Must come after the more specific compound phrases above.
    ("transit", TrackingStatus.IN_TRANSIT),
]


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=UTC)
    return dt


def _parse_status(text: str) -> TrackingStatus:
    lower = text.lower()
    for key, status in STATUS_MAP:
        if key in lower:
            return status
    return TrackingStatus.UNKNOWN


# Strings DPD renders when the Keycloak session has expired and the page
# degrades to guest mode. Checked case-insensitively against the raw HTML —
# the browser extension surfaces this as an auth_failed signal in its
# status reporting.
_GUEST_INDICATORS = (
    "guest user login",
    "inloggen/registreren",
    "maak een account aan of log in",
)


def _is_guest_page(html: str) -> bool:
    """Return True if the HTML looks like DPD's logged-out guest mode."""
    lower = html.lower()
    return any(indicator in lower for indicator in _GUEST_INDICATORS)


# Strings DPD renders when the site is experiencing a technical issue.
# The "Private customers portal" page with a generic error message.
_ERROR_INDICATORS = (
    "technical issue occurred",
    "technisch probleem opgetreden",
    "technische storing",
)


def _is_error_page(html: str) -> bool:
    """Return True if the HTML is a DPD error/outage page."""
    lower = html.lower()
    return any(indicator in lower for indicator in _ERROR_INDICATORS)


class DPD(CarrierBase):
    name = "dpd"
    auth_type = AuthType.BROWSER_PUSH
    public_track_blocked = True

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        self._client = http_client

    async def validate_token(self, tokens: AuthTokens) -> None:
        """No-op for browser-push carriers.

        The server doesn't have a DPD session to validate; the extension
        will exercise the stored credentials in a real browser on the next
        sync. Overriding the base default avoids calling ``sync_packages``
        which raises by design.
        """
        return

    async def sync_packages(
        self, tokens: AuthTokens, lookback_days: int = 30
    ) -> list[TrackingResult]:
        """Never called by the service layer for browser-push carriers.

        The tracking service early-returns for ``auth_type == BROWSER_PUSH``
        accounts. Kept to satisfy :class:`CarrierBase`'s abstract contract —
        if it fires, something's misconfigured, so we surface that loudly
        rather than silently returning ``[]``.
        """
        raise CarrierAuthError(
            self.name,
            "DPD syncs only via the DWMP Chrome extension. Install the "
            "extension and trigger a sync from its popup.",
        )

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        """Public tracking via postal-code verification (no login required).

        DPD NL lets guests view tracking details after verifying their
        postal code. The flow requires a browser (Cloudflare challenge)
        but no session cookies:

        1. Navigate to the parcel page as a guest.
        2. Fill the postal-code verification form and submit.
        3. Parse the resulting page for tracking events.

        Falls back to UNKNOWN if no ``postal_code`` is available.
        """
        postal_code = kwargs.get("postal_code") or ""
        if not postal_code:
            return TrackingResult(
                tracking_number=tracking_number,
                carrier=self.name,
                status=TrackingStatus.UNKNOWN,
            )

        try:
            html = await _playwright_guest_track(tracking_number, postal_code)
        except Exception as exc:
            logger.warning("DPD guest track failed for %s: %s", tracking_number, exc)
            return TrackingResult(
                tracking_number=tracking_number,
                carrier=self.name,
                status=TrackingStatus.UNKNOWN,
            )

        # The guest-verified page has the same DOM as the authenticated
        # parcels page, so reuse _parse_parcels_page (which handles both
        # the parcel list and the inline detail section).
        results = self._parse_parcels_page(html, context="track")
        for r in results:
            if r.tracking_number == tracking_number:
                return r
        # Fallback: try the detail-page parser (different DOM shape)
        return self._parse_tracking_page(tracking_number, html)

    def _parse_parcels_page(
        self,
        html: str,
        lookback_days: int = 30,
        context: Literal["sync", "track"] = "sync",
    ) -> list[TrackingResult]:
        if _is_error_page(html):
            raise CarrierSyncError(
                self.name,
                "DPD is experiencing a technical issue — try again later",
            )
        if _is_guest_page(html):
            if context == "track":
                raise CarrierTransientError(
                    self.name,
                    "DPD guest verification did not complete — postal code may be wrong or DPD is unavailable",
                )
            raise CarrierAuthError(
                self.name,
                "DPD session expired — the extension will re-login on the next sync",
            )

        soup = BeautifulSoup(html, "lxml")
        results: list[TrackingResult] = []
        # Find parcel links — handle both normal and escaped class attributes
        parcel_links = soup.select("a[href*='parcelNumber']")
        parcel_links = [link for link in parcel_links if "mailto" not in link.get("href", "")]

        for link in parcel_links:
            href = link.get("href", "")
            match = re.search(r"parcelNumber=(\w+)", href)
            if not match:
                continue

            tracking_number = match.group(1)

            # Sender name
            sender_el = link.select_one(".parcelAlias, .sender-text h4")
            sender = sender_el.get_text(strip=True) if sender_el else ""
            sender = sender.replace("Parcel from ", "").strip()

            # Create a PRE_TRANSIT event with sender name so the UI
            # can display "from <sender>" (same pattern as PostNL/DHL).
            events: list[TrackingEvent] = []
            if sender:
                events.append(TrackingEvent(
                    timestamp=no_date_fallback(),
                    status=TrackingStatus.PRE_TRANSIT,
                    description=sender,
                ))

            result = TrackingResult(
                tracking_number=tracking_number,
                carrier=self.name,
                status=TrackingStatus.IN_TRANSIT,
                events=events,
            )
            results.append(result)

        # If current parcel details are shown on the page, parse those too
        parcel_number_el = (
            soup.select_one(".parcelNumber")
            or soup.find(class_=re.compile(r"parcelNumber"))
        )
        if parcel_number_el:
            barcode = parcel_number_el.get_text(strip=True)

            # Parse status
            status_box = (
                soup.select_one(".parcelStatusBox")
                or soup.find(class_=re.compile(r"parcelStatusBox"))
            )
            status = TrackingStatus.UNKNOWN
            if status_box:
                status_icon = status_box.find(class_=re.compile(r"status-icon"))
                if status_icon:
                    classes = " ".join(status_icon.get("class", []))
                    status = _parse_status(classes)

                status_text_el = status_box.find(class_=re.compile(r"status-text"))
                if status_text_el and status == TrackingStatus.UNKNOWN:
                    status = _parse_status(status_text_el.get_text())

            # Parse tracking events from structured timeline
            events: list[TrackingEvent] = []

            # Real DPD DOM: .content-item-track li with .entry-date,
            # .entry-time, .place-track, .entry-body p
            for item in soup.select("li.content-item-track"):
                date_el = item.select_one(".entry-date")
                time_el = item.select_one(".entry-time")
                place_el = item.select_one(".place-track span")
                desc_el = item.select_one(".entry-body p")

                if not date_el:
                    continue
                date_str = date_el.get_text(strip=True)
                time_str = time_el.get_text(strip=True) if time_el else "00:00"
                try:
                    ts = datetime.strptime(
                        f"{date_str} {time_str}", "%d.%m.%Y %H:%M"
                    ).replace(tzinfo=UTC)
                except ValueError:
                    continue

                description = desc_el.get_text(strip=True) if desc_el else ""
                location = place_el.get_text(strip=True) if place_el else None

                if description:
                    events.append(TrackingEvent(
                        timestamp=ts,
                        status=_parse_status(description),
                        description=description,
                        location=location or None,
                    ))

            # Fallback: legacy .parcelDetailsBox selectors
            if not events:
                tracking_section = (
                    soup.select_one(".parcelDetailsBox")
                    or soup.find(class_=re.compile(r"parcelDetailsBox"))
                )
                if tracking_section:
                    event_items = tracking_section.select("li, .tracking-event, tr")
                    for item in event_items:
                        text = item.get_text(separator="\n", strip=True)
                        event = self._parse_event_text(text)
                        if event:
                            events.append(event)

            # Last resort: parse from body text
            if not events:
                body_text = soup.get_text(separator="\n", strip=True)
                tracking_idx = body_text.find("Tracking details")
                if tracking_idx > -1:
                    faq_idx = body_text.find("FAQ", tracking_idx)
                    end = faq_idx if faq_idx > tracking_idx else tracking_idx + 2000
                    tracking_text = body_text[tracking_idx:end]
                    events = self._parse_tracking_text(tracking_text)

            # Extract sender name from the "Delivery address" section.
            # The "From:" label is a .block-data-label followed by <p>SenderName</p>.
            sender = ""
            postal_code = ""
            for label_el in soup.select(".block-data-label"):
                label_text = label_el.get_text(strip=True)
                if label_text == "From:":
                    sibling = label_el.find_next_sibling("p")
                    if sibling:
                        sender = sibling.get_text(strip=True)

            # Extract postal code from delivery address line
            # e.g. "Cyclamenstraat 55 , 1431RZ Aalsmeer"
            addr_el = soup.select_one(".delivery-address-icon.location")
            if addr_el:
                addr_p = addr_el.find_parent("div")
                if addr_p:
                    addr_text = addr_p.get_text(strip=True)
                    pc_match = re.search(r"\b(\d{4}\s?[A-Z]{2})\b", addr_text)
                    if pc_match:
                        postal_code = pc_match.group(1).replace(" ", "")

            sorted_events = sorted(events, key=lambda e: e.timestamp)
            if status == TrackingStatus.UNKNOWN and sorted_events:
                status = sorted_events[-1].status

            # Add sender as a PRE_TRANSIT event — this is the "From:" label
            # for the UI, distinct from tracking PRE_TRANSIT events like
            # "exchanging data internally".
            if sender:
                sorted_events.insert(0, TrackingEvent(
                    timestamp=no_date_fallback(),
                    status=TrackingStatus.PRE_TRANSIT,
                    description=sender,
                ))

            # Update the matching result or add new one.
            found = False
            for i, r in enumerate(results):
                if r.tracking_number == barcode:
                    merged = list(sorted_events)
                    # If we didn't find a sender in the detail section,
                    # preserve the one from the parcel list.
                    if not sender:
                        for e in r.events:
                            if e.status == TrackingStatus.PRE_TRANSIT:
                                merged.insert(0, e)
                                break
                    results[i] = TrackingResult(
                        tracking_number=barcode,
                        carrier=self.name,
                        status=status,
                        events=sorted(merged, key=lambda e: e.timestamp),
                        postal_code=postal_code or None,
                    )
                    found = True
                    break

            if not found:
                results.append(TrackingResult(
                    tracking_number=barcode,
                    carrier=self.name,
                    status=status,
                    events=sorted_events,
                    postal_code=postal_code or None,
                ))

        return results

    def _parse_tracking_text(self, text: str) -> list[TrackingEvent]:
        """Parse tracking events from plain text block."""
        events: list[TrackingEvent] = []

        # Clean SSR whitespace: replace literal \n, strip lines
        text = text.replace("\\n", "\n")
        lines = [line.strip() for line in text.split("\n")]
        normalized = "\n".join(lines)
        # Collapse 2+ blank lines into one
        normalized = re.sub(r"\n{2,}", "\n\n", normalized)
        # Rejoin "DD.MM.YYYY\n,\nHH:MM" into one line
        normalized = re.sub(
            r"(\d{2}\.\d{2}\.\d{4})\n+,\n+(\d{2}:\d{2})",
            r"\1, \2",
            normalized,
        )

        # Pattern: "DD.MM.YYYY, HH:MM\n...\nDescription"
        # Capture date/time, then everything until the description line
        pattern = r"(\d{2}\.\d{2}\.\d{4}),?\s*(\d{2}:\d{2})?\n+([^\n]*)\n+([^\n]+)"
        for match in re.finditer(pattern, normalized):
            date_str, time_str, location, description = match.groups()
            time_str = time_str or "00:00"
            try:
                ts = datetime.strptime(
                    f"{date_str} {time_str}", "%d.%m.%Y %H:%M"
                ).replace(tzinfo=UTC)
            except ValueError:
                continue

            events.append(TrackingEvent(
                timestamp=ts,
                status=_parse_status(description),
                description=description.strip(),
                location=location.strip() or None,
            ))

        return events

    def _parse_event_text(self, text: str) -> TrackingEvent | None:
        """Parse a single tracking event from text."""
        match = re.match(
            r"(\d{2}\.\d{2}\.\d{4})\s*,?\s*(\d{2}:\d{2})\s*(.*)",
            text, re.DOTALL,
        )
        if not match:
            return None

        date_str, time_str, rest = match.groups()
        try:
            ts = datetime.strptime(
                f"{date_str} {time_str}", "%d.%m.%Y %H:%M"
            ).replace(tzinfo=UTC)
        except ValueError:
            return None

        lines = [line.strip() for line in rest.strip().split("\n") if line.strip()]
        location = lines[0] if lines else None
        description = lines[1] if len(lines) > 1 else lines[0] if lines else ""

        return TrackingEvent(
            timestamp=ts,
            status=_parse_status(description),
            description=description,
            location=location if location != description else None,
        )

    def _parse_tracking_page(self, tracking_number: str, html: str) -> TrackingResult:
        soup = BeautifulSoup(html, "lxml")
        events: list[TrackingEvent] = []
        status = TrackingStatus.UNKNOWN

        status_el = soup.select_one(".status-info, .parcelStatus, [data-status]")
        if status_el:
            status = _parse_status(status_el.get_text(strip=True))

        for row in soup.select(
            ".parcel-event, .tracking-event, tr.event, .statusList li"
        ):
            date_el = row.select_one(".date, .event-date, td:nth-child(1)")
            desc_el = row.select_one(".description, .event-description, td:nth-child(2)")
            loc_el = row.select_one(".location, .event-location, td:nth-child(3)")

            description = desc_el.get_text(strip=True) if desc_el else ""
            location = loc_el.get_text(strip=True) if loc_el else None
            date_text = date_el.get_text(strip=True) if date_el else ""

            try:
                ts = datetime.fromisoformat(date_text) if date_text else no_date_fallback()
            except ValueError:
                ts = no_date_fallback()

            if description:
                events.append(TrackingEvent(
                    timestamp=_ensure_utc(ts),
                    status=_parse_status(description),
                    description=description,
                    location=location or None,
                ))

        if not status_el and events:
            status = events[-1].status

        return TrackingResult(
            tracking_number=tracking_number,
            carrier=self.name,
            status=status,
            events=sorted(events, key=lambda e: e.timestamp),
        )


async def _playwright_guest_track(tracking_number: str, postal_code: str) -> str:
    """Navigate to the DPD parcel page as a guest, submit the postal-code
    verification form, and return the resulting HTML with tracking details.

    No session cookies or login needed — Cloudflare is the only gate, and
    Playwright + stealth handles it. The verification form accepts the
    delivery postal code as ``verificationCode``.
    """
    from playwright.async_api import async_playwright

    from dwmp.carriers.browser import (
        _USER_AGENT,
        _browser_lock,
        _launch_browser,
        _stealth,
    )

    parcel_url = f"{DPD_PARCELS_URL}?parcelNumber={tracking_number}"

    async with _browser_lock:
        async with _stealth(_USER_AGENT).use_async(async_playwright()) as pw:
            browser = await _launch_browser(pw)
            try:
                context = await browser.new_context(
                    user_agent=_USER_AGENT,
                    viewport={"width": 1280, "height": 800},
                    locale="nl-NL",
                    timezone_id="Europe/Amsterdam",
                )
                page = await context.new_page()

                # Step 1: navigate to parcel page (guest mode + Cloudflare)
                await page.goto(parcel_url, wait_until="networkidle", timeout=20_000)

                # Step 2: fill postal-code verification form if present
                verify_input = await page.query_selector(
                    "input[name='verificationCode']"
                )
                if verify_input:
                    await verify_input.fill(postal_code)
                    submit = await page.query_selector(
                        "button[type='submit'], input[name='validate']"
                    )
                    if submit:
                        await submit.click()
                    else:
                        await page.keyboard.press("Enter")
                    await page.wait_for_load_state("networkidle", timeout=15_000)

                    # After verification, DPD may redirect or reload with details
                    try:
                        await page.wait_for_selector(
                            ".parcelDetailsBox, .parcelStatusBox, "
                            "a[href*='parcelNumber']",
                            timeout=10_000,
                        )
                    except Exception:
                        pass  # Capture whatever we got

                html = await page.content()
                logger.info(
                    "DPD guest track complete for %s, %d bytes",
                    tracking_number, len(html),
                )
                return html
            finally:
                await browser.close()
