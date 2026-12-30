import html
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx

from dwmp.carriers.base import (
    AuthTokens,
    AuthType,
    CarrierBase,
    TrackingEvent,
    TrackingResult,
    TrackingStatus,
    no_date_fallback,
)

# Dynalogic (dynalogic.eu) delivers large items by appointment: the parcel has an
# order number and a delivery window, not a carrier tracking number. Its public
# track page (track.mydynalogic.eu) is an Angular app that asks this JSON API
# without a login. The API answers 403 unless the request looks like the page
# itself: a browser user agent and a Referer that is the track page.
DYNALOGIC_HOST = "track.mydynalogic.eu"
DYNALOGIC_API_URL = "https://{host}/api/transportorder/partial/ordernumber/{tn}"
DYNALOGIC_PAGE_URL = "https://{host}/track/login?ordernumber={tn}&_lang=nl"
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0 Safari/537.36"
)
AMSTERDAM = ZoneInfo("Europe/Amsterdam")

# The site shows four steps. Only step 1 (shipment registered) is confirmed
# against live data; the other three follow the order the site draws them in.
STEP_STATUS: dict[int, TrackingStatus] = {
    1: TrackingStatus.PRE_TRANSIT,
    2: TrackingStatus.IN_TRANSIT,
    3: TrackingStatus.OUT_FOR_DELIVERY,
    4: TrackingStatus.DELIVERED,
}

DUTCH_MONTHS = {
    "januari": 1, "februari": 2, "maart": 3, "april": 4, "mei": 5, "juni": 6,
    "juli": 7, "augustus": 8, "september": 9, "oktober": 10, "november": 11, "december": 12,
}
WINDOW_PATTERN = re.compile(
    r"(\d{1,2})\s+(" + "|".join(DUTCH_MONTHS) + r")\s+tussen\s+(\d{1,2}):(\d{2})\s+en\s+(\d{1,2}):(\d{2})",
    re.IGNORECASE,
)
BOLD_PATTERN = re.compile(r"<span[^>]*bold[^>]*>(.*?)</span>", re.DOTALL)
# A delivery date more than this many days in the past is next year's date.
YEAR_ROLLOVER_DAYS = 60


def tracking_page_url(tracking_number: str, host: str = DYNALOGIC_HOST) -> str:
    return DYNALOGIC_PAGE_URL.format(host=host, tn=tracking_number)


def strip_markup(markup: str | None) -> str:
    """The text of a snippet of HTML: no tags, no entities, one line."""
    text = re.sub(r"<br\s*/?>", " ", markup or "")
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    return re.sub(r"\s+", " ", text).strip()


def year_for_date(month: int, day: int, today: date) -> int:
    candidate = date(today.year, month, day)
    return today.year + 1 if (today - candidate).days > YEAR_ROLLOVER_DAYS else today.year


def delivery_window_from_text(text: str, today: date) -> tuple[datetime, datetime] | None:
    """The appointment window ("7 januari tussen 8:00 en 22:00") as two Amsterdam times."""
    found = WINDOW_PATTERN.search(text or "")
    if not found:
        return None
    day, month_name, from_hour, from_minute, to_hour, to_minute = found.groups()
    month = DUTCH_MONTHS[month_name.lower()]
    year = year_for_date(month, int(day), today)
    start = datetime(year, month, int(day), int(from_hour), int(from_minute), tzinfo=AMSTERDAM)
    end = datetime(year, month, int(day), int(to_hour), int(to_minute), tzinfo=AMSTERDAM)
    return start, end


class Dynalogic(CarrierBase):
    name = "dynalogic"
    auth_type = AuthType.MANUAL_TOKEN

    def __init__(
        self, http_client: httpx.AsyncClient | None = None, today: date | None = None
    ) -> None:
        self.client = http_client
        self.today = today

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        url = DYNALOGIC_API_URL.format(host=DYNALOGIC_HOST, tn=tracking_number)
        headers = {
            "User-Agent": BROWSER_USER_AGENT,
            "Accept": "application/json",
            "Locale": "nl",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": tracking_page_url(tracking_number),
        }
        async with self.open_client() as client:
            response = await client.get(url, headers=headers)
        if response.status_code >= 500:
            response.raise_for_status()
        body = response.json() if response.content else {}
        if not body.get("success") or not body.get("data"):
            return self.unknown_result(tracking_number)
        return self.parse_order(tracking_number, body["data"])

    async def sync_packages(
        self, tokens: AuthTokens, lookback_days: int = 30
    ) -> list[TrackingResult]:
        raise NotImplementedError(
            "Dynalogic account sync is not supported. "
            "Add parcels manually with the order number."
        )

    def open_client(self):
        if self.client:
            return KeepOpen(self.client)
        return httpx.AsyncClient()

    def unknown_result(self, tracking_number: str) -> TrackingResult:
        return TrackingResult(
            tracking_number=tracking_number,
            carrier=self.name,
            status=TrackingStatus.UNKNOWN,
        )

    def parse_order(self, tracking_number: str, data: dict) -> TrackingResult:
        status = STEP_STATUS.get(int(data.get("ActiveStep") or 0), TrackingStatus.UNKNOWN)
        caption = strip_markup(data.get("DetailCaption"))
        events = []
        if caption:
            events.append(
                TrackingEvent(timestamp=no_date_fallback(), status=status, description=caption)
            )
        window = delivery_window_from_text(
            strip_markup(data.get("DetailTextLine2")), today=self.today or date.today()
        )
        return TrackingResult(
            tracking_number=tracking_number,
            carrier=self.name,
            status=status,
            estimated_delivery=window[0] if window else None,
            delivery_window_end=window[1] if window else None,
            events=events,
            tracking_url=tracking_page_url(tracking_number),
        )


class KeepOpen:
    """Hands an injected client to `async with` without closing it."""

    def __init__(self, client: httpx.AsyncClient):
        self.client = client

    async def __aenter__(self) -> httpx.AsyncClient:
        return self.client

    async def __aexit__(self, *args: object) -> None:
        pass
