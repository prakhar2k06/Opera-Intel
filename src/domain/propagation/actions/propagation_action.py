from abc import ABC, abstractmethod

from ...assets.asset import Asset
from ...assets.property import Property
from ...events.domain_event import DomainEvent


class PropagationAction(ABC):
    property: Property

    @abstractmethod
    def calculate_value(self, event: DomainEvent, target_asset: Asset) -> object:
        pass
