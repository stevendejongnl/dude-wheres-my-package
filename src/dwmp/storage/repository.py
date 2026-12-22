import json
import os
from datetime import UTC, datetime, timedelta
from pathlib import Path

import aiosqlite

DB_PATH = Path(os.environ.get("DB_PATH", "dwmp.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    carrier TEXT NOT NULL,
    auth_type TEXT NOT NULL,
    tokens TEXT,
    username TEXT,
    lookback_days INTEGER NOT NULL DEFAULT 30,
    status TEXT NOT NULL DEFAULT 'connected',
    status_message TEXT,
    last_synced TEXT,
    sync_enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(carrier, username)
);

CREATE TABLE IF NOT EXISTS packages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tracking_number TEXT NOT NULL,
    carrier TEXT NOT NULL,
    label TEXT,
    postal_code TEXT,
    account_id INTEGER REFERENCES accounts(id) ON DELETE SET NULL,
    source TEXT NOT NULL DEFAULT 'manual',
    current_status TEXT NOT NULL DEFAULT 'unknown',
    estimated_delivery TEXT,
    delivery_window_end TEXT,
    last_refreshed_at TEXT,
    tracking_url TEXT,
    consecutive_failures INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(tracking_number, carrier)
);

CREATE TABLE IF NOT EXISTS tracking_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    package_id INTEGER NOT NULL REFERENCES packages(id) ON DELETE CASCADE,
    timestamp TEXT NOT NULL,
    status TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT,
    proof_photos TEXT,
    UNIQUE(package_id, timestamp, status)
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    package_id INTEGER REFERENCES packages(id) ON DELETE CASCADE,
    old_status TEXT NOT NULL,
    new_status TEXT NOT NULL,
    tracking_number TEXT NOT NULL,
    carrier TEXT NOT NULL,
    label TEXT,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS extension_logs (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    ts         TEXT NOT NULL,
    level      TEXT NOT NULL,
    category   TEXT NOT NULL,
    message    TEXT NOT NULL,
    data       TEXT,
    context    TEXT NOT NULL DEFAULT 'sw',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_extension_logs_ts ON extension_logs (ts DESC);

CREATE TABLE IF NOT EXISTS push_subscriptions (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    endpoint   TEXT NOT NULL UNIQUE,
    p256dh     TEXT NOT NULL,
    auth       TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


class PackageRepository:
    def __init__(self, db_path: Path = DB_PATH) -> None:
        self._db_path = db_path
        self._db: aiosqlite.Connection | None = None

    async def init(self) -> None:
        self._db = await aiosqlite.connect(self._db_path)
        self._db.row_factory = aiosqlite.Row
        await self._db.execute("PRAGMA foreign_keys = ON")
        await self._db.executescript(SCHEMA)
        await self._migrate()

    async def close(self) -> None:
        if self._db:
            await self._db.close()

    async def _migrate(self) -> None:
        """Run schema migrations for existing databases."""
        # v1.8: make notifications.package_id nullable for auth-failure notifications
        cursor = await self.db.execute("PRAGMA table_info(notifications)")
        for col in await cursor.fetchall():
            if col["name"] == "package_id" and col["notnull"]:
                await self.db.executescript("""
                    CREATE TABLE notifications_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        package_id INTEGER REFERENCES packages(id) ON DELETE CASCADE,
                        old_status TEXT NOT NULL,
                        new_status TEXT NOT NULL,
                        tracking_number TEXT NOT NULL,
                        carrier TEXT NOT NULL,
                        label TEXT,
                        is_read INTEGER NOT NULL DEFAULT 0,
                        created_at TEXT NOT NULL
                    );
                    INSERT INTO notifications_new SELECT * FROM notifications;
                    DROP TABLE notifications;
                    ALTER TABLE notifications_new RENAME TO notifications;
                """)
                break

        # v1.20: add packages.last_refreshed_at for unified-refresh scheduling,
        # plus packages.tracking_url as the escape hatch for carriers whose
        # public tracking lookup needs more than (tracking_number, postal_code)
        # — notably Amazon, where the per-parcel share token only surfaces on
        # the authenticated orders page and must be captured at discovery time.
        cursor = await self.db.execute("PRAGMA table_info(packages)")
        cols = {col["name"] for col in await cursor.fetchall()}
        if "delivery_window_end" not in cols:
            await self.db.execute(
                "ALTER TABLE packages ADD COLUMN delivery_window_end TEXT"
            )
            await self.db.commit()
        if "last_refreshed_at" not in cols:
            await self.db.execute(
                "ALTER TABLE packages ADD COLUMN last_refreshed_at TEXT"
            )
            await self.db.commit()
        if "tracking_url" not in cols:
            await self.db.execute(
                "ALTER TABLE packages ADD COLUMN tracking_url TEXT"
            )
            await self.db.commit()

        # v1.25: add accounts.postal_code so account-discovered packages
        # can inherit the delivery postal code for public tracking (DPD
        # guest verification, etc).
        cursor = await self.db.execute("PRAGMA table_info(accounts)")
        acct_cols = {col["name"] for col in await cursor.fetchall()}
        if "postal_code" not in acct_cols:
            await self.db.execute(
                "ALTER TABLE accounts ADD COLUMN postal_code TEXT"
            )
            await self.db.commit()

        # v1.38: add accounts.sync_enabled toggle
        if "sync_enabled" not in acct_cols:
            await self.db.execute(
                "ALTER TABLE accounts ADD COLUMN sync_enabled INTEGER NOT NULL DEFAULT 1"
            )
            await self.db.commit()

        # v1.27: add notifications.description for richer notification messages
        cursor = await self.db.execute("PRAGMA table_info(notifications)")
        notif_cols = {col["name"] for col in await cursor.fetchall()}
        if "description" not in notif_cols:
            await self.db.execute(
                "ALTER TABLE notifications ADD COLUMN description TEXT"
            )
            await self.db.commit()

        # v1.41: Amazon + DPD switched from server-side Playwright login
        # to browser-push only. Flip the auth_type on any pre-existing
        # accounts so the new service layer treats them correctly.
        # Stored credentials (username, tokens.refresh_token JSON) are
        # preserved — the Chrome extension reads them to perform the login
        # in the user's own browser.
        await self.db.execute(
            "UPDATE accounts SET auth_type = 'browser_push' "
            "WHERE carrier IN ('amazon', 'dpd') "
            "AND auth_type IN ('credentials', 'manual_token')"
        )
        await self.db.commit()

        # v1.53: add packages.consecutive_failures for staleness detection —
        # packages that repeatedly return nothing are skipped by the scheduler.
        cursor = await self.db.execute("PRAGMA table_info(packages)")
        pkg_cols = {col["name"] for col in await cursor.fetchall()}
        if "consecutive_failures" not in pkg_cols:
            await self.db.execute(
                "ALTER TABLE packages ADD COLUMN consecutive_failures INTEGER NOT NULL DEFAULT 0"
            )
            await self.db.commit()

        # v1.51: collapse extension_token → browser_payload. PostNL never
        # used the PATCH /accounts/{id}/token flow in production — the
        # extension always POSTs to /accounts/{id}/browser-payload.
        await self.db.execute(
            "UPDATE accounts SET auth_type = 'browser_payload' "
            "WHERE auth_type = 'extension_token'"
        )
        await self.db.commit()

        # v1.42: clean up duplicate timeline events caused by datetime.now()
        # fallback timestamps. Keeps the earliest event per
        # (package_id, status, description) group.
        await self.db.execute(
            """DELETE FROM tracking_events
               WHERE id NOT IN (
                   SELECT MIN(id)
                   FROM tracking_events
                   GROUP BY package_id, status, description
               )"""
        )
        await self.db.commit()

        # v1.65: add packages.resolved_manually. Without this, a package the
        # user manually marked delivered (because a carrier's own tracking
        # is permanently stuck, e.g. Amazon self-delivery) gets silently
        # overwritten back to the stale status on the very next sync — the
        # account-sync and refresh_package status writers need to know to
        # leave it alone.
        cursor = await self.db.execute("PRAGMA table_info(packages)")
        pkg_cols = {col["name"] for col in await cursor.fetchall()}
        if "resolved_manually" not in pkg_cols:
            await self.db.execute(
                "ALTER TABLE packages ADD COLUMN resolved_manually "
                "INTEGER NOT NULL DEFAULT 0"
            )
            await self.db.commit()

        # v1.70: add tracking_events.proof_photos (JSON array of image URLs)
        # for carriers that expose delivery proof photos — currently PDN
        # Express, looked up via Cainiao's PDN-specific enrichment call.
        cursor = await self.db.execute("PRAGMA table_info(tracking_events)")
        event_cols = {col["name"] for col in await cursor.fetchall()}
        if "proof_photos" not in event_cols:
            await self.db.execute(
                "ALTER TABLE tracking_events ADD COLUMN proof_photos TEXT"
            )
            await self.db.commit()

    @property
    def db(self) -> aiosqlite.Connection:
        assert self._db is not None, "Repository not initialized — call init() first"
        return self._db

    # --- Account methods ---

    async def add_account(
        self,
        carrier: str,
        auth_type: str,
        tokens: dict | None = None,
        username: str | None = None,
        lookback_days: int = 30,
        postal_code: str | None = None,
    ) -> int:
        now = datetime.now(UTC).isoformat()
        tokens_json = json.dumps(tokens) if tokens else None
        try:
            cursor = await self.db.execute(
                """INSERT INTO accounts
                   (carrier, auth_type, tokens, username, lookback_days,
                    postal_code, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (carrier, auth_type, tokens_json, username, lookback_days,
                 postal_code, now, now),
            )
            await self.db.commit()
            assert cursor.lastrowid is not None
            return cursor.lastrowid
        except aiosqlite.IntegrityError:
            raise ValueError(f"Account for {carrier} ({username}) already exists")

    async def get_account(self, account_id: int) -> dict | None:
        cursor = await self.db.execute(
            "SELECT * FROM accounts WHERE id = ?", (account_id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        result = dict(row)
        result["tokens"] = json.loads(result["tokens"]) if result["tokens"] else None
        return result

    async def list_accounts(self) -> list[dict]:
        cursor = await self.db.execute(
            "SELECT * FROM accounts ORDER BY created_at DESC"
        )
        rows = [dict(row) for row in await cursor.fetchall()]
        for row in rows:
            row["tokens"] = json.loads(row["tokens"]) if row["tokens"] else None
        return rows

    async def delete_account(self, account_id: int) -> bool:
        cursor = await self.db.execute(
            "DELETE FROM accounts WHERE id = ?", (account_id,)
        )
        await self.db.commit()
        return cursor.rowcount > 0

    async def update_account(
        self,
        account_id: int,
        tokens: dict,
        username: str | None = None,
        lookback_days: int = 30,
        postal_code: str | None = None,
    ) -> bool:
        """Update an existing account's credentials and settings.

        Overwrites tokens, username, lookback_days, and postal_code; resets
        status to 'connected' and clears status_message (callers reach this
        method only after a successful Test). Leaves carrier, auth_type,
        created_at, and last_synced untouched.
        """
        now = datetime.now(UTC).isoformat()
        tokens_json = json.dumps(tokens)
        try:
            cursor = await self.db.execute(
                """UPDATE accounts
                   SET tokens = ?, username = ?, lookback_days = ?,
                       postal_code = ?,
                       status = 'connected', status_message = NULL,
                       updated_at = ?
                   WHERE id = ?""",
                (tokens_json, username, lookback_days, postal_code, now,
                 account_id),
            )
            await self.db.commit()
        except aiosqlite.IntegrityError:
            raise ValueError(
                "Another account with that username already exists for this carrier",
            )
        return cursor.rowcount > 0

    async def update_account_tokens(
        self, account_id: int, tokens: dict
    ) -> None:
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE accounts SET tokens = ?, updated_at = ? WHERE id = ?",
            (json.dumps(tokens), now, account_id),
        )
        await self.db.commit()

    async def update_account_status(
        self, account_id: int, status: str, message: str | None = None
    ) -> None:
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE accounts SET status = ?, status_message = ?, updated_at = ? WHERE id = ?",
            (status, message, now, account_id),
        )
        await self.db.commit()

    async def update_account_last_synced(self, account_id: int) -> None:
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE accounts SET last_synced = ?, updated_at = ? WHERE id = ?",
            (now, now, account_id),
        )
        await self.db.commit()

    async def update_account_settings(
        self,
        account_id: int,
        lookback_days: int,
        postal_code: str | None = None,
    ) -> bool:
        """Update only non-credential settings without touching tokens."""
        now = datetime.now(UTC).isoformat()
        cursor = await self.db.execute(
            """UPDATE accounts
               SET lookback_days = ?, postal_code = ?, updated_at = ?
               WHERE id = ?""",
            (lookback_days, postal_code, now, account_id),
        )
        await self.db.commit()
        return cursor.rowcount > 0

    async def update_account_sync_enabled(
        self, account_id: int, enabled: bool,
    ) -> bool:
        now = datetime.now(UTC).isoformat()
        cursor = await self.db.execute(
            "UPDATE accounts SET sync_enabled = ?, updated_at = ? WHERE id = ?",
            (1 if enabled else 0, now, account_id),
        )
        await self.db.commit()
        return cursor.rowcount > 0

    # --- Package methods ---

    async def add_package(
        self,
        tracking_number: str,
        carrier: str,
        label: str | None = None,
        postal_code: str | None = None,
        account_id: int | None = None,
        source: str = "manual",
        tracking_url: str | None = None,
    ) -> int:
        now = datetime.now(UTC).isoformat()
        try:
            cursor = await self.db.execute(
                """INSERT INTO packages
                   (tracking_number, carrier, label, postal_code,
                    account_id, source, tracking_url, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (tracking_number, carrier, label, postal_code,
                 account_id, source, tracking_url, now, now),
            )
            await self.db.commit()
            assert cursor.lastrowid is not None
            return cursor.lastrowid
        except aiosqlite.IntegrityError:
            raise ValueError(f"Package {tracking_number} ({carrier}) is already tracked")

    async def get_package(self, package_id: int) -> dict | None:
        cursor = await self.db.execute(
            """SELECT p.*, a.last_synced AS account_last_synced
               FROM packages p
               LEFT JOIN accounts a ON p.account_id = a.id
               WHERE p.id = ?""",
            (package_id,),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def find_package(self, tracking_number: str, carrier: str) -> dict | None:
        cursor = await self.db.execute(
            "SELECT * FROM packages WHERE tracking_number = ? AND carrier = ?",
            (tracking_number, carrier),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def find_package_by_order_prefix(
        self, order_id: str, carrier: str
    ) -> dict | None:
        """Find a package keyed by ``order_id`` or ``order_id#<shipmentId>``.

        Amazon drops the per-shipment ship-track link once an order is
        delivered, so a later scrape re-keys that order by its bare order ID.
        This lets the persist path reconcile the bare ID against the existing
        ``orderId#shipmentId`` row instead of spawning a duplicate that can
        never dedupe against it.
        """
        cursor = await self.db.execute(
            "SELECT * FROM packages WHERE carrier = ? "
            "AND (tracking_number = ? OR tracking_number LIKE ?) "
            "ORDER BY id LIMIT 1",
            (carrier, order_id, f"{order_id}#%"),
        )
        row = await cursor.fetchone()
        return dict(row) if row else None

    async def list_packages(self) -> list[dict]:
        cursor = await self.db.execute(
            """SELECT p.*, a.last_synced AS account_last_synced
               FROM packages p
               LEFT JOIN accounts a ON p.account_id = a.id
               ORDER BY p.created_at DESC"""
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def list_packages_by_account(self, account_id: int) -> list[dict]:
        cursor = await self.db.execute(
            "SELECT * FROM packages WHERE account_id = ? ORDER BY created_at DESC",
            (account_id,),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def delete_package(self, package_id: int) -> bool:
        cursor = await self.db.execute(
            "DELETE FROM packages WHERE id = ?", (package_id,)
        )
        await self.db.commit()
        return cursor.rowcount > 0

    async def gc_packages(
        self,
        *,
        stale_unknown_days: int,
        stale_unknown_min_failures: int,
        delivered_days: int,
    ) -> dict[str, int]:
        """Delete packages no longer worth keeping. Two independent sweeps:

        - Dead parcels: status still ``unknown`` with no tracking events after
          ``stale_unknown_days`` days *and* ``stale_unknown_min_failures``
          failed lookups — the carrier never resolved them (orphaned account
          labels, retailer-side return barcodes, typo'd manual numbers).
        - Aged history: ``delivered`` / ``returned`` parcels not updated for
          ``delivered_days`` days. ``delivered_days <= 0`` disables this sweep.

        tracking_events and notifications cascade-delete with the package
        (schema FKs + ``PRAGMA foreign_keys = ON`` from :meth:`init`).
        """
        now = datetime.now(UTC)
        stale_cutoff = (now - timedelta(days=stale_unknown_days)).isoformat()

        stale_cur = await self.db.execute(
            """DELETE FROM packages
               WHERE current_status = 'unknown'
                 AND consecutive_failures >= ?
                 AND created_at < ?
                 AND NOT EXISTS (
                     SELECT 1 FROM tracking_events
                     WHERE tracking_events.package_id = packages.id
                 )""",
            (stale_unknown_min_failures, stale_cutoff),
        )
        stale_deleted = stale_cur.rowcount

        delivered_deleted = 0
        if delivered_days > 0:
            delivered_cutoff = (now - timedelta(days=delivered_days)).isoformat()
            del_cur = await self.db.execute(
                """DELETE FROM packages
                   WHERE current_status IN ('delivered', 'returned')
                     AND updated_at < ?""",
                (delivered_cutoff,),
            )
            delivered_deleted = del_cur.rowcount

        await self.db.commit()
        return {
            "stale_unknown": stale_deleted,
            "delivered": delivered_deleted,
        }

    async def update_status(
        self,
        package_id: int,
        status: str,
        estimated_delivery: str | None = None,
        delivery_window_end: str | None = None,
    ) -> None:
        """Update current_status, estimated_delivery, updated_at, and last_refreshed_at.

        Writing last_refreshed_at here (rather than exposing a separate method)
        means every successful status read — whether via sync_packages or
        track() — is recorded as a refresh. The scheduler uses this to avoid
        calling track() on packages an account sync just wrote.
        """
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE packages SET current_status = ?, estimated_delivery = ?,"
            " delivery_window_end = ?, updated_at = ?, last_refreshed_at = ?,"
            " consecutive_failures = 0 WHERE id = ?",
            (status, estimated_delivery, delivery_window_end, now, now, package_id),
        )
        await self.db.commit()

    async def mark_resolved(self, package_id: int, status: str) -> None:
        """Set status and flag the package as manually resolved.

        Sets ``resolved_manually`` so account-sync and refresh_package status
        writers skip it going forward — otherwise the very next sync just
        overwrites this back to whatever the carrier is still (incorrectly)
        reporting.
        """
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE packages SET current_status = ?, updated_at = ?,"
            " last_refreshed_at = ?, consecutive_failures = 0,"
            " resolved_manually = 1 WHERE id = ?",
            (status, now, now, package_id),
        )
        await self.db.commit()

    async def update_package_tracking_url(
        self, package_id: int, tracking_url: str
    ) -> None:
        """Backfill tracking_url on a package row (discovery started capturing one)."""
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE packages SET tracking_url = ?, updated_at = ? WHERE id = ?",
            (tracking_url, now, package_id),
        )
        await self.db.commit()

    async def update_package_label(self, package_id: int, label: str | None) -> None:
        """Set (or clear, with ``label=None``) the label on a package row.

        Used both to backfill a label during account sync (when the carrier
        now surfaces one it didn't before — e.g. a PostNL parcel synced
        before the GraphQL `title` field was mapped to label) and for a
        user-driven rename via ``TrackingService.update_package_label``.
        """
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE packages SET label = ?, updated_at = ? WHERE id = ?",
            (label, now, package_id),
        )
        await self.db.commit()

    async def update_package_postal_code(
        self, package_id: int, postal_code: str
    ) -> None:
        """Backfill postal_code on a package row.

        Used during account sync when the carrier now surfaces a postal_code
        it didn't before (e.g. a PostNL parcel whose detailsUrl we only
        started mining after v1.20). No-ops if the value is unchanged.
        """
        now = datetime.now(UTC).isoformat()
        await self.db.execute(
            "UPDATE packages SET postal_code = ?, updated_at = ? WHERE id = ?",
            (postal_code, now, package_id),
        )
        await self.db.commit()

    async def mark_refreshed(self, package_id: int, *, failure: bool = False) -> None:
        """Bump last_refreshed_at without changing status.

        Used when a carrier returned a result but status didn't warrant an
        update (e.g. track() returned UNKNOWN and we chose to preserve the
        existing status). Still counts as 'refreshed this cycle' so the
        scheduler won't retry it immediately.

        Pass ``failure=True`` when the refresh yielded nothing useful (transient
        error, empty UNKNOWN result). Increments ``consecutive_failures`` so the
        scheduler can stop polling packages that are permanently unavailable.
        """
        now = datetime.now(UTC).isoformat()
        if failure:
            await self.db.execute(
                "UPDATE packages SET last_refreshed_at = ?, updated_at = ?,"
                " consecutive_failures = consecutive_failures + 1 WHERE id = ?",
                (now, now, package_id),
            )
        else:
            await self.db.execute(
                "UPDATE packages SET last_refreshed_at = ?, updated_at = ? WHERE id = ?",
                (now, now, package_id),
            )
        await self.db.commit()

    # --- Event methods ---

    async def add_event(
        self,
        package_id: int,
        timestamp: datetime,
        status: str,
        description: str,
        location: str | None = None,
        proof_photos: list[str] | None = None,
    ) -> None:
        photos_json = json.dumps(proof_photos) if proof_photos else None
        await self.db.execute(
            """INSERT OR IGNORE INTO tracking_events
               (package_id, timestamp, status, description, location, proof_photos)
               SELECT ?, ?, ?, ?, ?, ?
               WHERE NOT EXISTS (
                   SELECT 1 FROM tracking_events
                   WHERE package_id = ? AND status = ? AND description = ?
               )""",
            (package_id, timestamp.isoformat(), status, description, location, photos_json,
             package_id, status, description),
        )
        if photos_json:
            # The event may already exist from an earlier sync (e.g. before
            # a postal code was on file to unlock PDN's proof photos) — the
            # INSERT OR IGNORE above is a no-op in that case, so backfill
            # the photos onto the existing row instead of losing them.
            await self.db.execute(
                """UPDATE tracking_events SET proof_photos = ?
                   WHERE package_id = ? AND status = ? AND description = ?
                   AND proof_photos IS NULL""",
                (photos_json, package_id, status, description),
            )
        await self.db.commit()

    async def get_events(self, package_id: int) -> list[dict]:
        cursor = await self.db.execute(
            "SELECT * FROM tracking_events WHERE package_id = ? ORDER BY timestamp",
            (package_id,),
        )
        events = [dict(row) for row in await cursor.fetchall()]
        for event in events:
            photos = event.get("proof_photos")
            event["proof_photos"] = json.loads(photos) if photos else None
        return events

    # --- Notification methods ---

    async def has_recent_auth_failure(self, carrier: str, status: str = "auth_failed") -> bool:
        """Check if the most recent notification for *carrier* is already
        a *status* transition.  Returns ``True`` when a duplicate
        notification should be suppressed."""
        cursor = await self.db.execute(
            """SELECT new_status FROM notifications
               WHERE carrier = ?
               ORDER BY created_at DESC LIMIT 1""",
            (carrier,),
        )
        row = await cursor.fetchone()
        return row is not None and row[0] == status

    async def has_unrecovered_cloudflare_alert(self, carrier: str) -> bool:
        """``True`` when the latest notification for *carrier* is a Cloudflare
        challenge and no account of that carrier has synced since."""
        cursor = await self.db.execute(
            """SELECT new_status = 'cloudflare_challenge' AND NOT EXISTS (
                   SELECT 1 FROM accounts
                   WHERE accounts.carrier = notifications.carrier
                     AND accounts.last_synced > notifications.created_at
               )
               FROM notifications
               WHERE carrier = ?
               ORDER BY created_at DESC LIMIT 1""",
            (carrier,),
        )
        row = await cursor.fetchone()
        return row is not None and bool(row[0])

    async def has_alert_since(self, carrier: str, status: str, since: str) -> bool:
        """``True`` when *carrier* got a *status* notification after *since*."""
        cursor = await self.db.execute(
            """SELECT 1 FROM notifications
               WHERE carrier = ? AND new_status = ? AND created_at > ?
               LIMIT 1""",
            (carrier, status, since),
        )
        return await cursor.fetchone() is not None

    async def add_notification(
        self,
        package_id: int | None,
        old_status: str,
        new_status: str,
        tracking_number: str,
        carrier: str,
        label: str | None = None,
        description: str | None = None,
    ) -> int:
        now = datetime.now(UTC).isoformat()
        cursor = await self.db.execute(
            """INSERT INTO notifications
               (package_id, old_status, new_status, tracking_number, carrier, label, description, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (package_id, old_status, new_status, tracking_number, carrier, label, description, now),
        )
        await self.db.commit()
        assert cursor.lastrowid is not None
        return cursor.lastrowid

    async def get_unread_count(self) -> int:
        cursor = await self.db.execute(
            "SELECT COUNT(*) FROM notifications WHERE is_read = 0"
        )
        row = await cursor.fetchone()
        return row[0] if row else 0

    async def list_notifications(
        self, limit: int = 50, offset: int = 0
    ) -> list[dict]:
        cursor = await self.db.execute(
            "SELECT * FROM notifications ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def mark_notification_read(self, notification_id: int) -> bool:
        cursor = await self.db.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = ? AND is_read = 0",
            (notification_id,),
        )
        await self.db.commit()
        return cursor.rowcount > 0

    async def mark_all_read(self) -> int:
        cursor = await self.db.execute(
            "UPDATE notifications SET is_read = 1 WHERE is_read = 0"
        )
        await self.db.commit()
        return cursor.rowcount

    async def delete_old_notifications(self, days: int = 30) -> int:
        cutoff = (datetime.now(UTC) - timedelta(days=days)).isoformat()
        cursor = await self.db.execute(
            "DELETE FROM notifications WHERE created_at < ?", (cutoff,)
        )
        await self.db.commit()
        return cursor.rowcount

    # --- Extension log methods ---

    async def add_extension_log_entries(self, entries: list[dict]) -> None:
        now = datetime.now(UTC).isoformat()
        await self.db.executemany(
            """INSERT INTO extension_logs (ts, level, category, message, data, context, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            [
                (
                    e.get("ts", now),
                    e.get("level", "info"),
                    e.get("category", ""),
                    e.get("message", ""),
                    json.dumps(e["data"]) if e.get("data") is not None else None,
                    e.get("context", "sw"),
                    now,
                )
                for e in entries
            ],
        )
        # Retain only the most recent 2000 entries
        await self.db.execute(
            """DELETE FROM extension_logs WHERE id NOT IN (
               SELECT id FROM extension_logs ORDER BY ts DESC LIMIT 2000)"""
        )
        await self.db.commit()

    async def list_extension_logs(
        self,
        limit: int = 500,
        level: str | None = None,
        context: str | None = None,
        since: str | None = None,
    ) -> list[dict]:
        clauses: list[str] = []
        params: list = []
        if level:
            clauses.append("level = ?")
            params.append(level)
        if context:
            clauses.append("context = ?")
            params.append(context)
        if since:
            clauses.append("ts > ?")
            params.append(since)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.append(limit)
        cursor = await self.db.execute(
            f"SELECT * FROM extension_logs {where} ORDER BY ts DESC LIMIT ?",
            params,
        )
        return [dict(row) for row in await cursor.fetchall()]

    async def clear_extension_logs(self) -> int:
        cursor = await self.db.execute("DELETE FROM extension_logs")
        await self.db.commit()
        return cursor.rowcount

    # --- Push subscription methods ---

    async def add_push_subscription(self, endpoint: str, p256dh: str, auth: str) -> None:
        await self.db.execute(
            """INSERT INTO push_subscriptions (endpoint, p256dh, auth)
               VALUES (?, ?, ?)
               ON CONFLICT(endpoint) DO UPDATE SET p256dh=excluded.p256dh, auth=excluded.auth""",
            (endpoint, p256dh, auth),
        )
        await self.db.commit()

    async def remove_push_subscription(self, endpoint: str) -> None:
        await self.db.execute(
            "DELETE FROM push_subscriptions WHERE endpoint = ?", (endpoint,)
        )
        await self.db.commit()

    async def get_all_push_subscriptions(self) -> list[dict]:
        cursor = await self.db.execute(
            "SELECT endpoint, p256dh, auth FROM push_subscriptions"
        )
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
