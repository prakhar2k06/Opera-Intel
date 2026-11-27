from dataclasses import dataclass

from ...assets.property import Property
from ...events.asset_property_changed_event import AssetPropertyChangedEvent
from ...events.domain_event import DomainEvent
from ..exceptions import InvalidPropagationTriggerDefinitionException
from .propagation_trigger import PropagationTrigger


@dataclass(frozen=True)
class PropertyChangedPropagationTrigger(PropagationTrigger):
    source_property: Property

    def __post_init__(self) -> None:
        if not isinstance(self.source_property, Property):
            raise InvalidPropagationTriggerDefinitionException

    def matches(self, event: DomainEvent) -> bool:
        if not isinstance(event, AssetPropertyChangedEvent):
            return False

        return event.property == self.source_property
