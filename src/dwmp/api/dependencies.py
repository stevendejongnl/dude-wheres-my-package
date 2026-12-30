from functools import lru_cache

from dwmp.carriers.amazon import Amazon
from dwmp.carriers.cainiao import Cainiao
from dwmp.carriers.dhl import DHL
from dwmp.carriers.dpd import DPD
from dwmp.carriers.dragonfly import Dragonfly
from dwmp.carriers.dynalogic import Dynalogic
from dwmp.carriers.gls import GLS
from dwmp.carriers.gofo import GoFo
from dwmp.carriers.postnl import PostNL
from dwmp.carriers.trunkrs import Trunkrs
from dwmp.carriers.ups import UPS
from dwmp.services.tracking import TrackingService
from dwmp.services.web_push_notifier import WebPushNotifier
from dwmp.storage.repository import PackageRepository


@lru_cache
def get_repository() -> PackageRepository:
    return PackageRepository()


@lru_cache
def get_web_push_notifier() -> WebPushNotifier:
    return WebPushNotifier(repository=get_repository())


@lru_cache
def get_tracking_service() -> TrackingService:
    return TrackingService(
        repository=get_repository(),
        notifier=get_web_push_notifier(),
        carriers={
            "amazon": Amazon(),
            "postnl": PostNL(),
            "dhl": DHL(),
            "dpd": DPD(),
            "gls": GLS(),
            "trunkrs": Trunkrs(),
            "gofo": GoFo(),
            "ups": UPS(),
            "dragonfly": Dragonfly(),
            "cainiao": Cainiao(),
            "dynalogic": Dynalogic(),
        },
    )
