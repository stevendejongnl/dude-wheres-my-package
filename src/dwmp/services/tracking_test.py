from datetime import UTC, datetime, timedelta

import pytest

from dwmp.carriers.base import (
    AuthTokens,
    AuthType,
    CarrierAuthError,
    CarrierBase,
    CarrierTransientError,
    TrackingEvent,
    TrackingResult,
    TrackingStatus,
)
from dwmp.services.tracking import TrackingService
from dwmp.storage.repository import PackageRepository


class StubCarrier(CarrierBase):
    name = "stub"
    auth_type = AuthType.CREDENTIALS

    def __init__(self, result: TrackingResult | None = None) -> None:
        self._result = result or TrackingResult(
            tracking_number="",
            carrier="stub",
            status=TrackingStatus.IN_TRANSIT,
            events=[
                TrackingEvent(
                    timestamp=datetime(2026, 4, 11, 10, 0, tzinfo=UTC),
                    status=TrackingStatus.IN_TRANSIT,
                    description="On its way",
                    location="Amsterdam",
                ),
            ],
        )

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(
            tracking_number=tracking_number,
            carrier=self._result.carrier,
            status=self._result.status,
            estimated_delivery=self._result.estimated_delivery,
            events=self._result.events,
        )

    async def sync_packages(
        self, tokens: AuthTokens, lookback_days: int = 30
    ) -> list[TrackingResult]:
        return [
            TrackingResult(
                tracking_number="SYNCED-001",
                carrier="stub",
                status=TrackingStatus.IN_TRANSIT,
            )
        ]

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        return AuthTokens(access_token="stub-token")


@pytest.fixture
async def repo(tmp_path):
    r = PackageRepository(db_path=tmp_path / "test.db")
    await r.init()
    yield r
    await r.close()


@pytest.fixture
def service(repo):
    return TrackingService(
        repository=repo,
        carriers={"stub": StubCarrier()},
    )


async def test_list_carriers(service: TrackingService):
    assert service.list_carriers() == ["stub"]


async def test_add_and_get_package(service: TrackingService):
    """add_package fetches immediately, so the stub's result is already applied."""
    pkg = await service.add_package(
        tracking_number="TEST1", carrier="stub", label="Test"
    )
    assert pkg["tracking_number"] == "TEST1"

    full = await service.get_package(pkg["id"])
    assert full is not None
    assert len(full["events"]) == 1
    assert full["events"][0]["description"] == "On its way"


async def test_add_package_fetches_immediately(service: TrackingService):
    pkg = await service.add_package(tracking_number="REF1", carrier="stub")
    assert pkg["current_status"] == "in_transit"
    assert len(pkg["events"]) == 1
    assert pkg["events"][0]["description"] == "On its way"


async def test_refresh_package_updates_status(service: TrackingService, repo):
    """Explicit refresh_package still works standalone, independent of add_package."""
    pkg_id = await repo.add_package(tracking_number="REF2", carrier="stub")

    refreshed = await service.refresh_package(pkg_id)
    assert refreshed is not None
    assert refreshed["current_status"] == "in_transit"
    assert len(refreshed["events"]) == 1
    assert refreshed["events"][0]["description"] == "On its way"


async def test_refresh_unknown_carrier_returns_package(repo):
    service = TrackingService(repository=repo, carriers={})
    pkg = await service.add_package(tracking_number="UNK1", carrier="nocarrier")
    result = await service.refresh_package(pkg["id"])
    assert result is not None
    assert result["current_status"] == "unknown"


async def test_refresh_nonexistent_returns_none(service: TrackingService):
    result = await service.refresh_package(999)
    assert result is None


async def test_mark_delivered_sets_status_and_event(service: TrackingService):
    pkg = await service.add_package(tracking_number="STALE1", carrier="stub")
    assert pkg["current_status"] == "in_transit"

    resolved = await service.mark_delivered(pkg["id"])
    assert resolved is not None
    assert resolved["current_status"] == "delivered"
    assert resolved["consecutive_failures"] == 0
    assert any(
        e["description"] == "Marked as delivered manually" for e in resolved["events"]
    )


async def test_mark_delivered_nonexistent_returns_none(service: TrackingService):
    result = await service.mark_delivered(999)
    assert result is None


async def test_update_package_label_renames(service: TrackingService):
    pkg = await service.add_package(
        tracking_number="LBL1", carrier="stub", label="Old"
    )
    updated = await service.update_package_label(pkg["id"], "New")
    assert updated is not None
    assert updated["label"] == "New"


async def test_update_package_label_clears_with_none(service: TrackingService):
    pkg = await service.add_package(
        tracking_number="LBL2", carrier="stub", label="Something"
    )
    updated = await service.update_package_label(pkg["id"], None)
    assert updated is not None
    assert updated["label"] is None


async def test_update_package_label_nonexistent_returns_none(service: TrackingService):
    result = await service.update_package_label(999, "X")
    assert result is None


async def test_update_package_postal_code_sets_and_refreshes(service: TrackingService):
    pkg = await service.add_package(tracking_number="PC1", carrier="stub")
    updated = await service.update_package_postal_code(pkg["id"], "1234AB")
    assert updated is not None
    assert updated["postal_code"] == "1234AB"
    # Confirms refresh_package actually ran (StubCarrier's events persisted).
    assert len(updated["events"]) == 1


async def test_update_package_postal_code_clears_with_none(service: TrackingService):
    pkg = await service.add_package(tracking_number="PC2", carrier="stub", postal_code="1234AB")
    updated = await service.update_package_postal_code(pkg["id"], None)
    assert updated is not None
    assert not updated["postal_code"]


async def test_update_package_postal_code_nonexistent_returns_none(service: TrackingService):
    result = await service.update_package_postal_code(999, "1234AB")
    assert result is None


async def test_update_package_postal_code_survives_refresh_failure(service: TrackingService):
    """A carrier error during the post-save refresh must not lose the saved
    postal code — the row was already updated, just report what we have."""

    class FailingCarrier(CarrierBase):
        name = "failing"
        auth_type = AuthType.CREDENTIALS

        async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
            raise RuntimeError("boom")

        async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30):
            raise NotImplementedError

    repo = service._repository
    service = TrackingService(repository=repo, carriers={"failing": FailingCarrier()})
    pkg_id = await repo.add_package(tracking_number="PC3", carrier="failing", source="manual")

    updated = await service.update_package_postal_code(pkg_id, "1234AB")
    assert updated is not None
    assert updated["postal_code"] == "1234AB"


# --- Notification tests ---


async def test_add_package_creates_notification_on_immediate_fetch(service: TrackingService):
    """The eager fetch inside add_package still goes through the same
    status-change notification path as an explicit refresh."""
    pkg = await service.add_package(tracking_number="NCHG1", carrier="stub")
    assert pkg["current_status"] == "in_transit"

    notifications = await service.list_notifications()
    assert len(notifications) == 1
    assert notifications[0]["old_status"] == "unknown"
    assert notifications[0]["new_status"] == "in_transit"
    assert notifications[0]["tracking_number"] == "NCHG1"


async def test_refresh_no_notification_when_status_unchanged(service: TrackingService):
    # add_package's own immediate fetch already goes unknown -> in_transit
    # (1 notification); both explicit refreshes below are in_transit -> in_transit.
    pkg = await service.add_package(tracking_number="NSAME1", carrier="stub")
    assert len(await service.list_notifications()) == 1

    await service.refresh_package(pkg["id"])
    assert len(await service.list_notifications()) == 1

    await service.refresh_package(pkg["id"])
    assert len(await service.list_notifications()) == 1


async def test_sync_creates_notification_on_status_change(service: TrackingService, repo):
    account_id = await repo.add_account(
        carrier="stub", auth_type="credentials",
        tokens={"access_token": "tok"}, username="user@test.com",
    )

    await service.sync_account(account_id)

    # Synced package went from unknown -> in_transit
    notifications = await service.list_notifications()
    assert len(notifications) == 1
    assert notifications[0]["new_status"] == "in_transit"


async def test_mark_notification_read(service: TrackingService):
    pkg = await service.add_package(tracking_number="MREAD1", carrier="stub")
    await service.refresh_package(pkg["id"])

    assert await service.get_unread_notification_count() == 1

    notifications = await service.list_notifications()
    await service.mark_notification_read(notifications[0]["id"])

    assert await service.get_unread_notification_count() == 0


async def test_mark_all_notifications_read(service: TrackingService):
    pkg1 = await service.add_package(tracking_number="MALL1", carrier="stub")
    await service.refresh_package(pkg1["id"])

    assert await service.get_unread_notification_count() == 1

    count = await service.mark_all_notifications_read()
    assert count == 1
    assert await service.get_unread_notification_count() == 0


# --- validate_account_* tests ---


class FailingCredCarrier(CarrierBase):
    name = "fail-cred"
    auth_type = AuthType.CREDENTIALS

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        return []

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        raise RuntimeError("invalid password")


class FailingTokenCarrier(CarrierBase):
    name = "fail-token"
    auth_type = AuthType.MANUAL_TOKEN

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        raise RuntimeError("token expired")


async def test_validate_credentials_success_returns_tokens_without_persisting(service: TrackingService, repo):
    tokens = await service.validate_account_credentials("stub", "user@test.com", "pw")

    assert tokens.access_token == "stub-token"
    accounts = await repo.list_accounts()
    assert accounts == []


async def test_validate_credentials_failure_raises_carrier_auth_error(repo):
    service = TrackingService(repository=repo, carriers={"fail-cred": FailingCredCarrier()})

    with pytest.raises(CarrierAuthError) as exc_info:
        await service.validate_account_credentials("fail-cred", "u", "p")

    assert exc_info.value.carrier == "fail-cred"
    assert "invalid password" in exc_info.value.message


async def test_validate_credentials_unknown_carrier(service: TrackingService):
    with pytest.raises(ValueError, match="Unknown carrier"):
        await service.validate_account_credentials("nope", "u", "p")


async def test_validate_credentials_wrong_auth_type(repo):
    service = TrackingService(
        repository=repo, carriers={"fail-token": FailingTokenCarrier()},
    )
    with pytest.raises(ValueError, match="does not use credentials"):
        await service.validate_account_credentials("fail-token", "u", "p")


async def test_validate_manual_token_success_does_not_persist(service: TrackingService, repo):
    tokens = await service.validate_account_manual_token("stub", "tok-1", "refresh-1")

    assert tokens.access_token == "tok-1"
    assert tokens.refresh_token == "refresh-1"
    assert await repo.list_accounts() == []


async def test_validate_manual_token_failure_raises_carrier_auth_error(repo):
    service = TrackingService(repository=repo, carriers={"fail-token": FailingTokenCarrier()})

    with pytest.raises(CarrierAuthError) as exc_info:
        await service.validate_account_manual_token("fail-token", "bad-token")

    assert exc_info.value.carrier == "fail-token"
    assert "token expired" in exc_info.value.message


async def test_validate_manual_token_unknown_carrier(service: TrackingService):
    with pytest.raises(ValueError, match="Unknown carrier"):
        await service.validate_account_manual_token("nope", "tok")


async def test_connect_credentials_persists_after_validation(service: TrackingService, repo):
    account = await service.connect_account_credentials("stub", "u@t.com", "pw")

    assert account["carrier"] == "stub"
    accounts = await repo.list_accounts()
    assert len(accounts) == 1


async def test_connect_manual_token_fails_when_token_invalid(repo):
    service = TrackingService(repository=repo, carriers={"fail-token": FailingTokenCarrier()})

    with pytest.raises(CarrierAuthError):
        await service.connect_account_manual_token("fail-token", "bad")

    # Failed connect must not persist a broken account
    assert await repo.list_accounts() == []


class ManualTokenStub(CarrierBase):
    name = "mt-stub"
    auth_type = AuthType.MANUAL_TOKEN

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        return []


async def test_update_manual_token_preserves_username(repo):
    """Token refresh from the extension must not wipe the stored username.

    Regression guard: PostNL (and future extension-driven carriers) persist
    ``username`` on the account row; prior implementation passed
    ``username=None`` on token refresh which NULL-ed that column.
    """
    service = TrackingService(repository=repo, carriers={"mt-stub": ManualTokenStub()})

    account_id = await repo.add_account(
        carrier="mt-stub", auth_type="browser_push",
        tokens={"access_token": "old", "refresh_token": None},
        username="remembered@example.com",
    )

    await service.update_account_manual_token(
        account_id, "mt-stub", "refreshed-token",
    )

    account = await repo.get_account(account_id)
    assert account is not None
    assert account["username"] == "remembered@example.com"
    assert (account["tokens"] or {}).get("access_token") == "refreshed-token"


async def test_update_manual_token_preserves_existing_refresh_token(repo):
    """Token refresh without a new refresh_token must keep the stored one.

    Regression guard: older extension versions PATCHed /accounts/{id}/token
    with only ``access_token``. The previous implementation overwrote
    ``refresh_token`` with ``None`` — wiping the credentials JSON that
    PostNL and other extension-driven carriers rely on for auto-login on
    the next sync. Recovery required the user to re-enter their password.
    """
    service = TrackingService(repository=repo, carriers={"mt-stub": ManualTokenStub()})

    stored_creds = '{"email": "u@example.com", "password": "p"}'
    account_id = await repo.add_account(
        carrier="mt-stub", auth_type="browser_push",
        tokens={"access_token": "old", "refresh_token": stored_creds},
        username="u@example.com",
    )

    # Caller passes refresh_token=None — emulates a PATCH body with only
    # ``access_token`` (the old extension's sync flow).
    await service.update_account_manual_token(
        account_id, "mt-stub", "refreshed-token", refresh_token=None,
    )

    account = await repo.get_account(account_id)
    assert account is not None
    tokens = account["tokens"] or {}
    assert tokens.get("access_token") == "refreshed-token"
    assert tokens.get("refresh_token") == stored_creds


class BrowserPayloadStub(CarrierBase):
    name = "bp-stub"
    auth_type = AuthType.BROWSER_PAYLOAD

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        return []


async def test_sync_account_skips_server_side_for_browser_payload(repo):
    """BROWSER_PAYLOAD carriers (PostNL) must not call sync_packages server-side.

    PostNL is driven entirely via the Chrome extension POSTing to
    ``/accounts/{id}/browser-payload`` — the scheduler and the account-row
    "Sync" button must leave it alone and return an empty list.
    """
    service = TrackingService(repository=repo, carriers={"bp-stub": BrowserPayloadStub()})
    account_id = await repo.add_account(
        carrier="bp-stub", auth_type="browser_payload",
        tokens={"access_token": ""},
        username="u@example.com",
    )

    results = await service.sync_account(account_id)

    assert results == []


# --- CarrierTransientError handling ---

class TransientCarrier(CarrierBase):
    name = "transient"
    auth_type = AuthType.CREDENTIALS

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        raise CarrierTransientError("transient", "connect timeout")

    async def sync_packages(
        self, tokens: AuthTokens, lookback_days: int = 30
    ) -> list[TrackingResult]:
        raise CarrierTransientError("transient", "connect timeout")

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        return AuthTokens(access_token="tok")


async def test_sync_account_does_not_set_auth_failed_on_transient_error(repo):
    """Transient carrier errors must NOT flip the account to auth_failed."""
    service = TrackingService(repository=repo, carriers={"transient": TransientCarrier()})
    account_id = await repo.add_account(
        carrier="transient", auth_type="credentials",
        tokens={"access_token": "tok"}, username="u",
    )
    with pytest.raises(CarrierTransientError):
        await service.sync_account(account_id)

    account = await repo.get_account(account_id)
    assert account["status"] == "connected"


async def test_refresh_package_swallows_transient_error(repo):
    """refresh_package should mark the package refreshed and NOT raise on transient errors."""
    service = TrackingService(repository=repo, carriers={"transient": TransientCarrier()})
    pkg_id = await repo.add_package(tracking_number="TRK1", carrier="transient")

    result = await service.refresh_package(pkg_id)
    assert result is not None

    # Package should be marked as refreshed (last_refreshed_at set)
    pkg = await repo.get_package(pkg_id)
    assert pkg["last_refreshed_at"] is not None


# --- Re-auth probe ---

class RecoveringCarrier(CarrierBase):
    """Carrier whose login succeeds (simulates recovered network)."""
    name = "recovering"
    auth_type = AuthType.CREDENTIALS

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(tracking_number=tracking_number, carrier="recovering", status=TrackingStatus.UNKNOWN)

    async def sync_packages(
        self, tokens: AuthTokens, lookback_days: int = 30
    ) -> list[TrackingResult]:
        return []

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        return AuthTokens(access_token=f"{username}:{password}")


async def test_sync_preserves_status_when_carrier_returns_unknown(repo):
    """Sync should not overwrite a valid status with UNKNOWN (DHL unmapped status bug)."""
    class UnknownSyncCarrier(CarrierBase):
        name = "unknown-sync"
        auth_type = AuthType.CREDENTIALS

        async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
            return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

        async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
            return [TrackingResult(tracking_number="PKG-1", carrier=self.name, status=TrackingStatus.UNKNOWN)]

        async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
            return AuthTokens(access_token="tok")

    carrier = UnknownSyncCarrier()
    service = TrackingService(repository=repo, carriers={"unknown-sync": carrier})

    account_id = await repo.add_account(
        carrier="unknown-sync", auth_type="credentials",
        tokens={"access_token": "tok"}, username="u@test.com",
    )

    # First sync: package created, status written as unknown (no prior status)
    await service.sync_account(account_id)
    pkg = (await service.list_packages())[0]
    assert pkg["current_status"] == "unknown"

    # Manually set to in_transit (simulating a successful refresh via unified API)
    await repo.update_status(pkg["id"], "in_transit")

    # Second sync: carrier returns UNKNOWN again — must NOT overwrite in_transit
    await service.sync_account(account_id)
    pkg = await service.get_package(pkg["id"])
    assert pkg["current_status"] == "in_transit"


async def test_sync_does_not_overwrite_manually_resolved_package(repo):
    """A package the user marked delivered must survive the next sync,
    even when the carrier still reports its old (stale) status — this is
    exactly the Amazon self-delivery bug "Mark delivered" exists to fix."""
    class StuckCarrier(CarrierBase):
        name = "stuck"
        auth_type = AuthType.CREDENTIALS

        async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
            return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.IN_TRANSIT)

        async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
            return [
                TrackingResult(
                    tracking_number="PKG-STUCK",
                    carrier=self.name,
                    status=TrackingStatus.IN_TRANSIT,
                    events=[
                        TrackingEvent(
                            timestamp=datetime(2026, 8, 5, tzinfo=UTC),
                            status=TrackingStatus.IN_TRANSIT,
                            description="Still delayed",
                        ),
                    ],
                )
            ]

        async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
            return AuthTokens(access_token="tok")

    carrier = StuckCarrier()
    service = TrackingService(repository=repo, carriers={"stuck": carrier})

    account_id = await repo.add_account(
        carrier="stuck", auth_type="credentials",
        tokens={"access_token": "tok"}, username="u@test.com",
    )

    await service.sync_account(account_id)
    pkg = (await service.list_packages())[0]
    assert pkg["current_status"] == "in_transit"

    resolved = await service.mark_delivered(pkg["id"])
    assert resolved["current_status"] == "delivered"

    # Carrier still (incorrectly) reports in_transit on the next sync —
    # the manual resolution must stick.
    await service.sync_account(account_id)
    pkg = await service.get_package(pkg["id"])
    assert pkg["current_status"] == "delivered"


async def test_refresh_preserves_status_when_unknown_result_has_events(repo):
    """track() returning UNKNOWN *with* events (unmapped carrier phrase) must
    not downgrade a delivered package back to unknown (PostNL pickup-point bug)."""
    class UnknownWithEventsCarrier(CarrierBase):
        name = "unk-events"
        auth_type = AuthType.MANUAL_TOKEN

        async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
            return TrackingResult(
                tracking_number=tracking_number,
                carrier=self.name,
                status=TrackingStatus.UNKNOWN,
                events=[TrackingEvent(
                    timestamp=datetime(2026, 7, 8, 14, 41, tzinfo=UTC),
                    status=TrackingStatus.UNKNOWN,
                    description="Zending is afgehaald bij PostNL-punt",
                )],
            )

        async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
            return []

        async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
            return AuthTokens(access_token="tok")

    service = TrackingService(repository=repo, carriers={"unk-events": UnknownWithEventsCarrier()})
    pkg = await service.add_package(tracking_number="PNT-1", carrier="unk-events")
    await repo.update_status(pkg["id"], "delivered")

    refreshed = await service.refresh_package(pkg["id"])
    assert refreshed is not None
    assert refreshed["current_status"] == "delivered"
    # events still appended for the timeline
    assert any("afgehaald" in e["description"] for e in refreshed["events"])


class LabeledSyncCarrier(CarrierBase):
    name = "labeled"
    auth_type = AuthType.CREDENTIALS

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        raise NotImplementedError

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        return [
            TrackingResult(
                tracking_number="TRK-LABEL",
                carrier="labeled",
                status=TrackingStatus.IN_TRANSIT,
                label="Hashop",
            )
        ]

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        return AuthTokens(access_token="stub-token")


async def test_sync_account_backfills_label_on_existing_package(repo):
    """An existing package synced before label-mapping existed gets it backfilled."""
    service = TrackingService(repository=repo, carriers={"labeled": LabeledSyncCarrier()})
    account_id = await repo.add_account(
        carrier="labeled", auth_type="credentials",
        tokens={"access_token": "token"},
        username="user@test.com",
    )
    await repo.add_package(
        tracking_number="TRK-LABEL", carrier="labeled", account_id=account_id, source="account",
    )

    await service.sync_account(account_id)

    pkg = await repo.find_package("TRK-LABEL", "labeled")
    assert pkg["label"] == "Hashop"


async def test_validate_account_credentials_by_id_recovers_auth_failed(repo):
    """A stuck auth_failed account transitions back to connected when login succeeds."""
    carrier = RecoveringCarrier()
    service = TrackingService(repository=repo, carriers={"recovering": carrier})

    account_id = await repo.add_account(
        carrier="recovering", auth_type="credentials",
        tokens={"access_token": "user@test.com:secret"},
        username="user@test.com",
    )
    await repo.update_account_status(account_id, "auth_failed", "Transient failure")

    await service.validate_account_credentials_by_id(account_id)

    account = await repo.get_account(account_id)
    assert account["status"] == "connected"


class EmptyUnknownCarrier(CarrierBase):
    """track() and sync both return an UNKNOWN result with no events —
    a parcel the carrier simply can't resolve (orphaned return label,
    retailer-side barcode)."""
    name = "empty-unknown"
    auth_type = AuthType.CREDENTIALS

    async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
        return TrackingResult(
            tracking_number=tracking_number, carrier=self.name,
            status=TrackingStatus.UNKNOWN,
        )

    async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
        return [TrackingResult(
            tracking_number="ORPH-1", carrier=self.name,
            status=TrackingStatus.UNKNOWN,
        )]

    async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
        return AuthTokens(access_token="tok")


async def test_refresh_empty_unknown_increments_failures_from_unknown(repo):
    """A package stuck at UNKNOWN whose refresh keeps returning nothing must
    accumulate consecutive_failures — otherwise it never trips the scheduler's
    skip threshold and lingers on the Active list forever."""
    service = TrackingService(repository=repo, carriers={"empty-unknown": EmptyUnknownCarrier()})
    # add_package's own immediate fetch already counts as the 1st failure.
    pkg = await service.add_package(tracking_number="ORPH-1", carrier="empty-unknown")
    assert pkg["current_status"] == "unknown"
    assert pkg["consecutive_failures"] == 1

    for expected in (2, 3, 4):
        refreshed = await service.refresh_package(pkg["id"])
        assert refreshed["current_status"] == "unknown"
        assert refreshed["consecutive_failures"] == expected


async def test_sync_empty_unknown_increments_failures_on_stuck_package(repo):
    """Same guarantee via the account-sync path."""
    service = TrackingService(repository=repo, carriers={"empty-unknown": EmptyUnknownCarrier()})
    account_id = await repo.add_account(
        carrier="empty-unknown", auth_type="credentials",
        tokens={"access_token": "tok"}, username="u@test.com",
    )

    await service.sync_account(account_id)
    pkg = (await service.list_packages())[0]
    assert pkg["current_status"] == "unknown"
    assert pkg["consecutive_failures"] == 0  # freshly created

    await service.sync_account(account_id)
    await service.sync_account(account_id)
    pkg = await service.get_package(pkg["id"])
    assert pkg["consecutive_failures"] == 2


async def test_sync_bare_order_id_reconciles_with_shipment_row(repo):
    """Amazon drops the ship-track link once an order is delivered, so a later
    scrape re-keys it by the bare order ID. That must reconcile against the
    existing orderId#shipmentId row, not spawn a duplicate that downgrades a
    delivered order back to in_transit."""
    class BareOrderCarrier(CarrierBase):
        name = "amazon"
        auth_type = AuthType.CREDENTIALS

        async def track(self, tracking_number: str, **kwargs: str) -> TrackingResult:
            return TrackingResult(tracking_number=tracking_number, carrier=self.name, status=TrackingStatus.UNKNOWN)

        async def sync_packages(self, tokens: AuthTokens, lookback_days: int = 30) -> list[TrackingResult]:
            return [TrackingResult(
                tracking_number="171-0000000-0000001",
                carrier=self.name,
                status=TrackingStatus.IN_TRANSIT,
                events=[TrackingEvent(
                    timestamp=datetime(2026, 7, 31, tzinfo=UTC),
                    status=TrackingStatus.IN_TRANSIT,
                    description="Onderweg, maar vertraagd",
                )],
            )]

        async def login(self, username: str, password: str, **kwargs: str) -> AuthTokens:
            return AuthTokens(access_token="tok")

    service = TrackingService(repository=repo, carriers={"amazon": BareOrderCarrier()})
    canonical_id = await repo.add_package(
        tracking_number="171-0000000-0000001#DYbZV7SKJ", carrier="amazon",
        source="account",
    )
    await repo.update_status(canonical_id, "delivered")

    account_id = await repo.add_account(
        carrier="amazon", auth_type="credentials",
        tokens={"access_token": "tok"}, username="u@test.com",
    )
    await service.sync_account(account_id)

    packages = await service.list_packages()
    assert len(packages) == 1
    assert packages[0]["tracking_number"] == "171-0000000-0000001#DYbZV7SKJ"
    assert packages[0]["current_status"] == "delivered"
    full = await service.get_package(canonical_id)
    assert full["events"] == []


async def test_cloudflare_alert_repeats_only_after_a_successful_sync(
    service: TrackingService, repo,
):
    account_id = await repo.add_account("dpd", "browser_push", tokens={})

    assert await service.notify_cloudflare_challenge("dpd") is True
    assert await service.notify_cloudflare_challenge("dpd") is False

    await repo.update_account_last_synced(account_id)

    assert await service.notify_cloudflare_challenge("dpd") is True
    assert await service.notify_cloudflare_challenge("dpd") is False


async def test_stale_sync_alerts_once_until_the_next_successful_sync(
    service: TrackingService, repo,
):
    account_id = await repo.add_account("postnl", "browser_payload", tokens={})

    async def alerts(hours_later: int) -> list[str]:
        now = datetime.now(UTC) + timedelta(hours=hours_later)
        stale = await service.notify_stale_syncs(max_age_hours=6, now=now)
        return [account["carrier"] for account in stale]

    assert await alerts(5) == []
    assert await alerts(7) == ["postnl"]
    assert await alerts(8) == []

    await repo.update_account_last_synced(account_id)

    assert await alerts(5) == []
    assert await alerts(7) == ["postnl"]


async def test_reported_sync_failure_shows_on_account_and_alerts_on_the_second(
    service: TrackingService, repo,
):
    account_id = await repo.add_account("postnl", "browser_payload", tokens={})

    assert await service.report_sync_failure(account_id, "Login failed") is False
    account = await repo.get_account(account_id)
    assert (account["status"], account["status_message"]) == ("error", "Login failed")

    assert await service.report_sync_failure(account_id, "Login failed") is True
    assert await service.report_sync_failure(account_id, "Login failed") is False
    stale = await service.notify_stale_syncs(
        max_age_hours=6, now=datetime.now(UTC) + timedelta(hours=7),
    )
    assert stale == []


async def test_server_poll_keeps_the_failure_of_a_browser_account(repo):
    service = TrackingService(repository=repo, carriers={"dpd": BrowserPushStub()})
    account_id = await repo.add_account("dpd", "browser_push", tokens={})
    await service.report_sync_failure(account_id, "Login failed")

    await service.sync_account(account_id)

    assert (await repo.get_account(account_id))["status"] == "error"


async def test_cloudflare_alert_stays_quiet_after_a_stale_sync_alert(
    service: TrackingService, repo,
):
    await repo.add_account("dpd", "browser_push", tokens={})
    assert await service.notify_cloudflare_challenge("dpd") is True
    await service.notify_stale_syncs(
        max_age_hours=6, now=datetime.now(UTC) + timedelta(hours=7),
    )

    assert await service.notify_cloudflare_challenge("dpd") is False


class BrowserPushStub(StubCarrier):
    name = "dpd"
    auth_type = AuthType.BROWSER_PUSH


async def test_reported_failure_of_a_server_synced_account_is_ignored(
    service: TrackingService, repo,
):
    account_id = await repo.add_account("stub", "credentials", tokens={})

    for _ in range(2):
        assert await service.report_sync_failure(account_id, "No sync URL") is False

    assert (await repo.get_account(account_id))["status"] == "connected"
