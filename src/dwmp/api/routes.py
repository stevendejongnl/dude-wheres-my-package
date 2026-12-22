import asyncio
import json
from collections.abc import AsyncIterator
from importlib.metadata import version as pkg_version
from urllib.parse import parse_qs

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import Response as RawResponse
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from dwmp.api import _log_stream
from dwmp.api.auth import create_token, verify_password
from dwmp.api.dependencies import get_repository, get_tracking_service, get_web_push_notifier
from dwmp.carriers.base import CarrierAuthError, CarrierSyncError
from dwmp.services.telegram_notifier import TelegramNotifier
from dwmp.services.tracking import TrackingService
from dwmp.services.web_push_notifier import WebPushNotifier
from dwmp.storage.repository import PackageRepository

router = APIRouter(prefix="/api/v1")

GITHUB_REPO = "stevendejongnl/dude-wheres-my-package"


# --- Request models ---

class AddPackageRequest(BaseModel):
    tracking_number: str
    carrier: str
    label: str | None = None
    postal_code: str | None = None


class CredentialsRequest(BaseModel):
    carrier: str
    username: str
    password: str
    totp_secret: str | None = None
    lookback_days: int = 30


class ManualTokenRequest(BaseModel):
    carrier: str
    access_token: str
    refresh_token: str | None = None
    lookback_days: int = 30
    user_agent: str | None = None


class AuthTokenRequest(BaseModel):
    password: str


class SyncFailureRequest(BaseModel):
    error: str


class CloudflareAlertRequest(BaseModel):
    carrier: str



def _has_stored_credentials(tokens: dict | None) -> bool:
    """Check if an account has stored login credentials in its refresh_token."""
    if not tokens:
        return False
    refresh = tokens.get("refresh_token")
    if not refresh or not isinstance(refresh, str):
        return False
    try:
        creds = json.loads(refresh)
        return isinstance(creds, dict) and bool(
            creds.get("email") or creds.get("username")
        )
    except (json.JSONDecodeError, TypeError):
        return False


# --- Auth endpoints ---


@router.post("/auth/token")
async def get_auth_token(body: AuthTokenRequest) -> dict:
    if not verify_password(body.password):
        raise HTTPException(status_code=401, detail="Invalid password")
    return {"token": create_token()}


# --- Carrier endpoints ---

MANUAL_TOKEN_HELP = (
    "Log in at the carrier's website, open browser DevTools (F12) > "
    "Network tab, look for API requests with an Authorization header, "
    "and use POST /api/v1/accounts/token with the Bearer token value."
)


@router.get("/carriers")
async def list_carriers(
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    carriers = []
    for name in service.list_carriers():
        carrier = service.get_carrier(name)
        entry: dict = {
            "name": name,
            "auth_type": carrier.auth_type if carrier else "unknown",
        }
        if carrier and carrier.auth_type == "manual_token":
            entry["auth_hint"] = MANUAL_TOKEN_HELP
        carriers.append(entry)
    return carriers


# --- Account endpoints ---

@router.post("/accounts/test/credentials")
async def test_credentials(
    body: CredentialsRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    try:
        await service.validate_account_credentials(
            body.carrier, body.username, body.password,
            totp_secret=body.totp_secret,
        )
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"ok": True}


@router.post("/accounts/test/token")
async def test_token(
    body: ManualTokenRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    try:
        await service.validate_account_manual_token(
            body.carrier, body.access_token, body.refresh_token,
            user_agent=body.user_agent,
        )
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return {"ok": True}


@router.post("/accounts/credentials", status_code=201)
async def connect_credentials(
    body: CredentialsRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    try:
        return await service.connect_account_credentials(
            body.carrier, body.username, body.password, body.lookback_days,
            totp_secret=body.totp_secret,
        )
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/accounts/token", status_code=201)
async def connect_manual_token(
    body: ManualTokenRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    try:
        return await service.connect_account_manual_token(
            body.carrier, body.access_token, body.refresh_token, body.lookback_days,
            user_agent=body.user_agent,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))



@router.get("/accounts")
async def list_accounts(
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    accounts = await service.list_accounts()
    for account in accounts:
        account["has_credentials"] = _has_stored_credentials(
            account.get("tokens"),
        )
        account.pop("tokens", None)
    return accounts


@router.get("/accounts/{account_id}")
async def get_account(
    account_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    account = await service.get_account(account_id)
    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")
    account["has_credentials"] = _has_stored_credentials(
        account.get("tokens"),
    )
    account.pop("tokens", None)
    return account


@router.get("/accounts/{account_id}/credentials")
async def get_account_credentials(
    account_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    """Return stored login credentials for the Chrome extension auto-login.

    Only returns credentials when they are stored in the account's
    refresh_token (e.g. DPD Keycloak email + password). The extension
    uses these to fill in the carrier login form in a real browser tab.
    """
    try:
        return await service.get_account_credentials(account_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/accounts/{account_id}", status_code=204)
async def delete_account(
    account_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> Response:
    deleted = await service.delete_account(account_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Account not found")
    return Response(status_code=204)


class BrowserPushRequest(BaseModel):
    html: str


class UniversalBrowserPushRequest(BaseModel):
    html: str
    url: str


class BrowserPayloadRequest(BaseModel):
    payload: dict


@router.post("/alerts/cloudflare", status_code=204)
async def alert_cloudflare(
    body: CloudflareAlertRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> Response:
    """Forward a Cloudflare-challenge alert from the extension.

    The extension's own chrome.notifications popup only shows inside the
    headless Kasm session where nobody is looking. Creating a DWMP
    notification lets the HA integration fire an event for automations;
    Telegram is sent directly, gated on the same dedup so repeated sync
    attempts don't spam.
    """
    created = await service.notify_cloudflare_challenge(body.carrier)
    if created:
        await TelegramNotifier().send_cloudflare_challenge(body.carrier)
    return Response(status_code=204)


# URL hostname → carrier name mapping for universal browser-push.
_URL_CARRIER_MAP: list[tuple[str, str]] = [
    ("amazon.nl", "amazon"),
    ("amazon.com", "amazon"),
    ("amazon.de", "amazon"),
    ("dpdgroup.com", "dpd"),
    ("dpd.nl", "dpd"),
    ("postnl.nl", "postnl"),
    ("dhlecommerce.nl", "dhl"),
    ("dhl.nl", "dhl"),
    ("dhl.com", "dhl"),
]


@router.post("/browser-push")
async def universal_browser_push(
    body: UniversalBrowserPushRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    """Universal browser-push: detect carrier from URL, find account, sync.

    The DWMP Chrome extension POSTs ``{html, url}`` here after scraping a
    carrier site in a real browser tab. We map the URL to a carrier, find
    the account, and sync.
    """
    from urllib.parse import urlparse
    hostname = urlparse(body.url).hostname or ""

    carrier_name = None
    for domain, carrier in _URL_CARRIER_MAP:
        if hostname == domain or hostname.endswith("." + domain):
            carrier_name = carrier
            break

    if not carrier_name:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown carrier site: {hostname}. "
            f"Supported: Amazon, DPD, PostNL, DHL.",
        )

    account = await service.find_account_by_carrier(carrier_name)
    if not account:
        raise HTTPException(
            status_code=404,
            detail=f"No {carrier_name} account connected. "
            f"Add one in the Accounts page first.",
        )

    try:
        return await service.sync_account_from_html(account["id"], body.html)
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except CarrierSyncError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/accounts/{account_id}/browser-push")
async def browser_push(
    account_id: int,
    body: BrowserPushRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    """Accept raw HTML captured by the DWMP Chrome extension and sync from it.

    The extension scrapes the carrier site in the user's real browser and
    POSTs the HTML here keyed to a specific account. Use ``POST
    /browser-push`` (no account_id) for auto-detection by URL.
    """
    try:
        return await service.sync_account_from_html(account_id, body.html)
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except CarrierSyncError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/accounts/{account_id}/browser-payload")
async def browser_payload(
    account_id: int,
    body: BrowserPayloadRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    try:
        return await service.sync_account_from_browser_payload(
            account_id, body.payload
        )
    except CarrierAuthError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except CarrierSyncError as exc:
        raise HTTPException(status_code=502, detail=exc.message)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/accounts/{account_id}/sync-failure", status_code=204)
async def sync_failure(
    account_id: int,
    body: SyncFailureRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> Response:
    """The extension could not sync this account."""
    try:
        alert = await service.report_sync_failure(account_id, body.error)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    if alert:
        account = await service.get_account(account_id)
        await TelegramNotifier().send_sync_failure(account["carrier"], body.error)
    return Response(status_code=204)


# --- Package endpoints ---

@router.post("/packages", status_code=201)
async def add_package(
    body: AddPackageRequest,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    try:
        return await service.add_package(
            tracking_number=body.tracking_number,
            carrier=body.carrier,
            label=body.label,
            postal_code=body.postal_code,
        )
    except ValueError:
        raise HTTPException(status_code=409, detail="Package already tracked")


@router.get("/packages")
async def list_packages(
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    return await service.list_packages()


@router.get("/packages/{package_id}")
async def get_package(
    package_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    pkg = await service.get_package(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail="Package not found")
    return pkg


@router.delete("/packages/{package_id}", status_code=204)
async def delete_package(
    package_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> Response:
    deleted = await service.delete_package(package_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Package not found")
    return Response(status_code=204)


@router.post("/packages/{package_id}/refresh")
async def refresh_package(
    package_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    pkg = await service.refresh_package(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail="Package not found")
    return pkg


@router.post("/packages/{package_id}/resolve")
async def resolve_package(
    package_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    """Manually mark a package as delivered when a carrier's tracking has gone stale."""
    pkg = await service.mark_delivered(package_id)
    if pkg is None:
        raise HTTPException(status_code=404, detail="Package not found")
    return pkg


# --- Notification endpoints ---

@router.get("/notifications")
async def list_notifications(
    limit: int = 50,
    offset: int = 0,
    service: TrackingService = Depends(get_tracking_service),
) -> list[dict]:
    return await service.list_notifications(limit, offset)


@router.get("/notifications/unread-count")
async def unread_count(
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    count = await service.get_unread_notification_count()
    return {"count": count}


@router.post("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: int,
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    marked = await service.mark_notification_read(notification_id)
    if not marked:
        raise HTTPException(status_code=404, detail="Notification not found or already read")
    return {"status": "ok"}


@router.post("/notifications/read-all")
async def mark_all_read(
    service: TrackingService = Depends(get_tracking_service),
) -> dict:
    count = await service.mark_all_notifications_read()
    return {"marked": count}


# --- Chrome extension auto-update endpoint ---


@router.get("/extension/updates.xml")
async def extension_update_xml(request: Request) -> RawResponse:
    """Chrome extension auto-update manifest.

    Chrome sends ``?x=id%3D<ext_id>%26v%3D<version>%26...``.
    We echo the extension ID back and always advertise the current
    server version — Chrome decides whether to install it.
    """
    version = pkg_version("dude-wheres-my-package")
    crx_url = (
        f"https://github.com/{GITHUB_REPO}/releases/download/"
        f"v{version}/dwmp-chrome-extension-{version}.crx"
    )

    # Parse extension ID from Chrome's query string
    appid = "extension"
    x_param = request.query_params.get("x", "")
    if x_param:
        parsed = parse_qs(x_param)
        appid = parsed.get("id", [appid])[0]

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<gupdate xmlns="http://www.google.com/update2/response" protocol="2.0">\n'
        f'  <app appid="{appid}">\n'
        f'    <updatecheck crbversion="*" version="{version}" src="{crx_url}"/>\n'
        "  </app>\n"
        "</gupdate>\n"
    )
    return RawResponse(content=xml, media_type="application/xml")



# --- Extension log endpoints ---


class ExtensionLogsRequest(BaseModel):
    entries: list[dict]


@router.post("/logs", status_code=204)
async def ingest_extension_logs(
    body: ExtensionLogsRequest,
    repo: PackageRepository = Depends(get_repository),
) -> None:
    if body.entries:
        await repo.add_extension_log_entries(body.entries)


@router.get("/logs")
async def get_extension_logs(
    limit: int = 500,
    level: str | None = None,
    context: str | None = None,
    since: str | None = None,
    repo: PackageRepository = Depends(get_repository),
) -> list[dict]:
    return await repo.list_extension_logs(limit=limit, level=level, context=context, since=since)


@router.get("/logs/stream")
async def stream_logs(request: Request) -> StreamingResponse:
    queue = _log_stream.subscribe()

    async def generate() -> AsyncIterator[str]:
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    entry = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"data: {json.dumps(entry)}\n\n"
                except TimeoutError:
                    yield ": keepalive\n\n"
        finally:
            _log_stream.unsubscribe(queue)

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.delete("/logs", status_code=204)
async def clear_extension_logs(
    repo: PackageRepository = Depends(get_repository),
) -> None:
    await repo.clear_extension_logs()


# --- Web Push subscription management ---


class PushSubscribeRequest(BaseModel):
    endpoint: str
    p256dh: str
    auth: str


class PushUnsubscribeRequest(BaseModel):
    endpoint: str


@router.get("/push/vapid-public-key")
async def get_vapid_public_key(
    notifier: WebPushNotifier = Depends(get_web_push_notifier),
) -> dict:
    return {"publicKey": notifier.public_key}


@router.post("/push/subscribe", status_code=204)
async def push_subscribe(
    body: PushSubscribeRequest,
    notifier: WebPushNotifier = Depends(get_web_push_notifier),
) -> None:
    await notifier.add_subscription(body.endpoint, body.p256dh, body.auth)


@router.delete("/push/subscribe", status_code=204)
async def push_unsubscribe(
    body: PushUnsubscribeRequest,
    notifier: WebPushNotifier = Depends(get_web_push_notifier),
) -> None:
    await notifier.remove_subscription(body.endpoint)
