from datetime import UTC, datetime

import httpx
import pytest

from dwmp.carriers.base import AuthTokens, AuthType, TrackingStatus
from dwmp.carriers.postnl import PostNL, _parse_status

# Frozen clock: all test fixtures use 2026-06-20/21 dates, which are well within
# the 30-day lookback window relative to this anchor.
_FROZEN_NOW = datetime(2026, 6, 22, 12, 0, 0, tzinfo=UTC)


def _frozen_clock(tz=None):
    return _FROZEN_NOW if tz is None else _FROZEN_NOW.astimezone(tz)


def test_parse_status_delivered():
    assert _parse_status("Bezorgd") == TrackingStatus.DELIVERED


def test_parse_status_in_transit():
    assert _parse_status("Onderweg naar bestemming") == TrackingStatus.IN_TRANSIT


def test_parse_status_announced_but_not_received():
    text = "Pakket is nog niet door PostNL ontvangen of verwerkt"
    assert _parse_status(text) == TrackingStatus.PRE_TRANSIT


def test_parse_status_out_for_delivery():
    assert _parse_status("Bezorger is onderweg") == TrackingStatus.OUT_FOR_DELIVERY


def test_parse_status_unknown():
    assert _parse_status("Some unknown text") == TrackingStatus.UNKNOWN


def test_parse_status_case_insensitive():
    assert _parse_status("bezorgd") == TrackingStatus.DELIVERED


def test_parse_status_picked_up_at_postnl_point():
    assert _parse_status("Zending is afgehaald bij PostNL-punt") == TrackingStatus.DELIVERED


def test_parse_status_ready_for_pickup_at_postnl_point():
    assert _parse_status("Pakket ligt klaar bij PostNL-punt") == TrackingStatus.READY_FOR_PICKUP


async def test_parse_json_response():
    carrier = PostNL()
    mock_data = {
        "colli": {
            "TEST123": {
                "identification": "TEST123-NL-1234AB",
                "statusPhase": {"message": "Bezorgd"},
                "lastObservation": "2026-06-11T14:00:00+02:00",
                "expectedDeliveryDate": "2026-06-12T00:00:00",
                "deliveryAddress": {"address": {"postalCode": "1234AB"}},
                "observations": [
                    {
                        "observationDate": "2026-06-11T10:00:00",
                        "description": "In ontvangst genomen",
                    },
                    {
                        "observationDate": "2026-06-11T14:00:00",
                        "description": "Bezorgd",
                    },
                ],
            }
        }
    }

    result = carrier._parse_json("TEST123", mock_data)
    assert result.status == TrackingStatus.DELIVERED
    assert len(result.events) == 3
    assert result.events[0].status == TrackingStatus.IN_TRANSIT
    assert result.events[-1].status == TrackingStatus.DELIVERED
    assert result.estimated_delivery is not None
    assert result.postal_code == "1234AB"
    assert result.tracking_url == "https://jouw.postnl.nl/track-and-trace/TEST123-NL-1234AB"


def test_postnl_is_browser_payload():
    assert PostNL().auth_type == AuthType.BROWSER_PAYLOAD


async def test_postnl_rejects_login():
    carrier = PostNL()
    with pytest.raises(NotImplementedError):
        await carrier.login("user", "pass")


def test_parse_graphql_shipment_delivered():
    carrier = PostNL()
    shipment = {
        "key": "abc123",
        "barcode": "3STEST000001",
        "title": "Pakket van bol",
        "delivered": True,
        "deliveredTimeStamp": "2026-06-10T14:30:00+02:00",
        "deliveryWindowFrom": "2026-06-10T12:00:00+02:00",
        "deliveryWindowTo": "2026-06-10T16:00:00+02:00",
        "creationDateTime": "2026-06-09T08:00:00+02:00",
        "shipmentType": "PARCEL",
    }
    result = carrier._parse_graphql_shipment(shipment)
    assert result.tracking_number == "3STEST000001"
    assert result.status == TrackingStatus.DELIVERED
    assert result.label == "Pakket van bol"
    assert len(result.events) == 2
    assert result.events[0].status == TrackingStatus.PRE_TRANSIT
    assert result.events[1].status == TrackingStatus.DELIVERED


def test_parse_graphql_shipment_in_transit():
    carrier = PostNL()
    shipment = {
        "key": "def456",
        "barcode": "3STEST000002",
        "title": "Pakket van Amazon",
        "delivered": False,
        "deliveryWindowFrom": "2026-06-12T09:00:00+02:00",
        "creationDateTime": "2026-06-11T10:00:00+02:00",
        "detailsUrl": "https://jouw.postnl.nl/track-and-trace/3STEST000002-NL-1234AB",
    }
    result = carrier._parse_graphql_shipment(shipment)
    assert result.tracking_number == "3STEST000002"
    assert result.status == TrackingStatus.IN_TRANSIT
    assert result.estimated_delivery is not None
    assert result.postal_code == "1234AB"
    assert result.tracking_url == "https://jouw.postnl.nl/track-and-trace/3STEST000002-NL-1234AB"


async def test_track_uses_public_api_with_tracking_url():
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/track-and-trace/api/trackAndTrace/3STEST000003-NL-1234AB"
        assert request.url.params["language"] == "nl"
        return httpx.Response(
            200,
            json={
                "colli": {
                    "3STEST000003": {
                        "identification": "3STEST000003-NL-1234AB",
                        "statusPhase": {"message": "Bezorger is onderweg"},
                        "lastObservation": "2026-06-21T09:58:33+02:00",
                        "deliveryAddress": {"address": {"postalCode": "1234AB"}},
                        "eta": {"start": "2026-06-21T13:45:00+02:00"},
                        "observations": [
                            {
                                "observationDate": "2026-06-21T09:11:07+02:00",
                                "description": "Zending is gesorteerd",
                            }
                        ],
                    }
                }
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        result = await PostNL(http_client=client).track(
            "3STEST000003",
            tracking_url="https://jouw.postnl.nl/track-and-trace/3STEST000003-NL-1234AB",
        )

    assert result.status == TrackingStatus.OUT_FOR_DELIVERY
    assert len(result.events) == 2
    assert result.events[-1].description == "Bezorger is onderweg"


async def test_sync_packages_enriches_active_shipments_with_public_timeline():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            assert request.url == httpx.URL("https://jouw.postnl.nl/account/api/graphql")
            return httpx.Response(
                200,
                json={
                    "data": {
                        "trackedShipments": {
                            "receiverShipments": [
                                {
                                    "barcode": "3STEST000004",
                                    "title": "Pakket van bol",
                                    "delivered": False,
                                    "deliveryWindowFrom": "2026-06-21T13:45:00+02:00",
                                    "creationDateTime": "2026-06-20T17:47:57+02:00",
                                    "detailsUrl": (
                                        "https://jouw.postnl.nl/track-and-trace/"
                                        "3STEST000004-NL-1234AB"
                                    ),
                                }
                            ],
                            "senderShipments": [],
                        }
                    }
                },
            )

        assert request.url.path == "/track-and-trace/api/trackAndTrace/3STEST000004-NL-1234AB"
        return httpx.Response(
            200,
            json={
                "colli": {
                    "3STEST000004": {
                        "identification": "3STEST000004-NL-1234AB",
                        "statusPhase": {"message": "Bezorger is onderweg"},
                        "lastObservation": "2026-06-21T09:58:33+02:00",
                        "deliveryAddress": {"address": {"postalCode": "1234AB"}},
                        "eta": {"start": "2026-06-21T13:45:00+02:00"},
                        "observations": [
                            {
                                "observationDate": "2026-06-21T09:11:07+02:00",
                                "description": "Zending is gesorteerd",
                            },
                            {
                                "observationDate": "2026-06-20T17:47:57+02:00",
                                "description": "Pakket is ontvangen door PostNL",
                            },
                        ],
                    }
                }
            },
        )

    async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
        results = await PostNL(http_client=client, now=_frozen_clock).sync_packages(
            AuthTokens(access_token="token"),
        )

    assert len(results) == 1
    assert results[0].status == TrackingStatus.OUT_FOR_DELIVERY
    assert len(results[0].events) == 3
    assert results[0].tracking_url == "https://jouw.postnl.nl/track-and-trace/3STEST000004-NL-1234AB"


def test_parse_browser_payload_prefers_detail_payload_for_active_shipments():
    carrier = PostNL(now=_frozen_clock)
    results = carrier._parse_browser_payload(
        {
            "shipments": [
                {
                    "barcode": "3STEST000005",
                    "title": "Pakket van bol",
                    "delivered": False,
                    "deliveryWindowFrom": "2026-06-21T13:45:00+02:00",
                    "creationDateTime": "2026-06-20T17:47:57+02:00",
                    "detailsUrl": "https://jouw.postnl.nl/track-and-trace/3STEST000005-NL-1234AB",
                },
                {
                    "barcode": "3STEST000006",
                    "title": "Pakket van bol",
                    "delivered": True,
                    "deliveredTimeStamp": "2026-06-21T14:30:00+02:00",
                    "creationDateTime": "2026-06-20T17:47:57+02:00",
                    "detailsUrl": "https://jouw.postnl.nl/track-and-trace/3STEST000006-NL-1234AB",
                },
            ],
            "details": [
                {
                    "tracking_number": "3STEST000005",
                    "data": {
                        "colli": {
                            "3STEST000005": {
                                "identification": "3STEST000005-NL-1234AB",
                                "statusPhase": {"message": "Bezorger is onderweg"},
                                "lastObservation": "2026-06-21T09:58:33+02:00",
                                "deliveryAddress": {"address": {"postalCode": "1234AB"}},
                                "eta": {"start": "2026-06-21T13:45:00+02:00"},
                                "observations": [
                                    {
                                        "observationDate": "2026-06-21T09:11:07+02:00",
                                        "description": "Zending is gesorteerd",
                                    }
                                ],
                            }
                        }
                    },
                }
            ],
        }
    )

    assert len(results) == 2
    active = next(r for r in results if r.tracking_number == "3STEST000005")
    delivered = next(r for r in results if r.tracking_number == "3STEST000006")
    assert active.status == TrackingStatus.OUT_FOR_DELIVERY
    assert len(active.events) == 2
    assert delivered.status == TrackingStatus.DELIVERED
    assert active.label == "Pakket van bol"


def test_parse_browser_payload_missing_details_falls_back_to_graphql():
    """When details list is shorter than shipments, the unmatched shipments use
    the GraphQL-parsed result rather than crashing or silently dropping them."""
    carrier = PostNL(now=_frozen_clock)
    results = carrier._parse_browser_payload(
        {
            "shipments": [
                {
                    "barcode": "3STEST000007",
                    "title": "Pakket A",
                    "delivered": False,
                    "deliveryWindowFrom": "2026-06-21T13:45:00+02:00",
                    "creationDateTime": "2026-06-20T17:47:57+02:00",
                },
                {
                    "barcode": "3STEST000008",
                    "title": "Pakket B",
                    "delivered": False,
                    "deliveryWindowFrom": "2026-06-22T09:00:00+02:00",
                    "creationDateTime": "2026-06-21T10:00:00+02:00",
                },
            ],
            "details": [
                {
                    "tracking_number": "3STEST000007",
                    "data": {
                        "colli": {
                            "3STEST000007": {
                                "identification": "3STEST000007-NL-1234AB",
                                "statusPhase": {"message": "Bezorger is onderweg"},
                                "lastObservation": "2026-06-21T09:58:33+02:00",
                                "deliveryAddress": {"address": {"postalCode": "1234AB"}},
                                "observations": [],
                            }
                        }
                    },
                }
                # 3STEST000008 has no details entry — simulates extension failure
            ],
        }
    )

    assert len(results) == 2
    r7 = next(r for r in results if r.tracking_number == "3STEST000007")
    r8 = next(r for r in results if r.tracking_number == "3STEST000008")
    assert r7.status == TrackingStatus.OUT_FOR_DELIVERY
    # 3STEST000008 falls back to GraphQL parse — status IN_TRANSIT from delivery window
    assert r8.status == TrackingStatus.IN_TRANSIT
