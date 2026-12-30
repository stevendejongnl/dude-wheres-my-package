from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx

from dwmp.carriers.base import AuthType, TrackingStatus
from dwmp.carriers.dynalogic import (
    Dynalogic,
    delivery_window_from_text,
    strip_markup,
    tracking_page_url,
)

AMSTERDAM = ZoneInfo("Europe/Amsterdam")
WINDOW_TEXT = (
    "Op dit moment is de zending nog niet door ons ontvangen. "
    '<span class="bold">De bezorgafspraak staat gepland voor donderdag 7 januari '
    "tussen 8:00 en 22:00 uur.</span>"
)


def order_payload(active_step=1, caption="Uw zending is bij ons aangemeld", detail=WINDOW_TEXT):
    return {
        "success": True,
        "data": {
            "TrackAndTraceNumber": "2270115727",
            "ProgressData": [{"StepNumber": n, "Status": 0, "Overlay": 0} for n in range(1, 5)],
            "ActiveStep": active_step,
            "DetailCaption": caption,
            "DetailTextLine1": "",
            "DetailTextLine2": detail,
            "OrderStatusForAddressee": "Open",
        },
        "error": None,
        "code": 200,
    }


def client_answering(captured, status_code=200, payload=None):
    class AnsweringTransport(httpx.AsyncBaseTransport):
        async def handle_async_request(self, request):
            captured["url"] = str(request.url)
            captured["headers"] = request.headers
            return httpx.Response(status_code, json=payload if payload is not None else order_payload())

    return httpx.AsyncClient(transport=AnsweringTransport())


def test_auth_type_is_manual_token():
    assert Dynalogic().auth_type == AuthType.MANUAL_TOKEN


def test_strip_markup_removes_tags_and_entities():
    assert strip_markup("a <span class=\"bold\">b&amp;c</span>  d") == "a b&c d"


def test_delivery_window_is_parsed_in_amsterdam_time():
    window = delivery_window_from_text(WINDOW_TEXT, today=date(2026, 12, 30))
    assert window == (
        datetime(2027, 1, 7, 8, 0, tzinfo=AMSTERDAM),
        datetime(2027, 1, 7, 22, 0, tzinfo=AMSTERDAM),
    )


def test_delivery_window_keeps_the_current_year_when_the_date_is_ahead():
    window = delivery_window_from_text("woensdag 6 mei tussen 9:30 en 12:00 uur", today=date(2026, 4, 1))
    assert window[0] == datetime(2026, 5, 6, 9, 30, tzinfo=AMSTERDAM)


def test_delivery_window_is_none_without_a_date():
    assert delivery_window_from_text("De zending is onderweg", today=date(2026, 12, 30)) is None


def test_tracking_page_url_holds_the_order_number():
    assert tracking_page_url("2270115727") == (
        "https://track.mydynalogic.eu/track/login?ordernumber=2270115727&_lang=nl"
    )


async def test_track_sends_browser_headers_and_parses_the_order():
    captured = {}
    carrier = Dynalogic(http_client=client_answering(captured), today=date(2026, 12, 30))
    result = await carrier.track("2270115727")

    assert captured["url"] == (
        "https://track.mydynalogic.eu/api/transportorder/partial/ordernumber/2270115727"
    )
    assert captured["headers"]["referer"] == tracking_page_url("2270115727")
    assert captured["headers"]["user-agent"].startswith("Mozilla/5.0")
    assert result.carrier == "dynalogic"
    assert result.status == TrackingStatus.PRE_TRANSIT
    assert result.estimated_delivery == datetime(2027, 1, 7, 8, 0, tzinfo=AMSTERDAM)
    assert result.delivery_window_end == datetime(2027, 1, 7, 22, 0, tzinfo=AMSTERDAM)
    assert result.tracking_url == tracking_page_url("2270115727")
    assert result.events[-1].description == "Uw zending is bij ons aangemeld"


async def test_track_maps_later_steps():
    expected = {
        2: TrackingStatus.IN_TRANSIT,
        3: TrackingStatus.OUT_FOR_DELIVERY,
        4: TrackingStatus.DELIVERED,
    }
    for step, status in expected.items():
        client = client_answering({}, payload=order_payload(active_step=step))
        result = await Dynalogic(http_client=client, today=date(2026, 12, 30)).track("2270115727")
        assert result.status == status


async def test_track_unknown_step_is_unknown():
    client = client_answering({}, payload=order_payload(active_step=0))
    result = await Dynalogic(http_client=client, today=date(2026, 12, 30)).track("2270115727")
    assert result.status == TrackingStatus.UNKNOWN


async def test_track_refused_order_is_unknown_not_an_error():
    refused = {"success": False, "data": None, "error": "You are not allowed to access this resource.", "code": 403}
    client = client_answering({}, status_code=403, payload=refused)
    result = await Dynalogic(http_client=client).track("2270115727")
    assert result.status == TrackingStatus.UNKNOWN
    assert result.events == []
