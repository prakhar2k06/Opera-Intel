from dataclasses import dataclass

from ...assets.asset import Asset
from ...assets.property import Property
from ...events.asset_property_changed_event import AssetPropertyChangedEvent
from ..exceptions import InvalidPropagationActionDefinitionException
from .propagation_action import PropagationAction


@dataclass(frozen=True)
class CopySourceValueAction(PropagationAction):
    property: Property

    def __post_init__(self) -> None:
        if not isinstance(self.property, Property):
            raise InvalidPropagationActionDefinitionException

    def calculate_value(
        self, event: AssetPropertyChangedEvent, target_asset: Asset
    ) -> object:
        return event.new_value
