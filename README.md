# Dude, Where's My Package?

Package tracking service for Dutch carriers. Runs as a container with a REST API and background poller.

**[Website](https://stevendejongnl.github.io/dude-wheres-my-package/)** | **[GitHub](https://github.com/stevendejongnl/dude-wheres-my-package)** | **[Chrome Extension](https://github.com/stevendejongnl/dude-wheres-my-package/releases/latest)**

## Carrier Setup

### Amazon

**Auth type:** `browser_push` — sync runs **only via the DWMP Chrome extension**.

Amazon's bot detection reliably blocks headless logins from server IPs
(CAPTCHA, push-MFA, OTP walls). After trying every server-side workaround we
settled on the only path that actually keeps working: the extension does the
login on your own browser using credentials you've stored on the account, then
pushes the rendered orders HTML back to DWMP via `POST /browser-push`.

**How to connect:**

1. Install the [DWMP Chrome extension](https://github.com/stevendejongnl/dude-wheres-my-package/releases/latest).
2. Open the DWMP web UI → **Accounts** → **Add Amazon**.
3. Enter your Amazon email, password, and (if MFA is enabled) the TOTP
   secret from your authenticator app's setup screen. Click **Save**.
4. Open the extension's popup and click **Sync** — it opens an Amazon tab,
   signs in using the stored credentials, and pushes the orders page back.

DWMP never talks to Amazon itself — there's no Playwright running on the
server, no CAPTCHA to solve, no cookie hijacking. The credentials stored on
the account are only ever read by the extension you installed.

**MFA:** TOTP (authenticator app) is supported. Push / SMS / approval-based
MFA is not — switch to TOTP in your Amazon security settings if your account
uses push-based approval.

### PostNL

**Auth type:** `browser_payload` — sync runs **only via the DWMP Chrome extension**.

PostNL signs you in on `login.postnl.nl` (Auth0). The extension fills the
stored username and password there, reads the access token from the
`jouw.postnl.nl` session, fetches your shipments through PostNL's GraphQL API
and pushes them to DWMP.

**How to connect:** add a PostNL account with your username and password on
`/accounts`, then enable auto-sync for it in the extension popup.

### DHL

**Auth type:** `credentials` (email + password)

DHL eCommerce NL (`my.dhlecommerce.nl`) uses cookie-based sessions with email/password login.

**Steps:**

1. Create a Mijn DHL account at https://my.dhlecommerce.nl/account/sign-up (if you don't have one)
2. Connect:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/accounts/credentials \
  -H "Content-Type: application/json" \
  -d '{
    "carrier": "dhl",
    "username": "<your email>",
    "password": "<your password>"
  }'
```

3. Sync your packages:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/accounts/<id>/sync
```

**API:** REST at `my.dhlecommerce.nl/receiver-parcel-api/parcels` — returns incoming and outgoing parcels. The eCommerce account API typically returns only ~2 events per package.

**DHL Unified Tracking API (optional):** If you set the `DHL_API_KEY` environment variable, dwmp uses the [DHL Unified Tracking API](https://developer.dhl.com) to fetch rich event timelines with 6+ events per package (pickup, sorting, customs, delivery attempts, etc.). Register for free at https://developer.dhl.com to get an API key. Without it, the app falls back to Playwright scraping of the eCommerce portal.

### DPD

**Auth type:** `browser_push` — sync runs **only via the DWMP Chrome extension**.

DPD routes logins through Keycloak SSO at `login.dpdgroup.com` and protects
the parcels page with Cloudflare. Every server-side workaround we tried
(headless Playwright, cookie replay, manual HTML paste) eventually breaks —
Cloudflare binds `cf_clearance` to the TLS fingerprint of the issuing browser,
so cookies captured elsewhere don't replay from the DWMP pod's IP.

A failed sync shows as `error` on the account. After two failures in a row you
get one alert.

The extension waits up to 3 minutes for a Cloudflare check to clear. You get an
alert only when it does not, and at most once until the next successful sync.

**How to connect:**

1. Install the [DWMP Chrome extension](https://github.com/stevendejongnl/dude-wheres-my-package/releases/latest).
2. Open the DWMP web UI → **Accounts** → **Add DPD**.
3. Enter your DPD email + password and click **Save**.
4. Open the extension's popup and click **Sync** — it opens a DPD tab,
   signs in through Keycloak as *you*, and pushes the parcels HTML back
   to DWMP via `POST /browser-push`.

DWMP never talks to DPD itself — no Playwright on the server, no Keycloak
dance, no cookie hijacking. The stored credentials are only ever read by
the extension you installed.

**Public tracking** stays server-side for packages whose account is no
longer active: DPD lets guests view tracking details after verifying the
delivery postal code, and DWMP's `track()` path uses a Playwright guest
flow to hit that endpoint. That's why `postal_code` is required on each
DPD package — without it the public-track fallback has nothing to verify.

### GLS

**Auth type:** `manual_token` (no account needed — public tracking)

GLS Netherlands (`gls-info.nl`) provides public parcel tracking. No login required — just the tracking number and postal code.

**Steps:**

Add a GLS parcel directly:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages \
  -H "Content-Type: application/json" \
  -d '{
    "tracking_number": "<your GLS tracking number>",
    "carrier": "gls",
    "postal_code": "<delivery postal code>"
  }'
```

**Important:** The `postal_code` field is **required** for GLS — the API won't return tracking data without it.

Refresh to fetch the latest tracking status:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages/<id>/refresh
```

**API:** REST at `apm.gls.nl/api/tracktrace/v1` — returns detailed scan events with depot names, timestamps, and delivery confirmation.

**Note:** GLS account sync is not supported. Parcels are tracked individually using the public API.

### Trunkrs

**Auth type:** public tracking — no account needed.

Trunkrs provides public shipment tracking via `parcel.trunkrs.nl`. No login required — just the tracking number and delivery postal code.

**Steps:**

Add a Trunkrs parcel directly:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages \
  -H "Content-Type: application/json" \
  -d '{
    "tracking_number": "<your Trunkrs tracking number>",
    "carrier": "trunkrs",
    "postal_code": "<delivery postal code>"
  }'
```

**Important:** The `postal_code` field is **required** — Trunkrs redirects to an error page without it.

Refresh to fetch the latest tracking status:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages/<id>/refresh
```

**API:** Trunkrs does not expose a public REST API. dwmp fetches the Next.js tracking page and extracts shipment state, delivery window, and scan events from the embedded `__NEXT_DATA__` JSON.

**Note:** Trunkrs account sync is not supported. Parcels are tracked individually.

### Dynalogic

**Auth type:** public tracking, no account and no postal code.

Dynalogic delivers large items by appointment (a delivery window, not a carrier tracking number). Use the order number from the delivery mail as the tracking number:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages \
  -H "Content-Type: application/json" \
  -d '{
    "tracking_number": "<your Dynalogic order number>",
    "carrier": "dynalogic"
  }'
```

**API:** dwmp calls the JSON API behind `track.mydynalogic.eu` (`/api/transportorder/partial/ordernumber/<number>`). It needs no login, but it answers 403 unless the request has a browser user agent and a `Referer` that is the track page. The status comes from the active step of four, and the delivery window ("7 januari tussen 8:00 en 22:00") fills the estimated delivery and its end. Step 1 is confirmed against live data; steps 2 to 4 follow the order of the site.

**Note:** The site shows no scan times, so the one event has no real timestamp. Dynalogic account sync is not supported.

### Cainiao (AliExpress + China → Europe parcels)

**Auth type:** public tracking — no account needed.

AliExpress orders (and most other China-origin parcels) ship through dozens
of different last-mile carriers — Cainiao Warehouse, China Post, 4PX,
Yanwen, PDN Express, YunExpress, and more — but every one of them reports
into **Cainiao Global**, AliExpress's umbrella logistics tracker, keyed by
the tracking number shown on your AliExpress order. One integration covers
all of them; no need to know which sub-carrier actually delivers.

**Steps:**

Add a Cainiao/AliExpress parcel directly — no postal code needed:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages \
  -H "Content-Type: application/json" \
  -d '{
    "tracking_number": "<your AliExpress tracking number, e.g. PDN0070419160>",
    "carrier": "cainiao"
  }'
```

Refresh to fetch the latest tracking status:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages/<id>/refresh
```

**API:** `global.cainiao.com/global/detail.json` — public, unauthenticated,
returns the full scan history in English regardless of which underlying
carrier is handling the parcel.

**Note:** There's no AliExpress account sync (see below) — parcels are
tracked individually by tracking number, same as GLS and Trunkrs.

### Manual Tracking (any carrier)

You can also track individual packages without an account:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/packages \
  -H "Content-Type: application/json" \
  -d '{
    "tracking_number": "3SXXXX123456789",
    "carrier": "postnl",
    "label": "New headphones",
    "postal_code": "1234AB"
  }'
```

## Quick Start

```bash
uv sync --all-extras
uv run pytest
uv run uvicorn dwmp.api.app:app --reload
```

Then visit <http://localhost:8000/> for the web UI (package list, account setup,
notifications), or hit the JSON API directly — see below.

## Development

Tests live next to the code (`*_test.py`) — `pytest` discovers them via the
`tool.pytest.ini_options` in `pyproject.toml`. Run the full suite with:

```bash
uv run pytest src/dwmp
uv run ruff check src/dwmp
```

### Seeding a demo database

`dwmp.testing` is the canonical store for sample accounts, packages, and
notifications — one place every test, Playwright run, or manual QA session can
reach for representative data. It covers every carrier and every notification
variant the UI renders (including the `auth_failed` alert card).

Seed a fresh SQLite DB for local visual testing:

```bash
uv run python -m dwmp.testing --db /tmp/dwmp-demo.db

DB_PATH=/tmp/dwmp-demo.db POLL_INTERVAL_MINUTES=99999 \
    uv run uvicorn dwmp.api.app:app --port 8087
```

Or use it from a test:

```python
from dwmp.testing import seed_all, SAMPLE_NOTIFICATIONS

async def test_something(repo):
    ids = await seed_all(repo)
    assert len(ids["notifications"]) == len(SAMPLE_NOTIFICATIONS)
```

Granular helpers (`seed_accounts`, `seed_packages`, `seed_notifications`) plus
raw `SAMPLE_*` constants are exported from the same module if you need a
tailored subset.

### Landing-page mockups

The mockups iframed from the gh-pages landing site
(`stevendejongnl.github.io/dude-wheres-my-package`) are **generated** from
the real Jinja templates seeded with the fixtures above — the landing
site never carries a hand-maintained copy of the app HTML.

```bash
uv run python -m dwmp.mockups --out /path/to/gh-pages/mockups
```

This writes `dashboard.html`, `notifications.html`, and `timeline.html`
into the target directory. The generator boots the FastAPI app in-process
against a throwaway SQLite DB, seeds via `dwmp.testing.seed_all`, hits
the real routes with an ASGI transport, then post-processes the HTML:

- strips the HTMX CDN script + the browser-push glue (no backend, so
  they'd flap trying to call home);
- pre-opens the notifications drawer with its fetched body for the
  notifications mockup;
- expands the first seeded card's body for the timeline mockup (with
  five synthetic PostNL tracking events);
- repoints `/static/...` asset URLs at the gh-pages-side `assets/`
  folder so the iframes render the icon/favicon offline.

`extension.html` stays hand-crafted for now — the Chrome-extension popup
is client-side rendered (`popup.js` fetches from the live API), which
doesn't slot into this server-side pipeline.

The release workflow (`.github/workflows/release.yml`) runs the generator
against the cloned `gh-pages` checkout on every released version, so the
mockups stay byte-identical to production with zero manual upkeep.

## PWA (Progressive Web App)

dwmp ships a web app manifest so you can install it on your home screen and run it as a standalone app — no App Store required.

**iOS (Safari):**

1. Open the dwmp URL in Safari.
2. Tap the **Share** button (bottom centre).
3. Tap **Add to Home Screen** → **Add**.
4. Launch the app from your home screen — it opens without browser chrome.

**Android (Chrome):**

1. Open the dwmp URL in Chrome.
2. Tap the **⋮** menu → **Add to Home screen** (or accept the install banner).

**Push notifications:** After installing, tap the bell icon in the top-right of the packages page and allow notifications when prompted. dwmp sends a native push notification whenever a tracked package changes status. Notifications are deduplicated across page reloads — you won't see the same alert twice on reopen.

## Web UI

Dwmp ships a server-rendered HTML UI at `/`:

- `/` — package list with the "Track a package" modal, per-package **Refresh** and **Delete** buttons, and collapsible **Details** sections showing postal code, tracking URL, estimated delivery, source, and timestamps
- `/accounts` — connected accounts with inline add/edit/test/sync flows and a delivery postal-code field on every carrier form (enables public-tracking fallback once account sessions expire). Amazon/DPD accounts are extension-driven and show credential fields only — no server-side login button
- `/notifications` — status-change history with unread badge and two card variants: **package updates** (carrier chip, tracking number, the new status as a single pill, the delivery description, and a `was {old status} · {time}` meta line — whole card clicks through to the package list) and **carrier alerts** (red-bordered card with ⚠ icon and an inline **Reconnect →** button that deep-links to the right carrier row on `/accounts`, for when a sync fails with `auth_failed`). Rich browser push notifications mirror the data so the native banner shows carrier, status, and event description.
- `/login` / `/logout` — password gate (only enabled when `PASSWORD_HASH` is set)

Form submissions show a loading overlay (blur + spinner) to prevent double-clicks.

All UI routes sit behind the same auth middleware as the API.

## Authentication

If the `PASSWORD_HASH` environment variable is set, every route except
`/health`, `/login`, `/api/v1/auth/token`, `/static`, `/docs`, `/openapi.json`
and `/redoc` requires auth. If it's unset, the app is open — fine for a
trusted LAN, not fine for the public internet.

Browsers get a cookie session via `/login`. The DWMP Chrome extension
exchanges the password for a long-lived JWT (365-day expiry) and presents
it as a `Bearer` token on every API call. Other API clients do the same:

```bash
curl -X POST https://dwmp.madebysteven.nl/api/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"password": "<your password>"}'
# → {"token": "eyJhbGciOi..."}
```

Then send `Authorization: Bearer <token>` on subsequent calls.

Generate a `PASSWORD_HASH` with:

```bash
python -c "from argon2 import PasswordHasher; print(PasswordHasher().hash('your-password'))"
```

## API

### Auth

```
POST   /api/v1/auth/token             # Exchange password for a JWT Bearer token
```

### Carriers

```
GET    /api/v1/carriers               # List carriers with auth_type and setup hints
```

### Accounts (connect carrier accounts)

```
POST   /api/v1/accounts/test/credentials  # Dry-run credentials without saving
POST   /api/v1/accounts/test/token        # Dry-run manual token without saving
POST   /api/v1/accounts/token             # Connect with manual token (PostNL, DPD)
POST   /api/v1/accounts/credentials       # Connect with email/password (Amazon, DHL)
GET    /api/v1/accounts                   # List connected accounts (tokens stripped)
GET    /api/v1/accounts/{id}              # Account details
DELETE /api/v1/accounts/{id}              # Disconnect account
POST   /api/v1/accounts/{id}/sync         # Force sync packages from account
POST   /api/v1/accounts/{id}/browser-push # Chrome extension: push scraped HTML keyed to one account
POST   /api/v1/browser-push               # Chrome extension: push scraped HTML, carrier auto-detected from URL
```

### Packages

```
GET    /api/v1/packages               # List all packages (from accounts + manual)
POST   /api/v1/packages               # Manually add {tracking_number, carrier, label?, postal_code?}
GET    /api/v1/packages/{id}          # Package details + event history
DELETE /api/v1/packages/{id}          # Stop tracking
POST   /api/v1/packages/{id}/refresh  # Force refresh single package
```

### Notifications

```
GET    /api/v1/notifications              # List notifications (query: limit, offset)
GET    /api/v1/notifications/unread-count # {"count": N}
POST   /api/v1/notifications/{id}/read    # Mark single notification read
POST   /api/v1/notifications/read-all     # Mark everything read
```

### Health

```
GET    /health                        # Health check + version
```

## Docker

```bash
docker build -t dwmp .
docker run -p 8000:8000 -v dwmp-data:/app/data dwmp
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `DB_PATH` | `dwmp.db` | SQLite database file path |
| `POLL_INTERVAL_MINUTES` | `30` | Background polling interval |
| `GC_ENABLED` | `true` | Daily garbage collector. Set `false`/`0`/`no` to disable. Prunes parcels stuck at `unknown` that the carrier never resolved (`GC_STALE_UNKNOWN_DAYS` old **and** past `MAX_CONSECUTIVE_FAILURES` failed lookups, no scan events — account- or manually-added), plus delivered/returned history past the retention window. Deletions cascade to events and notifications; housekeeping only, never notified. |
| `GC_STALE_UNKNOWN_DAYS` | `14` | Age threshold before a dead `unknown` parcel is pruned. |
| `GC_DELIVERED_DAYS` | `180` | Delete `delivered`/`returned` parcels not updated in this many days. `0` keeps delivered history forever. |
| `SYNC_STALE_HOURS` | `6` | Alert (notification and Telegram) when an account has had no successful sync for this long, for example after a failing login. One alert until it syncs again. `0` disables. |
| `PASSWORD_HASH` | *(unset)* | Argon2 hash of the login password. Unset → open access. See *Authentication* above for how to generate it. |
| `JWT_SECRET` | *(random)* | HS256 signing secret for session JWTs. Defaults to a per-process random value, so sessions invalidate on every restart unless you pin it. |
| `TZ` | `Europe/Amsterdam` | Display timezone for rendered dates/times in the web UI. |
| `PLAYWRIGHT_BROWSER_CHANNEL` | `chrome` | Playwright browser channel used by the DPD guest-track flow (public tracking fallback). Set empty to use bundled Chromium. |
| `DHL_API_KEY` | *(unset)* | Free API key from [developer.dhl.com](https://developer.dhl.com). Enables rich event timeline for DHL packages (6+ events). Without it, falls back to Playwright scraping. |
| `DWMP_PUBLIC_URL` | *(unset)* | Public-facing URL (e.g. `https://dwmp.madebysteven.nl`). Used by the Chrome extension's service worker when DWMP sits behind a reverse proxy or Cloudflare and its origin differs from the one the extension's popup was opened against. |
| `TELEGRAM_BOT_TOKEN` | *(unset)* | Telegram bot token (from `@BotFather`). When set together with `TELEGRAM_CHAT_ID`, dwmp sends a Telegram message for every package status change. |
| `TELEGRAM_CHAT_ID` | *(unset)* | Telegram chat or user ID to deliver status-change notifications to. Obtain it from `@userinfobot` or by messaging your bot and calling `getUpdates`. |
| `POD_NAME` | *(unset)* | Kubernetes Pod name (typically injected via the Downward API). When set, Telegram notifications include the pod name as context — useful in multi-replica deployments. |

## Kubernetes

```bash
kubectl apply -f kubernetes/
```

The app honors an `X-Ingress-Path` header for reverse proxies that strip a URL
prefix (used by the Home Assistant addon's ingress). Without the header the app
behaves as a plain root-mounted service, so direct-port and Kubernetes
deployments need no extra configuration.

## Home Assistant

Two pieces, designed to be installed together:

1. **Run dwmp as an HA addon** — wraps this image, exposes the web UI through
   HA ingress (sidebar tile), persists the database to the addon's `/data`
   volume. Install from
   [`madebysteven-ha-addons`](https://github.com/stevendejongnl/madebysteven-ha-addons):
   add the repo under *Settings → Add-ons → Add-on Store → ⋮ → Repositories*,
   then install **Dude, Where's My Package?** Set a password in the addon
   config and start it.

2. **Add the HA integration** — exposes parcels as `sensor.dwmp_packages`
   plus a Lovelace card and `dwmp_package_status_changed` events for
   automations. Install via HACS:
   add [`stevens-home-assistant-integrations`](https://github.com/stevendejongnl/stevens-home-assistant-integrations)
   as a custom repository (Integration), download, restart HA, then configure
   it against the addon's URL (e.g. `http://local-dwmp:8000`) and the password
   set in step 1.

The addon talks to dwmp over HTTP on its hassio-DNS hostname; the integration
talks to dwmp via the same REST API used by the curl examples above.

## License

MIT
